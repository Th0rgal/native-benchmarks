"""The published results. Usage: runner/publish.py write | check [--fresh DAYS] | skip FILE REASON

One run file per machine is published: the newest one in results/runs/. Times of different files are never mixed. `write`
checks every file there and derives from it (PROGRESS.md: from all of them):

results/dataset.json   what the web page shows: times, ratios with 95% intervals, compilers, machines, history,
                       progress, medians over random code layouts, naive C with Lean's allocator, and the reason for every time that is missing
results/sources.json   the program texts as they were measured
RESULTS.md             the same results as tables
PROGRESS.md            the change from run to run; it also reads results/history/ and results/acceptance/*-main-*

`check` fails if these four are not what `write` would make now. With --fresh it also fails if a published run is older
than DAYS days, or if a program or the harness has changed since it was measured; the dataset names such programs in
`outdated` and then gives no ratio to their expert version.

`skip` adds to a run file the cases on several cores or on the GPU that the run never came to, each with REASON. They get no times.

Needs the whole history of this repository, and a lean-native clone at LEAN_NATIVE_DIR to see which commits are on its main."""
import argparse, contextlib, datetime, io, json, math, os, re, statistics, subprocess, sys
from pathlib import Path
import accept, bench, host, progress, report
from suite import CUDA, LANES, PROGRAMS, contents, lanes_on
ROOT = Path(__file__).resolve().parent.parent
SCHEMA = "native-benchmarks.dataset.v4"
MACHINES = {"x86": (host.LEAN_CI, "x86_64"), "arm": (host.SPARK, "aarch64")}
FILES = {"lean": "naive.lean", "c": "naive.c", "rust": "naive.rs", "zig": "naive.zig", "python": "naive.py", "expert": "expert.c", "expert_x86": "expert_x86.c", "cuda": "expert.cu"}
USED = {"c_naive": ["c", "io"], "c_expert": ["expert", "io"], "cuda": ["cuda", "io"], "rust": ["rust"], "rattle": ["rust"], "zig": ["zig"], "python": ["python"]}  # every lean version: lean
HARNESS = {"c_naive": ["common.h"], "c_expert": ["common.h", "par.h"], "cuda": ["common.h", "gpu.h"], "rust": ["harness.rs"], "rattle": ["harness.rs"], "zig": ["harness.zig"], "python": ["harness.py"]}  # every lean version: harness.lean.*
NOISY = 0.05  # A/A difference above which the page marks a cell
OUT = ("results/dataset.json", "results/sources.json", "RESULTS.md", "PROGRESS.md")
def git(*a, ok=(0,)):
    r = subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True)
    if r.returncode not in ok: raise SystemExit(f"git {' '.join(a)}: {r.stderr.strip()}")
    return r
def tree(commit):
    """path -> blob of the programs and the harness at a commit, or in the working tree."""
    if commit: return {f: b for b, f in (re.match(r"\S+ blob (\S+)\t(.*)", l).groups() for l in git("ls-tree", "-r", commit, "programs", "common").stdout.splitlines())}
    fs = [f for f in git("ls-files", "programs", "common").stdout.splitlines() if (ROOT / f).exists()]
    return dict(zip(fs, git("hash-object", *fs).stdout.split()))
def base(impl): return impl.removesuffix("_gpu")
def path(p, impl, x86):
    """The source files that a version is made of, apart from the harness."""
    names = USED.get(base(impl), ["lean"])
    return [f"programs/{p}/{'io.h' if n == 'io' else FILES[n]}" for n in names] if not (x86 and base(impl) == "c_expert") else None
def files(p, impl, x86, t):
    fs = path(p, impl, x86)
    if fs is None: fs = [next(f for f in (f"programs/{p}/expert_x86.c", f"programs/{p}/expert.c") if f in t), f"programs/{p}/io.h"]
    return {f: t.get(f) for f in fs + [f"common/{h}" for h in HARNESS.get(base(impl), ["harness.lean.head", "harness.lean.tail"])]}
