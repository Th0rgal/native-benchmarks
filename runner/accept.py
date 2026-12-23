"""Does lean-native reach 99% of the expert's throughput in every applicable case?

runner/accept.py run --out results/acceptance/FILE.json [--all] [program ...]    measure, then judge
runner/accept.py judge FILE.json [...]                                           judge finished results

The cases are all 13 programs on one core at both sizes and on all pinned cores, and the CUDA programs on the
GPU. Expert means expert C, or CUDA C on the GPU. Each round times both versions one after the other, which
gives one throughput ratio per round (expert time / lean-native time).

PASS       the whole confidence interval of the median ratio is at least 0.99
FAIL       the whole interval is below 0.99, or there was no answer within RUN_LIMIT seconds (default 60),
           or the GPU version did not use the GPU
UNDECIDED  the interval contains 0.99: repeat with more --rounds
MISSING    not measured. `run` leaves out a program's later cells once one has failed, unless --all is given

"production" means that the measured lean-native commit is on origin/main and has no local changes. Everything
else is a "prototype" and never counts as accepted. Exits with 0 only if a production build passes every case."""
import argparse, json, math, os, subprocess, sys, tempfile, time
from pathlib import Path
os.environ["ACCEPT"] = "1"
from suite import PROGRAMS, FAST, ONE, RESULTS, applicable, cells
ROOT = Path(__file__).resolve().parent.parent
TARGET = 0.99
LIMIT = float(os.environ.get("RUN_LIMIT", 60))
def interval(ratios):
    """Median and its sign-test interval: at least 95% confidence for 6 rounds or more, without assuming a distribution."""
    s = sorted(ratios); n = len(s); k = 0
    while 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n <= 0.05: k += 1
    if not k: return s[0], 0.0, math.inf   # too few rounds to exclude anything
    return (s[n // 2] + s[(n - 1) // 2]) / 2, s[k - 1], s[n - k]
def verdict(cell, expert, native):
    if why := cell.get("failed"): return "FAIL", why
    x = cell.get("results", {})
    if not cell["complete"] or expert not in x or native not in x: return "MISSING", "no complete measurement"
    m, lo, hi = interval([e / l for e, l in zip(x[expert]["samples_ns"], x[native]["samples_ns"], strict=True)])
    return "PASS" if lo >= TARGET else "FAIL" if hi < TARGET else "UNDECIDED", f"{100 * m:.4g}% of expert throughput ({100 * lo:.4g} to {100 * hi:.4g})"
def kind(version, repo):
    """production or prototype, from the commit alone."""
    if version.endswith("-dirty"): return "prototype"
    r = subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", version, "origin/main"], capture_output=True, text=True)
    if r.returncode > 1: raise SystemExit(f"cannot look up lean-native {version} in {repo}: {r.stderr.strip()}")
    return "prototype" if r.returncode else "production"
def judge(path, repo):
    r = json.loads(Path(path).read_text()); k = kind(r["versions"]["lean-native"], repo); done = {(c["program"], c["cell"]): c for c in r["cells"]}
    many = next((c for _, c in done if c.startswith("large-") and c.endswith("core") and c != "large-1core"), None); count = {}
    if ("GB10" in r["host"]["machine"]) != (RESULTS == "results/spark.json"): raise SystemExit(f"{path}: judge a result on the kind of machine that made it")
    print(f"\n{path}: {k} lean-native {r['versions']['lean-native'][:12]}, {r['host']['machine']}, {r['date'][:10]}, {r['rounds']} rounds")
    for p, cell, expert, native in applicable():
        v, why = verdict(done[p, cell], expert, native) if (p, cell) in done else ("MISSING", "not measured")
        count[v] = count.get(v, 0) + 1; print(f"  {v:9} {p:15} {cell:13} {why}")
    total = sum(count.values()); ok = count.get("PASS", 0) == total and k == "production"
    print(f"  {k}: {count.get('PASS', 0)} of {total} pass, " + ", ".join(f"{count.get(v, 0)} {v.lower()}" for v in ("FAIL", "UNDECIDED", "MISSING")) + f" -> {'ACCEPTED' if ok else 'NOT ACCEPTED'}")
    return ok
def probe(p, cell, n, cpus, native):
    """Why this version cannot be measured, or None. One short run, watched for use of the GPU."""
    from bench import command, ENV
    gpu = native.endswith("_gpu"); used = False; end = time.monotonic() + LIMIT
    with tempfile.TemporaryFile("w+") as err:
        q = subprocess.Popen(command(p, native, n, 2), stdout=subprocess.DEVNULL, stderr=err, preexec_fn=lambda: os.sched_setaffinity(0, cpus),
                             env={**ENV, "THREADS": str(len(cpus)), "LEAN_NUM_THREADS": str(len(cpus)), "LEAN_NATIVE_GPU": "require" if gpu else "off"})
        while q.poll() is None:
            if gpu and not used:
                try: used = any("nvidia-uvm" in os.readlink(f) for f in Path(f"/proc/{q.pid}/fd").iterdir())
                except OSError: pass
            if time.monotonic() > end: q.kill(); q.wait(); return f"no answer within {LIMIT:g} s"
            time.sleep(0.002)
        err.seek(0)
        if q.returncode: return f"exit {q.returncode}: {err.read()[-200:].strip()}"
    if gpu and not used: return "did not open the GPU: it ran on the CPU"
def run(a, repo):
    out = ROOT / a.out; failed = []
    if out.exists() and not a.resume: raise SystemExit(f"{a.out} exists: give another --out, or --resume")
    for p in a.programs or PROGRAMS:
        for q, cell, n, cpus, impls in cells():
            if q != p: continue
            expert, native = (i for i, _ in impls)
            if why := probe(p, cell, n, cpus, native): failed.append({"program": p, "cell": cell, "n": n, "complete": False, "failed": why}); v = "FAIL"
            else:
                c = subprocess.run([sys.executable, "-u", ROOT / "runner/bench.py", "--rounds", str(a.rounds), "--cell", cell, "--resume", "--out", a.out, p])
                old = json.loads(out.read_text()) if out.exists() else {"cells": []}
                m = next((c for c in old["cells"] if (c["program"], c["cell"]) == (p, cell)), None)
                if m is None: raise SystemExit(f"{p}/{cell}: the benchmark stopped with exit code {c.returncode}")
                v, why = verdict(m, expert, native)
            print(f"{v:9} {p:15} {cell:13} {why}", flush=True)
            if v == "FAIL" and not a.all: break
    if not out.exists(): raise SystemExit("nothing could be measured: " + "; ".join(f"{c['program']}/{c['cell']}: {c['failed']}" for c in failed))
    r = json.loads(out.read_text()); have = {(c["program"], c["cell"]) for c in failed}
    r["cells"] = [c for c in r["cells"] if (c["program"], c["cell"]) not in have] + failed; out.write_text(json.dumps(r, indent=1) + "\n")
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = ap.add_subparsers(dest="mode", required=True)
    r = s.add_parser("run"); r.add_argument("--out", required=True); r.add_argument("--rounds", type=int, default=11); r.add_argument("--all", action="store_true"); r.add_argument("--resume", action="store_true"); r.add_argument("programs", nargs="*")
    j = s.add_parser("judge"); j.add_argument("files", nargs="+"); a = ap.parse_args()
    repo = os.environ.get("LEAN_NATIVE_DIR", str(ROOT.parent / "lean-native"))
    if a.mode == "run":
        if unknown := set(a.programs) - set(PROGRAMS): ap.error(f"no such program: {', '.join(sorted(unknown))}")
        run(a, repo)
    sys.exit(not all([judge(f, repo) for f in ([a.out] if a.mode == "run" else a.files)]))
if __name__ == "__main__": main()
