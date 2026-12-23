"""Markdown tables from a result file. Usage: runner/report.py results/results.json > RESULTS.md"""
import json, sys
COLS = [("c_naive", "C"), ("rust", "Rust"), ("zig", "Zig"), ("rattle", "Rattle"), ("lean_stock", "Lean"), ("lean_native", "lean-native"), ("python", "Python"), ("c_expert", "expert C")]
def us(ns): return "–" if ns is None else f"{ns / 1e3:,.2f}" if ns < 1e5 else f"{ns / 1e3:,.0f}"
def main(path):
    r = json.load(open(path)); cells = {(c["program"], c["cell"]): c for c in r["cells"] if c["complete"]}
    med = lambda p, cell, i: cells.get((p, cell), {"results": {}})["results"].get(i, {}).get("median_ns")
    def ratio(p):
        a = med(p, "small-1core", "lean_native")
        return f"{a / med(p, 'small-1core', 'c_expert'):,.1f}x" if a else "–"
    many = next((cell for _, cell in cells if cell.startswith("large-") and cell.endswith("core") and cell != "large-1core"), "large-10core")
    COLS[:] = [c for c in COLS if any(c[0] in x["results"] for x in cells.values())]; gpu = any(cell == "large-gpu" for _, cell in cells)
    core = r["host"].get("core", "Cortex-X925")
    programs = list(dict.fromkeys(p for p, _ in cells))
    print(f"# Results\n\nMedians of {r['rounds']} rounds in microseconds, on a {r['host']['machine']} ({r['host']['cpu']}). lean-native is commit `{r['versions']['lean-native'][:7]}`. Every answer was checked. All samples, versions and discarded runs are in [`{path}`]({path}).\n")
    print(f"## Small inputs, one {core} core\n\n| Program | n | " + " | ".join(n for _, n in COLS) + " | lean-native / expert C |\n|:--|--:|" + "--:|" * (len(COLS) + 1))
    for p in programs:
        c = cells.get((p, "small-1core"))
        if c: print(f"| {p} | {c['n']:,} | " + " | ".join(us(med(p, "small-1core", i)) for i, _ in COLS) + f" | {ratio(p)} |")
    if r.get("note"): print("\n" + r["note"])
    if not any(cell.startswith("large") for _, cell in cells): return
    print("\n## Large inputs\n\nThe naive versions run only where they finish in reasonable time.\n\n| Program | n | " + " | ".join(n for i, n in COLS if i not in ("python", "c_expert")) + f" | expert C | expert C, {many[6:-4]} cores |" + (" CUDA C, GPU |" if gpu else "") + "\n|:--|--:|" + "--:|" * (len(COLS) - (1 if any(i == "python" for i, _ in COLS) else 0) + 1 + gpu))
    for p in programs:
        c = cells.get((p, "large-1core"))
        if c: print(f"| {p} | {c['n']:,} | " + " | ".join(us(med(p, "large-1core", i)) for i, _ in COLS if i not in ("python", "c_expert")) + f" | {us(med(p, 'large-1core', 'c_expert'))} | {us(med(p, many, 'c_expert'))} |" + (f" {us(med(p, 'large-gpu', 'cuda'))} |" if gpu else ""))
if __name__ == "__main__": main(sys.argv[1])
