"""Data for the web page. Usage: runner/export_site.py <site data directory>
Writes native-benchmarks-results.json (medians on both machines) and native-benchmarks-sources.json (the measured source files)."""
import json, subprocess, sys
import host
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
RESULTS = {"x86": "results/results.json", "arm": "results/spark.json"}; MACHINES = {"results/results.json": host.LEAN_CI, "results/spark.json": host.SPARK}
FILES = {"lean": "naive.lean", "c": "naive.c", "rust": "naive.rs", "zig": "naive.zig", "python": "naive.py", "expert": "expert.c", "expert_x86": "expert_x86.c", "cuda": "expert.cu"}
def machine(path):
    r = json.loads((ROOT / path).read_text()); programs = {}
    if why := host.problem(r, MACHINES[path]): raise SystemExit(f"{path}: not to be published, {why}")
    if "planned" in r and (gone := host.missing(r)): raise SystemExit(f"{path}: not to be published, incomplete: {', '.join(gone)}")
    for c in r["cells"]:
        if c["complete"]: programs.setdefault(c["program"], {})[c["cell"]] = {"n": c["n"], "threads": c["threads"], "ns": {i: round(v["median_ns"], 1) for i, v in c["results"].items()}}
    return {"date": r["date"], "rounds": r["rounds"], "host": r["host"], "versions": r["versions"], "programs": programs}
def main(out):
    commit = subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    machines = {k: machine(p) for k, p in RESULTS.items()}
    programs = dict.fromkeys(p for m in machines.values() for p in m["programs"])
    data = {"schema": "native-benchmarks.site.v3", "commit": commit, "machines": machines}
    sources = {p: {k: (ROOT / "programs" / p / f).read_text().strip() for k, f in FILES.items() if (ROOT / "programs" / p / f).exists()} for p in programs}
    for name, d in (("results", data), ("sources", sources)): (Path(out) / f"native-benchmarks-{name}.json").write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
if __name__ == "__main__": main(*sys.argv[1:])
