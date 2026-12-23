"""Tests of the runner with fake programs; needs no compiler. Usage: python3 tests/test_runner.py"""
import hashlib, json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
CPU = min(os.sched_getaffinity(0))
SUITE = f"""X86 = True
FAST = [{CPU}]; RESULTS = "results/results.json"
PROGRAMS = {{"p": (5, 9, True)}}
def cells():
    yield "p", "small-1core", 5, FAST, [("c_naive", 8), ("rust", 8)]
    yield "p", "large-1core", 9, FAST, [("c_naive", 3), ("rust", 3)]
"""
class Runner(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, self.d)
        for f in ("bench.py", "compare.py", "pack.py"): (self.d / "runner").mkdir(exist_ok=True); shutil.copy(ROOT / "runner" / f, self.d / "runner")
        (self.d / "runner/suite.py").write_text(SUITE); (self.d / "build").mkdir()
        for i in ("c_naive", "rust"): self.program(i)
        self.exe("probe", "cat $(dirname $0)/probe.ns"); (self.d / "build/probe.ns").write_text("1000")
        self.record()
    def exe(self, name, body): f = self.d / "build" / name; f.write_text("#!/bin/sh\n" + body + "\n"); f.chmod(0o755)
    def program(self, i, digest=7, ns=1000): self.exe(f"p.{i}", f'echo "$(($1 * $2)) 0 {digest}$1$2 $((({ns} + $$ % 7) * ($2 - 1)))"')
    def record(self):
        self.info = {"versions": {"clang": "1"}, "commands": {}, "binaries": {f"p/{i}": hashlib.sha256((self.d / f"build/p.{i}").read_bytes()).hexdigest() for i in ("c_naive", "rust")}}
        (self.d / "build/build.json").write_text(json.dumps(self.info))
    def run_(self, tool, *a, ok=True, **env):
        r = subprocess.run([sys.executable, f"runner/{tool}.py", *a], cwd=self.d, capture_output=True, text=True, env={**os.environ, "MAX_OTHER_CORES": "999", "QUIET_WAIT": "0", **env}, timeout=300)
        self.assertEqual(r.returncode == 0, ok, r.stdout + r.stderr); return r.stdout + r.stderr
    def read(self, f="results/results.json"): return json.loads((self.d / f).read_text())
    def test_a_run_records_its_binaries_and_a_repeat_agrees(self):
        self.run_("bench", RETRIES="50"); r = self.read()
        self.assertEqual([c["complete"] for c in r["cells"]], [True, True]); self.assertEqual(r["binaries"], self.info["binaries"])
        self.assertEqual({len(v["samples_ns"]) for c in r["cells"] for v in c["results"].values()}, {11})
        self.run_("bench", "--out", "results/again.json", RETRIES="50"); self.run_("compare", "results/results.json", "results/again.json")
        self.run_("pack", "kept", "results/results.json", "results/again.json")
        subprocess.run("sha256sum -c --quiet SHA256SUMS && cat *.part-* | tar xJ", shell=True, check=True, cwd=self.d / "kept")
        self.assertEqual((self.d / "kept/build/p.rust").read_bytes(), (self.d / "build/p.rust").read_bytes())
        self.program("rust", ns=2000); self.assertIn("changed since", self.run_("bench", ok=False)); self.record()
        self.assertIn("binaries differ", self.run_("bench", "--resume", ok=False))
        self.assertIn("other binaries", self.run_("pack", "kept", "results/results.json", ok=False))
    def test_a_wrong_answer_stops_the_run(self):
        self.program("rust", digest=8); self.record(); self.assertIn("WRONG ANSWER p/rust", self.run_("bench", ok=False))
    def test_a_slow_probe_discards_the_run_and_an_incomplete_cell_fails(self):
        self.exe("probe", 'f=$(dirname $0)/n; n=$(cat $f 2>/dev/null || echo 0); echo $((n + 1)) > $f; [ $n -lt 20 ] && echo 1000 || echo 1500')
        out = self.run_("bench", "--cell", "small-1core", ok=False, RETRIES="1"); self.assertIn("INCOMPLETE: p/small-1core", out)
        c = self.read()["cells"][0]; self.assertFalse(c["complete"]); self.assertTrue(any("the probe was 50% slow" in d for d in c["dropped"]))
    def test_compare_finds_a_moved_median_and_a_different_answer(self):
        self.run_("bench", RETRIES="50"); r = self.read()
        r["cells"][0]["results"]["rust"]["median_ns"] *= 1.2; (self.d / "b.json").write_text(json.dumps(r)); self.assertIn("MOVED  20.0%  p/small-1core/rust", self.run_("compare", "results/results.json", "b.json", ok=False))
        r["cells"][1]["digest"] = "0"; (self.d / "b.json").write_text(json.dumps(r)); self.assertIn("ANSWER DIFFERS  p/large-1core", self.run_("compare", "results/results.json", "b.json", ok=False))
        r["host"]["cpu"] = "other"; (self.d / "b.json").write_text(json.dumps(r)); self.assertIn("different machines", self.run_("compare", "results/results.json", "b.json", ok=False))
if __name__ == "__main__": unittest.main()
