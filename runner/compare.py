"""Does a second run agree with the first? Usage: runner/compare.py FIRST SECOND [--limit 0.05]

Compares every cell that both files have. Exits with 1 if an answer differs, or if a median moved by
more than the limit. Both runs must come from the same machine, compilers and, when recorded, binaries."""
import argparse, json, statistics as st, sys
def load(path):
    r = json.load(open(path)); return r, {(c["program"], c["cell"]): c for c in r["cells"] if c["complete"]}
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("first"); ap.add_argument("second"); ap.add_argument("--limit", type=float, default=0.05); a = ap.parse_args()
    (x, cx), (y, cy) = load(a.first), load(a.second)
    if x["host"]["machine"] != y["host"]["machine"] or x["host"]["cpu"] != y["host"]["cpu"]: raise SystemExit("different machines: their times cannot be compared")
    if x["versions"] != y["versions"]: raise SystemExit("different compiler versions")
    same = x.get("binaries") and y.get("binaries") and {k: (x["binaries"][k], y["binaries"][k]) for k in x["binaries"].keys() & y["binaries"].keys()}
    if same and (d := sorted(k for k, (p, q) in same.items() if p != q)): raise SystemExit(f"different binaries: {', '.join(d)}")
    both = [k for k in cx if k in cy]; bad = False
    if not both: raise SystemExit("no cell in common")
    moved = []
    for k in both:
        if cx[k]["n"] != cy[k]["n"] or cx[k]["digest"] != cy[k]["digest"]: print(f"ANSWER DIFFERS  {k[0]}/{k[1]}"); bad = True; continue
        for i in cx[k]["results"].keys() & cy[k]["results"].keys():
            p, q = (c[k]["results"][i]["median_ns"] for c in (cx, cy)); moved.append((max(p, q) / min(p, q) - 1, k, i, p, q))
    moved.sort(reverse=True)
    for m, k, i, p, q in moved:
        if m > a.limit: print(f"MOVED {100 * m:5.1f}%  {k[0]}/{k[1]}/{i}: {p / 1e3:,.2f} -> {q / 1e3:,.2f} us"); bad = True
    print(f"{len(both)} cells, {len(moved)} medians: typical change {100 * st.median(m[0] for m in moved):.1f}%, largest {100 * moved[0][0]:.1f}%, {sum(m[0] > a.limit for m in moved)} above {100 * a.limit:g}%" + ("" if same else "; binaries were not recorded"))
    if only := sorted(f"{p}/{c}" for p, c in cx.keys() ^ cy.keys()): print(f"in one file only: {len(only)} cells")
    sys.exit(bad)
if __name__ == "__main__": main()
