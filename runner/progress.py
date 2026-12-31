"""Progress over time, made from the measured runs; `publish.py` writes and checks PROGRESS.md.

The sources of naive C and of the Lean programs, and clang, are the same in all runs that are used (`publish.comparable` sees to it).
So naive C is the fixed measure: a run gives the speed of lean-native against it, and that of expert C against it, each
on its own. Dividing two compilers' times of different runs directly would mix in the machine and the expert C."""
import json, math, re, statistics as st
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
T95 = [0, 12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228, 2.201, 2.179, 2.160, 2.145, 2.131, 2.120, 2.110, 2.101, 2.093, 2.086, 2.080, 2.074, 2.069, 2.064, 2.060, 2.056, 2.052, 2.048, 2.045, 2.042]
SLOWER = 1.05
def geomean(ratios):
    """-> (geometric mean, low, high): the 95% t-interval of the mean of the logarithms, over programs"""
    x = [math.log(r) for r in ratios]; m = st.mean(x)
    if len(x) < 3: return math.exp(m), None, None
    w = T95[len(x) - 1] * st.stdev(x) / math.sqrt(len(x)); return math.exp(m), math.exp(m - w), math.exp(m + w)
def kernels(run, lane):
    """A build with the switch for specialised kernels that is not listed as such: it must not count as progress of the compiler."""
    l = run.get("lanes", {}).get(lane, {}); return l.get("kind") != "specialised" and "LEAN_NATIVE_RULES" in l.get("switches", {})
def show(g): return "" if g is None else f"{g[0]:.3g}" + (f" ({g[1]:.3g} to {g[2]:.3g})" if g[1] else "")
def rows(history, machine, lane, load, cell="small-1core"):
    """One row per run of this configuration in which naive C was timed as well, oldest first."""
    out = []; first = None; before = None; best = {}; seen = [(h, t) for h in history if h["machine"] == machine and (t := {p: c[cell] for p, c in h["programs"].items() if "c_naive" in c.get(cell, {})})]
    last = next((e for h, t in reversed(seen) if h["experts"] and (e := {p: x["c_naive"] / x["c_expert"] for p, x in t.items() if "c_expert" in x})), None)  # the latest expert C, for every row
    for h, t in seen:
        rel = lambda i: {p: x["c_naive"] / x[i] for p, x in t.items() if i in x}  # speed against naive C
        expert, stock, mine = rel("c_expert") if h["experts"] else {}, rel("lean_stock"), rel(lane)  # a checkout with changes does not identify its expert C
        if first is None and expert: first = (h["date"][:10], expert)
        if lane not in h["compilers"] or not mine: continue
        run = load(h["file"])
        if kernels(run, lane): out.append({"date": h["date"], "file": h["file"], "commit": h["compilers"][lane]["commit"], "left_out": True}); continue
        over = lambda a, b: geomean([a[p] / b[p] for p in a if p in b]) if any(p in b for p in a) else None
        r = {"date": h["date"], "file": h["file"], "commit": h["compilers"][lane]["commit"], "cpu": h["cpu"], "identified": bool(h["experts"]), "programs": len(mine), "of": len(t), "missing": {p: "did not compile" if f"{p}/{lane}" in run.get("failed", {}) else "no complete measurement" for p in t if p not in mine}, "ndebug": "-DNDEBUG" not in h.get("note", ""), "naive": geomean(mine.values()), "stock": over(mine, stock),
             "expert_naive": geomean(expert.values()) if expert else None, "expert_last": over(mine, last) if last else None, "expert_first": over(mine, first[1]) if first else None, "first": first and first[0],
             "slower_than_stock": {p: stock[p] / mine[p] for p in mine if p in stock and stock[p] / mine[p] > SLOWER}}
        if before:
            r["step"] = over(mine, before["mine"]); r["expert_step"] = over(expert, before["expert"]) if expert and before["expert"] else None
            r["cpu_before"] = before["cpu"] if before["cpu"] != h["cpu"] else None
            r["slower_than_before"] = {p: before["mine"][p] / mine[p] for p in mine if p in before["mine"] and before["mine"][p] / mine[p] > SLOWER}
            r["slower_than_best"] = {p: (best[p][0] / mine[p], best[p][1], best[p][2] if best[p][2] != h["cpu"] else None) for p in mine if p in best and best[p][0] / mine[p] > SLOWER}
        for p, x in mine.items():
            if p not in best or x > best[p][0]: best[p] = (x, h["compilers"][lane]["commit"][:8], h["cpu"])
        before = {"mine": mine, "expert": expert, "cpu": h["cpu"]}; out.append(r)
    return out
def names(d): return ", ".join(f"`{p}` {x:.2f}" for p, x in sorted(d.items(), key=lambda x: -x[1])) or "none"
def on(cpu): return f"on another CPU, {re.sub(' [0-9]+-Core Processor$', '', cpu)}"
def bests(d): return ", ".join(f"`{p}` {x:.2f} (`{commit}`{f', {on(cpu)}' if cpu else ''})" for p, (x, commit, cpu) in sorted(d.items(), key=lambda x: -x[1][0])) or "none"
def cells(x):
    if "left_out" in x: return "| left out: this build also had the specialised kernels" + " |" * 6
    return f"| {x['programs']} of {x['of']} | {show(x['naive'])} | {show(x.get('step'))} | {show(x['stock'])}{'' if x['ndebug'] else ' *'} | {show(x['expert_last'])} | {show(x['expert_first'])} |"
