"""The runner and the scores of the blind suite."""
import json, math, os, statistics as st, subprocess, sys, tempfile, time, unittest
from pathlib import Path
from unittest import mock
ROOT = Path(__file__).resolve().parent.parent; sys.path[:0] = [str(ROOT / "blind"), str(ROOT / "runner")]
import bench, cells, run, score
V = ("c_naive", "c_expert", "lean_stock", "lean_stock_generic", "lean_native", "lean_native_baseline")
def times(ms, spread=0.0): return {"order_ns": [ms * 1e6 * (1 + spread * (i % 3 - 1)) for i in range(9)], "median_ns": ms * 1e6}
def result(programs, spread=0.0):
    """{name: (meta, {version: ms, or (kind of failure)})}; stock Lean takes 10 ms if nothing else is said."""
    res = {"host": {"arch": "x86_64"}, "configs": [{"id": v, "label": v} for v in V[4:]], "programs": {}, "built": {}, "cells": {}}
    for p, (meta, t) in programs.items():
        t = {"c_naive": 5, "c_expert": 1, "lean_stock": 10, "lean_stock_generic": 10, "lean_native": 5, "lean_native_baseline": 10, **t}
        res["programs"][p] = {"small": 1, "large": 2, "kind": "new", **meta}; no = {v: "why" for v, x in t.items() if x == "does not compile"}
        res["built"][p] = {"failed": no, "fallbacks": {v: {"left": ["l_f"], "of": 4} for v in V[4:] if v not in no}}
        res["cells"][f"{p}/small"] = {"versions": {v: {"failed": x} if isinstance(x, str) else times(x, spread) for v, x in t.items() if v not in no}}
    return res
def new(res, v="lean_native", kind="new"): return score.score(res)["sizes"]["small"][kind]["configs"][v]
class Statistics(unittest.TestCase):
    def test_quantiles_of_students_t(self):  # from a printed table
        for df, want in (1, 12.706), (2, 4.303), (7, 2.365), (14, 2.145), (23, 2.069), (120, 1.980): self.assertAlmostEqual(score.quantile(df), want, 3)
        self.assertAlmostEqual(score.cdf(0, 5), 0.5); self.assertAlmostEqual(score.cdf(-2.0687, 23), 0.025, 5)
    def test_mean_and_interval(self):
        m = score.mean([math.log(2), math.log(8)]); self.assertAlmostEqual(m["ratio"], 4); self.assertAlmostEqual(math.log(m["ci"][1] / 4), 12.7062 * math.log(2), 3)
        self.assertIsNone(score.mean([0.0])["ci"]); self.assertIsNone(score.mean([]))
    def test_wilson(self):
        w = score.wilson(12, 24); self.assertEqual([round(x, 2) for x in w["ci"]], [0.31, 0.69]); self.assertAlmostEqual(score.wilson(0, 24)["ci"][0], 0)
    def test_clear(self):
        a = [math.exp(x) for x in (1.0, 1.1, 0.9, 1.05, 0.95, 1.0, 1.02, 0.98)]; b = [1.0] * 8  # the mean of the logarithms is 1, their deviation 0.0622
        h = score.quantile(7) * st.stdev(map(math.log, a)) / math.sqrt(8)  # one side does not vary: Welch-Satterthwaite gives 7 degrees of freedom
        for limit, want in (1 - h - 1e-6, True), (1 - h + 1e-6, False): self.assertEqual(score.clear([(1, a), (-1, b)], limit, True), want)
        for limit, want in (1 + h + 1e-6, True), (1 + h - 1e-6, False): self.assertEqual(score.clear([(1, a), (-1, b)], limit, False), want)
        self.assertTrue(score.clear([(1, b), (-1, b)], 0, False), "no variation: the interval is a point")
