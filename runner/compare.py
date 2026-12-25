"""Does a second run agree with the first? Usage: runner/compare.py FIRST SECOND [--limit 0.05] [--cell NAME] [--legacy]

Exits with 0 only if both runs are complete, have the same cells and versions, gave the same answers, no median
moved by more than the limit, and no cell ran next to a neighbour, judged by the quieter of the two runs. Both must
come from the same machine, compilers and binaries.
--cell compares one kind of cell, such as small-1core, when only that was repeated.
--legacy accepts files from before 2026-12-24, which name neither their binaries nor the cells that were planned."""
import argparse, json, statistics as st, sys
import host
from bench import slowdown
def load(path, a):
    r = json.load(open(path)); gone = host.missing(r)
    if "planned" not in r and a.legacy: gone = [f"{c['program']}/{c['cell']}" for c in r["cells"] if not c["complete"]]
    if a.cell: gone = [g for g in gone if g.endswith("/" + a.cell) or "/" not in g]
    if gone: raise SystemExit(f"{path} is incomplete: {', '.join(gone)}")
    return r, {(c["program"], c["cell"]): c for c in r["cells"] if not a.cell or c["cell"] == a.cell}
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("first"); ap.add_argument("second"); ap.add_argument("--limit", type=float, default=0.05); ap.add_argument("--cell"); ap.add_argument("--legacy", action="store_true"); a = ap.parse_args()
    (x, cx), (y, cy) = load(a.first, a), load(a.second, a)
    for k in ("machine", "cpu"):
        if x["host"][k] != y["host"][k]: raise SystemExit("different machines: their times cannot be compared")
    if x["versions"] != y["versions"] or x.get("target_cpu") != y.get("target_cpu"): raise SystemExit("different compilers or target CPU")
    if x["rounds"] != y["rounds"]: raise SystemExit("different numbers of rounds")
    if not cx: raise SystemExit("no cells")
    if only := sorted(f"{p}/{c}" for p, c in cx.keys() ^ cy.keys()): raise SystemExit(f"measured in one run only: {', '.join(only)} (--cell compares one kind)")
    if ("probe" in x) != ("probe" in y): raise SystemExit("one run watched for neighbours and the other did not")
    limit = min(r["probe"]["limit"] for r in (x, y)) if "probe" in x else None
    if "probe" in x and (q := max(p := [r["probe"]["best_ns"]["1"] for r in (x, y)]) / min(p)) > limit: raise SystemExit(f"the machine was {100 * (q - 1):.0f}% slower during one whole run")
    moved = []; bad = False
    if "probe" in x:
        best = {int(k): min(r["probe"]["best_ns"].get(k, float("inf")) for r in (x, y)) for k in x["probe"]["best_ns"].keys() | y["probe"]["best_ns"].keys()}
        for path, cells in ((a.first, cx), (a.second, cy)):
            for (p, c), v in cells.items():
                if (q := slowdown(best, v["probe_max_ns"], v["threads"])) > limit: print(f"NEIGHBOUR {100 * (q - 1):4.1f}%  {p}/{c} in {path}: slower than allowed, judged by the quieter of the two runs"); bad = True
    for k in cx:
        rx, ry = cx[k]["results"], cy[k]["results"]
        if rx.keys() != ry.keys(): raise SystemExit(f"{k[0]}/{k[1]}: different versions were measured")
        for i in rx:
            if i == "python": continue
            h = [r.get("binaries", {}).get(f"{k[0]}/{i.removesuffix('_gpu')}") for r in (x, y)]
            if None in h and not a.legacy: raise SystemExit(f"{k[0]}/{i}: the binary was not recorded")
            if h[0] != h[1]: raise SystemExit(f"{k[0]}/{i}: different binaries")
        if cx[k]["n"] != cy[k]["n"] or cx[k]["digest"] != cy[k]["digest"]: print(f"ANSWER DIFFERS  {k[0]}/{k[1]}"); bad = True; continue
        for i in rx: p, q = rx[i]["median_ns"], ry[i]["median_ns"]; moved.append((max(p, q) / min(p, q) - 1, k, i, p, q))
    moved.sort(reverse=True)
    for m, k, i, p, q in moved:
        if m > a.limit: print(f"MOVED {100 * m:5.1f}%  {k[0]}/{k[1]}/{i}: {p / 1e3:,.2f} -> {q / 1e3:,.2f} us"); bad = True
    if moved: print(f"{len(cx)} cells, {len(moved)} medians: typical change {100 * st.median(m[0] for m in moved):.1f}%, largest {100 * moved[0][0]:.1f}%, {sum(m[0] > a.limit for m in moved)} above {100 * a.limit:g}%" + ("; binaries were not recorded" if "binaries" not in x or "binaries" not in y else ""))
    print("DOES NOT AGREE" if bad else "agrees"); sys.exit(bad)
if __name__ == "__main__": main()