def mislabelled(have):
    """The lane lean_native is the production compiler. No other one is called that, even if its commit is merged later."""
    if "lean_native" not in have: yield "no production lean-native"
    for i, l in have.items():
        if i != "lean_native":
            if l["kind"] == "production": yield f"{i} is called production"
        elif (k := accept.kind(l["commit"], os.environ.get("LEAN_NATIVE_DIR") or str(ROOT.parent / "lean-native"), l["switches"])) != "production" or l["kind"] != k: yield f"{i} is called {l['kind']}, and {l['commit'][:12]} is a {k} build"
def one_compiler(r):
    """The file names one build of the production compiler everywhere, without switches."""
    have = r["lanes"].get("lean_native", {}); one = r.get("lean_native", {})
    if r["versions"].get("lean-native") != have.get("commit"): yield "two different commits for lean_native"
    if one.get("switches") != {} or one.get("sha256") != have.get("sha256"): yield "lean_native was built with switches, or with two different compilers"
def named(suite, arch):
    """The configurations that lanes.json asked for when the run was made."""
    text = git("show", f"{suite}:runner/lanes.json", ok=(0, 128)).stdout  # nothing for a suite from before that file
    return {l["id"]: l for l in lanes_on(arch, text) if arch in l["arch"]} if text else {}
def described(suite, arch, have):
    """label, branch and note of each configuration: as in lanes.json when the run was made, but with today's note if it still names the commit that was measured."""
    old, new = named(suite, arch), {l["id"]: l for l in lanes_on(arch)}
    return {i: {**{k: v for k, v in old[i].items() if k in ("label", "branch", "note")}, **({"note": new[i]["note"]} if new.get(i, {}).get("commit") == l["commit"] and "note" in new[i] else {})} for i, l in have.items()}
