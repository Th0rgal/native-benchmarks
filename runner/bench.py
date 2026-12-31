"""Interleaved benchmark. Usage: runner/bench.py [--rounds 11] [--out FILE] [program ...]

Each round runs every version of a cell once, in an order that rotates and flips between
rounds. Each run is checked against naive C (or expert C where naive is impractical) on the
same input. A run disturbed by other work is discarded and repeated on the spot; if it cannot
be repeated cleanly, the whole round is discarded.
The first implementation of each cell runs twice per round: that pair is the A/A noise.

On x86 a probe also times a fixed loop on the pinned CPUs before each run. A virtual machine sees time
taken from it as "stolen", but not a neighbour on the other hardware thread of the same core; that
slows the probe. The probe is judged against the fastest single CPU of the machine, seen at any time of the
run, so a neighbour that is there from the start does not become the normal case: cells that were accepted
before a faster probe was seen are rejected afterwards.

Exits with 1 unless every planned cell is complete. The file lists what was planned."""
import argparse, functools, hashlib, json, math, os, resource, statistics as st, subprocess, sys, tempfile, threading, time
from pathlib import Path
import host
from suite import NO_RATTLE, ONLY, PROGRAMS, PUBLISH, RESULTS, cells, FAST, X86
ALL = os.sched_getaffinity(0)
def away():
    """CPUs for the runner itself: not the pinned ones, nor the other hardware threads of their cores if there is a choice."""
    def shared(c):
        try: t = Path(f"/sys/devices/system/cpu/cpu{c}/topology/thread_siblings_list").read_text().strip()
        except OSError: return False
        return any(int(a) <= f <= int(b or a) for a, _, b in (r.partition("-") for r in t.split(",")) for f in FAST)
    rest = ALL - set(FAST); return {c for c in rest if not shared(c)} or rest or ALL
ROOT = Path(__file__).resolve().parent.parent
B = ROOT / os.environ.get("BUILD", "build")
MAX_OTHER = float(os.environ.get("MAX_OTHER_CORES", 4))  # raise only for inputs that fit in the private cache
TICK = os.sysconf("SC_CLK_TCK")
# Same allocator policy for every version: keep freed pages instead of returning them to the kernel, and
# ask for huge pages, as Lean's allocator does.
ENV = {**os.environ, "GLIBC_TUNABLES": "glibc.malloc.mmap_threshold=1073741824:glibc.malloc.trim_threshold=2147483647:glibc.malloc.hugetlb=1"}
CELL_LIMIT = float(os.environ.get("CELL_LIMIT", 2400))  # seconds after which a disturbed case on several cores or on the GPU is given up
RETRIES = int(os.environ.get("RETRIES", 8))  # disturbed runs of one program before its whole round is given up
def busy():
    out = {}
    for l in Path("/proc/stat").read_text().splitlines():
        f = l.split()
        if f[0].startswith("cpu") and f[0] != "cpu": v = list(map(int, f[1:9])); out[int(f[0][3:])] = sum(v) - v[3] - v[4]
    return out
PROBE_LIMIT = float(os.environ.get("PROBE_LIMIT", 1.10))  # slowdown of the probe that counts as a disturbance
TURBO = 1.15  # how much slower one of several busy cores may be than a single one, because the clock drops
def slowdown(best, ns, cpus):
    """Against the fastest probe on as many CPUs, which itself has to be plausible next to a single one."""
    return ns / (best[1] if cpus == 1 else min(best.get(cpus, ns), TURBO * best[1]))
