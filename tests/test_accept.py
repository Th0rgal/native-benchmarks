"""Tests of the acceptance gate with fake programs and made-up results; needs no compiler. Usage: python3 tests/test_accept.py"""
import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile, unittest, unittest.mock
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "runner"))
import accept, bench, host
def cell(native, expert=1000.0, n=11, **kw):
    f = lambda v: {"samples_ns": v if isinstance(v, list) else [v + i for i in range(n)]}
    return {"complete": True, "results": {"c_expert": f(expert), "lean_native": f(native)}, **kw}
v = lambda c: accept.verdict(c, "c_expert", "lean_native")[0]
class Verdict(unittest.TestCase):
    def test_the_bar_is_99_percent_of_throughput(self):
        self.assertEqual(v(cell(1000.0)), "PASS"); self.assertEqual(v(cell(500.0)), "PASS")
        self.assertEqual(v(cell(1009.0)), "PASS"); self.assertEqual(v(cell(1012.0)), "FAIL")
    def test_noise_is_undecided_not_a_pass(self):
        self.assertEqual(v(cell([900.0] * 7 + [1100.0] * 4, [1000.0] * 11)), "UNDECIDED")
        self.assertEqual(v(cell([1000.0] * 3, [1000.0] * 3)), "UNDECIDED"); self.assertEqual(accept.interval([0.5, 1.0, 1.0, 1.0, 1.0])[0], 1.0)
    def test_one_outlier_does_not_decide(self):
        self.assertEqual(v(cell([1000.0] * 10 + [9000.0], [1000.0] * 11)), "PASS"); self.assertEqual(v(cell([1100.0] * 10 + [10.0], [1000.0] * 11)), "FAIL")
    def test_missing_and_failed_cells_never_pass(self):
        self.assertEqual(v(cell(500.0) | {"complete": False}), "MISSING"); self.assertEqual(v({"complete": True, "results": {}}), "MISSING")
        self.assertEqual(v({"complete": False, "failed": "no answer within 60 s"}), "FAIL")
class Kind(unittest.TestCase):
    def test_only_clean_commits_of_main_are_production(self):
        d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, d)
        def git(*a): return subprocess.run(["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t", *a], check=True, capture_output=True, text=True).stdout.strip()
        git("init", "-q"); git("commit", "-q", "--allow-empty", "-m", "a"); main = git("rev-parse", "HEAD"); git("update-ref", "refs/remotes/origin/main", main)
        git("commit", "-q", "--allow-empty", "-m", "b"); branch = git("rev-parse", "HEAD")
        self.assertEqual([accept.kind(x, d) for x in (main, main + "-dirty", branch)], ["production", "prototype", "prototype"]); self.assertEqual(accept.kind(main, d, {"LEAN_NATIVE_E2": "1"}), "prototype")
        with self.assertRaises(SystemExit): accept.kind("0" * 40, d)
