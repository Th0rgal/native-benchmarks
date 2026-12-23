"""Tests of the acceptance gate with fake programs and made-up results; needs no compiler. Usage: python3 tests/test_accept.py"""
import argparse, json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "runner"))
import accept, bench, host, suite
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
        self.assertEqual(v(cell([1000.0] * 3, [1000.0] * 3)), "UNDECIDED")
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
        self.assertEqual([accept.kind(x, d) for x in (main, main + "-dirty", branch)], ["production", "prototype", "prototype"])
        with self.assertRaises(SystemExit): accept.kind("0" * 40, d)
class Judge(unittest.TestCase):
    def setUp(self):
        """Judge as on a machine with enough cores, and start from a result that is accepted: otherwise a refusal shows nothing."""
        if suite.X86: self.addCleanup(setattr, accept, "FAST", accept.FAST); accept.FAST = list(range(1, 9))
        self.assertTrue(self.judged("production"))
    def judged(self, kind, change=lambda cells: None, **file):
        size = accept.wanted_cells()
        cells = [{"program": p, "cell": c, "n": size[p, c][0], "threads": size[p, c][1], "complete": True, "digest": "7", "probe_max_ns": 1000, "results": {i: {"samples_ns": [1000.0] * 11} for i in (e, l)}} for p, c, e, l in suite.applicable()]; change(cells)
        r = {"versions": {"lean-native": "x"}, "host": {"machine": accept.MACHINE}, "target_cpu": "default", "suite": "abc", "date": "2026-01-01", "rounds": 11, "probe": {"best_ns": {"1": 1000}}, "gpu_opened": [f"{p}/{c}" for p, c, _, l in suite.applicable() if l.endswith("_gpu")],
             "binaries": {f"{p}/{i.removesuffix('_gpu')}": "h" for p, _, e, l in suite.applicable() for i in (e, l)}, "cells": cells, **file}
        with tempfile.NamedTemporaryFile("w", suffix=".json") as f:
            json.dump({k: v for k, v in r.items() if v is not None}, f); f.flush()
            old, accept.kind = accept.kind, lambda *a: kind
            try: return accept.judge(f.name, "")
            finally: accept.kind = old
    def test_accepted_means_every_case_and_production(self):
        self.assertTrue(self.judged("production")); self.assertFalse(self.judged("prototype"))
        self.assertFalse(self.judged("production", lambda c: c.pop())); self.assertFalse(self.judged("production", lambda c: c[3].update(complete=False)))
    def test_incomplete_evidence_is_never_accepted(self):
        for file in ({"target_cpu": None}, {"target_cpu": "native"}, {"suite": "abc-dirty"}, {"suite": None}, {"binaries": None}, {"rounds": 12},
                     {"rounds": 5, "cells": [{"program": p, "cell": c, "complete": True, "digest": "7", "probe_max_ns": 1000, "results": {i: {"samples_ns": [1000.0] * 5} for i in (e, l)}} for p, c, e, l in suite.applicable()]}):
            with self.subTest(file=list(file.items())[0]): self.assertFalse(self.judged("production", **file))
        for change in (dict(n=1), dict(threads=99)):
            with self.subTest(cell=change): self.assertFalse(self.judged("production", lambda c: c[2].update(change)))
        if suite.GPU: self.assertFalse(self.judged("production", gpu_opened=None)); self.assertFalse(self.judged("production", gpu_opened=["chacha20/large-gpu"]))
        for name, change in {"answer": lambda c: c[0].pop("digest"), "samples": lambda c: [x["samples_ns"].pop() for x in c[0]["results"].values()], "a version": lambda c: c[0]["results"].popitem()}.items():
            with self.subTest(missing=name): self.assertFalse(self.judged("production", change))
    def test_on_x86_the_probe_is_evidence_too(self):
        old, accept.MACHINE = accept.MACHINE, host.LEAN_CI; results, accept.RESULTS = accept.RESULTS, "results/results.json"; fast, accept.FAST = accept.FAST, [1, 2, 3, 4, 5, 6, 7, 8]
        try:
            self.assertTrue(self.judged("production")); self.assertFalse(self.judged("production", probe=None)); self.assertFalse(self.judged("production", lambda c: c[0].pop("probe_max_ns")))
            accept.FAST = [1, 2, 3]; self.assertFalse(self.judged("production"), "a small VM")
        finally: accept.FAST = fast; accept.MACHINE, accept.RESULTS = old, results
    def test_another_machine_is_not_accepted(self): self.assertFalse(self.judged("production", host={"machine": "other x86_64 machine"}))
class Resume(unittest.TestCase):
    def test_a_file_of_another_build_is_refused(self):
        d = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, d); (d / "build").mkdir(); old, accept.ROOT = accept.ROOT, d
        info = {"versions": {"lean-native": "a"}, "binaries": {"matmul/c_expert": "1"}, "target_cpu": "default"}
        (d / "build/build.json").write_text(json.dumps(info)); (d / "r.json").write_text(json.dumps({**info, "binaries": {"matmul/c_expert": "2"}, "cells": []}))
        try:
            with self.assertRaisesRegex(SystemExit, "binaries differ"): accept.run(argparse.Namespace(out="r.json", resume=True, programs=["matmul"], rounds=11, all=False), "")
        finally: accept.ROOT = old
class Probe(unittest.TestCase):
    def setUp(self): self.d = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, self.d); self.b, bench.B = bench.B, self.d
    def tearDown(self): bench.B = self.b
    def probe(self, body, native="lean_native"):
        f = self.d / "matmul.lean_native"; f.write_text("#!/bin/sh\n" + body + "\n"); f.chmod(0o755)
        return accept.probe("matmul", "large-gpu", 5, [min(os.sched_getaffinity(0))], native)
    def test_answers_crashes_and_timeouts(self):
        old, accept.LIMIT = accept.LIMIT, 0.5
        try: self.assertIsNone(self.probe("echo 1")); self.assertIn("exit 3: boom", self.probe("echo boom >&2; exit 3")); self.assertIn("no answer within 0.5 s", self.probe("exec sleep 5"))
        finally: accept.LIMIT = old
    def test_a_gpu_version_that_runs_on_the_cpu_fails(self):
        self.assertIn("ran on the CPU", self.probe("sleep 0.1", "lean_native_gpu"))
        g = self.d / "nvidia-uvm"; g.touch(); self.assertIsNone(self.probe(f"exec 7< {g}; sleep 0.2", "lean_native_gpu"))
if __name__ == "__main__": unittest.main()