def mark(x): return "" if x.get("identified", True) else " †"
def notes(r):
    """What a reader has to know about single rows: an unidentified checkout, and lean.ci's different CPUs."""
    o = ["", "† The checkout had changes that were not committed. Its programs are taken to be those of the commit; that cannot be verified."] if any(not x.get("identified", True) for x in r) else []
    cpus = {}
    for x in r:
        if "cpu" in x: cpus.setdefault(x["cpu"], []).append(x["date"][:16].replace("T", " "))
    return o + (["", "CPU: " + "; ".join(f"{c} ({', '.join(d)})" for c, d in cpus.items()) + "."] if len(cpus) > 1 else [])
def experts(history, configurations, machine, load):
    """One row per run with an identified expert C, oldest first."""
    r = [x for x in {x["file"]: x for c in configurations for x in rows(history, machine, c["id"], load) if "left_out" not in x}.values() if x["expert_naive"]]; return sorted(r, key=lambda x: x["date"])
def data(history, configurations, machines, load):
    """The tables of PROGRESS.md for the web page. Every number is [mean, low, high] over programs, above 1 is faster; below 3 programs it is [mean]."""
    num = lambda g: g and [float(f"{x:.4g}") for x in g if x is not None]
    keep = lambda x: {k: x[k] for k in ("date", "file", "commit", "cpu", "programs", "of", "missing")} | {k: num(v) for k, v in (("vs_naive", x["naive"]), ("step", x.get("step")), ("vs_stock", x["stock"]), ("vs_latest_expert", x["expert_last"]), ("vs_first_expert", x["expert_first"])) if v} | {
        k: {p: round(v, 3) for p, v in x[k].items()} for k in ("slower_than_stock", "slower_than_before") if k in x} | (
        {"slower_than_best": {p: {"ratio": round(v, 3), "commit": commit} | ({"other_cpu": cpu} if cpu else {}) for p, (v, commit, cpu) in x["slower_than_best"].items()}} if "slower_than_best" in x else {}) | ({} if x["ndebug"] else {"stock_without_ndebug": True}) | ({} if x["identified"] else {"unidentified": True})
    return {m: {"configurations": {c["id"]: r for c in configurations if (r := [keep(x) for x in rows(history, m, c["id"], load) if "left_out" not in x])},
                "expert_c": [{**{k: x[k] for k in ("date", "file", "cpu")}, "vs_naive": num(x["expert_naive"])} for x in experts(history, configurations, m, load)]} for m, _ in machines}
def text(history, configurations, machines, load=lambda f: json.loads((ROOT / f).read_text())):
    o = ["# Progress", "", "Made by `runner/publish.py` from the measured runs; do not edit. Small input, one core, the thirteen known programs.", "",
         "Every number in the tables is a geometric mean over the programs, with its 95% interval over programs (t-interval of the logarithms); **above 1 is faster**. The interval says how much the mean depends on which programs are in the suite. It is wide because the programs differ a lot, and it is not the noise of the measurement.", "",
         "Naive C is the same in all runs of a table, and so are the Lean programs, the harness, the inputs and the compiler that builds C; runs with others are not shown. So \"against naive C\" is the fixed measure, for lean-native and for expert C separately. The change since the run before is the mean over the programs that both runs have. The last two columns compare every run with the same two expert versions: the first one and the latest one of this machine, each by its own speed against naive C. So a change within a column never comes from a new expert C, and the difference between the two columns is the progress of expert C.", "",
         f"\"Slower\" lists programs whose time is more than {100 * (SLOWER - 1):.0f}% longer. Each run times one build, and the place of the code in memory alone can change a short loop by more than that (see the README), so an entry is a reason to look, not a proof. The best run before is the fastest of many, so its entries are partly luck; they show losses that stay over several runs.", ""]
    for key, label in machines:
        o += [f"## {label}", ""]
        for c in configurations:
            r = rows(history, key, c["id"], load)
            if not any("left_out" not in x for x in r): continue
            o += [f"### {c['label']} ({c['kind']})", "", "| Run | Commit | Programs | Against naive C | Change since the run before | Against stock Lean | Against latest expert C | Against first expert C |", "|:--|:--|--:|--:|--:|--:|--:|--:|"]
            o += [f"| {x['date'][:16].replace('T', ' ')} | `{x['commit'][:8]}`{mark(x)} {cells(x)}" for x in r]
            if any("left_out" not in x and not x["ndebug"] for x in r): o += ["", "\\* Stock Lean was built without `-DNDEBUG` in this run, which makes it slower than later."]
            o += notes(r)
            x = [x for x in r if "left_out" not in x][-1]; o += ["", f"- Slower than stock Lean in the last run: {names(x['slower_than_stock'])}.", f"- Slower than in the run before{f' ({on(c)})' if (c := x.get('cpu_before')) else ''}: {names(x['slower_than_before']) if 'slower_than_before' in x else 'no run before'}.", *([f"- Slower than in the best run before, against naive C: {bests(x['slower_than_best'])}."] if "slower_than_best" in x else []), f"- No time in the last run: {', '.join(f'`{p}` ({why})' for p, why in x['missing'].items()) or 'none'}.", *([f"- First expert C: the run of {x['first']}."] if x["first"] else []), ""]
        r = experts(history, configurations, key, load)
        o += ["### Expert C", "", "| Run | Against naive C |", "|:--|--:|"] + [f"| {x['date'][:16].replace('T', ' ')} | {show(x['expert_naive'])} |" for x in r] + [y for y in notes(r) if not y.startswith("†")] + [y for d in sorted({h["date"][:16].replace("T", " ") for h in history if h["machine"] == key and not h["experts"]}) for y in ("", f"No row for {d}: the checkout had changes that were not committed, so its expert C is not identified.")] + [""]
    return "\n".join(o).rstrip("\n") + "\n"