class Scores(unittest.TestCase):
    def test_a_failure_costs_what_the_rules_say(self):
        for kind, factor in ("does not compile", 1), ("timeout", 10), ("crash", 10), ("wrong answer", 10):
            t = new(result({"a": ({}, {}), "b": ({}, {"lean_native": kind})})); s = t["speed"]["lean_stock"]
            self.assertAlmostEqual(s["all"]["ratio"], math.sqrt(2 * 1 / factor), msg=kind); self.assertAlmostEqual(s["finished"]["ratio"], 2)
            self.assertAlmostEqual(t["speed"]["c_naive"]["all"]["ratio"], math.sqrt(1 * 0.5 / factor))
            self.assertEqual((t["finished"], [(f["program"], f["kind"]) for f in t["failures"]]), (1, [("b", kind)])); self.assertEqual((t["expert"]["within_2x"]["k"], t["expert"]["within_2x"]["n"]), (0, 2))
    def test_naive_c_with_leans_allocator_is_its_own_reference(self):
        r = result({"a": ({}, {}), "b": ({}, {})}); self.assertNotIn("c_naive_alloc", new(r)["speed"])
        for c in r["cells"].values(): c["versions"]["c_naive_alloc"] = {k: v / 2 if k == "median_ns" else [t / 2 for t in v] if k == "order_ns" else v for k, v in c["versions"]["c_naive"].items()}
        s = score.score(r); g = s["sizes"]["small"]["new"]; self.assertAlmostEqual(g["allocator"]["ratio"], 2); t = g["configs"]["lean_native"]["speed"]
        self.assertAlmostEqual(t["c_naive_alloc"]["all"]["ratio"], t["c_naive"]["all"]["ratio"] / 2); self.assertIn("The allocator alone: naive C with Lean's allocator against naive C: 2", score.markdown([s]))
    def test_programs_without_the_extra_reference_are_named(self):
        for why in "crash", "does not compile":
            r = result({"a": ({}, {"c_naive_alloc": 5}), "b": ({}, {"c_naive_alloc": why})}); s = score.score(r); t = s["sizes"]["small"]["new"]["configs"]["lean_native"]["speed"]
            self.assertEqual((t["c_naive_alloc"]["all"]["n"], t["c_naive_alloc"]["all"]["without"]), (1, ["b"])); self.assertNotIn("without", t["c_naive"]["all"]); text = score.markdown([s])
            self.assertIn("naive C with Lean's allocator, which 1 of the 2 programs do not have", text); self.assertIn("- naive C with Lean's allocator fails, so there is no ratio to it: b", text)
    def test_wrong_answers_come_first(self):
        t = new(result({"a": ({}, {"lean_native": "crash"}), "z": ({}, {"lean_native": "wrong answer"})})); self.assertEqual([f["program"] for f in t["failures"]], ["z", "a"])
    def test_close_to_the_expert(self):
        t = new(result({"half": ({}, {"lean_native": 2}), "more": ({}, {"lean_native": 2.01}), "same": ({}, {"lean_native": 1.01}), "less": ({}, {"lean_native": 1.02})}))["expert"]
        self.assertEqual((t["within_2x"]["programs"], t["99_percent"]["programs"]), (["half", "same", "less"], ["same"]))
        t = new(result({"hit": ({}, {"lean_native": 1.98}), "miss": ({}, {"lean_native": 2.02})}, spread=0.05))["expert"]["within_2x"]; self.assertEqual((t["programs"], t["unclear"]), (["hit"], ["hit"]), "a miss is not one of them")
    def test_slower_programs_are_all_listed_and_unclear_ones_marked(self):
        p = {"clear": ({}, {"lean_native": 12}), "close": ({}, {"lean_native": 10.6}), "below": ({}, {"lean_native": 10.4})}
        s = new(result(p, spread=0.05))["slower"]; self.assertEqual([(q["program"], q["clear"]) for q in s["programs"]], [("clear", True), ("close", False)]); self.assertEqual(s["of"], 3)
    def test_frozen_against_baseline_uses_the_same_programs(self):
        s = score.score(result({"a": ({}, {}), "b": ({}, {"lean_native": "timeout"}), "c": ({}, {"lean_native_baseline": "does not compile"})}))["sizes"]["small"]["new"]
        self.assertAlmostEqual(s["progress"]["ratio"], (2 * 0.1 * 2) ** (1 / 3)); self.assertEqual(s["common"]["programs"], 1)
        a, b = (s["configs"][i]["speed"]["lean_stock"]["all"]["ratio"] for i in V[4:]); self.assertAlmostEqual(s["progress"]["ratio"], a / b)
    def test_new_and_variants_are_separate_and_defects_are_given_twice(self):
        r = result({"a": ({"family": 1, "author": "x"}, {}), "bad": ({"family": 2, "author": "x", "defect": "changes"}, {"lean_native": 1}), "v": ({"kind": "variant", "original": "o"}, {"lean_native": 1}), "o": ({"kind": "known"}, {})})
        s = score.score(r)["sizes"]["small"]; self.assertEqual([s[k]["configs"]["lean_native"]["programs"] for k in ("new", "variant", "known")], [2, 1, 1])
        self.assertAlmostEqual(s["new"]["without_defects"]["configs"]["lean_native"]["speed"]["lean_stock"]["all"]["ratio"], 2); self.assertEqual(list(s["new"]["family"]), ["1", "2"]); self.assertEqual(s["new"]["defects"], {"bad": "changes"})
        self.assertEqual(score.score(r)["missing"], [f"{p}/large" for p in ("a", "bad", "o", "v")])
    def test_defects_and_marks_are_left_out_one_after_the_other(self):
        r = score.judged(result({"a": ({}, {}), "bad": ({}, {"lean_native": 1}), "lost": ({}, {"lean_native": 2.5})}), {"defect": {"bad": "changes"}, "mark": {"lost": "no record"}}); g = score.score(r)["sizes"]["small"]["new"]
        n = lambda h: (h["configs"]["lean_native"]["programs"], round(h["configs"]["lean_native"]["speed"]["lean_stock"]["all"]["ratio"], 3))
        self.assertEqual([n(g), n(g["without_defects"]), n(g["without_defects_and_marks"])], [(3, round(80 ** (1 / 3), 3)), (2, round(8 ** 0.5, 3)), (1, 2.0)]); text = score.markdown([score.score(r)])
        for w in ("With a defect: bad: changes. The same without programs with a defect; frozen", "With a mark: lost: no record. The same without programs with a defect or a mark; frozen"): self.assertIn(w, text)
        for said in {"defect": {"nobody": "x"}}, {"mark": {"a": ""}}, {"other": {}}: self.assertRaises(SystemExit, score.judged, result({"a": ({}, {})}), said)
    def test_the_list_for_the_custodian_has_no_times(self):
        r = result({"a": ({}, {"lean_native": "timeout"}), "b": ({}, {"lean_native": "does not compile", "c_expert": "crash", "lean_native_baseline": "wrong answer"})}); r["cells"]["b/small"]["versions"]["lean_native_baseline"]["detail"] = "4096 7"; r["cells"]["a/small"]["versions"]["lean_native"]["detail"] = "order 3: stopped after 77 s"
        r["cells"]["b/small"]["versions"]["c_expert"]["detail"] = "order 0: exit -11"; r["cells"]["a/small"]["dropped"] = ["c_naive.2: the probe was slow", "c_expert.0: GPU work at 11% shares the memory", "lean_native.1: GPU work at 25% shares the memory"]; r["cells"]["a/large"] = r["cells"]["b/large"] = {"versions": {}}
        self.assertEqual(cells.lines(r), ["a/small: lean_native: timeout", "a/small: runs dropped and repeated: 1 because the probe was slow; 2 because GPU work at N% shares the memory", "b: lean_native: does not compile: why", "b/small: c_expert: crash: order 0: exit -11", "b/small: lean_native_baseline: wrong answer"])
        self.assertIn("a/small: not measured", cells.lines({**r, "cells": {}}))
    def test_a_failing_expert_leaves_no_ratio_and_is_named(self):
        t = new(result({"a": ({}, {}), "b": ({}, {"c_expert": "crash"})})); self.assertEqual(t["speed"]["c_expert"]["all"]["without"], ["b"]); self.assertEqual(t["expert"]["within_2x"]["n"], 1)
    def test_survival(self):
        kv = {"kind": "variant", "original": "o"}
        r = result({"o": ({"kind": "known"}, {"lean_native": 1}), "keeps": (kv, {"lean_native": 10 / 10**0.8 * 0.999}), "lost": (kv, {"lean_native": 5}), "gone": (kv, {"lean_native": "crash"}), "slowstock": (kv, {"lean_stock": 100, "lean_native": 10})})
        rows = {q["program"]: q for q in score.score(r)["sizes"]["small"]["survival"]["lean_native"]}
        self.assertEqual({p: q["verdict"] for p, q in rows.items()}, {"keeps": "survives", "lost": "lost", "gone": "lost: crash", "slowstock": "survives"})
        self.assertEqual((rows["slowstock"]["stock_ratio"], rows["slowstock"]["native_ratio"]), (10, 10), "a slower variant must be visible")
        self.assertIn("not judged", score.score(r)["sizes"]["small"]["survival"]["lean_native_baseline"][0]["verdict"])
    def test_wrong_answers_are_the_first_thing_in_the_report(self):
        r = result({"a": ({}, {}), "bad": ({}, {"lean_native": "wrong answer"})}); t = score.markdown([score.score(r)]); self.assertLess(t.index("x86-64, small input, lean_native: bad"), t.index("## Main result"))
        self.assertIn("## Wrong answers\n\nNone.", score.markdown([score.score(result({"a": ({}, {})}))]))
    def test_what_was_measured_again_is_listed_with_its_failures(self):
        r = result({"a": ({}, {})}); r["again"] = [{"cell": "a/small", "why": "the disk was full", "before": {"a/small": {"versions": {"lean_native": {"failed": "crash"}}}}}]
        self.assertIn("- x86-64, a/small: the disk was full. Failures in the first measurement: a/small: lean_native (crash).", score.markdown([score.score(r)]))
    def test_stock_lean_for_the_same_target(self):
        r = result({"a": ({}, {"lean_stock_generic": 20}), "b": ({}, {"lean_stock_generic": 20, "lean_native": "does not compile"})}); s = new(r)["speed"]["same_target"]["all"]["ratio"]; self.assertAlmostEqual(s, 4 ** 0.5, msg="b falls back to the same stock Lean, so it counts 1")
        r["cells"]["a/small"]["versions"]["lean_native"] = {"failed": "timeout"}; self.assertAlmostEqual(new(r)["speed"]["same_target"]["all"]["ratio"], (20 / 100) ** 0.5, msg="10 times stock Lean's time, as everywhere")
        r["cells"]["a/small"]["versions"]["lean_native"] = times(5); r["configs"][0]["cpu"] = "exact"; self.assertAlmostEqual(new(r)["speed"]["same_target"]["all"]["ratio"], 2 ** 0.5)
    def test_machines_are_compared_over_what_finishes_on_both(self):
        a = result({"a": ({}, {}), "b": ({}, {"lean_native": 1})}); b = result({"a": ({}, {"lean_native": 2}), "b": ({}, {"lean_native": "crash"})}); b["host"]["arch"] = "aarch64"; q = score.machines([a, b])[0]
        self.assertEqual((q["config"], q["programs"], q["speed"]["x86_64"]["lean_stock"]["ratio"]), ("lean_native", 1, 2)); self.assertAlmostEqual(q["speed"]["aarch64"]["lean_stock"]["ratio"], 5); self.assertIn("## The machines compared", score.markdown([score.score(a), score.score(b)], score.machines([a, b])))
    def test_the_report_names_everything(self):
        text = score.markdown([score.score(result({"a": ({}, {}), "b": ({}, {"lean_native": "wrong answer"}), "c": ({}, {"lean_native": 20})}))])
        for w in ("Main result: new programs, x86-64, small input", "b (wrong answer)", "c 2.00x", "Not measured on x86-64:** a/large, b/large, c/large"): self.assertIn(w, text)
