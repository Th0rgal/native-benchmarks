"""Build and time the blind suite, as blind/PROTOCOL.md says.

Usage: LANES_DIR=<folder with one checkout per configuration> blind/run.py --suite DIR --configs FILE --out FILE [program ...]

DIR has common/ and programs/<name>/ like this repository, and suite.json: {name: {"small": n, "large": n, ...}}.
For a rehearsal with the known programs DIR is this repository, and blind/SIZES.json has the sizes.
FILE lists the configurations of lean-native: [{"id", "commit", "flags", "switches", "cpu": "generic" or "exact", "build", "files"}].
Everything is built in build/blind. A finished program and input is saved at once; the same command goes on after an interruption.
A failure of lean-native is a result. A failure of the machine or of this script stops it."""
import argparse, concurrent.futures as cf, hashlib, json, os, random, re, shutil, signal, statistics as st, subprocess, sys, threading, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "runner"))
import bench, build, host
from layouts import LOADER
from suite import ONE, X86
SEEDS, ROUNDS, TARGET_NS = range(1, 9), {"small": 7, "large": 3}, 25e6
TIMED, PROCESS_NS, CHECK_NS = 3, 5e9, 60e9  # timed iterations at least; more only while a process takes less than PROCESS_NS and naive C can check the answer in CHECK_NS
FACTOR, GRACE = 10, 10  # the limit of one run, in times of stock Lean; seconds that a process gets on top
MEMORY, COMPILE = 16 << 30, 600  # bytes; seconds
B = ROOT / "build/blind"
OTHERS = ("c_naive", "c_naive_alloc", "c_expert", "lean_stock", "lean_stock_generic")
STRICT = "-ffp-contract=off"
class NotBuilt(Exception): """This version does not compile. That is a result."""
def pids(session):
    """Processes of a session with their resident bytes."""
    for d in Path("/proc").iterdir():
        if d.name.isdigit():
            try:
                if int((d / "stat").read_text().rsplit(")", 1)[1].split()[3]) == session: yield int(d.name), int((d / "statm").read_text().split()[1]) * os.sysconf("SC_PAGE_SIZE")
            except (OSError, IndexError): pass