def ndebug(r, programs=PROGRAMS): return all("-DNDEBUG" in " ".join(r.get("commands", {}).get(f"{p}/lean_stock", [])) for p in programs)
def sha(x): return isinstance(x, str) and re.fullmatch("[0-9a-f]{64}", x)
def invalid(r, key):
    """Everything that keeps a run from being published."""
    machine, arch = MACHINES[key]; x86 = key == "x86"
    if why := host.problem(r, machine): yield why
    if r.get("schema") != "native-benchmarks.v2": yield f"schema {r.get('schema')}"
    if "target_cpu" not in r: yield "the target CPU was not recorded"
    if gone := [k for k in r.get("failed", {}) if not k.split("/")[1].startswith("lean_native_")]: yield f"did not compile: {', '.join(gone)}"
    if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", r["date"]) or datetime.datetime.fromisoformat(r["date"]) > datetime.datetime.now(datetime.timezone.utc): yield f"impossible date {r['date']}"
    if r["rounds"] < accept.ROUNDS: yield f"{r['rounds']} rounds, {accept.ROUNDS} are needed"
    if not re.fullmatch("[0-9a-f]{40}", r.get("suite", "")): yield f"the suite was changed, or its commit was not recorded: {r.get('suite')}"
    elif git("merge-base", "--is-ancestor", r["suite"], "HEAD", ok=(0, 1, 128)).returncode: yield f"the suite commit {r['suite'][:12]} is not part of this history"
    else:
        want = named(r["suite"], arch); got = r.get("lanes", {})
        for i in want.keys() | got.keys():
            if i not in got or i not in want: yield f"{i} was not measured" if i in want else f"{i} is not in lanes.json"
            elif x := [k for k in ("commit", "switches", "kind") if want[i][k] != got[i][k]]: yield f"{i} has another {' and '.join(x)} than lanes.json"
    have = r.get("lanes", {})
    yield from mislabelled(have)
    yield from one_compiler({"lanes": {}, **r})
    failed = set(r.get("failed", {}))
    if x := failed & r["binaries"].keys(): yield f"did not compile, and has a binary: {', '.join(sorted(x))}"
    if x := [i for i in have if all(f"{p}/{i}" in failed for p in PROGRAMS)]: yield f"compiled no program, so something it needs was not built: {', '.join(x)}"
    if x := [i for i, l in have.items() if not sha(l["sha256"])] + [k for k, h in r["binaries"].items() if not sha(h)]: yield f"no valid hash: {', '.join(x)}"
    if not ndebug(r): yield "stock Lean was built without -DNDEBUG"
    best = {int(k): v for k, v in r.get("probe", {}).get("best_ns", {}).items()}
    if x86 and (1 not in best or not r["probe"].get("limit", math.inf) <= accept.PROBE_LIMIT or not all(0 < v < math.inf for v in best.values())): yield "no probe for neighbours, or a loose limit for it"
    cells = {(c["program"], c["cell"]): c for c in r["cells"]}; plan = list(contents(x86, list(have), every=True))
    if len(cells) != len(r["cells"]): yield "a case is in the file more than once"
    if x := cells.keys() - {(p, cell) for p, cell, _ in plan}: yield f"unexpected: {', '.join(sorted('/'.join(k) for k in x))}"
    for p, cell, impls in plan:
        c = cells.get((p, cell)); name = f"{p}/{cell}"
        if not c: yield f"{name} was not measured"; continue
        if c["n"] != PROGRAMS[p][0 if cell.startswith("small") else 1]: yield f"{name}: n is {c['n']}"
        gone = c.get("unmeasured", {})
        for i, why in gone.items():
            if i not in impls or not i.startswith("lean_native"): yield f"{name}: {i} has no time"
            elif not isinstance(why, str) or not why.strip(): yield f"{name}: {i} has no time and no reason"
            elif i in c.get("results", {}): yield f"{name}: {i} has a time and a reason for having none"
            elif why.startswith("did not compile") != (f"{p}/{base(i)}" in r["failed"]): yield f"{name}: the file does not say clearly if {i} compiled"
            elif not why.startswith("did not compile") and f"{p}/{base(i)}" not in r["binaries"]: yield f"{name}: the binary of {i} was not recorded"
        if not c["complete"]:
            if cell.endswith("-1core"): yield f"incomplete: {name}"
            elif "not_measured" in c:
                if not isinstance(c["not_measured"], str) or not c["not_measured"].strip(): yield f"{name} was not measured, and has no reason"
                elif any(c.get(k) for k in ("results", "dropped", "rejected", "unmeasured")): yield f"{name} was measured, and says that it was not"
            elif not (c.get("dropped") or c.get("rejected")): yield f"{name} is incomplete, and nothing was discarded"
            continue
        if not {"threads", "aa_noise", "results"} <= c.keys(): yield f"{name} is marked complete, and has no rounds"; continue
        if c["threads"] != (1 if cell.endswith("-1core") else 8 if x86 else 10): yield f"{name}: {c['threads']} threads"
        if not c.get("digest"): yield f"{name}: the answer was not recorded"
        if not c.get("max_other_cores", math.inf) <= accept.MAX_OTHER: yield f"{name}: too much other work was allowed"
        if x86:
            if "probe_max_ns" not in c: yield f"{name}: no probe for neighbours"
            elif c["threads"] not in best: yield f"{name}: no probe on {c['threads']} cores"
            elif 1 in best and not (s := bench.slowdown(best, c["probe_max_ns"], c["threads"])) <= accept.PROBE_LIMIT: yield f"{name}: the probe was {100 * (s - 1):.0f}% slow"
        for i in impls:
            if i in gone: continue
            if f"{p}/{base(i)}" in failed: yield f"{name}: {i} did not compile, and the case does not say so"
            if len(c["results"].get(i, {}).get("samples_ns", [])) != r["rounds"]: yield f"{name}: {i} does not have {r['rounds']} rounds"
            elif not all(math.isfinite(x) and x > 0 for x in c["results"][i]["samples_ns"]): yield f"{name}: {i} has impossible times"
            elif c["results"][i]["median_ns"] != statistics.median(c["results"][i]["samples_ns"]): yield f"{name}: the median of {i} is not that of its samples"
            elif i != "python" and f"{p}/{base(i)}" not in r["binaries"]: yield f"{name}: the binary of {i} was not recorded"
        if x := set(c["results"]) - set(impls): yield f"{name}: unexpected {', '.join(sorted(x))}"
