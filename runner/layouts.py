"""How much does the order of the functions in memory change the times?

Usage: LEAN_NATIVE_DIR=<checkout> runner/layouts.py --out FILE [program ...]
Compiles naive C, expert C, stock Lean and lean-native once, links each in the normal order and in 8 random ones
(lld --shuffle-sections), and times the 9 links in turns on one core with the small input. The C programs are linked
with lld here and the published ones are not, so their normal order is not the published program."""
import argparse, concurrent.futures as cf, json, os, random, shutil, statistics as st, time
from pathlib import Path
import bench, build, host
from suite import ONE, PROGRAMS, X86
SEEDS, ROUNDS, TARGET_NS = range(1, 9), 7, 25e6
VERSIONS = ("c_naive", "c_expert", "lean_stock", "lean_native")
L = build.B / "layouts"
LOADER = "/lib64/ld-linux-x86-64.so.2" if X86 else "/lib/ld-linux-aarch64.so.1"  # clang without the Nix wrapper names none, and lld has no default
def link(p, t):
    """Compile with the suite's own commands, with every function in its own section, and link 9 times."""
    d = L / p; d.mkdir(parents=True); w = d / "work"; cmds = dict(build.all_commands(p, t)); o = lambda v: d / f"{v}.o"
    env = {**os.environ, "PATH": f"{Path(t['lean']).parent}:{os.environ['PATH']}", "LEAN_NATIVE_TELEMETRY": "off", "LEAN_NUM_THREADS": "1", "LEAN_NATIVE_CACHE_DISABLE": "1"}
    def objects(c, v): i = c.index("-o"); return [x for x in c[:i] + c[i + 2:] if x != "-lm"] + ["-ffunction-sections", "-c", "-o", o(v)]
    for v in ("c_naive", "c_expert"): build.sh(objects(cmds[v][0], v))
    build.sh(cmds["lean_stock"][0], env=env); build.sh(objects(cmds["lean_stock"][1], "lean_stock"), env=env)
    c = cmds["lean_native"][0]; whole = d / "whole"
    build.sh([{str(build.B / f"{p}.lean_native"): whole, str(build.B / f"{p}.receipt.json"): d / "receipt.json"}.get(str(x), x) for x in c], env={**env, "LEAN_NATIVE_KEEP_WORK_DIR": str(w)}, cwd=d)
    lld = ["-fuse-ld=lld", f"-B{Path(t['lean']).parent}", f"-Wl,--dynamic-linker={LOADER}", "-pthread"]
    for s in (0, *SEEDS):
        order = [f"-Wl,--shuffle-sections=.text*={s}"] if s else []; out = lambda v: ["-o", L / f"{p}.{v}.{s}"]
        for v in ("c_naive", "c_expert"): build.sh([t["clang"], *lld, o(v), "-lm", *order, *out(v)])
        build.sh([t["leanc"], "-O3", o("lean_stock"), *order, *out("lean_stock")], env=env)
        build.sh([t["leanc"], "-O3", "-flto=thin", "-ffat-lto-objects", "-Wl,--fat-lto-objects", w / "lnir.o", w / "stock.o", *order, *out("lean_native")], env=env)
    if (L / f"{p}.lean_native.0").read_bytes() != whole.read_bytes(): raise SystemExit(f"{p}: linking lean-native's objects again gives another program than lean-native itself")
def measure(p, v, probe):
    """-> median ns of each link, for one iteration count that takes about TARGET_NS"""
    n = PROGRAMS[p][0]; run = lambda s, k: bench.execute(p, f"{v}.{s}", n, k, ONE)
    if run(0, 4)[0][:3] != bench.execute(p, "c_naive.0", n, 4, ONE)[0][:3]: raise SystemExit(f"WRONG ANSWER {p}/{v}")
    k = 4  # the first iteration is not timed
    while (ns := int(run(0, k)[0][3])) < TARGET_NS / 4 and k < 1 << 24: k *= 4
    k = 1 + max(3, round(TARGET_NS * (k - 1) / ns))
    times = {s: [] for s in (0, *SEEDS)}; want = run(0, k)[0][:3]; dropped = 0
    for _ in range(ROUNDS):
        seq = list(times); random.shuffle(seq)
        for s in seq:
            for _ in range(20):
                before = probe(ONE) if probe else 0; f, why = run(s, k)
                if f[:3] != want: raise SystemExit(f"WRONG ANSWER {p}/{v} order {s}")
                if probe and probe.slowdown(max(before, probe(ONE)), 1) > bench.PROBE_LIMIT: why = "the probe was slow"
                if not why: break
                dropped += 1; bench.wait_quiet(ONE)
            else: raise SystemExit(f"{p}/{v}: 20 disturbed runs in a row, the last one because {why}")
            times[s].append(int(f[3]) / (k - 1))
    return {"iterations": k, "dropped": dropped, "samples_ns": [times[s] for s in times]}
def main():
    a = argparse.ArgumentParser(); a.add_argument("--out", required=True); a.add_argument("programs", nargs="*"); a = a.parse_args()
    if unknown := set(a.programs) - set(PROGRAMS): raise SystemExit(f"no such program: {', '.join(sorted(unknown))}")
    build.check_cpu(); t = build.tools(); build.check_lean(t); build.check_fresh(t)
    if s := build.switches(): raise SystemExit(f"unset {', '.join(s)}: this measures lean-native's default settings")
    shutil.rmtree(L, ignore_errors=True); L.mkdir(parents=True); programs = a.programs or list(PROGRAMS)
    with cf.ThreadPoolExecutor(int(os.environ.get("JOBS", 4))) as ex: list(ex.map(lambda p: link(p, t), programs))
    if X86: build.sh([t["clang"], "-O2", "-pthread", "-o", L / "probe", build.ROOT / "common/probe.c"])
    os.sched_setaffinity(0, bench.away()); bench.B = L; probe = bench.Probe() if X86 else None; random.seed(1)
    res = {"schema": "native-benchmarks.layouts.v1", "date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "host": host.describe(), "suite": bench.suite_commit(),
           "lean_native": build.sh(["git", "-C", build.LEAN_NATIVE, "describe", "--always", "--dirty", "--abbrev=40"]).strip(), "target_cpu": os.environ.get("TARGET_CPU") or "default",
           "input": "small", "cpus": ONE, "seeds": [0, *SEEDS], "note": "Seed 0 is the normal order. `factors` are medians divided by the median over the random orders.", "programs": {}}
    for p in programs:
        row = res["programs"][p] = {}
        for v in VERSIONS:
            m = measure(p, v, probe); med = [st.median(x) for x in m["samples_ns"]]; mid = st.median(med[1:])
            row[v] = {"median_ns": mid, "factors": [round(x / mid, 3) for x in med], "spread": round(max(med) / min(med), 3), **m}
        print(f"{p:15} " + "  ".join(f"{v} {r['factors'][0]:.2f} ({min(r['factors']):.2f}-{max(r['factors']):.2f})" for v, r in row.items()), flush=True); bench.save(Path(a.out).absolute(), res)
if __name__ == "__main__": main()
