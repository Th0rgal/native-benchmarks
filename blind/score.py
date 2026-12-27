"""The scores of blind/PROTOCOL.md. Usage: blind/score.py [--json FILE] RESULT.json ... > SCORES.md

Every result file is one machine, from blind/run.py. suite.json, which the result holds, says for each program its
kind ("new", "variant" or "known"), family, author, the original of a variant, and a defect if reviewers found one."""
import argparse, json, math, statistics as st, sys
from pathlib import Path
STOCK, GENERIC, NAIVE, EXPERT = "lean_stock", "lean_stock_generic", "c_naive", "c_expert"
FROZEN, BASELINE = "lean_native", "lean_native_baseline"
PENALTY = 10  # a timeout, a crash and a wrong answer count as this many times stock Lean's time
ARCH = {"x86_64": "x86-64", "aarch64": "ARM64"}
def cdf(t, df):
    """Student's t: P(T <= t), by the continued fraction of the incomplete beta function."""
    x = df / (df + t * t); a, b = df / 2, 0.5
    def frac(a, b, x):
        c, d = 1.0, 1 / max(1 - (a + b) * x / (a + 1), 1e-300); h = d
        for m in range(1, 1000):
            for n in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)), -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
                d = 1 / (1 + n * d or 1e-300); c = 1 + n / c or 1e-300; h *= c * d
            if abs(c * d - 1) < 1e-15: break
        return h
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x)) if 0 < x < 1 else 0
    tail = (front * frac(a, b, x) / a if x < (a + 1) / (a + b + 2) else 1 - front * frac(b, a, 1 - x) / b) / 2 if t else 0.5
    return 1 - tail if t > 0 else tail
def quantile(df, p=0.975):
    lo, hi = 0.0, 1.0
    while cdf(hi, df) < p: hi *= 2
    for _ in range(200):
        mid = (lo + hi) / 2; lo, hi = (mid, hi) if cdf(mid, df) < p else (lo, mid)
    return (lo + hi) / 2
def mean(logs):
    """Geometric mean with the 95% t-interval of the mean of the logarithms."""
    if not logs: return None
    m = st.fmean(logs); h = quantile(len(logs) - 1) * st.stdev(logs) / math.sqrt(len(logs)) if len(logs) > 1 else None
    return {"n": len(logs), "ratio": math.exp(m), "ci": h is not None and [math.exp(m - h), math.exp(m + h)] or None}
def wilson(k, n, z=1.959963984540054):
    if not n: return None
    c, h = (k / n + z * z / (2 * n)), z * math.sqrt(k / n * (1 - k / n) / n + z * z / (4 * n * n)); d = 1 + z * z / n
    return {"k": k, "n": n, "ci": [max(0, (c - h) / d), min(1, (c + h) / d)]}
def clear(terms, limit, above):
    """Whether the interval of the sum of weight * log(time) lies on the side of the limit that the medians show. terms: [(weight, times of the 8 random orders)]"""
    logs = [(w, [math.log(x) for x in xs]) for w, xs in terms]; parts = [(w * w * st.variance(xs) / len(xs), len(xs) - 1) for w, xs in logs]
    L = sum(w * st.fmean(xs) for w, xs in logs); V = sum(v for v, _ in parts)
    h = quantile(V * V / sum(v * v / d for v, d in parts)) * math.sqrt(V) if V > 0 else 0
    return L - h > limit if above else L + h <= limit
class Cell:
    """One program on one machine and input: what happened to each version, and the time that counts."""
    def __init__(self, res, p, size):
        self.p, self.meta = p, res["programs"][p]; self.built = res["built"][p]; self.v = res["cells"][f"{p}/{size}"]["versions"]
    def failure(self, v):
        if v in self.built["failed"]: return "does not compile", self.built["failed"][v]
        r = self.v[v]; return (r["failed"], r.get("detail", "")) if "failed" in r else None
    def ok(self, v): return not self.failure(v)
    def time(self, v): return self.v[v]["median_ns"]
    def orders(self, v): return self.v[v]["order_ns"][1:]
    def counted(self, v):
        """The time that enters the mean over all programs."""
        f = self.failure(v); return self.time(v) if not f else self.time(STOCK) * (1 if f[0] == "does not compile" else PENALTY)
    def over(self, a, b, limit):
        """Whether time(a) / time(b) is above the limit, and whether that is clear."""
        above = self.time(a) / self.time(b) > limit; return above, clear([(1, self.orders(a)), (-1, self.orders(b))], math.log(limit), above)