def interval(samples, digits):
    m, lo, hi = accept.interval(samples); return [float(f"{x:.{digits}g}") for x in (m, lo, hi)]
DISTURBED = "other work on the machine disturbed too many runs"  # why a case on several cores or on the GPU has no times
def absent(p, cell, impl, x86):
    """Why a version is not timed in a cell, by design."""
    naive = PROGRAMS[p][2]
    if impl == "rattle" and not x86: return "Rattle only makes x86-64 programs"
    if impl == "cuda": return "this machine has no GPU" if x86 else "no CUDA version of this program" if p not in CUDA else "runs on the GPU only"
    if cell == "large-gpu": return "does not use the GPU"
    if impl == "python": return "Python would take too long at this size"
    if not cell.endswith("-1core"): return "uses one core only"
    return "the simple algorithm would take too long at this size" if not naive else None
def published(key, file, r, now):
    x86 = key == "x86"; then = tree(r["suite"]); have = r["lanes"]; programs = {}; outdated = {}
    known = ["c_naive", "rust", "zig", "rattle", "lean_stock", *(l["id"] for l in LANES), *(i for i in have if i not in {l["id"] for l in LANES}), "python", "c_expert", "cuda"]
    for p in PROGRAMS:
        if old := [i for i in known if files(p, i, x86, then) != files(p, i, x86, now) and (not i.startswith("lean_native") or i in have) and not (i == "cuda" and (x86 or p not in CUDA)) and (x86 or i != "rattle")]: outdated[p] = old
    for c in r["cells"]:
        p, cell = c["program"], c["cell"]; res = c.get("results", {}) if c["complete"] else {}; exp = "cuda" if cell == "large-gpu" else "c_expert"; times = {}; missing = {}
        for i in known:
            j = f"{i}_gpu" if cell == "large-gpu" and i.startswith("lean_native") else i
            if j in res:
                s = res[j]["samples_ns"]; t = times[i] = {"ns": interval(s, 6)}
                for name, ref in (("vs_naive", "c_naive"), ("vs_expert", exp)):
                    if ref in res and not (ref == exp and exp in outdated.get(p, [])): t[name] = interval([a / b for a, b in zip(s, res[ref]["samples_ns"], strict=True)], 5)
            elif j in c.get("unmeasured", {}): missing[i] = c["unmeasured"][j]
            elif f"{p}/{i}" in r["failed"]: missing[i] = bench.uncompiled(r, p, i)
            elif not c["complete"] and i in have or not c["complete"] and i == exp: missing[i] = c.get("not_measured", DISTURBED)
            elif i.startswith("lean_native"): missing[i] = next((l.get("missing", {}).get(MACHINES[key][1]) for l in lanes_on(MACHINES[key][1]) if l["id"] == i), None) or "not in this run"
            elif why := absent(p, cell, i, x86): missing[i] = why
            else: missing[i] = "not in this run"
        programs.setdefault(p, {})[cell] = {"n": c["n"], **({"threads": c["threads"], "aa_noise": c["aa_noise"]} if c["complete"] else {}), "discarded_runs": len(c.get("dropped", [])), **({"noisy": True} if c["complete"] and c["aa_noise"] > NOISY else {}), "expert": exp, "times": times, "missing": missing}
    same = {}
    for i in have:
        for j in have:
            if i < j and (s := [p for p in PROGRAMS if r["binaries"].get(f"{p}/{i}") == r["binaries"].get(f"{p}/{j}") is not None]): same.setdefault(j, {})[i] = s
    said = described(r["suite"], MACHINES[key][1], have)
    flags = {i: re.sub(r"\bmax_subarray\b", "<program>", " && ".join(c)) for k, c in r["commands"].items() for q, i in [k.split("/")] if q == "max_subarray"} | {i: re.sub(r"\bmatmul\b", "<program>", " && ".join(c)) for k, c in r["commands"].items() for q, i in [k.split("/")] if (q, i) == ("matmul", "cuda")}
    return {"file": file, "date": r["date"], "rounds": r["rounds"], "suite": r["suite"], "host": r["host"], "versions": r["versions"], "commands": flags,
            "lanes": {i: {**said[i], **l, **({"same_program_as": same[i]} if i in same else {})} for i, l in have.items()},
            "outdated": outdated, "programs": {p: programs[p] for p in PROGRAMS}}