class Probe:
    """Times a fixed loop on the pinned CPUs, and knows the fastest it has been on this machine."""
    def __init__(self, known=None):
        self.exe = B / "probe"; self.best = {int(k): v for k, v in (known or {}).items()}; self.calibrate()
    def __call__(self, cpus):
        ns = int(subprocess.run([self.exe, *map(str, cpus)], capture_output=True, text=True, check=True).stdout)
        self.best[len(cpus)] = min(ns, self.best.get(len(cpus), ns)); return ns
    def calibrate(self):
        """Every CPU alone: one of them without a neighbour is enough to know what quiet looks like."""
        for _ in range(3):
            for c in sorted(ALL): self([c])
    def slowdown(self, ns, cpus): return slowdown(self.best, ns, cpus)
    def recheck(self, res):
        """Reject cells that were accepted against a baseline that turned out to be slow."""
        res["probe"] = {"limit": PROBE_LIMIT, "best_ns": self.best}
        for c in res["cells"]:
            if c["complete"] and (s := self.slowdown(c["probe_max_ns"], c["threads"])) > PROBE_LIMIT:
                c["complete"] = False; c["rejected"] = f"the probe was up to {100 * (s - 1):.0f}% slower than later in the run"
                print(f"{c['program']:15} {c['cell']:13} REJECTED: {c['rejected']}", flush=True)
def stolen(cpus):
    """Seconds that the hypervisor gave to others while these CPUs wanted to run."""
    return sum(int(f[8]) for f in (l.split() for l in Path("/proc/stat").read_text().splitlines()) if f[0][3:].isdigit() and f[0].startswith("cpu") and int(f[0][3:]) in cpus) / TICK
def ran(cpus):
    """Per CPU, from the scheduler: nanoseconds that tasks ran, and that they waited for it. The kernel counts the time
    of a task only when it leaves the CPU, so step on each of these CPUs first: that interrupts whatever runs there."""
    mine = os.sched_getaffinity(0)
    try:
        for c in cpus: os.sched_setaffinity(0, {c})
    finally: os.sched_setaffinity(0, mine)
    return {int(f[0][3:]): (int(f[7]), int(f[8])) for f in (l.split() for l in Path("/proc/schedstat").read_text().splitlines()) if f[0].startswith("cpu")}
def own(cpus):
    """CPU seconds of the runner itself, if it has no CPU but the pinned ones: that is not other work."""
    if not os.sched_getaffinity(0) <= set(cpus): return 0
    u = resource.getrusage(resource.RUSAGE_SELF); return u.ru_utime + u.ru_stime
def gpu_others():
    """Busiest foreign GPU process, percent, sampled over about one second."""
    o = subprocess.run(["nvidia-smi", "pmon", "-c", "1", "-s", "u"], capture_output=True, text=True).stdout
    return max([int(f[3]) for f in (l.split() for l in o.splitlines() if not l.startswith("#")) if len(f) > 3 and f[3].isdigit()], default=0)
GPU_SHARE = 10  # percent of foreign GPU work allowed next to CPU cells; it does not move their medians
class GpuWatch:
    """Records GPU use every second while CPU cells run: the GPU shares its memory with the CPU, so foreign GPU work can slow single runs up to 3.5x; medians did not move below 40% use."""
    def __init__(self):
        self.f = tempfile.TemporaryFile("w+")
        self.p = subprocess.Popen(["nvidia-smi", "pmon", "-s", "u", "-d", "1"], stdout=self.f, stderr=subprocess.DEVNULL)  # on the CPUs of the runner
    def mark(self): return os.fstat(self.f.fileno()).st_size
    def busiest(self, since):
        if self.p.poll() is not None: raise SystemExit("nvidia-smi pmon stopped")
        text = os.pread(self.f.fileno(), 1 << 24, since).decode()
        return max([int(f[3]) for f in (l.split() for l in text.splitlines() if not l.startswith("#")) if len(f) > 3 and f[3].isdigit()], default=0)
    def wait_idle(self, limit=900):
        """Wait for two idle seconds, so that a burst of GPU work does not use up the retries."""
        end = time.monotonic() + limit
        while time.monotonic() < end:
            since = self.mark(); time.sleep(2.1)
            if self.busiest(since) <= GPU_SHARE: return
    def stop(self): self.p.terminate(); self.p.wait()
