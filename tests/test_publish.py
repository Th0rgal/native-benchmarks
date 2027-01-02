"""Tests of the publisher with made-up results in a copy of this repository; needs no compiler. Usage: python3 tests/test_publish.py"""
import copy, datetime, hashlib, json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "runner")); sys.dont_write_bytecode = True
import accept, host, progress, publish
from suite import LANES, PROGRAMS, contents, lanes, lanes_on
def h(x): return hashlib.sha256(x.encode()).hexdigest()
def run(key, suite, date="2026-12-26T00:00:00Z"):
    """A complete run in which every version is twice as slow as the one before it."""
    x86 = key == "x86"; ids = lanes("x86_64" if x86 else "aarch64"); cells = []; bins = {}
    for p, cell, impls in contents(x86, ids, every=True):
        gone = {i: "did not open the GPU: it ran on the CPU" for i in impls if i.endswith("_gpu")}; impls = [i for i in impls if i not in gone]
        cells.append({"program": p, "cell": cell, "n": PROGRAMS[p][0 if cell.startswith("small") else 1], "threads": 1 if cell.endswith("-1core") else 8 if x86 else 10, "complete": True, "max_other_cores": 4.0, "aa_noise": 0.01,
            "digest": p + cell.split("-")[0] + "1" * cell.endswith("-1core"), "probe_max_ns": 1.05, "dropped": [], "unmeasured": gone, "results": {i: {"median_ns": 100.0 * 2 ** k, "samples_ns": [100.0 * 2 ** k] * 11} for k, i in enumerate(impls)}})
        for i in [*impls, *gone]: bins[f"{p}/{i.removesuffix('_gpu')}"] = h(p + i.removesuffix("_gpu"))
    main = lanes_on("x86_64" if x86 else "aarch64")[0]["commit"]
    return {"schema": "native-benchmarks.v2", "date": date, "rounds": 11, "host": {"machine": publish.MACHINES[key][0], "cpu": "cpu"}, "planned": [f"{c['program']}/{c['cell']}" for c in cells], "suite": suite, "target_cpu": "default", "failed": {},
            "probe": {"limit": 1.1, "best_ns": {"1": 1, "8": 1}}, "lean_native": {"sha256": h("lean_native"), "switches": {}}, "versions": {"lean-native": main, "clang": "1"}, "lanes": {l["id"]: {"commit": l["commit"], "kind": l["kind"], "switches": l["switches"], "sha256": h(l["id"])} for l in lanes_on("x86_64" if x86 else "aarch64") if l["id"] in ids},
            "binaries": bins, "commands": {k: [f"cc -DNDEBUG {k}"] for k in bins}, "cells": cells}
PROTOTYPES = {l["commit"] for a in ("x86_64", "aarch64") for l in lanes_on(a)[1:]} | {"1" * 40}
def none(r):
    """The kernels configuration compiled nothing."""
    r["failed"] = {f"{p}/lean_native_kernels": "no library" for p in PROGRAMS}
    for k in r["failed"]: del r["binaries"][k]
    for c in r["cells"]:
        if c["results"].pop("lean_native_kernels", None): c["unmeasured"]["lean_native_kernels"] = "did not compile: no library"