def speed(cells, v, other, finished=False):
    """Geometric mean of time(other) / time(v). Programs on which the other one fails have no ratio; they are named."""
    use = [c for c in cells if c.ok(other) and (not finished or c.ok(v))]
    r = mean([math.log(c.time(other) / c.counted(v)) for c in use]); gone = [c.p for c in cells if not c.ok(other)]
    return r and {**r, **({"without": gone} if gone else {})}
def table(cells, v):
    """Everything about one configuration on one machine and input."""
    done = [c for c in cells if c.ok(v)]; out = {"programs": len(cells), "finished": len(done), "failures": [{"program": c.p, "kind": c.failure(v)[0], "detail": c.failure(v)[1]} for c in cells if not c.ok(v)]}
    out["failures"].sort(key=lambda f: (f["kind"] != "wrong answer", f["kind"], f["program"]))
    out["speed"] = {o: {"all": speed(cells, v, o), "finished": speed(cells, v, o, True)} for o in (STOCK, GENERIC, NAIVE, EXPERT)}
    ref = [c for c in cells if c.ok(EXPERT)]; out["expert"] = {}
    for name, limit in ("within_2x", 2), ("99_percent", 1 / 0.99):
        got = [(c, *c.over(v, EXPERT, limit)) for c in ref if c.ok(v)]
        out["expert"][name] = {**(wilson(sum(not a for _, a, _ in got), len(ref)) or {}), "programs": [c.p for c, a, _ in got if not a], "unclear": [c.p for c, _, s in got if not s]}
    slow = [(c, *c.over(v, STOCK, 1.05)) for c in done]
    out["slower"] = {"of": len(done), "programs": [{"program": c.p, "ratio": c.time(v) / c.time(STOCK), "clear": s} for c, a, s in slow if a]}
    fb = [c.built["fallbacks"][v] for c in cells if v in c.built["fallbacks"]]; out["fallbacks"] = {"left": sum(len(f["left"]) for f in fb), "of": sum(f["of"] for f in fb), "programs": len(fb)}
    return out
def paired(cells):
    """The frozen commit against the baseline commit, over the same programs, failures counted as in the means."""
    return mean([math.log(c.counted(BASELINE) / c.counted(FROZEN)) for c in cells])
def variants(cells, originals, v):
    out = []
    for c in cells:
        o = originals.get(c.meta["original"]); row = {"program": c.p, "original": c.meta["original"]}; out.append(row)
        if not o: row["verdict"] = "the original was not measured"; continue
        if not o.ok(v): row["verdict"] = f"the original fails: {o.failure(v)[0]}"; continue
        g0 = row["original_gain"] = o.time(STOCK) / o.time(v); row["stock_ratio"] = c.time(STOCK) / o.time(STOCK)
        if c.ok(v): row["gain"] = c.time(STOCK) / c.time(v); row["native_ratio"] = c.time(v) / o.time(v)
        if g0 < 1.10: row["verdict"] = "not judged: the original gains less than 1.10"; continue
        if not c.ok(v): row["verdict"] = f"lost: {c.failure(v)[0]}"; continue
        keeps = math.log(row["gain"]) >= 0.8 * math.log(g0)
        sure = clear([(-1, c.orders(STOCK)), (1, c.orders(v)), (0.8, o.orders(STOCK)), (-0.8, o.orders(v))], 0, not keeps)  # the negative of L, so that a tie counts as kept
        row["verdict"] = ("survives" if keeps else "lost") + ("" if sure else " (unclear)")
    return out