def past(files_):
    """One entry per run with a production compiler, oldest first. Times of one entry come from one run."""
    out = []
    for f in files_:
        r = json.loads((ROOT / f).read_text()); key = next((k for k, (m, _) in MACHINES.items() if m == r["host"]["machine"]), None)
        if not key: raise SystemExit(f"{f}: unknown machine {r['host']['machine']}")
        clean = re.fullmatch("[0-9a-f]{40}", r["suite"]); then = tree(r["suite"].removesuffix("-dirty")); cells = {}
        for c in r["cells"]:
            if c["complete"] and (t := {base(i): float(f"{statistics.median(v['samples_ns']):.5g}") for i, v in c["results"].items() if i in ("c_naive", "c_expert", "cuda", "lean_stock") or i.startswith("lean_native")}): cells.setdefault(c["program"], {})[c["cell"]] = t
        lanes = r.get("lanes") or {"lean_native": {"commit": r["versions"]["lean-native"], "switches": r.get("lean_native", {}).get("switches", {})}}
        if not r.get("lanes"): lanes["lean_native"]["kind"] = "production"  # checked on the next line
        if bad := list(mislabelled(lanes)) + (list(one_compiler(r)) if r.get("lanes") else []): raise SystemExit(f"{f}: {'; '.join(bad)}")
        notes = ([] if clean else ["the suite had local changes, so its expert versions are not identified"]) + (["stock Lean was built without -DNDEBUG, which makes it slower than in later runs"] if not ndebug(r, [p for p, x in cells.items() if any("lean_stock" in t for t in x.values())]) else [])
        if any(l["kind"] == "experimental" and l["switches"].get("LEAN_NATIVE_RULES") for l in lanes.values()): notes.append("the hybrid build also had the specialised kernels, so do not compare it with hybrid builds without them")
        out.append({"file": f, "machine": key, "date": r["date"], "rounds": r["rounds"], "cpu": r["host"]["cpu"], "suite": r["suite"], **({"note": "; ".join(notes)} if notes else {}),
                    "compilers": {i: {k: l[k] for k in ("commit", "kind")} for i, l in lanes.items()},
                    "experts": {p: then.get(f"programs/{p}/expert_x86.c" if key == "x86" and f"programs/{p}/expert_x86.c" in then else f"programs/{p}/expert.c", "")[:12] for p in cells} if clean else {},
                    "programs": {p: cells[p] for p in PROGRAMS if p in cells}})
    out.sort(key=lambda e: (e["date"], e["file"])); before = {}
    for e in out:  # lean.ci gives out machines with different CPUs
        if before.setdefault(e["machine"], e["cpu"]) != e["cpu"]:
            e["note"] = "; ".join([*([e["note"]] if "note" in e else []), f"another CPU than in the run before ({before[e['machine']]}), so compare ratios and not times"]); before[e["machine"]] = e["cpu"]
    return out
