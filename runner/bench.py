"""Interleaved benchmark. Usage: runner/bench.py [--rounds 11] [--out FILE] [program ...]

Each round runs every version of a cell once, in an order that rotates and flips between
rounds. Each run is checked against naive C (or expert C where naive is impractical) on the
same input. A run disturbed by other work is discarded and repeated on the spot; if it cannot
be repeated cleanly, the whole round is discarded.
The first implementation of each cell runs twice per round: that pair is the A/A noise.

On x86 a probe also times a fixed loop on the pinned CPUs before each run. A virtual machine sees time
taken from it as "stolen", but not a neighbour on the other hardware thread of the same core; that
slows the probe. Exits with 1 if a cell stayed incomplete."""
import argparse, hashlib, json, os, platform, statistics as st, subprocess, sys, tempfile, time
from pathlib import Path
from suite import PROGRAMS, RESULTS, cells, FAST, X86
SLOW = set(range(os.cpu_count())) - set(FAST)
ROOT = Path(__file__).resolve().parent.parent
B = ROOT / os.environ.get("BUILD", "build")
MAX_OTHER = float(os.environ.get("MAX_OTHER_CORES", 4))  # raise only for inputs that fit in the private cache
TICK = os.sysconf("SC_CLK_TCK")
# Same allocator policy for every version: keep freed pages instead of returning them to the kernel, and
# ask for huge pages, as Lean's allocator does.
ENV = {**os.environ, "GLIBC_TUNABLES": "glibc.malloc.mmap_threshold=1073741824:glibc.malloc.trim_threshold=2147483647:glibc.malloc.hugetlb=1"}
RETRIES = int(os.environ.get("RETRIES", 8))  # disturbed runs of one program before its whole round is given up
def busy():
    out = {}
    for l in Path("/proc/stat").read_text().splitlines():
        f = l.split()
        if f[0].startswith("cpu") and f[0] != "cpu": v = list(map(int, f[1:9])); out[int(f[0][3:])] = sum(v) - v[3] - v[4]
    return out
def cpu_name(): return next((l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), platform.machine())
PROBE_LIMIT = float(os.environ.get("PROBE_LIMIT", 1.10))  # slowdown of the probe that counts as a disturbance
class Probe:
    """Slowdown of the pinned CPUs against the fastest probe seen so far on as many of them."""
    def __init__(self): self.best = {}; self.exe = B / "probe"
    def __call__(self, cpus):
        ns = int(subprocess.run([self.exe, *map(str, cpus)], capture_output=True, text=True, check=True).stdout)
        self.best[len(cpus)] = best = min(ns, self.best.get(len(cpus), ns))
        return ns / best
def stolen(cpus):
    """Seconds that the hypervisor gave to others while these CPUs wanted to run."""
    return sum(int(f[8]) for f in (l.split() for l in Path("/proc/stat").read_text().splitlines()) if f[0][3:].isdigit() and f[0].startswith("cpu") and int(f[0][3:]) in cpus) / TICK
def ran():
    """Nanoseconds of task time per CPU, from the scheduler."""
    return {int(f[0][3:]): int(f[7]) for f in (l.split() for l in Path("/proc/schedstat").read_text().splitlines()) if f[0].startswith("cpu")}
def gpu_others():
    """Busiest foreign GPU process, percent, sampled over about one second."""
    o = subprocess.run(["nvidia-smi", "pmon", "-c", "1", "-s", "u"], capture_output=True, text=True).stdout
    return max([int(f[3]) for f in (l.split() for l in o.splitlines() if not l.startswith("#")) if len(f) > 3 and f[3].isdigit()], default=0)
GPU_SHARE = 10  # percent of foreign GPU work allowed next to CPU cells; it does not move their medians
class GpuWatch:
    """Records GPU use every second while CPU cells run: the GPU shares its memory with the CPU, so foreign GPU work can slow single runs up to 3.5x; medians did not move below 40% use."""
    def __init__(self):
        self.f = tempfile.TemporaryFile("w+")
        self.p = subprocess.Popen(["nvidia-smi", "pmon", "-s", "u", "-d", "1"], stdout=self.f, stderr=subprocess.DEVNULL, preexec_fn=lambda: os.sched_setaffinity(0, SLOW))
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
def wait_quiet(cpus, limit=float(os.environ.get("QUIET_WAIT", 180))):
    """Wait until other work leaves the pinned cores idle and uses at most MAX_OTHER cores in total."""
    end = time.monotonic() + limit
    while time.monotonic() < end:
        b0, r0, t0 = busy(), ran(), time.monotonic(); time.sleep(0.15); w = time.monotonic() - t0; b1, r1 = busy(), ran()
        if sum(r1[c] - r0[c] for c in cpus) / 1e9 <= 0.02 * w * len(cpus) and sum(b1[c] - b0[c] for c in b1) / TICK <= MAX_OTHER * w: return
