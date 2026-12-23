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
class Only(unittest.TestCase):
    """The real suite.py, restricted with ONLY."""
    def cells(self, only):
        code = "import platform; platform.machine = lambda: 'x86_64'; import suite; suite.FAST or suite.FAST.append(0); print([(p, c, [i for i, _ in v]) for p, c, _, _, v in suite.cells()])"
        r = subprocess.run([sys.executable, "-c", code], cwd=ROOT / "runner", capture_output=True, text=True, env={**os.environ, "ONLY": only, "NO_RATTLE": "0", "PYTHONDONTWRITEBYTECODE": "1"})
        return eval(r.stdout) if r.returncode == 0 else r.stderr
    def test_only_keeps_these_versions_where_a_reference_answer_exists(self):
        full, some = self.cells(""), self.cells("c_naive,rust,rattle"); self.assertEqual(len(full), 39)
        small = [c for c in some if c[1] == "small-1core"]; self.assertEqual(len(small), 13); self.assertEqual({tuple(c[2]) for c in some}, {("c_naive", "rust", "rattle")})
        self.assertEqual({c[0] for c in some if c[1] == "large-1core"}, {"pipeline", "chacha20", "life", "compaction", "crc32c", "expr_trees"})
        self.assertIn("ONLY needs c_naive", self.cells("rust"))
    def test_check_all_checks_only_these_versions_and_finds_a_wrong_answer(self):
        d = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, d); (d / "tests").mkdir(); shutil.copy(ROOT / "tests/check_all.sh", d / "tests"); (d / "build").mkdir()
        programs = "divisor_sum walsh_hadamard max_subarray pipeline chacha20 matmul life histogram compaction lower_bound crc32c nqueens expr_trees".split()
        def exe(name, body): f = d / "build" / name; f.write_text("#!/bin/sh\n" + body + "\n"); f.chmod(0o755)
        for p in programs: exe(f"{p}.c_naive", "echo $1 0 $1 5"); exe(f"{p}.rust", "echo $1 0 $1 9")
        def check(**env): return subprocess.run(["bash", "tests/check_all.sh"], cwd=d, capture_output=True, text=True, env={**os.environ, "THREADS_MANY": "1", "NO_RATTLE": "1", **env})
        r = check(ONLY="c_naive,rust"); self.assertEqual((r.returncode, r.stdout.count(" ok\n")), (0, 61), r.stdout + r.stderr)
        self.assertIn("c_expert:not-built", check(ONLY="").stdout)
        exe("crc32c.rust", "echo $1 0 1 9"); r = check(ONLY="c_naive,rust"); self.assertEqual(r.returncode, 1); self.assertIn("crc32c n=255  rust:MISMATCH", r.stdout)
if __name__ == "__main__": unittest.main()