def score(res):
    """All tables of one machine."""
    ids = [c["id"] for c in res["configs"]]; sizes = [s for s in ("small", "large") if any(k.endswith("/" + s) for k in res["cells"])]
    out = {"host": res["host"], "configs": res["configs"], "missing": sorted(f"{p}/{s}" for p in res["programs"] for s in ("small", "large") if f"{p}/{s}" not in res["cells"]), "sizes": {}}
    for s in sizes:
        every = [Cell(res, p, s) for p in res["programs"] if f"{p}/{s}" in res["cells"]]; o = out["sizes"][s] = {}
        kind = lambda k, cs=every: [c for c in cs if c.meta.get("kind", "known") == k]
        for k in "new", "variant", "known":
            if not (cs := kind(k)): continue
            g = o[k] = {"configs": {i: table(cs, i) for i in ids}}
            both = [c for c in cs if all(c.ok(i) for i in ids)]; g["common"] = {"programs": len(both), "speed": {i: speed(both, i, STOCK) for i in ids}}
            if {FROZEN, BASELINE} <= set(ids): g["progress"] = paired(cs)
            if bad := [c.p for c in cs if c.meta.get("defect")]:
                good = [c for c in cs if not c.meta.get("defect")]; g["defects"] = {c.p: c.meta["defect"] for c in cs if c.meta.get("defect")}
                g["without_defects"] = {"configs": {i: table(good, i) for i in ids}, **({"progress": paired(good)} if "progress" in g else {})}
            for by in "family", "author":
                if groups := sorted({c.meta[by] for c in cs if by in c.meta}, key=str): g[by] = {str(x): {i: speed([c for c in cs if c.meta.get(by) == x], i, STOCK) for i in ids} for x in groups}
        if vs := kind("variant"): o["survival"] = {i: variants(vs, {c.p: c for c in kind("known")}, i) for i in ids}
        o["programs"] = {c.p: {"time_ns": {v: c.time(v) if c.ok(v) else c.failure(v)[0] for v in (NAIVE, EXPERT, STOCK, GENERIC, *ids)}} for c in every}
    return out
def x(r): return "–" if not r else f"{r['ratio']:.2f}" + (f" ({r['ci'][0]:.2f} to {r['ci'][1]:.2f})" if r["ci"] else "")
def share(w): return f"{w['k']} of {w['n']} ({100 * w['ci'][0]:.0f}% to {100 * w['ci'][1]:.0f}%)" + (f", {len(w['unclear'])} unclear" if w["unclear"] else "") if "k" in w else "–"
TITLE = {"new": "new programs", "variant": "variants", "known": "known programs"}
def headline(arch, g, size, kind):
    f, b = (g["configs"].get(i) for i in (FROZEN, BASELINE))
    if not f or not b: return []
    return [f"| | frozen commit | baseline commit |", "|:--|--:|--:|", *[f"| speed against {n} | {x(f['speed'][o]['all'])} | {x(b['speed'][o]['all'])} |" for o, n in ((STOCK, "stock Lean"), (NAIVE, "naive C"), (EXPERT, "expert C"))],
            f"| finished | {f['finished']} of {f['programs']} | {b['finished']} of {b['programs']} |", "", f"Frozen against baseline commit, same programs: **{x(g['progress'])}**.", ""]