def command(p, impl, n, it):
    exe = [sys.executable, "-I", str(ROOT / f"programs/{p}/naive.py")] if impl == "python" else [str(B / f"{p}.{impl.removesuffix('_gpu')}")]  # one lean-native binary for both
    return exe + [str(n), str(it)]
def execute(p, impl, n, it, cpus):
    """-> (output fields, reason the run was disturbed or None)"""
    env = {**ENV, "THREADS": str(len(cpus)), "LEAN_NUM_THREADS": str(len(cpus)), "LEAN_NATIVE_GPU": "require" if impl.endswith("_gpu") else "off"}
    b0, r0, s0, t0 = busy(), ran(), stolen(cpus), time.monotonic()
    pr = subprocess.Popen(command(p, impl, n, it), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env, preexec_fn=lambda: os.sched_setaffinity(0, cpus))
    out, err = pr.stdout.read(), pr.stderr.read()
    _, status, ru = os.wait4(pr.pid, 0); pr.returncode = os.waitstatus_to_exitcode(status)
    wall, b1, r1 = time.monotonic() - t0, busy(), ran()
    if pr.returncode: raise SystemExit(f"{p}/{impl} n={n}: exit {pr.returncode} {err[-500:]}")
    mine = ru.ru_utime + ru.ru_stime
    pinned = sum(r1[c] - r0[c] for c in cpus) / 1e9 - mine
    total = sum(b1[c] - b0[c] for c in b1) / TICK - mine
    why = None
    if pinned > 0.02 * wall * len(cpus) + 0.001: why = f"other work took {100 * pinned / wall / len(cpus):.0f}% of the pinned cores"
    elif (s := stolen(cpus) - s0) > 0.02 * wall * len(cpus) + 0.01: why = f"the hypervisor took {100 * s / wall / len(cpus):.0f}% of the pinned cores"
    elif total > MAX_OTHER * wall + 0.1: why = f"other work used {total / wall:.1f} cores"
    return out.split(), why
def check_binaries(info):
    """The files about to be measured are the ones build.py recorded."""
    if "binaries" not in info: raise SystemExit("build.json has no hashes: run runner/build.py again")
    bad = [k for k, h in info["binaries"].items() if hashlib.file_digest(open(B / k.replace("/", "."), "rb"), "sha256").hexdigest() != h]
    if bad: raise SystemExit(f"changed since runner/build.py: {', '.join(bad)}")
