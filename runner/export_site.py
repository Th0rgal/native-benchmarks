"""Data for the web page. Usage: runner/export_site.py results/results.json <site data directory>
Writes native-benchmarks-results.json (medians) and native-benchmarks-sources.json (the measured source files)."""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
FILES = {"lean": "naive.lean", "c": "naive.c", "rust": "naive.rs", "zig": "naive.zig", "python": "naive.py", "expert": "expert.c", "cuda": "expert.cu"}
def main(path, out):
    r = json.load(open(path)); programs = {}
    for c in r["cells"]:
        if c["complete"]: programs.setdefault(c["program"], {})[c["cell"]] = {"n": c["n"], "threads": c["threads"], **({"busy": True} if c.get("max_other_cores", 4) > 4 else {}), "ns": {i: round(v["median_ns"], 1) for i, v in c["results"].items()}}
    commit = subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    data = {"schema": "native-benchmarks.site.v2", "date": r["date"], "rounds": r["rounds"], "host": r["host"], "versions": r["versions"], "commit": commit, "programs": programs}
    sources = {p: {k: (ROOT / "programs" / p / f).read_text().strip() for k, f in FILES.items() if (ROOT / "programs" / p / f).exists()} for p in programs}
    for name, d in (("results", data), ("sources", sources)): (Path(out) / f"native-benchmarks-{name}.json").write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
if __name__ == "__main__": main(*sys.argv[1:])