def on_gpu(impl): return impl == "cuda" or impl.endswith("_gpu")
def wait_quiet(cpus, gpu=False, limit=float(os.environ.get("QUIET_WAIT", 180))):
    """Wait until other work leaves the pinned cores idle (each of them, or for GPU runs their average) and uses at most MAX_OTHER cores in total."""
    end = time.monotonic() + limit
    while time.monotonic() < end:
        b0, r0, t0 = busy(), ran(cpus), time.monotonic(); time.sleep(0.15); w = time.monotonic() - t0; b1, r1 = busy(), ran(cpus)
        used = [(r1[c][0] - r0[c][0]) / 1e9 for c in cpus]
        if (sum(used) / len(cpus) if gpu else max(used)) <= 0.02 * w and sum(b1[c] - b0[c] for c in b1) / TICK <= MAX_OTHER * w: return
def command(p, impl, n, it):
    exe = [sys.executable, "-I", str(ROOT / f"programs/{p}/naive.py")] if impl == "python" else [str(B / f"{p}.{impl.removesuffix('_gpu')}")]  # one lean-native binary for both
    return exe + [str(n), str(it)]
class Failed(SystemExit):
    """The program did not end with exit code 0. `stolen`: the share of the time in which the hypervisor had stopped it."""
    def __init__(self, text, stolen=0): super().__init__(text); self.stolen = stolen