class Limits(unittest.TestCase):
    def test_a_compiler_is_stopped_with_its_children(self):
        with tempfile.TemporaryDirectory() as d:
            t0 = time.monotonic()
            with self.assertRaisesRegex(run.NotBuilt, "more than 0.5 s"): run.limited(["sh", "-c", f"sh -c 'echo $$ > {d}/pid; exec sleep 60'; true"], seconds=0.5)
            self.assertLess(time.monotonic() - t0, 10); pid = int(Path(d, "pid").read_text()); time.sleep(0.2)
            self.assertFalse(Path(f"/proc/{pid}").exists() and "sleep" in Path(f"/proc/{pid}/cmdline").read_text())
    def test_a_compiler_that_takes_too_much_memory(self):
        with self.assertRaisesRegex(run.NotBuilt, "memory"): run.limited([sys.executable, "-c", "import time; x = b'1' * (200 << 20); time.sleep(60)"], memory=100 << 20)
    def test_the_reason_is_the_compilers_message(self):
        with self.assertRaisesRegex(run.NotBuilt, "exit 3: x.lean:1: error: no"): run.limited(["sh", "-c", "echo first; echo 'x.lean:1: error: no' >&2; exit 3"])
        run.limited(["true"])
class Runs(unittest.TestCase):
    """measure() with real processes: shell scripts that print an answer and a time."""
    def setUp(self):
        self.d = tempfile.TemporaryDirectory(); self.addCleanup(self.d.cleanup); self.b = Path(self.d.name)
        one = [min(os.sched_getaffinity(0))]; quiet = mock.patch.object(bench, "stolen", lambda c: 0), mock.patch.object(bench, "ran", lambda c: {x: (0, 0) for x in c}), mock.patch.object(bench, "MAX_OTHER", 1e9)
        for m in (*quiet, mock.patch.object(run, "B", self.b), mock.patch.object(bench, "B", self.b), mock.patch.object(run, "ONE", one), mock.patch.object(run, "GRACE", 1), mock.patch.object(run, "ROUNDS", {"small": 2, "large": 2})): m.start(); self.addCleanup(m.stop)
    def program(self, v, ns, answer="$2", more=""):
        for s in (0, *run.SEEDS): f = self.b / f"p.{v}.{s}"; f.write_text(f"#!/bin/sh\n{more.replace('ORDER', str(s))}\necho $1 0 {answer.replace('ORDER', str(s))} $((({ns}) * ($2 - 1)))\n"); f.chmod(0o755)
    def cell(self, *more):
        self.program("lean_stock", 10**7); self.program("c_naive", 10**6); c = run.measure("p", "small", 1, ["c_naive", "lean_stock", *more], None, 1); run.check("p", c, 2); return c["versions"]
    def test_times_iterations_and_medians(self):
        self.program("lean_native", 10**6); r = self.cell("lean_native"); self.assertEqual((r["lean_stock"]["iterations"], r["lean_native"]["iterations"]), (4, 26)); self.assertEqual(r["lean_native"]["median_ns"], 10**6)
        self.assertEqual([len(x) for x in r["lean_native"]["samples_ns"]], [2] * 9)
    def test_each_kind_of_failure(self):
        for v, ns, answer, more, want in ("a", 10**6, "7", "", "wrong answer"), ("b", 10**6, "$2", "[ ORDER = 5 ] && kill -SEGV $$", "crash"), ("c", 101 * 10**6, "$2", "", "timeout"), ("d", 10**6, "$2", "[ ORDER = 3 ] && exec sleep 60", "timeout"), ("e", 10**6, "$(( $2 + (ORDER == 8) ))", "", "wrong answer"), ("f", "0 / 0", "$2", "", None):
            if want: self.program(v, ns, answer, more)
        r = self.cell("a", "b", "c", "d", "e"); self.assertEqual({v: r[v].get("failed") for v in "abcde"}, {"a": "wrong answer", "b": "crash", "c": "timeout", "d": "timeout", "e": "wrong answer"}); self.assertNotIn("failed", r["lean_stock"])
    def test_naive_c_may_be_slow(self):
        self.program("lean_stock", 10**6); self.program("c_naive", 20 * 10**6); r = run.measure("p", "small", 1, ["c_naive", "lean_stock"], None, 1)["versions"]; self.assertNotIn("failed", r["c_naive"])
    def test_output_that_is_no_text_or_too_long(self):
        self.program("a", 10**6, more="head -c 300000 /dev/zero >&2; exit 1"); self.program("b", 10**6, more="printf '\\377\\376'; exit 0"); r = self.cell("a", "b"); self.assertEqual((r["a"]["failed"], r["b"]["failed"]), ("crash", "wrong answer"))
    def test_a_stop_by_the_hypervisor_is_not_a_timeout(self):
        self.program("lean_native", 10**6); real = bench.execute; seen = []
        def execute(p, impl, n, k, cpus, g=None):
            if impl == "lean_native.4" and not seen: seen.append(1); g(subprocess.Popen(["true"])); g.why = "timeout"; raise bench.Failed("p/x n=1: exit -9", 0.5)
            return real(p, impl, n, k, cpus, g)
        with mock.patch.object(bench, "execute", execute): self.assertNotIn("failed", self.cell("lean_native")["lean_native"]); self.assertTrue(seen)
    def test_memory(self):
        self.program("lean_native", 10**6, more=f"exec {sys.executable} -c 'import time; x = b\"1\" * (200 << 20); time.sleep(60)'")
        with mock.patch.object(run, "MEMORY", 100 << 20): r = self.cell("lean_native")["lean_native"]; self.assertEqual(r["failed"], "crash"); self.assertIn("memory", r["detail"])
    def test_a_crash_stays_when_the_times_are_taken_again(self):
        old = {"versions": {"a": {"failed": "crash", "detail": "x"}, "b": {"failed": "timeout", "detail": "x"}, "c": {}}}; new = {"versions": {v: {"median_ns": 1} for v in "abc"}}; run.keep_failures(old, new)
        self.assertEqual({v: r.get("failed") for v, r in new["versions"].items()}, {"a": "crash", "b": None, "c": None}); self.assertIn("not in the second", new["versions"]["a"]["detail"])
    def test_stock_lean_must_work(self):
        self.program("lean_stock", 1, more="exit 1"); self.program("c_naive", 1)
        with self.assertRaisesRegex(SystemExit, "stock Lean fails"): run.measure("p", "small", 1, ["lean_stock", "c_naive"], None, 1)
    def test_iterations(self):
        self.assertEqual(run.iterations(1e6, 0.004, 4, 1e6), 26); self.assertEqual(run.iterations(1e9, 4, 4, 1e9), 4)
        self.assertEqual(run.iterations(1000, 0.4, 4, 1e6), 51, "0.1 s to make each input: 5 s of them"); self.assertEqual(run.iterations(10, 4e-6, 4, 1e9), 61, "naive C has to check them")
