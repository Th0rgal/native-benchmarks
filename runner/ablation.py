"""The same compiler with its source rewrites and without them (--no-rewrites): what do the rewrites change?

Usage: LEAN_NATIVE_DIR=<built checkout> runner/ablation.py --out FILE [program ...]
Needs a suite built by build.py. Builds every program twice with the production flags. If the two files are the same,
nothing is timed. Otherwise 15 rounds, in rotating order, of with, without, and with again (A/A), on one pinned core.
All three must give the same answer. Disturbed runs are not repeated, so this is rougher than bench.py."""
import argparse, json, os, statistics as st, subprocess, time
from pathlib import Path
import build, host
from suite import ONE, PROGRAMS
FLAGS = ["--backend=hybrid", "--lto=thin", "--enable-dataflow", "--no-kernel"]; LIMIT, TARGET_NS = 20, 25e6
def per_iteration(ns, k):
    """The programs do not time their first iteration if they do more than one."""
    return ns / max(1, k - 1)
def run(exe, n, k):
    try: p = subprocess.run(["taskset", "-c", str(ONE[0]), exe, str(n), str(k)], capture_output=True, text=True, timeout=LIMIT)
    except subprocess.TimeoutExpired: return None
    if p.returncode: raise SystemExit(f"{exe} {n} {k}: exit {p.returncode} {p.stderr[-300:]}")
    f = p.stdout.split(); return f[2], per_iteration(int(f[3]), k)
def compile_one(p, v, d):
    exe, r, t = d / f"{p}.{v}", d / f"{p}.{v}.json", time.time()
    b = subprocess.run([build.LEAN_NATIVE / ".lake/build/bin/lean-native", "build-exe", build.ROOT / f"build/{p}.lean", "-o", exe, *FLAGS, *(["--no-rewrites"] if v == "without" else []), "--backend-receipt", r], capture_output=True, text=True)
    if b.returncode: return {"ok": False, "error": b.stderr[-400:]}
    return {"ok": True, "s": round(time.time() - t, 2), "bytes": exe.stat().st_size, "rules": [(x["function"], x["installed"], [y["rule"] for y in x.get("rules") or []]) for x in json.loads(r.read_text()).get("rewrites", [])]}
def summary(samples, k):
    """Medians, gain and A/A difference from the samples (ns for one iteration)."""
    m = {v: st.median(x) for v, x in samples.items()}
    return {"rounds": len(samples["with"]), "iterations": k, "median_ns": m, "gain": m["without"] / st.median(samples["with"] + samples["again"]), "aa": abs(m["with"] / m["again"] - 1), "samples_ns": samples}
def measure(d, p, n):
    exe = {v: d / f"{p}.{'without' if v == 'without' else 'with'}" for v in ("with", "without", "again")}; first = {v: run(exe[v], n, 2) for v in ("with", "without")}
    if late := [v for v in first if not first[v]]: return {"n": n, "no_answer_in_20s": late, **{f"{v}_ns_first": x[1] for v, x in first.items() if x}}
    k = {v: 1 + max(1, min(2000, round(TARGET_NS / first["without" if v == "without" else "with"][1]))) for v in exe}; T = {v: [] for v in exe}
    for r in range(15 if max(t for _, t in first.values()) < 1.5e9 else 5):
        o = list(exe); o = o[r % 3:] + o[:r % 3]
        for v in o:
            if not (x := run(exe[v], n, k[v])): raise SystemExit(f"{p} {n}: no answer in {LIMIT} s")
            T[v].append(x[1])
    if len(a := {run(exe[v], n, 3)[0] for v in ("with", "without")}) > 1: raise SystemExit(f"WRONG ANSWER {p} {n}: {a}")
    return {"n": n, **summary(T, k)}
def main():
    a = argparse.ArgumentParser(); a.add_argument("--out", required=True); a.add_argument("programs", nargs="*"); a = a.parse_args(); d = build.ROOT / "build/ablation"; d.mkdir(exist_ok=True)
    git = lambda repo: subprocess.run(["git", "-C", repo, "describe", "--always", "--dirty", "--abbrev=40"], capture_output=True, text=True, check=True).stdout.strip()
    res = {"schema": "native-benchmarks.ablation.v1", "date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "host": host.describe(), "suite": git(build.ROOT), "lean_native": git(build.LEAN_NATIVE), "flags": FLAGS, "switch": "--no-rewrites", "core": ONE[0], "programs": {}}
    for p in a.programs or sorted(PROGRAMS):
        e = res["programs"][p] = {"build": {v: compile_one(p, v, d) for v in ("with", "without")}, "sizes": {}}
        if not all(b["ok"] for b in e["build"].values()): print(p, "did not compile"); continue
        e["same_file"] = (d / f"{p}.with").read_bytes() == (d / f"{p}.without").read_bytes()
        if e["same_file"]: print(p, "same file"); continue
        for size, n in zip(("small", "large"), PROGRAMS[p][:2]):
            s = e["sizes"][size] = measure(d, p, n); print(p, size, f"gain {s['gain']:.2f} A/A {s['aa']:.2%}" if "gain" in s else f"no answer: {s['no_answer_in_20s']}", flush=True)
    Path(a.out).write_text(json.dumps(res, indent=1) + "\n")
if __name__ == "__main__": main()