def save(path, res):
    path.parent.mkdir(exist_ok=True); tmp = path.with_suffix(".tmp"); tmp.write_text(json.dumps(res, indent=1) + "\n"); tmp.replace(path)
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--rounds", type=int, default=11); ap.add_argument("--out", default=RESULTS)
    ap.add_argument("--cell"); ap.add_argument("--no-gpu", action="store_true"); ap.add_argument("--resume", action="store_true", help="keep the complete cells already in --out"); ap.add_argument("programs", nargs="*"); a = ap.parse_args()
    if a.rounds < 11: print("note: fewer than 11 rounds, exploratory only")
    if unknown := set(a.programs) - set(PROGRAMS): ap.error(f"no such program: {', '.join(sorted(unknown))}")
    info = json.loads((B / "build.json").read_text()); check_binaries(info); probe = Probe() if X86 else None
    res = {"schema": "native-benchmarks.v2", "date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "rounds": a.rounds,
           "host": {"machine": "lean.ci virtual machine", "core": "Zen 5" if "9950X" in cpu_name() else "x86-64", "cpu": cpu_name(), "vcpus": os.cpu_count(), "kernel": platform.release()} if X86 else
                   {"machine": "NVIDIA DGX Spark (GB10)", "cpu": "10x Cortex-X925 + 10x Cortex-A725", "kernel": platform.release(),
                    "gpu": subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()},
           "suite": subprocess.run(["git", "-C", ROOT, "describe", "--always", "--dirty", "--abbrev=40"], capture_output=True, text=True).stdout.strip(), **info, "cells": []}
    o = ROOT / a.out
    if a.resume and o.exists():
        old = json.loads(o.read_text())
        if diff := [k for k in ("versions", "rounds", "binaries", "host", "suite") if old.get(k) != res[k]]: raise SystemExit(f"--resume: {', '.join(diff)} differ from the finished cells")
        res["cells"] = [c for c in old["cells"] if c["complete"]]
    have = {(c["program"], c["cell"]) for c in res["cells"]}
    for p, cell, n, cpus, impls in cells():
        if (p, cell) in have or (a.no_gpu and cell.endswith("gpu")): continue
        if (a.programs and p not in a.programs) or (a.cell and cell != a.cell): continue
        gpu = cell.endswith("gpu"); want = {}
        for it in {i for _, i in impls}:
            ref = "c_naive" if cell.startswith("small") or PROGRAMS[p][2] else "c_expert"
            want[it] = execute(p, ref, n, it, cpus)[0][:3]
        order = [impls[0]] + impls; names = ["A/A"] + [i for i, _ in impls]
        t = {k: [] for k in names}; dev = {k: [] for k in names}; dropped = []; load = []; probes = []
        r = 0; watch = GpuWatch() if cell.startswith("large") and not gpu and not X86 else None
        if watch: time.sleep(1.5); watch.wait_idle()
        while len(t["A/A"]) < a.rounds:
            if len(dropped) > 30 * a.rounds: break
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
                    slow = probe(cpus) if probe else 1
                    f, w = execute(p, impl, n, it, cpus)
                    if not w and slow > PROBE_LIMIT: w = f"the probe was {100 * (slow - 1):.0f}% slow"
                    if f[:3] != want[it]: raise SystemExit(f"WRONG ANSWER {p}/{impl} n={n}: {f[:3]} expected {want[it]}")
                    if watch and not w:
                        time.sleep(1.1)  # let the last second be recorded
                        if (g := watch.busiest(since)) > GPU_SHARE: w = f"GPU work at {g}% shares the memory"; dropped.append(f"{impl}: {w}"); watch.wait_idle(); continue
                    if not w: probes.append(slow); break
                    dropped.append(f"{impl}: {w}"); wait_quiet(cpus)
                if w: why = f"{impl}: {w}"; break
                got[names[j]] = [int(x) / (it - 1) for x in f[3:]]
            if gpu and not why and (g := gpu_others()) > 3: why = f"another GPU process at {g}%"
            if why: dropped.append(why); continue
            load.append(os.getloadavg()[0])
            for q, v in got.items(): t[q].append(v[0]); dev[q] += v[1:]
        if watch: watch.stop()
        full = len(t["A/A"]) >= a.rounds
        if not t["A/A"]: print(f"{p:15} {cell:13} NO CLEAN ROUNDS: {dropped[-1]}", flush=True); res["cells"].append({"program": p, "cell": cell, "n": n, "complete": False, "dropped": dropped}); save(o, res); continue
        med = {q: st.median(v) for q, v in t.items()}; first = impls[0][0]
        noise = abs(med["A/A"] - med[first]) / min(med["A/A"], med[first])
        res["cells"].append({"program": p, "cell": cell, "n": n, "cpus": cpus, "threads": len(cpus), "complete": full, "max_other_cores": MAX_OTHER, "aa_noise": round(noise, 4), "digest": want[impls[0][1]][2],
            "dropped": dropped, "load1": [round(x, 2) for x in load], **({"probe_max": round(max(probes), 3)} if probe else {}),
            "results": {i: {"median_ns": med[i], "samples_ns": t[i], **({"kernel_median_ns": st.median(dev[i]), "kernel_samples_ns": dev[i]} if dev[i] else {})} for i, _ in impls}})
        print(f"{p:15} {cell:13} noise {100 * noise:4.1f}% dropped {len(dropped):2}{'' if full else ' INCOMPLETE'}  " + "  ".join(f"{i}={med[i] / 1e3:.1f}us" for i, _ in impls), flush=True)
        save(o, res)
    if bad := [f"{c['program']}/{c['cell']}" for c in res["cells"] if not c["complete"]]: raise SystemExit(f"INCOMPLETE: {', '.join(bad)}")
if __name__ == "__main__": main()