class Judge(unittest.TestCase):
    def setUp(self):
        """Start from results of both machines that are accepted: otherwise a refusal shows nothing."""
        for m in (host.SPARK, host.LEAN_CI): self.assertTrue(self.judged(machine=m))
    def judged(self, change=lambda cells: None, kind="production", machine=host.SPARK, **file):
        need = accept.required(machine)
        cells = [{"program": p, "cell": c, "n": n, "threads": t, "complete": True, "digest": "7", "probe_max_ns": 1000, "max_other_cores": 4.0, "results": {i: {"samples_ns": [1000.0] * 11} for i in (e, l)}} for (p, c), (e, l, n, t) in need.items()]; change(cells)
        r = {"versions": {"lean-native": "x"}, "host": {"machine": machine}, "target_cpu": "default", "suite": "abc", "date": "2026-01-01", "rounds": 11, "probe": {"limit": 1.1, "best_ns": {"1": 1000}}, "gpu_opened": [f"{p}/{c}" for p, c in need if c.endswith("-gpu")],
             "lean_native": {"sha256": "h", "switches": {}}, "binaries": {f"{p}/{i.removesuffix('_gpu')}": "h" for (p, _), (e, l, _, _) in need.items() for i in (e, l)}, "cells": cells, **file}
        with tempfile.NamedTemporaryFile("w", suffix=".json") as f:
            json.dump({k: v for k, v in r.items() if v is not None}, f); f.flush()
            old, accept.kind = accept.kind, lambda v, repo, switches=None: "prototype" if switches else kind
            try: return accept.judge(f.name, "")
            finally: accept.kind = old
    def test_accepted_means_every_case_and_production(self):
        self.assertFalse(self.judged(kind="prototype")); self.assertFalse(self.judged(lambda c: c.pop())); self.assertFalse(self.judged(lambda c: c[3].update(complete=False)))
    def test_a_file_is_judged_by_the_machine_it_names(self):
        self.assertEqual((len(accept.required(host.SPARK)), len(accept.required(host.LEAN_CI))), (44, 39))
        self.assertIn(("life", "large-8core"), accept.required(host.LEAN_CI)); self.assertIn(("life", "large-10core"), accept.required(host.SPARK))
    def test_incomplete_evidence_is_never_accepted(self):
        for file in ({"target_cpu": None}, {"target_cpu": "native"}, {"suite": "abc-dirty"}, {"suite": None}, {"binaries": None}, {"rounds": 12}, {"lean_native": None}, {"lean_native": {"sha256": "h"}}, {"lean_native": {"sha256": "h", "switches": {"LEAN_NATIVE_E2": "1"}}}, {"gpu_opened": None}, {"gpu_opened": ["chacha20/large-gpu"]}):
            with self.subTest(file=list(file.items())[0]): self.assertFalse(self.judged(**file))
        def ten_rounds(cells):
            for c in cells:
                for x in c["results"].values(): x["samples_ns"].pop()
        self.assertFalse(self.judged(ten_rounds, rounds=10))
        for change in (dict(n=1), dict(threads=99), dict(max_other_cores=100.0)):
            with self.subTest(cell=change): self.assertFalse(self.judged(lambda c: c[2].update(change)))
        for name, change in {"answer": lambda c: c[0].pop("digest"), "samples": lambda c: [x["samples_ns"].pop() for x in c[0]["results"].values()], "a version": lambda c: c[0]["results"].popitem(), "limit": lambda c: c[0].pop("max_other_cores")}.items():
            with self.subTest(missing=name): self.assertFalse(self.judged(change))
    def test_on_x86_a_quiet_probe_is_evidence_too(self):
        j = lambda *a, **k: self.judged(*a, machine=host.LEAN_CI, **k)
        for probe in (None, {"limit": 100.0, "best_ns": {"1": 1000}}, {"best_ns": {"1": 1000}}): self.assertFalse(j(probe=probe))
        self.assertFalse(j(lambda c: c[0].pop("probe_max_ns"))); self.assertFalse(j(lambda c: c[0].update(probe_max_ns=1101))); self.assertTrue(j(lambda c: c[0].update(probe_max_ns=1100)))
    def test_another_machine_is_not_accepted(self): self.assertFalse(self.judged(machine="other x86_64 machine")); self.assertFalse(self.judged(machine="other aarch64 machine"))
class Main(unittest.TestCase):
    def test_the_default_checkout_and_the_measured_file_do_not_depend_on_the_current_folder(self):
        for a in (unittest.mock.patch.object(sys, "argv", ["accept.py", "run", "--out", "x.json"]), unittest.mock.patch.dict(os.environ, {"LEAN_NATIVE_DIR": ""}), unittest.mock.patch.object(accept, "run")): a.start(); self.addCleanup(a.stop)
        with unittest.mock.patch.object(accept, "judge", return_value=True) as judge, self.assertRaises(SystemExit): accept.main()
        judge.assert_called_once_with(accept.ROOT / "x.json", str(accept.ROOT.parent / "lean-native"))