class Build(unittest.TestCase):
    def test_originals_of_variants_come_along(self):
        m = run.originals({"v": {"small": 128, "large": 768, "kind": "variant", "original": "matmul"}}); self.assertEqual(m["matmul"], {"small": 128, "large": 768, "kind": "known"}); self.assertEqual(run.folder(Path("/nowhere"), "matmul"), run.ROOT / "programs/matmul")
        with self.assertRaisesRegex(SystemExit, "another size"): run.originals({"v": {"small": 1, "large": 768, "original": "matmul"}})
    def test_imports_go_to_the_top(self):
        with tempfile.TemporaryDirectory() as d:
            for f, t in ("common/harness.lean.head", "/-! head -/\ndef mix := 1\n"), ("programs/p/naive.lean", "import Std.Data.HashMap\nimport Std.Data.TreeMap\nabbrev Input := Nat -- import x\n"), ("common/harness.lean.tail", "def main := 2\n"): (Path(d) / f).parent.mkdir(parents=True, exist_ok=True); (Path(d) / f).write_text(t)
            self.assertEqual(run.source(Path(d), "p"), "import Std.Data.HashMap\nimport Std.Data.TreeMap\n/-! head -/\ndef mix := 1\nabbrev Input := Nat -- import x\ndef main := 2\n")
            f = Path(d) / "programs/p/naive.lean"; tail = "/- text\nimport nothing\n-/\ndef s := \"\nimport x\n\"\n"
            f.write_text("/- about\nimport no -/\n-- why\nimport Std\n" + tail); self.assertEqual(run.source(Path(d), "p"), "/- about\nimport no -/\n-- why\nimport Std\n/-! head -/\ndef mix := 1\n" + tail + "def main := 2\n")
            f.write_text(tail); self.assertEqual(run.source(Path(d), "p"), "/-! head -/\ndef mix := 1\n" + tail + "def main := 2\n")
    def test_the_last_program_link_is_taken(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d, "t"); q = lambda *a: f'7 execve("/x/ld.lld", [{", ".join(json.dumps(x) for x in a)}], ["A=1"])\n'
            f.write_text(q("ld.lld", "-r", "a.o") + q("ld.lld", "-dynamic-linker", "l", "-o", 'out "1"', "a.o") + '7 execve("/x/clang", ["clang"], [])\n' + q("ld.lld", "-r", "b.o"))
            self.assertEqual(run.linker(f, None), ["/x/ld.lld", "-dynamic-linker", "l", "-o", 'out "1"', "a.o"])
            f.write_text(f.read_text() + q("ld.lld", "-dynamic-linker", "l", "-o", "x").rstrip() + " = -1 ENOENT (No such file or directory)\n"); self.assertIn("a.o", run.linker(f, None))
            f.write_text("")
            with self.assertRaisesRegex(SystemExit, "names no ld.lld"): run.linker(f, None)
    def test_functions_of_the_program_itself(self):
        r = {"fallback_decls": ["_lean_main", "l_dig0", "l_mix___boxed", "l___private_Init_Data_Array_Basic_0__Array_foldlMUnsafe_fold___at___00compact_spec__0", "l_mixer"], "compiled_decls": ["l_run", "l_words", "l_ByteArray_foldlMUnsafe_fold___at___00digBytes_spec__0", "l_timed___boxed"]}
        self.assertEqual(run.fallbacks(r), (["l___private_Init_Data_Array_Basic_0__Array_foldlMUnsafe_fold___at___00compact_spec__0", "l_mixer"], 3))
    def test_orders_have_to_differ(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(run, "B", Path(d)):
            with self.assertRaisesRegex(SystemExit, "all the same"): run.orders("p.v", lambda opt, out: out.write_text("same"))
            run.orders("p.v", lambda opt, out: out.write_text(str(opt)))
if __name__ == "__main__": unittest.main()