def markdown(scores):
    lines = ["# Scores", "", "Made by `blind/score.py`; the rules are in [PROTOCOL.md](PROTOCOL.md). A speed is (time of the other) / (time of lean-native), as a geometric mean with its 95% interval: above 1, lean-native is faster. \"All\" counts a program that does not compile with stock Lean's time, and a timeout, crash or wrong answer with 10 times that.", ""]
    first = next((s for s in scores if s["host"]["arch"] == "x86_64"), scores[0]); g0 = first["sizes"].get("small", {})
    if k := next((k for k in ("new", "known") if k in g0), None): lines += [f"## Main result: {TITLE[k]}, {ARCH[first['host']['arch']]}, small input", "", *headline(first["host"]["arch"], g0[k], "small", k)]
    for s in scores:
        label = {c["id"]: c["label"] for c in s["configs"]}
        if s["missing"]: lines += [f"**Not measured on {ARCH[s['host']['arch']]}:** {', '.join(s['missing'])}.", ""]
        for size, o in s["sizes"].items():
            for k in "new", "variant", "known":
                if k not in o: continue
                g = o[k]; lines += [f"## {ARCH[s['host']['arch']]}, {size} input, {TITLE[k]}", ""]
                for tag, h in (("", g), *([("without programs with a defect", g["without_defects"])] if "defects" in g else [])):
                    if tag: lines += [f"With a defect: {'; '.join(f'{p}: {d}' for p, d in g['defects'].items())}. The same {tag}:", ""]
                    lines += ["| configuration | finished | stock Lean, all | stock Lean, finished | stock Lean, generic CPU | naive C, all | expert C, all | within 2x of expert C | 99% of expert C | slower than stock Lean | own functions left to stock Lean's C |", "|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|"]
                    for i, t in h["configs"].items():
                        sl = t["slower"]; unclear = sum(not q["clear"] for q in sl["programs"]); sp = t["speed"]
                        lines.append(f"| {label[i]} | {t['finished']} of {t['programs']} | {x(sp[STOCK]['all'])} | {x(sp[STOCK]['finished'])} | {x(sp[GENERIC]['all'])} | {x(sp[NAIVE]['all'])} | {x(sp[EXPERT]['all'])} | {share(t['expert']['within_2x'])} | {share(t['expert']['99_percent'])} | {len(sl['programs'])} of {sl['of']}{f', {unclear} unclear' if unclear else ''} | {t['fallbacks']['left']} of {t['fallbacks']['of']} |")
                    lines.append("")
                for i, t in g["configs"].items():
                    if t["failures"]: lines.append(f"- {label[i]}, failures: " + "; ".join(f"{f['program']} ({f['kind']})" for f in t["failures"]))
                    if t["slower"]["programs"]: lines.append(f"- {label[i]}, slower than stock Lean: " + ", ".join(f"{q['program']} {q['ratio']:.2f}x{'' if q['clear'] else ' (unclear)'}" for q in sorted(t["slower"]["programs"], key=lambda q: -q["ratio"])))
                    if gone := t["speed"][EXPERT]["all"] and t["speed"][EXPERT]["all"].get("without"): lines.append(f"- expert C fails, so there is no ratio to it: {', '.join(gone)}") if i == FROZEN else None
                lines += ["", f"Over the {g['common']['programs']} programs that finish in every configuration, against stock Lean: " + ", ".join(f"{label[i]} {x(r)}" for i, r in g["common"]["speed"].items()) + ".", ""]
                for by in "family", "author":
                    if by in g: lines += [f"| {by} | " + " | ".join(label[i] for i in g["configs"]) + " |", "|:--|" + "--:|" * len(g["configs"]), *[f"| {n} | " + " | ".join(x(r) for r in row.values()) + " |" for n, row in g[by].items()], ""]
            if "survival" in o:
                lines += [f"## {ARCH[s['host']['arch']]}, {size} input: do gains survive another way of writing?", "", "| variant | of | configuration | gain of the original | gain of the variant | time, variant / original | the same, stock Lean | verdict |", "|:--|:--|:--|--:|--:|--:|--:|:--|"]
                n = lambda v: "–" if v is None else f"{v:.2f}"
                lines += [f"| {r['program']} | {r['original']} | {label[i]} | {n(r.get('original_gain'))} | {n(r.get('gain'))} | {n(r.get('native_ratio'))} | {n(r.get('stock_ratio'))} | {r['verdict']} |" for i, rows in o["survival"].items() for r in rows] + [""]
            ids = [NAIVE, EXPERT, STOCK, GENERIC, *label]; name = {NAIVE: "naive C", EXPERT: "expert C", STOCK: "stock Lean", GENERIC: "stock Lean, generic CPU", **label}
            lines += [f"## {ARCH[s['host']['arch']]}, {size} input: all times in ms", "", "| program | " + " | ".join(name[i] for i in ids) + " |", "|:--|" + "--:|" * len(ids)]
            lines += [f"| {p} | " + " | ".join(t if isinstance(t, str) else f"{t / 1e6:.4g}" for t in (q["time_ns"][i] for i in ids)) + " |" for p, q in o["programs"].items()] + [""]
    return "\n".join(lines).rstrip() + "\n"
def main():
    a = argparse.ArgumentParser(); a.add_argument("--json", type=Path); a.add_argument("results", nargs="+", type=Path); a = a.parse_args()
    scores = [score(json.loads(f.read_text())) for f in a.results]
    if a.json: a.json.write_text(json.dumps(scores, indent=1) + "\n")
    sys.stdout.write(markdown(scores))
if __name__ == "__main__": main()