LAYOUTS = {"x86": "results/checks/lean-ci-code-layouts.json", "arm": "results/checks/spark-code-layouts.json"}
def layouts(key, m):
    """Production lean-native over random orders of the functions, if runner/layouts.py measured the published commit; otherwise only the reason."""
    f = LAYOUTS[key]; commit = m["lanes"]["lean_native"]["commit"]
    if not (ROOT / f).exists(): return {"missing": "not measured on this machine"}
    r = json.loads((ROOT / f).read_text())
    if r["host"]["machine"] != MACHINES[key][0]: raise SystemExit(f"{f} was measured on {r['host']['machine']}")
    if r["lean_native"] != commit: return {"missing": f"measured for {r['lean_native'][:12]}, not for the published commit"}
    return {"file": f, "date": r["date"], "cpu": r["host"]["cpu"], "commit": commit, "orders": len(r["seeds"]) - 1,
            "programs": {p: {"vs_stock": float(f"{x['lean_stock']['median_ns'] / x['lean_native']['median_ns']:.4g}"), "spread": x["lean_native"]["spread"], "stock_spread": x["lean_stock"]["spread"]} for p, x in r["programs"].items()}}
ALLOCATOR = {"x86": "results/checks/lean-ci-lean-allocator.json", "arm": "results/checks/spark-lean-allocator.json"}
def allocator(key, m, run):
    """How much faster naive C is with the allocator of Lean's own objects, if it was measured as in the published run: the same naive C, clang version, Lean (its allocator) and target CPU; otherwise only the reason."""
    f = ALLOCATOR[key]
    if not (ROOT / f).exists(): return {"missing": "not measured on this machine"}
    r = json.loads((ROOT / f).read_text())
    if r["host"]["machine"] != MACHINES[key][0]: raise SystemExit(f"{f} was measured on {r['host']['machine']}")
    if bad := host.missing(r): raise SystemExit(f"{f} is incomplete: {', '.join(bad)}")
    if r["suite"].endswith("-dirty"): raise SystemExit(f"{f} was measured from files that are not in a commit")
    now, then = tree(m["suite"]), tree(r["suite"])
    if len({(x["versions"]["clang"].split(" (")[0], x["versions"].get("lean"), x.get("target_cpu", "default")) for x in (r, run)}) > 1 or [p for p in PROGRAMS if files(p, "c_naive", key == "x86", now) != files(p, "c_naive", key == "x86", then)]: return {"missing": "measured with another naive C, clang, Lean or target CPU than the published run"}
    digests = {(c["program"], c["cell"]): c["digest"] for c in run["cells"] if c["complete"]}
    for c in r["cells"]:
        n = f"{f}: {c['program']}/{c['cell']}"; t = [len(c["results"].get(i, {}).get("samples_ns", [])) for i in ("c_naive", "c_naive_lean_alloc")]
        if min(t) < 11 or t[0] != t[1]: raise SystemExit(f"{n} does not have 11 rounds of both versions")
        if digests.get((c["program"], c["cell"]), c["digest"]) != c["digest"]: raise SystemExit(f"{n} has another answer than the published run")
    out = {}
    for c in r["cells"]:
        a, b = (c["results"][i]["samples_ns"] for i in ("c_naive", "c_naive_lean_alloc")); out.setdefault(c["program"], {})[c["cell"]] = interval([x / y for x, y in zip(a, b, strict=True)], 4)
    return {"file": f, "date": r["date"], "cpu": r["host"]["cpu"], "programs": {p: out[p] for p in PROGRAMS if p in out}}
