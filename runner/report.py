"""Markdown table from two result files. Usage: runner/report.py results/baseline.json results/final.json"""
import json, sys
def load(f):
    r = json.load(open(f)); return r, {(c["program"], c["cell"]): c for c in r["cells"] if c["complete"]}
def us(ns): return "–" if ns is None else f"{ns / 1e3:,.1f}" if ns < 1e6 else f"{ns / 1e3:,.0f}"
def main(before, after):
    (_, old), (r, new) = load(before), load(after)
    med = lambda c, i: (c or {"results": {}})["results"].get(i, {}).get("median_ns")
    print(f"lean-native before `{_['versions']['lean-native'][:7]}`, after `{r['versions']['lean-native'][:7]}`; medians of {r['rounds']} rounds, µs.\n")
    print("| Program | Cell | naive C | stock Lean | lean-native before | lean-native after | expert | after / expert |\n|:--|:--|--:|--:|--:|--:|--:|--:|")
    for k, c in new.items():
        gpu = k[1].endswith("gpu"); e = med(c, "cuda" if gpu else "c_expert"); a = med(c, "lean_native_gpu" if gpu else "lean_native")
        b = med(old.get(k), "lean_native")
        print(f"| {k[0]} | {k[1]} | {us(med(c, 'c_naive'))} | {us(med(c, 'lean_stock'))} | {us(b)} | {us(a)} | {us(e)} | {'–' if a is None else f'{a / e:.2f}x'} |")
if __name__ == "__main__": main(*sys.argv[1:])
