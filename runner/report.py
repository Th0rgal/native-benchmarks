"""Markdown tables from one result file per machine; runner/publish.py writes RESULTS.md with it. Usage: runner/report.py FILE.json [...]"""
import json, statistics, sys
from pathlib import Path
from suite import LANES, PROGRAMS
SHORT = {"lean_native": "lean-native LLVM only", "lean_native_hybrid": "hybrid (experimental)", "lean_native_kernels": "special kernels (prototype)"}
COLS = [("c_naive", "C"), ("rust", "Rust"), ("zig", "Zig"), ("rattle", "Rattle"), ("lean_stock", "Lean"), *((l["id"], SHORT.get(l["id"], l["id"])) for l in LANES), ("python", "Python"), ("c_expert", "expert C"), ("cuda", "CUDA C")]
def us(ns): return "–" if ns is None else f"{ns / 1e3:,.2f}" if ns < 1e5 else f"{ns / 1e3:,.0f}"
def table(head, rows): print("| " + " | ".join(head) + " |\n|:--|" + "--:|" * (len(head) - 1)); [print("| " + " | ".join(r) + " |") for r in rows]; print()
CLEAR = 1.1  # from this factor on, the tables name programs that Lean's allocator makes faster in C
def allocator(a, cpu, lead):
    """Naive C uses the allocator of the C library; Lean programs bring their own. lead(p, cell) is how many times as fast as naive C lean-native is in the published run."""
    if "missing" in a: return f"Naive C with Lean's allocator: {a['missing']}.\n"
    clear = [(p, cell, x[0]) for p, c in a["programs"].items() for cell, x in c.items() if x[1] > CLEAR or x[2] < 1 / CLEAR]
    where = f"measured separately{f' on another CPU, {a["cpu"]}' if a['cpu'] != cpu else ''}: [data]({a['file']})"
    if not clear: return f"The C times are with the allocator of the C library. With the one that Lean programs use, naive C is not clearly more than 10% faster or slower on any program ({where}).\n"
    out = [f"The C times are with the allocator of the C library. With the one that Lean programs use, naive C differs clearly by more than 10% only here ({where}):\n"]
    for p, cell, x in clear:
        l = lead(p, cell); out.append(f"- {p}, {cell.split('-')[0]} input: C is {x:.2f}x as fast with it." + (f" lean-native LLVM only is {l:.2f}x as fast as C in the table below, and about {l / x:.2f}x as fast as C with Lean's allocator." if l else ""))
    return "\n".join(out) + "\n"
def machine(path, name, outdated, alloc=None):
    r = json.loads(Path(path).read_text()); cells = {(c["program"], c["cell"]): c for c in r["cells"]}; h = r["host"]
    def med(p, cell, i): x = cells[p, cell]["results"] if cells[p, cell]["complete"] else {}; v = x.get(i) or x.get(f"{i}_gpu"); return v and statistics.median(v["samples_ns"])
    print(f"## {h['machine']}\n\n{h['cpu']}. Medians of {r['rounds']} rounds in microseconds, measured on {r['date'][:10]} with suite `{r['suite'][:12]}`. All samples, versions, commands and discarded runs are in [`{name}`]({name}).\n")
    for i, l in r.get("lanes", {}).items(): print(f"- {SHORT.get(i, i)}: `{l['commit'][:12]}`, {l['kind']}" + (f", built with {' '.join(f'`{k}={v}`' for k, v in l["switches"].items())}" if l["switches"] else ", default settings"))
    print()
    if alloc: print(allocator(alloc, h["cpu"], lambda p, cell: med(p, cell, "lean_native") and med(p, cell, "c_naive") / med(p, cell, "lean_native")))
    for p, i in outdated.items(): print(f"**{p} has changed since this run** ({', '.join(i)}); its times are those of the old source, and there is no ratio to an expert version that changed.\n")
    for cell in [c for c in ("small-1core", "large-1core", "large-8core", "large-10core", "large-gpu") if any(c == k for _, k in cells)]:
        here = [p for p in PROGRAMS if (p, cell) in cells]; cols = [c for c in COLS if any(med(p, cell, c[0]) for p in here)]; expert = "cuda" if cell == "large-gpu" else "c_expert"
        size, where = cell.split("-"); print(f"### {size.capitalize()} inputs, {'GPU' if where == 'gpu' else where.replace('core', ' core' if where == '1core' else ' cores')}\n")
        ratio = lambda p: f"{med(p, cell, 'lean_native') / med(p, cell, expert):,.1f}x" if med(p, cell, "lean_native") and med(p, cell, expert) and expert not in outdated.get(p, []) else "–"
        why = {}
        for p in here:
            if not cells[p, cell]["complete"]: why.setdefault(cells[p, cell].get("not_measured", "other work on the machine disturbed too many runs"), []).append(p)
        for w, ps in why.items(): print(f"No times for {', '.join(ps) if len(ps) < len(here) else 'any program'}: {w}.\n")
        table(["Program", "n"] + [n for _, n in cols] + ["LLVM only / expert"], [[p, f"{cells[p, cell]['n']:,}"] + [us(med(p, cell, i)) for i, _ in cols] + [ratio(p)] for p in here])
def main(paths, names=None, outdated=None, alloc=None):
    print("# Results\n\nWritten by `runner/publish.py`; do not edit. The suite runs on two machines. Compare versions within one machine, not across them. Every answer was checked.\n")
    print("Only the first lean-native column is the production compiler. The hybrid and the special kernels are prototypes that are not on lean-native's main branch. A dash means no time: the reason is in [`results/dataset.json`](results/dataset.json).\n")
    print("Rattle compiles the Rust source at `-O3` without proofs. Its Rust mode checks every integer operation for overflow at run time, which the Rust build does not. C, Rust, Zig and stock Lean are built for the exact CPU, and so are the lean-native configurations with `LEAN_NATIVE_MARCH=native` below. lean-native's default settings build for a generic CPU, and Rattle uses AVX2 at most.\n")
    for p, n, o, a in zip(paths, names or paths, outdated or [{}] * len(paths), alloc or [None] * len(paths)): machine(p, n, o, a)
if __name__ == "__main__": main(sys.argv[1:])