def comparable(history):
    """PROGRESS.md measures against naive C. Of each machine it takes the runs that timed naive C on every program with the small input, and
    in which naive C, the Lean sources, their harness, clang, the target CPU and the input are the same as in the newest such run."""
    newest = {}; keep = []
    for h in reversed(history):
        if any("c_naive" not in h["programs"].get(p, {}).get("small-1core", {}) for p in PROGRAMS): continue
        t = tree(h["suite"].removesuffix("-dirty")); r = json.loads((ROOT / h["file"]).read_text())
        m = ([t.get(f) for f in ("common/common.h", "common/harness.lean.head", "common/harness.lean.tail", *(f"programs/{p}/{x}" for p in PROGRAMS for x in ("naive.c", "io.h", "naive.lean")))],
             r["versions"]["clang"].split(" (")[0], r.get("target_cpu", "default"), sorted((c["program"], c["n"]) for c in r["cells"] if c["cell"] == "small-1core"))
        if newest.setdefault(h["machine"], m) == m: keep.insert(0, h)
    return keep
def make():
    runs = {}; bad = []
    for f in sorted((ROOT / "results/runs").glob("*.json")):
        r = json.loads(f.read_text()); key = next((k for k, (m, _) in MACHINES.items() if m == r["host"]["machine"]), "x86"); name = str(f.relative_to(ROOT))
        bad += [f"{name}: {w}" for w in invalid(r, key)]; runs.setdefault(key, []).append((r["date"], name, r))
    if bad: raise SystemExit("not to be published:\n  " + "\n  ".join(bad))
    if gone := [m for k, (m, _) in MACHINES.items() if k not in runs]: raise SystemExit(f"results/runs/ has no run on: {', '.join(gone)}")
    newest = {k: max(runs[k], key=lambda x: x[:2]) for k in MACHINES}; now = tree(None)
    digests = {}
    for k, (_, name, r) in newest.items():
        for c in r["cells"]:
            # On several cores and on the GPU the input and the number of repetitions are the same.
            if c["complete"] and digests.setdefault((c["program"], c["cell"] if c["cell"].endswith("-1core") else "large"), c["digest"]) != c["digest"]: raise SystemExit(f"{name}: {c['program']}/{c['cell']} has another answer than the same case elsewhere")
    old = [str(f.relative_to(ROOT)) for f in [*(ROOT / "results/history").glob("*.json"), *(ROOT / "results/acceptance").glob("*-main-*.json")]]
    machines = {k: published(k, name, r, now) for k, (_, name, r) in newest.items()}; blobs = {}; where = {}
    for k, m in machines.items():
        t = tree(m["suite"]); where[k] = {p: {l: t[f] for l, n in FILES.items() if (f := f"programs/{p}/{n}") in t} for p in PROGRAMS}
        for b in {b for x in where[k].values() for b in x.values()}: blobs[b] = git("cat-file", "blob", b).stdout.strip()
    data = {"schema": SCHEMA, "repository": "https://github.com/Th0rgal/native-benchmarks",
            "statistics": "ns is the median time of one run in nanoseconds; vs_naive and vs_expert are the median over rounds of the time divided by that of naive C and of the expert version in the same round, so below 1 is faster. Each is [median, low, high] with a sign-test interval of at least 95%.",
            "configurations": [{k: l[k] for k in ("id", "label", "kind", "note")} for l in lanes_on(None)], "machines": machines,
            "history": past(old + [name for k in runs for _, name, _ in runs[k]])}
    shown = (comparable(data["history"]), data["configurations"], [("x86", "lean.ci (x86-64)"), ("arm", "DGX Spark (ARM64)")], lambda f: json.loads((ROOT / f).read_text()))
    data["progress"] = progress.data(*shown)
    data["layouts"] = {k: layouts(k, machines[k]) for k in MACHINES}
    data["allocator"] = {k: allocator(k, machines[k], newest[k][2]) for k in MACHINES}
    with contextlib.redirect_stdout(io.StringIO()) as md: report.main([str(ROOT / newest[k][1]) for k in MACHINES], [newest[k][1] for k in MACHINES], [machines[k]["outdated"] for k in MACHINES], [data["allocator"][k] for k in MACHINES])
    text = lambda d: json.dumps(d, indent=None, separators=(",", ":"), ensure_ascii=False)
    lines = "{\n" + ",\n".join(f"{json.dumps(k)}:" + ("[\n" + ",\n".join(map(text, v)) + "\n]" if isinstance(v, list) else "{\n" + ",\n".join(f"{json.dumps(a)}:{text(b)}" for a, b in v.items()) + "\n}" if isinstance(v, dict) else text(v)) for k, v in data.items()) + "\n}\n"
    return data, dict(zip(OUT, (lines, json.dumps({"schema": "native-benchmarks.sources.v2", "machines": where, "texts": dict(sorted(blobs.items()))}, indent=1, ensure_ascii=False) + "\n", md.getvalue().rstrip("\n") + "\n", progress.text(*shown))))
