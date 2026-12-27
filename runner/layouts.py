"""How much does the order of the functions in memory change the times?

Usage: LEAN_NATIVE_DIR=<checkout> runner/layouts.py --out FILE [program ...]
Compiles naive C, expert C, stock Lean and lean-native once, links each in the normal order and in 8 random ones
(lld --shuffle-sections), and times the 9 links in turns on one core with the small input. The C programs are linked
with lld here and the published ones are not, so their normal order is not the published program.
Works in build/layouts. The file is only written if naive C gives the same answers for every input that was timed."""
import argparse, concurrent.futures as cf, json, os, random, shutil, statistics as st, subprocess, time
from pathlib import Path
import bench, build, host
from suite import ONE, PROGRAMS, X86
SEEDS, ROUNDS, TARGET_NS, CHECK_NS = range(1, 9), 7, 25e6, 30e9  # CHECK_NS: how long naive C may take to check the answer of a fast version
VERSIONS = ("c_naive", "c_expert", "lean_stock", "lean_native")
L = build.ROOT / "build/layouts"
LOADER = "/lib64/ld-linux-x86-64.so.2" if X86 else "/lib/ld-linux-aarch64.so.1"  # clang without the Nix wrapper names none, and lld has no default
def link(p, t):
    """Compile with the suite's own commands, with every function in its own section, and link 9 times."""
    d = L / p; d.mkdir(parents=True); w = d / "work"; cmds = dict(build.all_commands(p, t)); o = lambda v: d / f"{v}.o"
    env = {**os.environ, "PATH": f"{Path(t['lean']).parent}:{os.environ['PATH']}", "TMPDIR": str(d), "LEAN_NATIVE_TELEMETRY": "off", "LEAN_NUM_THREADS": "1", "LEAN_NATIVE_CACHE_DISABLE": "1"}
    def objects(c, v): i = c.index("-o"); return [x for x in c[:i] + c[i + 2:] if x != "-lm"] + ["-ffunction-sections", "-c", "-o", o(v)]
    for v in ("c_naive", "c_expert"): build.sh(objects(cmds[v][0], v), env=env)
    build.sh(cmds["lean_stock"][0], env=env); build.sh(objects(cmds["lean_stock"][1], "lean_stock"), env=env)
    build.sh(cmds["lean_native"][0], env={**env, "LEAN_NATIVE_KEEP_WORK_DIR": str(w)}, cwd=d)
    lld = ["-fuse-ld=lld", f"-B{Path(t['lean']).parent}", f"-Wl,--dynamic-linker={LOADER}", "-pthread"]
    for s in (0, *SEEDS):
        order = [f"-Wl,--shuffle-sections=.text*={s}"] if s else []; out = lambda v: ["-o", L / f"{p}.{v}.{s}"]
        for v in ("c_naive", "c_expert"): build.sh([t["clang"], *lld, o(v), "-lm", *order, *out(v)], env=env)
        build.sh([t["leanc"], "-O3", o("lean_stock"), *order, *out("lean_stock")], env=env)
        build.sh([t["leanc"], "-O3", "-flto=thin", "-ffat-lto-objects", "-Wl,--fat-lto-objects", w / "lnir.o", w / "stock.o", *order, *out("lean_native")], env=env)
    if (L / f"{p}.lean_native.0").read_bytes() != (L / f"{p}.lean_native").read_bytes(): raise SystemExit(f"{p}: linking lean-native's objects again gives another program than lean-native itself")
def measure(p, v, probe, most=1 << 24):
    """Time the 9 links of one version with one iteration count, which takes about TARGET_NS and is at most `most`."""
    n = PROGRAMS[p][0]; dropped = []; probes = []
    def run(s, k):
        for _ in range(20):
            ns = probe(ONE) if probe else 0; f, why = bench.execute(p, f"{v}.{s}", n, k, ONE); ns = max(ns, probe(ONE)) if probe else 0
            if not why and probe and probe.slowdown(ns, 1) > bench.PROBE_LIMIT: why = "the probe was slow"
            if not why: probes.append(ns); return f
            dropped.append(why); bench.wait_quiet(ONE)
        raise SystemExit(f"{p}/{v}: 20 disturbed runs in a row, the last one because {why}")
    k = 4  # the first iteration is not timed
    while (ns := int(run(0, k)[3])) < TARGET_NS / 4 and k < most: k *= 4
    k = min(most, 1 + max(3, round(TARGET_NS * (k - 1) / max(ns, 1)))); probes.clear()
    times = {s: [] for s in (0, *SEEDS)}; want = run(0, k)[:3]
    for _ in range(ROUNDS):
        seq = list(times); random.shuffle(seq)
        for s in seq:
            if (f := run(s, k))[:3] != want: raise SystemExit(f"WRONG ANSWER {p}/{v} order {s}: {f[:3]} expected {want}")
            times[s].append(int(f[3]) / (k - 1))
    med = [st.median(x) for x in times.values()]; mid = st.median(med[1:])
    return {"median_ns": mid, "factors": [round(x / mid, 3) for x in med], "spread": round(max(med) / min(med), 3), "iterations": k, "answer": want,
            "dropped": dropped, **({"probe_max_ns": max(probes)} if probe else {}), "samples_ns": list(times.values())}