def execute(p, impl, n, it, cpus, guard=None):
    """-> (output fields, reason the run was disturbed or None). `guard` is called with the process, to watch it."""
    env = {**ENV, "THREADS": str(len(cpus)), "LEAN_NUM_THREADS": str(len(cpus)), "LEAN_NATIVE_GPU": "require" if impl.endswith("_gpu") else "off"}
    b0, r0, o0, s0, t0 = busy(), ran(cpus), own(cpus), stolen(cpus), time.monotonic()
    pr = subprocess.Popen(command(p, impl, n, it), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace", env=env, preexec_fn=lambda: os.sched_setaffinity(0, cpus))
    if guard: guard(pr)
    err = []; reader = threading.Thread(target=lambda: err.append(pr.stderr.read())); reader.start()  # at the same time: a full pipe would stop the program
    out = pr.stdout.read(); reader.join(); err = err[0]
    _, status, ru = os.wait4(pr.pid, 0); pr.returncode = os.waitstatus_to_exitcode(status)
    wall, b1, r1, o1 = time.monotonic() - t0, busy(), ran(cpus), own(cpus)
    if pr.returncode: raise Failed(f"{p}/{impl} n={n}: exit {pr.returncode} {err[-500:]}", (stolen(cpus) - s0) / wall / len(cpus))
    mine = ru.ru_utime + ru.ru_stime + o1 - o0
    pinned = sum(r1[c][0] - r0[c][0] for c in cpus) / 1e9 - mine
    # On several cores one late thread delays all the others, so what counts is the core that suffered most. No thread
    # lost more than was waited for on one core, nor more than the other work on all of them.
    # A GPU run is judged by the average: its CPU threads mostly wait, and the driver's own kernel threads run on these cores.
    gpu = on_gpu(impl); share = len(cpus) if gpu else 1
    if len(cpus) > 1 and not gpu: pinned = min(pinned, max(r1[c][1] - r0[c][1] for c in cpus) / 1e9)
    total = sum(b1[c] - b0[c] for c in b1) / TICK - mine
    why = None
    # On one core, a program that was never forced off it lost nothing: the other work ran before or after it.
    if pinned > 0.02 * wall * share + 0.001 and (len(cpus) > 1 or gpu or ru.ru_nivcsw): why = f"other work took {100 * pinned / wall / share:.0f}% of {'the pinned cores' if gpu else 'a pinned core'}"
    elif (s := stolen(cpus) - s0) > 0.02 * wall * len(cpus) + 0.01: why = f"the hypervisor took {100 * s / wall / len(cpus):.0f}% of the pinned cores"
    elif total > MAX_OTHER * wall + 0.1: why = f"other work used {total / wall:.1f} cores"
    return out.split(), why
@functools.lru_cache(None)
def answer(p, impl, n, cpus):
    return subprocess.run(command(p, impl, n, 2), capture_output=True, text=True, check=True, preexec_fn=lambda: os.sched_setaffinity(0, cpus), env={**ENV, "THREADS": str(len(cpus))}).stdout.split()[:3]
def cannot(p, cell, n, cpus, native, limit):
    """Why this version cannot be measured, or None. One short run with a checked answer, watched for use of the GPU."""
    gpu = native.endswith("_gpu"); used = False; end = time.monotonic() + limit
    with tempfile.TemporaryFile("w+") as err, tempfile.TemporaryFile("w+") as out:
        q = subprocess.Popen(command(p, native, n, 2), stdout=out, stderr=err, preexec_fn=lambda: os.sched_setaffinity(0, cpus),
                             env={**ENV, "THREADS": str(len(cpus)), "LEAN_NUM_THREADS": str(len(cpus)), "LEAN_NATIVE_GPU": "require" if gpu else "off"})
        while q.poll() is None:
            if gpu and not used:
                try: used = any("nvidia-uvm" in os.readlink(f) for f in Path(f"/proc/{q.pid}/fd").iterdir())
                except OSError: pass
            if time.monotonic() > end: q.kill(); q.wait(); return f"no answer within {limit:g} s"
            time.sleep(0.002)
        err.seek(0)
        if q.returncode: return f"exit {q.returncode}: {err.read()[-200:].strip()}"
        out.seek(0)
        if (got := out.read().split()[:3]) != (want := answer(p, reference(p, cell), n, tuple(cpus))): raise SystemExit(f"WRONG ANSWER {p}/{native} n={n}: {got} expected {want}")
    if gpu and not used: return "did not open the GPU: it ran on the CPU"
def uncompiled(info, p, i): return (why := info["failed"].get(f"{p}/{i.removesuffix('_gpu')}")) and f"did not compile: {why.splitlines()[0].strip()}"
LIMIT = float(os.environ.get("RUN_LIMIT", 20))  # seconds for two iterations of lean-native, in a run to be published
def check_binaries(info, plan):
    """Every version that the plan needs was built, and is the file that build.py recorded."""
    if "failed" not in info: raise SystemExit("build.json is from an older build.py: run runner/build.py again")
    need = {f"{p}/{i.removesuffix('_gpu')}" for p, cell, _, _, impls in plan for i in [i for i, _ in impls] + [reference(p, cell)] if i != "python"}
    if gone := sorted(k for k in need - set(info["binaries"]) if not (PUBLISH and k in info["failed"] and k.split("/")[1].startswith("lean_native_"))): raise SystemExit("not built: " + ", ".join(k + (" (did not compile)" if k in info["failed"] else "") for k in gone) + ". Nothing was measured.")
    unchanged(info)
def unchanged(info):
    bad = [k for k, h in info["binaries"].items() if hashlib.sha256((B / k.replace("/", ".")).read_bytes()).hexdigest() != h]
    if bad: raise SystemExit(f"changed since runner/build.py: {', '.join(bad)}")
def reference(p, cell): return "c_naive" if cell.startswith("small") or PROGRAMS[p][2] else "c_expert"
def save(path, res):
    path.parent.mkdir(parents=True, exist_ok=True); tmp = path.with_suffix(".tmp"); tmp.write_text(json.dumps(res, indent=1) + "\n"); tmp.replace(path)
def suite_commit(): return subprocess.run(["git", "-C", ROOT, "describe", "--always", "--dirty", "--abbrev=40"], capture_output=True, text=True).stdout.strip()
SAME = ("versions", "rounds", "binaries", "target_cpu", "host", "suite", "lean_native", "lanes", "failed")  # what a file needs to have in common with the run that resumes it
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--rounds", type=int, default=11); ap.add_argument("--out", help=f"default on the published machine: {RESULTS}")
    ap.add_argument("--cell"); ap.add_argument("--no-gpu", action="store_true"); ap.add_argument("--resume", action="store_true", help="keep the complete cells already in --out"); ap.add_argument("programs", nargs="*"); a = ap.parse_args()
    if a.rounds < 11: print("note: fewer than 11 rounds, exploratory only")
    if unknown := set(a.programs) - set(PROGRAMS): ap.error(f"no such program: {', '.join(sorted(unknown))}")
    info = json.loads((B / "build.json").read_text()); here = host.describe()
    plan = [c for c in cells() if not (a.no_gpu and c[1].endswith("gpu")) and (not a.programs or c[0] in a.programs) and (not a.cell or c[1] == a.cell)]
    if not plan: ap.error("no such cell")
    if not FAST: ap.error("no core to measure on: suite.py leaves the first one to the system, and on the DGX Spark uses the Cortex-X925 ones")
    if not a.out:
        if why := host.problem({"host": here, "target_cpu": info.get("target_cpu")}): ap.error(f"give --out: {RESULTS} is for the published machine, and this is {why}")
        if len(FAST) != (many := 8 if X86 else 10): ap.error(f"give --out: {RESULTS} is measured on {many} cores, and this machine has {len(FAST)} for it")
        if PUBLISH and (a.rounds < 11 or a.programs or a.cell or a.no_gpu or ONLY or (X86 and NO_RATTLE)): ap.error(f"give --out: {RESULTS} is for a whole run of every version and at least 11 rounds")
        if (ROOT / RESULTS).exists() and not a.resume: ap.error(f"{RESULTS} exists: give --resume or another --out")
        a.out = RESULTS
    check_binaries(info, plan); os.sched_setaffinity(0, away())
    res = {"schema": "native-benchmarks.v2", "date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "rounds": a.rounds,
           "host": here, "planned": [f"{p}/{cell}" for p, cell, *_ in plan],
           "suite": suite_commit(), **info, "cells": []}
    o = ROOT / a.out; known = None
    if a.resume and o.exists():
        old = json.loads(o.read_text())
        if diff := [k for k in SAME if old.get(k) != res.get(k)]: raise SystemExit(f"--resume: {', '.join(diff)} differ from the finished cells")
        # Unfinished cells are measured again if they are planned now. The others stay, with what was discarded.
        res = {**{k: v for k, v in old.items() if k not in res}, **res, "cells": old["cells"]}; known = old.get("probe", {}).get("best_ns")
        res["planned"] = list(dict.fromkeys(old["planned"] + res["planned"]))
    probe = Probe(known) if X86 else None
    if probe:
        probe.recheck(res)
        if res["cells"]: save(o, res)  # a rejection counts even if nothing is measured after it
    again = {(p, cell) for p, cell, *_ in plan}; res["cells"] = [c for c in res["cells"] if c["complete"] or (c["program"], c["cell"]) not in again]
    have = {(c["program"], c["cell"]) for c in res["cells"]}
    for p, cell, n, cpus, impls in plan:
        if (p, cell) in have: continue
        if probe:
            probe.calibrate(); probe.recheck(res)
            if res["cells"]: save(o, res)
        gpu = cell.endswith("gpu"); want = {}; unmeasured = {}
        if PUBLISH:  # say why a configuration of lean-native has no time here, instead of leaving it out
            unmeasured = {i: why for i, _ in impls if i.startswith("lean_native") and (why := uncompiled(info, p, i) or cannot(p, cell, n, cpus, i, LIMIT))}
            impls = [(i, k) for i, k in impls if i not in unmeasured]
            for i, why in unmeasured.items(): print(f"{p:15} {cell:13} {i}: {why}", flush=True)
        if not impls: raise SystemExit(f"{p}/{cell}: nothing left to measure")
        for it in sorted({i for _, i in impls}):
            want[it] = execute(p, reference(p, cell), n, it, cpus)[0][:3]
        order = [impls[0]] + impls; names = ["A/A"] + [i for i, _ in impls]
        t = {k: [] for k in names}; dev = {k: [] for k in names}; dropped = []; load = []; probes = []
        r = 0; watch = GpuWatch() if cell.startswith("large") and not gpu and not X86 else None
        if watch: time.sleep(1.5); watch.wait_idle()
        end = time.monotonic() + (math.inf if cell.endswith("-1core") else CELL_LIMIT)
        while len(t["A/A"]) < a.rounds:
            if len(dropped) > 30 * a.rounds: break
            if dropped and time.monotonic() > end: dropped.append(f"given up after {CELL_LIMIT / 60:g} minutes with {len(t['A/A'])} of {a.rounds} rounds"); break
            if gpu:
                for _ in range(300):
                    if gpu_others() <= 3: break
                    time.sleep(2)
            seq = list(range(len(order))); k = r % len(seq); seq = seq[k:] + seq[:k]; seq = seq[::-1] if r % 2 else seq; r += 1
            got, why = {}, None
            for j in seq:
                impl, it = order[j]
                for _ in range(RETRIES):
                    since = watch and watch.mark()
                    ns = probe(cpus) if probe else 0
                    f, w = execute(p, impl, n, it, cpus)
                    if probe: ns = max(ns, probe(cpus)); slow = probe.slowdown(ns, len(cpus))
                    if probe and not w and slow > PROBE_LIMIT: w = f"the probe was {100 * (slow - 1):.0f}% slow"
                    if f[:3] != want[it]: raise SystemExit(f"WRONG ANSWER {p}/{impl} n={n}: {f[:3]} expected {want[it]}")
                    if watch and not w:
                        time.sleep(1.1)  # let the last second be recorded
                        if (g := watch.busiest(since)) > GPU_SHARE: w = f"GPU work at {g}% shares the memory"; dropped.append(f"{impl}: {w}"); watch.wait_idle(); continue
                    if not w: probes.append(ns); break
                    dropped.append(f"{impl}: {w}")
                    if time.monotonic() > end: break
                    wait_quiet(cpus, on_gpu(impl))
                if w: why = f"{impl}: {w}"; break
                got[names[j]] = [int(x) / (it - 1) for x in f[3:]]
            if gpu and not why and (g := gpu_others()) > 3: why = f"another GPU process at {g}%"
            if why: dropped.append(why); continue
            load.append(os.getloadavg()[0])
            for q, v in got.items(): t[q].append(v[0]); dev[q] += v[1:]
        if watch: watch.stop()
        full = len(t["A/A"]) >= a.rounds
        ended = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())  # a file can be filled over several days
        if not t["A/A"]: print(f"{p:15} {cell:13} NO CLEAN ROUNDS: {dropped[-1]}", flush=True); res["cells"].append({"program": p, "cell": cell, "n": n, "complete": False, "ended": ended, **({"unmeasured": unmeasured} if unmeasured else {}), "dropped": dropped}); save(o, res); continue
        med = {q: st.median(v) for q, v in t.items()}; first = impls[0][0]
        noise = abs(med["A/A"] - med[first]) / min(med["A/A"], med[first])
        res["cells"].append({"program": p, "cell": cell, "n": n, "cpus": cpus, "threads": len(cpus), "complete": full, "ended": ended, "max_other_cores": MAX_OTHER, "aa_noise": round(noise, 4), "digest": want[impls[0][1]][2],
            **({"unmeasured": unmeasured} if unmeasured else {}), "dropped": dropped, "load1": [round(x, 2) for x in load], **({"probe_max_ns": max(probes)} if probe else {}),
            "results": {i: {"median_ns": med[i], "samples_ns": t[i], **({"kernel_median_ns": st.median(dev[i]), "kernel_samples_ns": dev[i]} if dev[i] else {})} for i, _ in impls}})
        print(f"{p:15} {cell:13} noise {100 * noise:4.1f}% dropped {len(dropped):2}{'' if full else ' INCOMPLETE'}  " + "  ".join(f"{i}={med[i] / 1e3:.1f}us" for i, _ in impls), flush=True)
        if probe: probe.recheck(res)
        save(o, res)
    if bad := host.missing(res): raise SystemExit(f"INCOMPLETE: {', '.join(bad)}")
if __name__ == "__main__": main()