def stale(data, days, now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc)
    for k, m in data["machines"].items():
        age = (now - datetime.datetime.fromisoformat(m["date"])).days
        if age > days: yield f"{m['file']} is {age} days old, at most {days} are allowed"
        for p, i in m["outdated"].items(): yield f"{k}: {p} has changed since it was measured ({', '.join(i)})"
        for l in lanes_on(MACHINES[k][1]):
            if l["id"] in m["lanes"] and m["lanes"][l["id"]]["switches"] != l["switches"]: yield f"{k}: {l['id']} was measured with other switches than lanes.json names"
            if l["id"] in m["lanes"] and m["lanes"][l["id"]]["commit"] != l["commit"]: yield f"{k}: {l['id']} was measured at {m['lanes'][l['id']]['commit'][:12]}, and lanes.json names {l['commit'][:12]}"
            if MACHINES[k][1] in l["arch"] and l["id"] not in m["lanes"]: yield f"{k}: {l['id']} was not measured"
def skip(file, why):
    """Adds the cases on several cores or on the GPU that a run never came to, with the reason. A case on one core cannot be left out."""
    r = json.loads(file.read_text()); x86 = r["host"]["machine"] == MACHINES["x86"][0]; have = {(c["program"], c["cell"]) for c in r["cells"]}
    gone = [(p, cell) for p, cell, _ in contents(x86, list(r["lanes"]), every=True) if (p, cell) not in have]
    if not why.strip(): raise SystemExit("give a reason")
    if bad := [f"{p}/{cell}" for p, cell in gone if cell.endswith("-1core")]: raise SystemExit(f"measure these first: {', '.join(bad)}")
    r["cells"] += [{"program": p, "cell": cell, "n": PROGRAMS[p][1], "complete": False, "not_measured": why} for p, cell in gone]
    r["planned"] = list(dict.fromkeys(r["planned"] + [f"{p}/{cell}" for p, cell in gone])); file.write_text(json.dumps(r, indent=1) + "\n")
    print(f"not measured: {', '.join('/'.join(g) for g in gone) or 'nothing'}")
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("mode", choices=["write", "check", "skip"]); ap.add_argument("file", nargs="?", type=Path); ap.add_argument("reason", nargs="?"); ap.add_argument("--fresh", type=int, metavar="DAYS"); a = ap.parse_args()
    if (a.mode == "skip") != bool(a.file and a.reason) or a.mode != "skip" and a.file: ap.error("skip needs a run file and a reason, write and check take neither")
    if a.mode == "skip": return skip(a.file, a.reason)
    data, texts = make(); bad = []
    for f, t in texts.items():
        if a.mode == "write": (ROOT / f).write_text(t)
        elif not (ROOT / f).exists() or (ROOT / f).read_text() != t: bad.append(f"{f} is not what `runner/publish.py write` makes from results/")
    late = list(stale(data, a.fresh if a.fresh is not None else 10 ** 6))
    for l in late: print(("STALE: " if a.fresh is not None else "note: ") + l)
    if a.fresh is not None: bad += late
    for k, m in data["machines"].items(): print(f"{k}: {m['file']}, {m['date']}, lean-native {m['versions']['lean-native'][:12]}, suite {m['suite'][:12]}")
    if bad: raise SystemExit("FAILED:\n  " + "\n  ".join(bad))
if __name__ == "__main__": main()
