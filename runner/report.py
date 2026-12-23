"""Markdown tables from the result files of both machines. Usage: runner/report.py results/results.json results/spark.json > RESULTS.md"""
import json, sys
COLS = [("c_naive", "C"), ("rust", "Rust"), ("zig", "Zig"), ("rattle", "Rattle"), ("lean_stock", "Lean"), ("lean_native", "lean-native"), ("python", "Python"), ("c_expert", "expert C")]
def us(ns): return "–" if ns is None else f"{ns / 1e3:,.2f}" if ns < 1e5 else f"{ns / 1e3:,.0f}"
def table(head, rows): print("| " + " | ".join(head) + " |\n|:--|" + "--:|" * (len(head) - 1)); [print("| " + " | ".join(r) + " |") for r in rows]; print()
def machine(path):
    r = json.load(open(path)); cells = {(c["program"], c["cell"]): c for c in r["cells"] if c["complete"]}; h = r["host"]
    med = lambda p, cell, i: cells.get((p, cell), {"results": {}})["results"].get(i, {}).get("median_ns")
    cols = [c for c in COLS if any(c[0] in x["results"] for x in cells.values())]; names = dict.fromkeys(cell for _, cell in cells)
    many = [n for n in names if n.startswith("large-") and n.endswith("core") and n != "large-1core"]; gpu = "large-gpu" in names
    programs = list(dict.fromkeys(p for p, _ in cells))
    print(f"## {h['machine']}\n\n{h['cpu']}. Medians of {r['rounds']} rounds in microseconds, measured on {r['date'][:10]}. All samples, versions and discarded runs are in [`{path}`]({path}).\n")
    print("### Small inputs, one core\n")
    ratio = lambda p: f"{med(p, 'small-1core', 'lean_native') / med(p, 'small-1core', 'c_expert'):,.1f}x"
    table(["Program", "n"] + [n for _, n in cols] + ["lean-native / expert C"], [[p, f"{cells[p, 'small-1core']['n']:,}"] + [us(med(p, "small-1core", i)) for i, _ in cols] + [ratio(p)] for p in programs if (p, "small-1core") in cells])
    large = [c for c in cols if c[0] != "python"]
    print("### Large inputs\n\nOne core unless the column says otherwise. The naive versions run only where they finish in reasonable time.\n")
    table(["Program", "n"] + [n for _, n in large] + [f"expert C, {m[6:-4]} cores" for m in many] + ["CUDA C, GPU"] * gpu,
          [[p, f"{cells[p, 'large-1core']['n']:,}"] + [us(med(p, "large-1core", i)) for i, _ in large] + [us(med(p, m, "c_expert")) for m in many] + [us(med(p, "large-gpu", "cuda"))] * gpu for p in programs if (p, "large-1core") in cells])
def main(paths):
    v = json.load(open(paths[0]))["versions"]
    print(f"# Results\n\nThe suite runs on two machines. Compare versions within one machine, not across them. lean-native is commit `{v['lean-native'][:7]}`" + (f" and Rattle is commit `{v['rattle'][:7]}`" if "rattle" in v else "") + ". Every answer was checked.\n")
    if "rattle" in v: print("Rattle compiles the Rust source at `-O3` without proofs. Its Rust mode checks every integer operation for overflow at run time, which the Rust build does not.\n")
    print("C, Rust, Zig and stock Lean are built for the exact CPU. lean-native and Rattle have no option for that: lean-native builds for a generic CPU, and Rattle uses AVX2 at most.\n")
    for p in paths: machine(p)
if __name__ == "__main__": main(sys.argv[1:])