def limited(cmd, seconds=COMPILE, memory=MEMORY, **kw):
    """Run a compiler with all its children in a session of its own, and stop all of them at a limit."""
    p = subprocess.Popen([str(c) for c in cmd], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", start_new_session=True, **kw)
    out = []; t = threading.Thread(target=lambda: out.append(p.stdout.read())); t.start(); end = time.monotonic() + seconds; why = None
    while p.poll() is None and not why:
        time.sleep(0.1)
        if time.monotonic() > end: why = f"more than {seconds:g} s"
        elif sum(m for _, m in pids(p.pid)) > memory: why = f"more than {memory >> 30} GB of memory"
    if why:
        for q, _ in pids(p.pid):
            try: os.kill(q, signal.SIGKILL)
            except ProcessLookupError: pass
        p.wait()
    t.join()
    if why or p.returncode: raise NotBuilt(why or f"exit {p.returncode}: " + (next((l for l in out[0].splitlines() if "error" in l), "") or out[0][-300:]).strip()[:300])
def linker(trace, tmp):
    """The command with which ld.lld made the program, from strace's log: configurations link in different ways."""
    found = []
    for l in trace.read_text(errors="replace").splitlines():
        if (m := re.search(r'execve\(("[^"]*/ld\.lld"), \[(.*?)\], (?:\[|0x)', l)) and not re.search(r"= -1 \w+ \(.*\)$", l):  # not the places where it was looked for in vain
            a = [json.loads(m[1]), *[json.loads(q) for q in re.findall(r'"(?:[^"\\]|\\.)*"', m[2])][1:]]
            if "-dynamic-linker" in a: found.append(a)
    if not found: raise SystemExit(f"{trace} names no ld.lld that links a program")
    return found[-1]
def replaced(receipt): return receipt.get("kernel", {}).get("path") == "kernel"
def sha(f): return build.sha256(f)
def orders(name, make):
    """Link in the normal order and in 8 random ones; `make` gets the options and the output."""
    for s in (0, *SEEDS): make([f"--shuffle-sections=.text*={s}"] if s else [], B / f"{name}.{s}")
    if len({sha(B / f"{name}.{s}") for s in (0, *SEEDS)}) < 3: raise SystemExit(f"{name}: the random orders are all the same program")
ALLOCATOR = """#include <errno.h>
#include <stddef.h>
#include <stdlib.h>
#include "%s/include/lean/mimalloc.h"
void lean_internal_panic_out_of_memory(void) { abort(); }
void *malloc(size_t n) { return mi_malloc(n); }
void free(void *p) { mi_free(p); }
void *calloc(size_t n, size_t s) { return mi_calloc(n, s); }
void *realloc(void *p, size_t n) { return mi_realloc(p, n); }
void *reallocarray(void *p, size_t n, size_t s) { return mi_reallocarray(p, n, s); }
void *aligned_alloc(size_t a, size_t n) { return mi_aligned_alloc(a, n); }
void *memalign(size_t a, size_t n) { return mi_memalign(a, n); }
int posix_memalign(void **p, size_t a, size_t n) { return mi_posix_memalign(p, a, n); }
void *valloc(size_t n) { return mi_valloc(n); }
void *pvalloc(size_t n) { return mi_pvalloc(n); }
size_t malloc_usable_size(void *p) { return mi_usable_size(p); }
"""
def lean_allocator(t):
    """What to link so that a C program and the C library use the allocator of Lean's own objects (mimalloc, from stock Lean's libleanrt.a). The program is compiled as without it."""
    top = Path(build.sh([t["lean"], "--print-prefix"]).strip()); o = B / "alloc.o"; (B / "alloc.c").write_text(ALLOCATOR % top)
    build.sh([t["clang"], "-O3", "-fno-builtin", "-c", B / "alloc.c", "-o", o]); return [o, top / "lib/lean/libleanrt.a", *(top / "lib" / f"lib{x}.a" for x in ("c++", "c++abi", "unwind"))]
def build_c(suite, p, v, t, alloc=()):
    d = folder(suite, p); src = d / ("naive.c" if v.startswith("c_naive") else "expert_x86.c" if X86 and (d / "expert_x86.c").exists() else "expert.c"); o = B / f"{p}.{v}.o"
    build.sh([t["clang"], "-O3", *build.CFLAGS, STRICT, "-ffunction-sections", "-pthread", "-c", src, "-o", o])
    orders(f"{p}.{v}", lambda opt, out: build.sh([t["clang"], "-fuse-ld=lld", f"-B{Path(t['lean']).parent}", f"-Wl,--dynamic-linker={LOADER}", "-pthread", o, *alloc, "-lm", *[f"-Wl,{x}" for x in opt], "-o", out]))
def folder(suite, p):
    """The original of a variant can be left out of the suite: it is then the one of this repository."""
    d = suite / "programs" / p; return d if d.exists() else ROOT / "programs" / p
def originals(meta):
    """The originals of the variants are measured too, with the sizes of the variants."""
    sizes = json.loads((ROOT / "blind/SIZES.json").read_text())
    for o in dict.fromkeys(m["original"] for m in list(meta.values()) if "original" in m): meta.setdefault(o, {**sizes[o], "kind": "known"})
    if bad := [p for p, m in meta.items() if "original" in m and [m[s] for s in ROUNDS] != [meta[m["original"]][s] for s in ROUNDS]]: raise SystemExit(f"another size than the original: {', '.join(bad)}")
    return meta
def source(suite, p):
    """The program between the two parts of the harness. Its imports go to the top, where Lean wants them, with the comments before them."""
    lines = (folder(suite, p) / "naive.lean").read_text().splitlines(True); depth = last = 0
    for i, l in enumerate(lines):
        if not depth and re.match(r"import\s", l): last = i + 1
        elif not depth and l.strip() and not re.match(r"\s*(--|/-)", l): break  # the first line of code ends the imports
        depth += 0 if not depth and l.lstrip().startswith("--") else l.count("/-") - l.count("-/")
    return "".join([*lines[:last], (suite / "common/harness.lean.head").read_text(), *lines[last:], (suite / "common/harness.lean.tail").read_text()])
def build_stock(p, v, t):
    exact = f"-march={build.CPU}" if X86 else f"-mcpu={build.CPU}"; o = B / f"{p}.{v}.o"  # leanc's own default is the generic CPU
    build.sh([t["leanc"], "-O3", "-DNDEBUG", *([exact] if v == "lean_stock" else []), STRICT, "-ffunction-sections", "-c", B / f"{p}.c", "-o", o])
    orders(f"{p}.{v}", lambda opt, out: build.sh([t["leanc"], "-O3", o, *[f"-Wl,{x}" for x in opt], "-o", out]))
def build_native(p, c, env):
    """Let lean-native build the program as a user would, then repeat its last step with other orders."""
    name = f"{p}.{c['id']}"; d = B / f"{name}.d"; tmp = d / "tmp"; tmp.mkdir(parents=True); exe = d / "program"; receipt = d / "receipt.json"; kept = d / "kept"
    e = {**env, "TMPDIR": str(tmp), "LEAN_NATIVE_TELEMETRY": "off", "LEAN_NATIVE_CACHE_DISABLE": "1", "LEAN_NATIVE_KEEP_WORK_DIR": str(kept), **c["switches"]}
    tool = build.LANES_DIR / c["id"] / ".lake/build/bin/lean-native"
    limited(["strace", "--seccomp-bpf", "-f", "-qq", "-v", "-s", "1000000", "-e", "trace=execve", "-e", "signal=none", "-o", d / "trace", tool, "build-exe", B / f"{p}.lean", "-o", exe, *c["flags"], "--backend-receipt", receipt], env=e, cwd=build.LANES_DIR / c["id"])
    if not exe.exists(): raise NotBuilt("the compiler wrote no program")
    if not receipt.exists(): raise NotBuilt("no receipt, so nothing says whether a kernel replaced a loop")
    try: r = json.loads(receipt.read_text())
    except ValueError as x: raise NotBuilt(f"the receipt is not readable: {x}")
    if c["kind"] == "production" and replaced(r): raise NotBuilt("a prepared kernel replaced a loop")
    cmd = linker(d / "trace", tmp); i = cmd.index("-o")
    for w in {m[1] for a in cmd if (m := re.match(rf"({re.escape(str(tmp))}/[^/]+)/", a))}:
        if not Path(w).exists() and kept.exists(): Path(w).symlink_to(kept)
    orders(name, lambda opt, out: build.sh([*cmd[:i], *opt, "-o", out, *cmd[i + 2:]], env=e, cwd=build.LANES_DIR / c["id"]))
    if sha(B / f"{name}.0") != sha(exe): raise SystemExit(f"{name}: linking again gives another program than lean-native itself")
    return r
HARNESS = ("mix", "rnd", "dig", "dig0", "words", "bytes", "digWords", "digBytes", "timed", "main")
def fallbacks(r):
    """Functions of the program itself: (left to stock Lean's C, all). Not those of the harness; copies of library functions made for the program count."""
    def own(d):
        x = re.sub(r"_spec__.*", "", d.rsplit("___at___00", 1)[-1]) if "___at___00" in d else re.sub(r"^(_lean_|l_)", "", d)
        return not any(x == h or x.startswith((h + "___", h + "_spec")) for h in HARNESS)
    left = [d for d in r.get("fallback_decls", []) if own(d)]; return left, len(left) + sum(map(own, r.get("compiled_decls", [])))
class Guard:
    """Kills a process at its limits, and knows which one it was."""
    def __init__(self, seconds): self.seconds = seconds; self.why = None
    def __call__(self, pr): self.fd = os.pidfd_open(pr.pid); self.over = threading.Event(); self.t = threading.Thread(target=self.watch, args=(pr.pid,), daemon=True); self.t.start()
    def watch(self, pid):
        end = time.monotonic() + self.seconds
        while not self.over.wait(min(0.2, max(0.001, end - time.monotonic()))):
            try: rss = int(Path(f"/proc/{pid}/statm").read_text().split()[1]) * os.sysconf("SC_PAGE_SIZE")
            except (OSError, IndexError): return
            why = "timeout" if time.monotonic() > end else "memory" if rss > MEMORY else None
            if why:
                try: signal.pidfd_send_signal(self.fd, signal.SIGKILL); self.why = why
                except ProcessLookupError: pass
                return
    def stop(self):
        if hasattr(self, "over"): self.over.set(); self.t.join(); os.close(self.fd)
class Failure(Exception): """(kind, detail): timeout, crash or wrong answer."""
def run(p, v, s, n, k, limit, probe, notes, watch=None):
    """One clean run: (answer, ns of the timed iterations, seconds of the process). `limit` is for one iteration, in ns."""
    for _ in range(20):
        g = Guard(k * limit / 1e9 + GRACE if limit else 3600); ns = probe(ONE) if probe else 0; since = watch and watch.mark(); t0 = time.monotonic()
        try: f, why = bench.execute(p, f"{v}.{s}", n, k, ONE, g)
        except bench.Failed as e:
            if g.why == "timeout" and e.stolen > 0.1: notes["dropped"].append(f"{v}.{s}: stopped at the limit, but the hypervisor took {100 * e.stolen:.0f}% of the time"); why = "the hypervisor stopped it"; continue
            raise Failure(*{None: ("crash", f"order {s}: " + str(e).split(": ", 1)[-1][:200]), "timeout": ("timeout", f"order {s}: stopped after {g.seconds:.0f} s"), "memory": ("crash", f"order {s}: more than {MEMORY >> 30} GB of memory")}[g.why])
        finally: g.stop()
        took = time.monotonic() - t0; ns = max(ns, probe(ONE)) if probe else 0
        if not why and probe and probe.slowdown(ns, 1) > bench.PROBE_LIMIT: why = "the probe was slow"
        if watch and not why:
            time.sleep(1.1)  # let the last second be recorded
            if (busy := watch.busiest(since)) > bench.GPU_SHARE: why = f"GPU work at {busy}% shares the memory"; watch.wait_idle()
        if len(f) < 4 or not f[3].isdigit(): raise Failure("wrong answer", f"order {s}: printed {' '.join(f)[:100]!r}")
        if not why: notes["probe_max_ns"] = max(ns, notes.get("probe_max_ns", 0)); return f[:3], int(f[3]), took
        notes["dropped"].append(f"{v}.{s}: {why}"); bench.wait_quiet(ONE)
    raise SystemExit(f"{p}/{v}: 20 disturbed runs in a row, the last one because {why}")
def iterations(first, took, k, naive):
    """How many iterations: 3 timed ones, or as many as TARGET_NS needs, within PROCESS_NS and CHECK_NS. `first` is ns per iteration, `took` seconds for k of them with the setup."""
    most = min(PROCESS_NS / max(took * 1e9 / k, 1), CHECK_NS / max(naive or first, 1))
    return 1 + max(TIMED, min(int(most), -int(-TARGET_NS // max(first, 1))))
def measure(p, size, n, versions, probe, seed):
    """On the DGX Spark the GPU shares the memory with the CPU: with the large input its use is watched, as in the main suite."""
    watch = bench.GpuWatch() if size == "large" and not X86 and shutil.which("nvidia-smi") else None
    try: return measured(p, size, n, versions, probe, seed, watch)
    finally:
        if watch: watch.stop()
def measured(p, size, n, versions, probe, seed, watch):
    """All versions and orders of one program in random turns. Stock Lean comes first, because it sets the limit."""
    notes = {"dropped": []}; row = {v: {} for v in versions}; ks = {}; limit = None; naive = None
    def fail(v, e): row[v] = {"failed": e.args[0], "detail": e.args[1]}; ks.pop(v, None)
    for v in sorted(versions, key=lambda v: (v != "lean_stock", v != "c_naive")):
        lim = None if v == "c_naive" else limit  # naive C is the reference: it has to finish
        try:
            k = 1 + TIMED
            while True:  # until the time of one iteration is known well enough
                _, ns, took = run(p, v, 0, n, k, lim, probe, notes, watch); one = ns / (k - 1)
                if ns >= TARGET_NS / 4 or (more := iterations(one, took, k, naive)) <= 2 * k: break
                k = min(4 * k, more)
            ks[v] = iterations(one, took, k, naive)
            if v == "lean_stock": limit = FACTOR * one
            if v == "c_naive": naive = one
        except Failure as e:
            if v == "lean_stock": raise SystemExit(f"{p} {size}: stock Lean fails, so there is no limit and no score: {e.args}")
            fail(v, e)
    times = {v: {s: [] for s in (0, *SEEDS)} for v in ks}; answers = {}; rest = {v: [] for v in ks}; rnd = random.Random(f"{seed}/{p}/{size}")
    for _ in range(ROUNDS[size]):
        turn = [(v, s) for v in times for s in times[v]]; rnd.shuffle(turn)
        for v, s in turn:
            if v not in ks: continue
            try:
                a, ns, took = run(p, v, s, n, ks[v], None if v == "c_naive" else limit, probe, notes, watch)
                if answers.setdefault(v, a) != a: raise Failure("wrong answer", f"order {s}: {a}, before {answers[v]}")
                times[v][s].append(ns / (ks[v] - 1)); rest[v].append(took * 1e9 - ns)
            except Failure as e: fail(v, e)
    for v, k in ks.items(): row[v] = {"iterations": k, "answer": answers[v], "samples_ns": list(times[v].values()), "order_ns": [st.median(x) for x in times[v].values()]}
    for v in ks: row[v]["median_ns"] = st.median(row[v]["order_ns"][1:]); row[v]["untimed_ns"] = round(st.median(rest[v]))  # per process: the start, the inputs, the first iteration and the hashes
    for v in ks:
        if v not in ("lean_stock", "c_naive") and row[v]["median_ns"] > FACTOR * row["lean_stock"]["median_ns"]: row[v].update(failed="timeout", detail=f"slower than {FACTOR} times stock Lean")
    return {"n": n, "versions": row, **notes}
def check(p, cell, jobs):
    """Naive C computes every answer again with the same iterations, on all cores, after the timing."""
    ok = {v: r for v, r in cell["versions"].items() if "answer" in r}
    if "c_naive" not in ok: raise SystemExit(f"{p}: naive C fails, so no answer can be checked: {cell['versions']['c_naive']}")
    def right(k): return subprocess.run([B / f"{p}.c_naive.0", str(cell["n"]), str(k)], capture_output=True, text=True, check=True, env={**bench.ENV, "THREADS": "1"}, preexec_fn=lambda: os.sched_setaffinity(0, bench.ALL)).stdout.split()[:3]
    with cf.ThreadPoolExecutor(jobs) as ex: want = dict(zip(ks := sorted({r["iterations"] for r in ok.values()}), ex.map(right, ks)))
    for r in ok.values():
        if r["answer"] != want[r["iterations"]]: r.update(failed="wrong answer", detail=f"{r['answer']}, naive C {want[r['iterations']]}")
def keep_failures(old, new):
    """After a disturbed measurement the times are taken again. A crash or a wrong answer is not a time: it stays, also if it does not come back."""
    for v, r in old["versions"].items():
        if r.get("failed") in ("crash", "wrong answer") and "failed" not in new["versions"].get(v, {"failed": 1}): new["versions"][v].update(failed=r["failed"], detail=f"in the first measurement of this cell, not in the second: {r['detail']}")
def check_configs(configs, t):
    for c in configs:
        d = build.LANES_DIR / c["id"]
        if c["kind"] == "production" and (c["switches"] or "--no-kernel" not in c["flags"]): raise SystemExit(f"{c['id']}: the production compiler has no switches and gets --no-kernel")
        if c["kind"] == "production" and subprocess.run(["git", "-C", d, "merge-base", "--is-ancestor", c["commit"], "origin/main"]).returncode: raise SystemExit(f"{c['id']}: {c['commit']} is not on lean-native's main, as far as {d} knows it (git fetch?)")
        have = build.sh(["git", "-C", d, "describe", "--always", "--dirty", "--abbrev=40", "--exclude", "*"]).strip()
        if have != c["commit"]: raise SystemExit(f"{d} is at {have}, and the configuration names {c['commit']}")
        build.check_fresh(t, d, c["build"], c.get("files", []))
        if (d / "lean-toolchain").read_text().strip().split(":")[-1] != "v" + build.lean_version(t).split("version ")[1].split(",")[0].split("-")[0]: raise SystemExit(f"{c['id']} wants another Lean")
def digest(*files): h = hashlib.sha256(); [h.update(hashlib.sha256(f.read_bytes()).digest()) for f in files]; return h.hexdigest()
def main():
    a = argparse.ArgumentParser(); a.add_argument("--suite", type=Path, required=True); a.add_argument("--configs", type=Path, required=True); a.add_argument("--out", type=Path, required=True)
    a.add_argument("--size", choices=ROUNDS, action="append"); a.add_argument("--build-only", action="store_true"); a.add_argument("--again", action="append", default=[], metavar="CELL", help="after a failure of the machine: measure <program>/<size> again, or build and measure <program> again"); a.add_argument("--reason", help="why; it is recorded with the old result"); a.add_argument("programs", nargs="*"); a = a.parse_args(); jobs = int(os.environ.get("JOBS", 4))
    own = a.suite / "suite.json"; meta = json.loads((own if own.exists() else a.suite / "blind/SIZES.json").read_text()); meta = originals(meta) if own.exists() else meta; configs = [c for c in json.loads(a.configs.read_text()) if os.uname().machine in c.get("arch", [os.uname().machine])]
    if unknown := set(a.programs) - set(meta): raise SystemExit(f"no such program: {', '.join(sorted(unknown))}")
    if not ONE: raise SystemExit("no core to measure on")
    if s := build.switches(): raise SystemExit(f"unset {', '.join(s)}: the configurations name their switches")
    if not shutil.which("strace"): raise SystemExit("strace is needed, to see how lean-native links")
    build.check_cpu(); build.LEAN_NATIVE = build.LANES_DIR / configs[0]["id"]; t = build.tools(); build.check_lean(t); check_configs(configs, t)
    names = a.programs or list(meta); suite = a.suite.resolve(); versions = [*OTHERS, *(c["id"] for c in configs)]
    head = {"schema": "native-benchmarks.blind.v1", "host": {"arch": os.uname().machine, **host.describe()}, "target_cpu": os.environ.get("TARGET_CPU") or "default", "runner": bench.suite_commit(), "configs": configs, "tools": {k: build.sh([t[k], "--version"]).splitlines()[0] for k in ("clang", "lean")},
            "seeds": [0, *SEEDS], "rounds": ROUNDS, "programs": meta, "suite": digest(*sorted(f for d in ("common", "programs") for f in (suite / d).rglob("*") if f.is_file()), *sorted(f for p in meta if folder(suite, p).parent != suite / "programs" for f in folder(suite, p).glob("*") if f.is_file()))}
    res = {**head, "date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "built": {}, "cells": {}}; out = a.out.resolve()
    if out.exists():
        old = json.loads(out.read_text())
        if diff := [k for k in head if old.get(k) != json.loads(json.dumps(head[k]))]: raise SystemExit(f"{out} was measured with another {', '.join(diff)}: give another --out")
        res = old
    if a.again and not a.reason: raise SystemExit("--again needs --reason")
    for x in a.again:
        p = x.split("/")[0]; gone = [k for k in res["cells"] if k == x or p == x and k.startswith(p + "/")]
        if p not in names: raise SystemExit(f"--again {x}: give {p} as a program too")
        if x not in res["cells"] and x not in res["built"]: raise SystemExit(f"--again {x}: there is no such result")
        res.setdefault("again", []).append({"cell": x, "why": a.reason, "date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "before": {k: res["cells"].pop(k) for k in gone}, **({"built": res["built"].pop(p)} if p == x else {})})
    for p in [q for q in names if q in res["built"]]:  # an interrupted run goes on with the same programs
        if any(not (B / f).exists() or sha(B / f) != h for f, h in res["built"][p]["binaries"].items()): raise SystemExit(f"{p}: the programs in {B} are not the ones of {out}")
    todo = [p for p in names if p not in res["built"]]
    if not res["built"] and not a.again: shutil.rmtree(B, ignore_errors=True)
    B.mkdir(parents=True, exist_ok=True); env = {**os.environ, "PATH": f"{Path(t['lean']).parent}:{os.environ['PATH']}", "LEAN_NUM_THREADS": "1"}
    for p in todo:
        for f in B.glob(f"{p}.*"): shutil.rmtree(f) if f.is_dir() else f.unlink()
        (B / f"{p}.lean").write_text(source(suite, p)); build.sh([t["lean"], "-c", B / f"{p}.c", B / f"{p}.lean"], env=env)
    alloc = lean_allocator(t) if todo else None
    def job(j):
        p, v = j; c = next((c for c in configs if c["id"] == v), None)
        try: r = build_c(suite, p, v, t, alloc if v == "c_naive_alloc" else ()) if v.startswith("c_") else build_stock(p, v, t) if v.startswith("lean_stock") else build_native(p, c, env); return j, None, r
        except (NotBuilt, SystemExit) as e:
            if isinstance(e, SystemExit) and v != "c_naive_alloc": raise
            [f.unlink() for f in B.glob(f"{p}.{v}.[0-9]")]; return j, str(e), None  # only this extra reference is then missing
    with cf.ThreadPoolExecutor(jobs) as ex:
        for (p, v), why, r in ex.map(job, [(p, v) for p in todo for v in versions]):
            b = res["built"].setdefault(p, {"binaries": {}, "failed": {}, "fallbacks": {}})
            if why: b["failed"][v] = why; print(f"{p}/{v} does not compile: {why}", flush=True); continue
            b["binaries"] |= {f"{p}.{v}.{s}": sha(B / f"{p}.{v}.{s}") for s in (0, *SEEDS)}
            if r: left, every = fallbacks(r); b["fallbacks"][v] = {"left": left, "of": every}
    if X86: build.sh([t["clang"], "-O2", "-pthread", "-o", B / "probe", ROOT / "common/probe.c"])
    bench.save(out, res)
    if a.build_only: return
    bench.B = B; os.sched_setaffinity(0, bench.away()); probe = bench.Probe(res.get("probe", {}).get("best_ns")) if X86 else None
    def late(c): return probe and probe.slowdown(c["probe_max_ns"], 1) > bench.PROBE_LIMIT
    for _ in range(5):  # a quieter moment later on can show that a neighbour was there all the time
        plan = [(p, size) for p in names for size in a.size or ROUNDS if not (c := res["cells"].get(f"{p}/{size}")) or late(c)]
        if not plan: break
        for p, size in plan:
            t0 = time.monotonic(); ok = [v for v in versions if v not in res["built"][p]["failed"]]
            c = measure(p, size, meta[p][size], ok, probe, res["suite"]); check(p, c, jobs); c["seconds"] = round(time.monotonic() - t0)
            if old := res["cells"].get(f"{p}/{size}"): keep_failures(old, c); res.setdefault("again", []).append({"cell": f"{p}/{size}", "why": "the probe was slower than later in the run", "date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "before": {f"{p}/{size}": old}})
            res["cells"][f"{p}/{size}"] = c
            if probe: res["probe"] = {"best_ns": probe.best}
            bench.save(out, res); stock = c["versions"]["lean_stock"]["median_ns"]
            print(f"{p:16} {size:5} {c['seconds']:5} s  " + "  ".join(f"{v} {r.get('failed') or format(stock / r['median_ns'], '.2f')}" for v, r in c["versions"].items()), flush=True)
    else: raise SystemExit("the machine does not become quiet")
if __name__ == "__main__": main()