class Run(unittest.TestCase):
    """accept.run with a fake probe, and a fake bench.py that does what the test says."""
    def setUp(self):
        self.d = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, self.d); (self.d / "build").mkdir(); (self.d / "runner").mkdir()
        for o, k, v in ((accept, "ROOT", self.d), (bench, "B", self.d / "build"), (accept, "probe", self.probe), (bench, "suite_commit", lambda: "abc"), (host, "describe", lambda: {"machine": "m"}), (accept, "accept_cells", self.cells)): self.addCleanup(setattr, o, k, getattr(o, k)); setattr(o, k, v)
        self.probed = []; self.why = None; self.program("c_expert"); self.program("cuda"); self.program("lean_native"); self.record()
    def cells(self): yield "matmul", "small-1core", 96, [1], [("c_expert", 8), ("lean_native", 8)]; yield "matmul", "large-gpu", 2048, [1], [("cuda", 6), ("lean_native_gpu", 6)]
    def program(self, i, text="x"): (self.d / f"build/matmul.{i}").write_text(text)
    def record(self):
        self.info = {"versions": {"lean-native": "a"}, "target_cpu": "default", "lean_native": {"sha256": "h", "switches": {}}, "binaries": {f"matmul/{i}": hashlib.sha256((self.d / f"build/matmul.{i}").read_bytes()).hexdigest() for i in ("c_expert", "cuda", "lean_native")}}
        (self.d / "build/build.json").write_text(json.dumps(self.info))
    def probe(self, p, cell, *a): self.probed.append(cell); return self.why
    def bench(self, body="sys.exit(1)"):
        (self.d / "runner/bench.py").write_text(f"import json, sys\nfrom pathlib import Path\ncell = sys.argv[sys.argv.index('--cell') + 1]; o = Path({str(self.d / 'r.json')!r})\n{body}\n")
    GOOD = """r = json.loads(o.read_text()) if o.exists() else dict(json.loads((o.parent / 'build/build.json').read_text()), rounds=11, suite='abc', host={'machine': 'm'}, cells=[])
e, l = ('cuda', 'lean_native_gpu') if cell.endswith('gpu') else ('c_expert', 'lean_native')
r['cells'].append({'program': 'matmul', 'cell': cell, 'complete': True, 'results': {i: {'samples_ns': [1000.0] * 11} for i in (e, l)}}); o.write_text(json.dumps(r))"""
    def run_(self, rounds=11, resume=False): accept.run(argparse.Namespace(out="r.json", resume=resume, programs=["matmul"], rounds=rounds, all=True))
    def read(self): return json.loads((self.d / "r.json").read_text())
    def cell(self, i): return next((c for c in self.read()["cells"] if c["cell"] == i), None)
    def test_finished_cells_are_kept_and_not_measured_again(self):
        self.bench(self.GOOD); self.run_(); self.assertEqual(self.read()["gpu_opened"], ["matmul/large-gpu"]); self.probed.clear(); self.bench()
        self.run_(resume=True); self.assertEqual(self.probed, [])
    def test_a_file_of_another_build_or_run_is_refused(self):
        self.bench(self.GOOD); self.run_()
        with self.assertRaisesRegex(SystemExit, "rounds differ"): self.run_(rounds=31, resume=True)
        self.program("lean_native", "swapped")
        with self.assertRaisesRegex(SystemExit, "changed since"): self.run_(resume=True)
        self.record()
        with self.assertRaisesRegex(SystemExit, "binaries differ"): self.run_(resume=True)
    def test_a_gpu_cell_that_was_not_seen_on_the_gpu_is_measured_again(self):
        self.bench(self.GOOD); self.run_(); r = self.read(); del r["gpu_opened"]; (self.d / "r.json").write_text(json.dumps(r)); self.bench()
        with self.assertRaisesRegex(SystemExit, "large-gpu: the benchmark stopped"): self.run_(resume=True)
        self.assertIsNone(self.cell("large-gpu")); self.assertEqual(self.read()["gpu_opened"], [])
    def test_a_stopped_benchmark_is_not_hidden_by_an_unfinished_cell(self):
        self.bench(self.GOOD); self.run_(); r = self.read(); r["cells"][0]["complete"] = False; (self.d / "r.json").write_text(json.dumps(r)); self.bench("sys.exit('WRONG ANSWER')")
        with self.assertRaisesRegex(SystemExit, "small-1core: the benchmark stopped with exit code 1"): self.run_(resume=True)
    def test_a_failure_is_in_the_file_at_once(self):
        self.bench(self.GOOD); self.run_(); r = self.read(); r["gpu_opened"] = []; (self.d / "r.json").write_text(json.dumps(r)); self.why = "ran on the CPU"; self.run_(resume=True)
        self.assertEqual(self.cell("large-gpu")["failed"], "ran on the CPU"); self.assertTrue(self.cell("small-1core")["complete"])
class Probe(unittest.TestCase):
    def setUp(self): self.d = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, self.d); self.b, bench.B = bench.B, self.d
    def tearDown(self): bench.B = self.b
    def probe(self, body, native="lean_native"):
        bench.answer.cache_clear()
        for i, b in (("c_expert", "echo 5 2 7 100 100"), ("lean_native", body)): f = self.d / f"matmul.{i}"; f.write_text("#!/bin/sh\n" + b + "\n"); f.chmod(0o755)
        return accept.probe("matmul", "large-gpu", 5, [min(os.sched_getaffinity(0))], native)
    def test_answers_crashes_and_timeouts(self):
        old, accept.LIMIT = accept.LIMIT, 0.5
        try: self.assertIsNone(self.probe("echo 5 2 7 9 9")); self.assertIn("exit 3: boom", self.probe("echo boom >&2; exit 3")); self.assertIn("no answer within 0.5 s", self.probe("exec sleep 5"))
        finally: accept.LIMIT = old
    def test_a_wrong_answer_stops_everything(self):
        for i in ("lean_native", "lean_native_gpu"):
            with self.assertRaisesRegex(SystemExit, f"WRONG ANSWER matmul/{i} n=5"): self.probe("echo 5 2 8 9 9", i)
    def test_a_gpu_version_that_runs_on_the_cpu_fails(self):
        self.assertIn("ran on the CPU", self.probe("sleep 0.1; echo 5 2 7 9 9", "lean_native_gpu"))
        g = self.d / "nvidia-uvm"; g.touch(); self.assertIsNone(self.probe(f"exec 7< {g}; sleep 0.2; echo 5 2 7 9 9", "lean_native_gpu"))
if __name__ == "__main__": unittest.main()