def measure_all(p, probe):
    row = {"c_naive": measure(p, "c_naive", probe)}; most = max(4, int(CHECK_NS / row["c_naive"]["median_ns"]))
    for v in VERSIONS[1:]: row[v] = measure(p, v, probe, most)
    print(f"{p:15} " + "  ".join(f"{v} {r['factors'][0]:.2f} ({min(r['factors']):.2f}-{max(r['factors']):.2f})" for v, r in row.items()), flush=True); return row
def recheck(rows, probe):
    """A quieter moment later on can show that a neighbour was there all the time: measure these programs again."""
    for _ in range(5):
        late = [p for p, row in rows.items() if any(probe.slowdown(m["probe_max_ns"], 1) > bench.PROBE_LIMIT for m in row.values())]
        if not late: return
        for p in late: print(f"{p}: again, the machine was not quiet"); rows[p] = measure_all(p, probe)
    raise SystemExit("the machine does not become quiet")
def reference(p, k):
    return subprocess.run([L / f"{p}.c_naive.0", str(PROGRAMS[p][0]), str(k)], capture_output=True, text=True, check=True, env={**bench.ENV, "THREADS": "1"}, preexec_fn=lambda: os.sched_setaffinity(0, bench.ALL)).stdout.split()[:3]
def check(rows, jobs):
    """Naive C computes every answer again, with the same iterations. After the timing, because it takes long."""
    todo = sorted({(-m["iterations"] * row["c_naive"]["median_ns"], p, m["iterations"]) for p, row in rows.items() for m in row.values()})
    with cf.ThreadPoolExecutor(jobs) as ex: right = dict(ex.map(lambda x: (x[1:], reference(*x[1:])), todo))
    if bad := [f"{p}/{v}" for p, row in rows.items() for v, m in row.items() if m["answer"] != right[p, m["iterations"]]]: raise SystemExit(f"WRONG ANSWER, another one than naive C: {', '.join(bad)}")
def main():
    a = argparse.ArgumentParser(); a.add_argument("--out", required=True); a.add_argument("programs", nargs="*"); a = a.parse_args(); jobs = int(os.environ.get("JOBS", 4))
    if unknown := set(a.programs) - set(PROGRAMS): raise SystemExit(f"no such program: {', '.join(sorted(unknown))}")
    if not ONE: raise SystemExit("no core to measure on: suite.py leaves the first one to the system, and on the DGX Spark uses the Cortex-X925 ones")
    build.check_cpu(); t = build.tools(); build.check_lean(t); build.check_fresh(t)
    if s := build.switches(): raise SystemExit(f"unset {', '.join(s)}: this measures lean-native's default settings")
    shutil.rmtree(L, ignore_errors=True); L.mkdir(parents=True); programs = a.programs or list(PROGRAMS)
    build.B = bench.B = L; build.USE_RATTLE = False  # everything is written to this folder
    with cf.ThreadPoolExecutor(jobs) as ex: list(ex.map(lambda p: link(p, t), programs))
    if X86: build.sh([t["clang"], "-O2", "-pthread", "-o", L / "probe", build.ROOT / "common/probe.c"])
    os.sched_setaffinity(0, bench.away()); probe = bench.Probe() if X86 else None; random.seed(1)
    res = {"schema": "native-benchmarks.layouts.v1", "date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "host": host.describe(), "suite": bench.suite_commit(),
           "lean_native": build.sh(["git", "-C", build.LEAN_NATIVE, "describe", "--always", "--dirty", "--abbrev=40"]).strip(), "target_cpu": os.environ.get("TARGET_CPU") or "default",
           "input": "small", "cpus": ONE, "seeds": [0, *SEEDS], "note": "Seed 0 is the normal order. `factors` are medians divided by the median over the random orders."}
    rows = {p: measure_all(p, probe) for p in programs}
    if probe: recheck(rows, probe); res["probe"] = {"best_ns": probe.best[1]}
    check(rows, jobs); bench.save(Path(a.out).absolute(), {**res, "programs": rows}); print("naive C gives the same answers")
if __name__ == "__main__": main()
