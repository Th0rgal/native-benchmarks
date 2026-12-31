"""Same compiler, with the source rewrites and without (--no-rewrites): R/nb must be built. Usage: ablation.py R OUT.json, with R/ln (lean-native, built).
Per program and size: 15 interleaved rounds of with, without, with again (A/A), one pinned core, equal digests."""
import json, os, statistics as st, subprocess, sys, time
R, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
sys.path.insert(0, R + "/nb/runner"); os.chdir(R + "/nb")
import suite
core = str(suite.ONE[0]); D = R + "/ablate"; os.makedirs(D, exist_ok=True); res = {}
L = R + "/ln/.lake/build/bin/lean-native"; flags = ["--backend=hybrid", "--lto=thin", "--enable-dataflow", "--no-kernel"]
def run(exe, n, k):
    try: p = subprocess.run(["taskset", "-c", core, exe, str(n), str(k)], capture_output=True, text=True, timeout=20)
    except subprocess.TimeoutExpired: return None, None
    if p.returncode: return "exit %d" % p.returncode, None
    f = p.stdout.split(); return f[2], int(f[3]) / k
for p in sorted(suite.PROGRAMS):
    e = res[p] = {"build": {}, "sizes": {}}
    for v, extra in (("with", []), ("without", ["--no-rewrites"])):
        t = time.time(); r = f"{D}/{p}.{v}.json"
        b = subprocess.run([L, "build-exe", f"build/{p}.lean", "-o", f"{D}/{p}.{v}", *flags, *extra, "--backend-receipt", r], capture_output=True, text=True)
        e["build"][v] = {"ok": b.returncode == 0, "s": round(time.time() - t, 2), "bytes": os.path.getsize(f"{D}/{p}.{v}") if b.returncode == 0 else None,
            "rules": [(x["function"], x["installed"], [y["rule"] for y in x.get("rules") or []]) for x in json.load(open(r)).get("rewrites", [])] if b.returncode == 0 else b.stderr[-400:]}
    if not all(b["ok"] for b in e["build"].values()): continue
    e["same_file"] = open(f"{D}/{p}.with", "rb").read() == open(f"{D}/{p}.without", "rb").read()
    for size, n in zip(("small", "large"), suite.PROGRAMS[p][:2]):
        if e["same_file"]: continue
        first = {v: run(f"{D}/{p}.{v}", n, 1) for v in ("with", "without")}
        s = e["sizes"][size] = {"n": n, "digest_equal": first["with"][0] == first["without"][0] if all(first[v][1] for v in first) else None, "no_answer_in_20s": [v for v in first if first[v][1] is None]}
        if s["no_answer_in_20s"]:
            for v in first:
                if first[v][1]: s[v + "_ns_first"] = first[v][1]
            continue
        T = {"with": [], "without": [], "again": []}; dig = set()
        its = {v: max(1, min(2000, int(25e6 / first[v][1]) + 1)) for v in first}; its["again"] = its["with"]
        k = {v: its[v] for v in T}; rounds = 15 if max(t for _, t in first.values()) < 1.5e9 else 5
        for r in range(rounds):
            order = ["with", "without", "again"]; order = order[r % 3:] + order[:r % 3]
            for v in order: T[v].append(run(f"{D}/{p}.{'with' if v == 'again' else v}", n, k[v])[1])
        dig = {run(f"{D}/{p}.{v}", n, 3)[0] for v in ("with", "without")}
        m = {v: st.median(T[v]) for v in T}
        s.update(rounds=rounds, iterations=k, samples_ns=T, median_ns=m, digests=len(dig), gain=m["without"] / st.median(T["with"] + T["again"]), aa=abs(m["with"] / m["again"] - 1))
        print(p, size, "gain %.3f" % s["gain"], "A/A %.2f%%" % (100 * s["aa"]), "digests", len(dig), flush=True)
    json.dump({"core": core, "programs": res}, open(out, "w"), indent=1)
json.dump({"core": core, "programs": res}, open(out, "w"), indent=1); print("DONE")