class Publish(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.top = Path(tempfile.mkdtemp()); cls.addClassCleanup(shutil.rmtree, cls.top); cls.src = cls.top / "src"
        subprocess.run(["git", "clone", "-q", "--shared", ROOT, cls.src], check=True)
        subprocess.run(["git", "-C", cls.src, "config", "user.email", "t@t"], check=True); subprocess.run(["git", "-C", cls.src, "config", "user.name", "t"], check=True)
    def setUp(self):
        self.d = self.src; subprocess.run(["git", "-C", self.d, "checkout", "-q", "--force", "HEAD"], check=True); subprocess.run(["git", "-C", self.d, "clean", "-qfd", "results"], check=True)
        for f in (self.d / "results/runs").glob("*.json"): f.unlink()
        self.head = subprocess.run(["git", "-C", self.d, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        for a in (mock.patch.object(publish, "ROOT", self.d), mock.patch.object(accept, "kind", lambda c, repo, s=None: "prototype" if s or c in PROTOTYPES else "production")): a.start(); self.addCleanup(a.stop)
        self.r = {k: run(k, self.head) for k in publish.MACHINES}; self.save()
    def save(self, **names):
        (self.d / "results/runs").mkdir(parents=True, exist_ok=True)
        for k, r in self.r.items(): (self.d / f"results/runs/{names.get(k, k)}.json").write_text(json.dumps(r))
    def cli(self, *a):
        with mock.patch.object(sys, "argv", ["publish.py", *a]): publish.main()
    def refused(self, why):
        with self.assertRaises(SystemExit) as e: self.cli("write")
        self.assertIn(why, str(e.exception))
    def test_write_then_check(self):
        self.cli("write"); self.cli("check"); d = json.loads((self.d / "results/dataset.json").read_text()); c = d["machines"]["x86"]["programs"]["matmul"]
        t = c["small-1core"]["times"]; self.assertEqual(t["c_naive"]["ns"], [100.0] * 3); self.assertEqual(t["rust"]["vs_naive"], [2.0] * 3); self.assertEqual(t["c_expert"]["vs_expert"], [1.0] * 3)
        self.assertIn("too long", c["large-1core"]["missing"]["c_naive"]); self.assertEqual([d["machines"][k]["lanes"]["lean_native_hybrid"]["commit"] for k in ("x86", "arm")], [next(l["commit"] for l in lanes_on(a) if l["id"] == "lean_native_hybrid") for a in ("x86_64", "aarch64")])
        self.assertIn("ran on the CPU", d["machines"]["arm"]["programs"]["matmul"]["large-gpu"]["missing"]["lean_native"])
        (self.d / "results/dataset.json").write_text("{}")
        with self.assertRaises(SystemExit) as e: self.cli("check")
        self.assertIn("results/dataset.json is not what", str(e.exception))
    def test_every_version_has_a_time_or_a_reason_in_every_cell(self):
        d = publish.make()[0]
        for m in d["machines"].values():
            for p in m["programs"].values():
                for c in p.values(): self.assertFalse(set(c["times"]) & set(c["missing"])); self.assertEqual(len(c["times"]) + len(c["missing"]), 7 + len(LANES) + 1); self.assertNotIn("not in this run", c["missing"].values())
    def test_an_invalid_run_is_refused(self):
        def change(f): r = copy.deepcopy(self.good); f(r); self.r["x86"] = r; self.save()
        self.good = copy.deepcopy(self.r["x86"])
        for why, f in (("10 rounds", lambda r: r.update(rounds=10)), ("suite was changed", lambda r: r.update(suite=self.head + "-dirty")), ("not part of this history", lambda r: r.update(suite="0" * 40)),
                       ("incomplete: divisor_sum/small-1core", lambda r: r["cells"][0].update(complete=False)), ("was not measured", lambda r: (r["cells"].pop(0), r["planned"].pop(0))), ("does not have 11 rounds", lambda r: r["cells"][0]["results"]["rust"]["samples_ns"].pop()),
                       ("impossible times", lambda r: r["cells"][0]["results"]["rust"]["samples_ns"].__setitem__(0, 0)), (f"and {lanes_on('x86_64')[0]['commit'][:12]} is a prototype build", lambda r: r["lanes"]["lean_native"].update(switches={"LEAN_NATIVE_E2": "1"})),
                       ("lean_native_kernels is called production", lambda r: r["lanes"]["lean_native_kernels"].update(kind="production")), ("TARGET_CPU", lambda r: r.update(target_cpu="native")), ("did not compile", lambda r: r.update(failed={"a/b": "x"})), ("loose limit", lambda r: r["probe"].update(limit=9)),
                       ("lean_native is called specialised", lambda r: (r["lanes"]["lean_native"].update(r["lanes"]["lean_native_kernels"]), r["versions"].update({"lean-native": r["lanes"]["lean_native"]["commit"]}))),
                       ("built with switches", lambda r: r["lean_native"].update(switches={"LEAN_NATIVE_E2": "1"})), ("two different compilers", lambda r: r["lean_native"].update(sha256=h("x"))), ("without -DNDEBUG", lambda r: r["commands"].update({"matmul/lean_stock": ["cc"]})),
                       ("lean_native_hybrid was not measured", lambda r: r["lanes"].pop("lean_native_hybrid")), ("another commit than lanes.json", lambda r: r["lanes"]["lean_native_hybrid"].update(commit="1" * 40)), ("another switches than lanes.json", lambda r: r["lanes"]["lean_native_kernels"].update(switches={})),
                       ("impossible date", lambda r: r.update(date="2999-01-01T00:00:00Z")), ("impossible date", lambda r: r.update(date="2026-12-26T00:00:00")),
                       ("a time and a reason", lambda r: r["cells"][0]["unmeasured"].update(lean_native="slow")), ("no time and no reason", lambda r: (r["cells"][0]["results"].pop("lean_native"), r["cells"][0]["unmeasured"].update(lean_native=" "))),
                       ("say clearly if lean_native compiled", lambda r: (r["cells"][0]["results"].pop("lean_native"), r["cells"][0]["unmeasured"].update(lean_native="did not compile: x"))),
                       ("binary of lean_native was not recorded", lambda r: (r["cells"][0]["results"].pop("lean_native"), r["cells"][0]["unmeasured"].update(lean_native="slow"), r["binaries"].pop("divisor_sum/lean_native"))),
                       ("no valid hash", lambda r: r["binaries"].update({"matmul/rust": ""})), ("not that of its samples", lambda r: r["cells"][0]["results"]["rust"].update(median_ns=1.0)),
                       ("is marked complete, and has no rounds", lambda r: r["cells"][0].pop("threads")), ("more than once", lambda r: r["cells"].insert(0, {**r["cells"][0], "threads": 9})), ("unexpected: divisor_sum/small-9core", lambda r: r["cells"].append({**r["cells"][0], "cell": "small-9core"})),
                       ("not measured, and has no reason", lambda r: r["cells"][2].update(complete=False, not_measured=" ")), ("says that it was not", lambda r: r["cells"][2].update(complete=False, not_measured="off")), ("says that it was not", lambda r: (r["cells"][2].update(complete=False, not_measured="off", rejected="slow"), r["cells"][2].pop("results"))), ("incomplete: divisor_sum/small-1core", lambda r: r["cells"][0].update(complete=False, not_measured="off")), ("nothing was discarded", lambda r: r["cells"][2].update(complete=False)), ("n is -1", lambda r: r["cells"][2].update(complete=False, dropped=["noise"], n=-1)),
                       ("compiled no program", lambda r: none(r)), ("has a binary", lambda r: r.update(failed={"expr_trees/lean_native_hybrid": "x"})), ("the case does not say so", lambda r: r.update(failed={"expr_trees/lean_native_hybrid": "x"})),
                       ("without -DNDEBUG", lambda r: r["commands"].pop("matmul/lean_stock")), ("no probe on 8", lambda r: r["probe"]["best_ns"].pop("8")), ("loose limit", lambda r: r["probe"].update(limit=float("nan"))),
                       ("no probe", lambda r: r["probe"].pop("best_ns")), ("no probe", lambda r: r["cells"][0].pop("probe_max_ns")), ("the probe was 50% slow", lambda r: r["cells"][0].update(probe_max_ns=1.5)), ("another answer", lambda r: r["cells"][2].update(digest="8")),
                       ("rust has no time", lambda r: (r["cells"][0]["results"].pop("rust"), r["cells"][0]["unmeasured"].update(rust="slow"))), ("another answer", lambda r: r["cells"][0].update(digest="8"))):
            with self.subTest(why): change(f); self.refused(why)
    def test_a_disturbed_case_on_many_cores_and_an_uncompiled_prototype_have_reasons(self):
        r = self.r["x86"]; c = next(c for c in r["cells"] if (c["program"], c["cell"]) == ("matmul", "large-8core")); c.clear(); c.update(program="matmul", cell="large-8core", n=PROGRAMS["matmul"][1], complete=False, dropped=["noise"])
        r["failed"] = {"expr_trees/lean_native_hybrid": "unexpected"}; del r["binaries"]["expr_trees/lean_native_hybrid"]
        for c in r["cells"]:
            if c["program"] == "expr_trees": del c["results"]["lean_native_hybrid"]; c["unmeasured"]["lean_native_hybrid"] = "did not compile: unexpected"
        # Without one clean round an older bench.py did not write why a version was left out.
        i = next(i for i, c in enumerate(r["cells"]) if (c["program"], c["cell"]) == ("expr_trees", "large-8core")); r["cells"][i] = {"program": "expr_trees", "cell": "large-8core", "n": PROGRAMS["expr_trees"][1], "complete": False, "dropped": ["noise"]}
        self.save(); self.cli("write"); self.cli("check"); m = json.loads((self.d / "results/dataset.json").read_text())["machines"]["x86"]["programs"]
        c = m["matmul"]["large-8core"]; self.assertEqual(c["times"], {}); self.assertEqual({c["missing"][i] for i in ("c_expert", "lean_native", "lean_native_hybrid")}, {publish.DISTURBED}); self.assertEqual(c["missing"]["rust"], "uses one core only")
        md = (self.d / "RESULTS.md").read_text(); self.assertIn("| matmul | %s | – |" % f"{PROGRAMS['matmul'][1]:,}", md)
        self.assertEqual(m["expr_trees"]["small-1core"]["missing"]["lean_native_hybrid"], "did not compile: unexpected"); self.assertEqual(m["expr_trees"]["large-8core"]["missing"]["lean_native_hybrid"], "did not compile: unexpected")
    def test_cases_the_run_never_came_to_are_added_with_the_reason(self):
        r = self.r["x86"]; r["cells"] = [c for c in r["cells"] if (c["program"], c["cell"]) != ("matmul", "large-8core")]; r["planned"].remove("matmul/large-8core"); self.save(); self.refused("matmul/large-8core was not measured")
        f = next(f for f in (self.d / "results/runs").glob("*.json") if json.loads(f.read_text())["host"]["machine"] == publish.MACHINES["x86"][0])
        self.cli("skip", str(f), "the VM was off"); self.cli("write"); self.cli("check")
        c = json.loads((self.d / "results/dataset.json").read_text())["machines"]["x86"]["programs"]["matmul"]["large-8core"]
        self.assertEqual(c["times"], {}); self.assertEqual({c["missing"][i] for i in ("c_expert", "lean_native")}, {"the VM was off"}); self.assertEqual(c["missing"]["rust"], "uses one core only")
        r["cells"].pop(0); self.save(); self.assertRaises(SystemExit, publish.skip, f, "the VM was off"); self.assertRaises(SystemExit, self.cli, "check", str(f))
    def test_gpu_times_are_those_of_the_same_compiler_everywhere(self):
        c = next(c for c in self.r["arm"]["cells"] if (c["program"], c["cell"]) == ("matmul", "large-gpu")); del c["unmeasured"]["lean_native_gpu"]; c["results"]["lean_native_gpu"] = {"median_ns": 250.0, "samples_ns": [250.0] * 11}
        self.save(); d = publish.make()[0]; self.assertEqual(d["machines"]["arm"]["programs"]["matmul"]["large-gpu"]["times"]["lean_native"]["ns"], [250.0] * 3)
        self.assertEqual(next(h for h in d["history"] if h["file"] == "results/runs/arm.json")["programs"]["matmul"]["large-gpu"], {"cuda": 100.0, "lean_native": 250.0})
        self.assertFalse([i for h in d["history"] for p in h["programs"].values() for c in p.values() for i in c if i.endswith("_gpu")])
    def test_a_prototype_that_is_merged_later_stays_what_it_was(self):
        with mock.patch.object(accept, "kind", lambda *a: "production"): d = publish.make()[0]
        self.assertEqual(d["machines"]["x86"]["lanes"]["lean_native_hybrid"]["kind"], "experimental")
    def test_a_run_gets_todays_note_only_for_the_commit_it_measured(self):
        new = [{"id": "lean_native", "label": "L", "kind": "production", "commit": "a" * 40, "arch": ["x86_64"], "note": "new"}]
        with mock.patch.object(publish, "named", lambda *a: {"lean_native": {**new[0], "note": "old"}}), mock.patch.object(publish, "lanes_on", lambda *a: new):
            for commit, note in (("a" * 40, "new"), ("b" * 40, "old")):
                self.assertEqual(publish.described("s", "x86_64", {"lean_native": {"commit": commit}}), {"lean_native": {"label": "L", "note": note}})
    def test_only_the_versions_that_use_a_file_are_outdated_by_it(self):
        def outdated(f): t = self.d / f; old = t.read_text(); t.write_text(old + "\n"); m = publish.make()[0]["machines"]; t.write_text(old); return m["x86"]["outdated"], m["arm"]["outdated"]
        self.assertEqual(outdated("programs/matmul/expert.cu"), ({}, {"matmul": ["cuda"]}))
        x86, arm = outdated("common/harness.py"); self.assertEqual(x86, {p: ["python"] for p in PROGRAMS}); self.assertEqual(arm, x86)
        x86, arm = outdated("common/harness.rs"); self.assertEqual((x86["life"], arm["life"]), (["rust", "rattle"], ["rust"]))
        self.assertEqual(outdated("common/probe.c"), ({}, {}))
    def test_only_the_newest_run_counts_and_files_are_not_mixed(self):
        old = run("x86", self.head, "2026-12-24T00:00:00Z")
        for c in old["cells"]:
            for v in c["results"].values(): v.update(median_ns=7.0, samples_ns=[7.0] * 11)
        (self.d / "results/runs/older.json").write_text(json.dumps(old)); d = publish.make()[0]
        self.assertEqual(d["machines"]["x86"]["file"], "results/runs/x86.json"); self.assertNotIn('"ns":[7.0', json.dumps(d["machines"], separators=(",", ":"))); self.assertIn("results/runs/older.json", [h["file"] for h in d["history"]])
        self.assertEqual([h["date"] for h in d["history"]], sorted(h["date"] for h in d["history"])); self.assertIn("results/history/2026-12-23-spark.json", [h["file"] for h in d["history"]])
    def test_a_changed_expert_is_outdated_and_gets_no_ratio(self):
        f = self.d / "programs/life/expert.c"; f.write_text(f.read_text() + "\n"); d = publish.make()[0]; m = d["machines"]
        self.assertEqual(m["arm"]["outdated"], {"life": ["c_expert"]}); self.assertEqual(m["x86"]["outdated"], {})
        t = m["arm"]["programs"]["life"]["small-1core"]["times"]; self.assertNotIn("vs_expert", t["lean_native"]); self.assertIn("vs_naive", t["lean_native"]); self.assertIn("vs_expert", m["x86"]["programs"]["life"]["small-1core"]["times"]["lean_native"])
        x86, arm = publish.make()[1]["RESULTS.md"].split("## " + host.SPARK); row = lambda t: next(l for l in t.splitlines() if l.startswith("| life |"))
        self.assertTrue(row(arm).endswith("| – |")); self.assertTrue(row(x86).endswith("x |")); self.assertIn("life has changed", arm); self.assertNotIn("has changed", x86)
        self.cli("write"); self.cli("check")
        with self.assertRaises(SystemExit) as e: self.cli("check", "--fresh", "100000")
        self.assertIn("life has changed", str(e.exception))
    def test_the_history_says_what_is_not_comparable_and_which_commit_is_production(self):
        with mock.patch.object(accept, "kind", lambda c, repo, s=None: "prototype" if s else "production"): h = publish.past(["results/acceptance/spark-main-d918b01.json"])[0]
        self.assertEqual(h["compilers"]["lean_native"]["kind"], "production"); self.assertNotIn("note", h)
        self.assertIn("without -DNDEBUG", publish.past(["results/history/2026-12-26-spark-7cec987.json"])[0]["note"])
        self.assertIn("the hybrid build also had the specialised kernels", publish.past(["results/history/2026-12-26-spark-7cec987.json"])[0]["note"])
        r = json.loads((publish.ROOT / "results/history/2026-12-26-spark-7cec987.json").read_text()); r["lanes"]["lean_native_hybrid"]["switches"] = {}; f = publish.ROOT / "results/history/plain.json"; f.write_text(json.dumps(r)); self.addCleanup(f.unlink)
        self.assertNotIn("hybrid", publish.past(["results/history/plain.json"])[0]["note"])  # the kernels of another configuration do not count
        with mock.patch.object(accept, "kind", lambda *a: "prototype"), self.assertRaises(SystemExit) as e: publish.past(["results/acceptance/spark-main-d918b01.json"])
        self.assertIn("is a prototype build", str(e.exception))
    def test_the_history_says_when_the_cpu_changed(self):
        f = "results/history/2026-12-26-spark-7cec987.json"; r = json.loads((publish.ROOT / f).read_text()); names = []
        for day, cpu in ((27, "A"), (28, "B"), (29, "B")):
            r["host"]["cpu"] = cpu; r["date"] = f"2026-12-{day}T00:00:00Z"; names.append(f"results/history/cpu{day}.json"); g = publish.ROOT / names[-1]; g.write_text(json.dumps(r)); self.addCleanup(g.unlink)
        self.assertEqual(["another CPU than in the run before (A)" in h["note"] for h in publish.past(names[::-1])], [False, True, False])
    def test_an_old_run_is_stale(self):
        d = publish.make()[0]; day = lambda n: datetime.datetime(2026, 12, 26, 1, tzinfo=datetime.timezone.utc) + datetime.timedelta(n)
        self.assertEqual(list(publish.stale(d, 30, day(30))), []); self.assertEqual(len(list(publish.stale(d, 30, day(31)))), 2)
class Progress(unittest.TestCase):
    """progress.py with two made-up runs: lean-native and expert C each become twice as fast."""
    def setUp(self):
        self.run = {"lanes": {"lean_native": {"kind": "production", "switches": {}}, "hybrid": {"kind": "experimental", "switches": {}}}, "failed": {}}
        cell = lambda native, expert, scale=1: {"small-1core": {"c_naive": 100.0 * scale, "lean_stock": 400.0 * scale, "lean_native": native * scale, "hybrid": native * scale, "c_expert": expert * scale}}
        entry = lambda day, native, expert, scale: {"file": day, "machine": "x86", "date": f"2026-12-{day}T00:00:00Z", "cpu": "C", "experts": {"a": "1"}, "compilers": {"lean_native": {"commit": day * 20}, "hybrid": {"commit": day * 20}}, "programs": {p: cell(native, expert, scale) for p in "abcd"}}
        self.h = [entry("01", 400.0, 10.0, 1), entry("02", 200.0, 5.0, 3)]  # the second machine is three times slower
    def rows(self, lane="lean_native"): return progress.rows(self.h, "x86", lane, lambda f: self.run)
    def test_compiler_and_expert_are_kept_apart(self):
        a, b = self.rows(); near = lambda g, x: self.assertAlmostEqual(g[0], x)
        near(a["naive"], 0.25); near(b["naive"], 0.5); near(b["step"], 2); near(b["expert_step"], 2); near(b["stock"], 2)
        near(a["expert_first"], 1 / 40); near(b["expert_first"], 1 / 20); near(a["expert_last"], 1 / 80); near(b["expert_last"], 1 / 40)  # each column has one expert C
    def test_interval_is_over_programs(self):
        g, low, high = progress.geomean([1, 2, 4]); self.assertAlmostEqual(g, 2); self.assertAlmostEqual(high / g, g / low); self.assertAlmostEqual(high, 2 * 2 ** (4.303 / 3 ** 0.5), places=3)
        self.assertEqual(progress.geomean([3, 3])[1:], (None, None))
    def test_slower_and_missing_programs_are_named(self):
        self.h[1]["programs"]["a"]["small-1core"]["lean_native"] = 3000.0; del self.h[1]["programs"]["b"]["small-1core"]["lean_native"]; self.run["failed"] = {"b/lean_native": "error"}
        b = self.rows()[1]; self.assertEqual((list(b["slower_than_stock"]), list(b["slower_than_before"]), b["missing"], b["programs"], b["of"]), (["a"], ["a"], {"b": "did not compile"}, 3, 4))
        t = progress.text(self.h, [{"id": "lean_native", "label": "L", "kind": "production"}], [("x86", "X")], lambda f: self.run); self.assertIn("`b` (did not compile)", t); self.assertIn("| 3 of 4 |", t)
    def test_a_loss_against_the_best_run_stays_visible(self):
        """Slower once and the same after that: the run before does not show it any more, the best one does."""
        slow = copy.deepcopy(self.h[1]); slow.update(date="2026-12-03T00:00:00Z", file="03"); slow["compilers"]["lean_native"]["commit"] = "c" * 40
        for p in slow["programs"].values(): p["small-1core"]["lean_native"] *= 2
        self.h += [slow, {**copy.deepcopy(slow), "date": "2026-12-04T00:00:00Z", "file": "04"}]; r = self.rows(); best = r[1]["commit"][:8]
        self.assertNotIn("slower_than_best", r[0]); self.assertEqual((r[1]["slower_than_best"], r[3]["slower_than_before"]), ({}, {}))
        self.assertEqual({p: (round(x, 6), c, cpu) for p, (x, c, cpu) in r[3]["slower_than_best"].items()}, {p: (2, best, None) for p in self.h[0]["programs"]})
        t = progress.text(self.h, [{"id": "lean_native", "label": "L", "kind": "production"}], [("x86", "X")], lambda f: self.run); self.assertIn(f"against naive C: `a` 2.00 (`{best}`)", t)
        for h in self.h[2:]: h["cpu"] = "AMD D 16-Core Processor"
        r = self.rows(); self.assertEqual((r[2]["cpu_before"], r[3]["cpu_before"], r[3]["slower_than_best"]["a"][2]), ("C", None, "C"))
        c = [{"id": "lean_native", "label": "L", "kind": "production"}]; t = progress.text(self.h[:3], c, [("x86", "X")], lambda f: self.run)
        self.assertIn("run before (on another CPU, C): `a` 2.00", t); self.assertIn(f"against naive C: `a` 2.00 (`{best}`, on another CPU, C)", t)
        self.assertEqual(progress.data(self.h, c, [("x86", "X")], lambda f: self.run)["x86"]["configurations"]["lean_native"][3]["slower_than_best"]["a"], {"ratio": 2, "commit": best, "other_cpu": "C"})
        self.h[0]["cpu"] = "AMD D 16-Core Processor"; self.assertIn("on another CPU, AMD D)", progress.text(self.h[:2], c, [("x86", "X")], lambda f: self.run))
    def test_a_build_with_hidden_kernels_is_left_out(self):
        self.run["lanes"]["hybrid"]["switches"] = {"LEAN_NATIVE_RULES": "1"}; self.assertEqual([x.get("left_out") for x in self.rows("hybrid")], [True, True])
        t = progress.text(self.h, [{"id": "hybrid", "label": "H", "kind": "experimental"}], [("x86", "X")], lambda f: self.run); self.assertNotIn("### H", t)
        self.run["lanes"]["hybrid"]["kind"] = "specialised"; self.assertNotIn("left_out", self.rows("hybrid")[0])
    def test_a_checkout_with_changes_has_no_expert_and_is_marked(self):
        self.h[0]["experts"] = {}; self.h[1]["cpu"] = "D"; a, b = self.rows(); self.assertEqual((a["expert_first"], a["expert_naive"], b["first"]), (None, None, "2026-12-02")); self.assertAlmostEqual(a["expert_last"][0], 1 / 80)
        t = progress.text(self.h, [{"id": "lean_native", "label": "L", "kind": "production"}], [("x86", "X")], lambda f: self.run)
        self.assertEqual(t.count("` † |"), 1); self.assertIn("No row for 2026-12-01 00:00", t); self.assertIn("CPU: C (2026-12-01 00:00); D (2026-12-02 00:00).", t)
    def test_only_runs_with_the_same_yardstick_are_compared(self):
        """Every source that naive C or a Lean program is made from, the compiler, the CPU, the sizes, and all programs."""
        d = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, d); same = {f"programs/{p}/{x}": "1" for p in "ab" for x in ("naive.c", "naive.lean", "io.h")} | {f"common/{x}": "1" for x in ("common.h", "harness.lean.head", "harness.lean.tail")}
        for e in self.h: e["suite"] = e["file"]; e["programs"] = {p: e["programs"][p] for p in "ab"}
        def kept(sources={}, n=1, programs="ab", **more):
            old = {**self.h[0], "programs": {p: self.h[0]["programs"][p] for p in programs}}; trees = {"01": {**same, **sources}, "02": same}
            for f, k, m in ("01", n, more), ("02", 1, {}): (d / f).write_text(json.dumps({"versions": {"clang": "clang 1 (x)"}, "cells": [{"program": p, "cell": "small-1core", "n": k} for p in "ab"], **m}))
            with mock.patch.object(publish, "ROOT", d), mock.patch.object(publish, "PROGRAMS", {"a": 0, "b": 0}), mock.patch.object(publish, "tree", trees.get): return [e["file"] for e in publish.comparable([old, self.h[1]])]
        self.assertEqual(kept(), ["01", "02"])
        for f in same: self.assertEqual(kept({f: "2"}), ["02"], f)
        self.assertEqual([kept(n=2), kept(programs="a"), kept(target_cpu="native"), kept(versions={"clang": "clang 2 (x)"})], [["02"]] * 4)
    def test_the_dataset_has_the_same_numbers_as_the_page(self):
        self.run["lanes"]["hybrid"]["switches"] = {"LEAN_NATIVE_RULES": "1"}; self.h[0]["note"] = "stock Lean was built without -DNDEBUG"; c = [{"id": i, "label": i, "kind": "k"} for i in ("lean_native", "hybrid")]
        d = progress.data(self.h, c, [("x86", "X")], lambda f: self.run)["x86"]; a, b = d["configurations"]["lean_native"]; r = self.rows()[1]
        self.assertEqual(list(d["configurations"]), ["lean_native"])  # a build with hidden kernels is not shown as progress
        for k, v in ("vs_naive", "naive"), ("step", "step"), ("vs_stock", "stock"), ("vs_latest_expert", "expert_last"), ("vs_first_expert", "expert_first"):
            for x, y in zip(b[k], r[v]): self.assertAlmostEqual(x / y, 1, places=3)
        self.assertNotIn("step", a); self.assertEqual((a.get("stock_without_ndebug"), b.get("stock_without_ndebug"), b["commit"]), (True, None, r["commit"]))
        self.assertEqual([x["file"] for x in d["expert_c"]], ["01", "02"]); self.assertAlmostEqual(d["expert_c"][1]["vs_naive"][0] / d["expert_c"][0]["vs_naive"][0], 2)
        self.h[0]["experts"] = {}; self.assertEqual([x["file"] for x in progress.data(self.h, c, [("x86", "X")], lambda f: self.run)["x86"]["expert_c"]], ["02"])
    def test_layouts_are_only_shown_for_the_published_commit(self):
        d = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, d); m = {"lanes": {"lean_native": {"commit": "a" * 40}}}; f = d / "x.json"; row = lambda ns, s: {"median_ns": ns, "spread": s}
        r = {"host": {"machine": publish.MACHINES["x86"][0], "cpu": "C"}, "date": "D", "lean_native": "a" * 40, "seeds": list(range(9)), "programs": {"p": {"lean_stock": row(300.0, 1.2), "lean_native": row(200.0, 1.1)}}}
        with mock.patch.object(publish, "ROOT", d), mock.patch.object(publish, "LAYOUTS", {"x86": "x.json"}):
            self.assertEqual(publish.layouts("x86", m), {"missing": "not measured on this machine"})
            f.write_text(json.dumps(r)); x = publish.layouts("x86", m); self.assertEqual((x["orders"], x["programs"]), (8, {"p": {"vs_stock": 1.5, "spread": 1.1, "stock_spread": 1.2}}))
            f.write_text(json.dumps({**r, "lean_native": "b" * 40})); self.assertEqual(list(publish.layouts("x86", m)), ["missing"])
            f.write_text(json.dumps({**r, "host": {"machine": "other"}})); self.assertRaises(SystemExit, publish.layouts, "x86", m)
    def test_the_allocator_is_only_compared_as_in_the_published_run(self):
        d = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, d); f = d / "x.json"; t = {f"programs/{p}/naive.c": "1" for p in publish.PROGRAMS}; v = {"clang": "c1", "lean": "l1"}
        def cell(a=[300.0] * 11, b=[150.0] * 11, digest="7", **more): return {"program": "expr_trees", "cell": "small-1core", "complete": True, "digest": digest, "results": {"c_naive": {"samples_ns": a}, "c_naive_lean_alloc": {"samples_ns": b}}, **more}
        run = {"versions": v, "cells": [cell()]}; m = {"suite": "a"}
        r = {"host": {"machine": publish.MACHINES["x86"][0], "cpu": "C"}, "date": "D", "suite": "b", "versions": v, "planned": ["expr_trees/small-1core"], "cells": [cell()]}
        with mock.patch.object(publish, "ROOT", d), mock.patch.object(publish, "ALLOCATOR", {"x86": "x.json"}), mock.patch.object(publish, "tree", lambda c: {**t, **({"programs/life/naive.c": "2"} if c == "other" else {})}):
            get = lambda **k: (f.write_text(json.dumps({**r, **k})), publish.allocator("x86", m, run))[1]
            self.assertEqual(publish.allocator("x86", m, run), {"missing": "not measured on this machine"})
            for same in ({}, {"versions": {**v, "clang": "c1 (https://x)"}}): self.assertEqual(get(**same)["programs"], {"expr_trees": {"small-1core": [2.0, 2.0, 2.0]}})
            for other in ({"suite": "other"}, {"versions": {**v, "clang": "c2"}}, {"versions": {**v, "lean": "l2"}}, {"target_cpu": "native"}): self.assertEqual(list(get(**other)), ["missing"], other)
            for bad in ({"suite": "b-dirty"}, {"host": {"machine": "other"}}, {"cells": []}, {"cells": [cell(digest="8")]}, {"cells": [cell(b=[])]}, {"cells": [cell(b=[1.0] * 10)]}, {"cells": [cell([1.0] * 10, [1.0] * 10)]}, {"cells": [cell(complete=False)]}): self.assertRaises(SystemExit, get, **bad)
    def test_the_tables_give_the_lead_with_and_without_the_allocator(self):
        import report; say = lambda x, cpu="C", lead=6.0: report.allocator({"file": "F", "cpu": "C", "programs": {"expr_trees": {"large-1core": x}}}, cpu, lambda p, cell: lead)
        self.assertIn("- expr_trees, large input: C is 2.00x as fast with it. lean-native LLVM only is 6.00x as fast as C in the table below, and about 3.00x as fast as C with Lean's allocator.", say([2, 1.9, 2.1]))
        self.assertIn("is 0.50x as fast", say([0.5, 0.4, 0.6])); self.assertNotIn("lean-native LLVM only", say([2, 1.9, 2.1], lead=None)); self.assertIn("not clearly more than 10%", say([1.2, 1.05, 1.3]))
        self.assertIn("on another CPU, C:", say([2, 1.9, 2.1], "D")); self.assertNotIn("another CPU", say([2, 1.9, 2.1])); self.assertIn("not measured", report.allocator({"missing": "not measured on this machine"}, "C", None))

if __name__ == "__main__": unittest.main()
