"""Tests of the runner with fake programs; needs no compiler. Usage: python3 tests/test_runner.py"""
import hashlib, json, os, shutil, subprocess, sys, tempfile, types, unittest
from pathlib import Path
from unittest import mock
ROOT = Path(__file__).resolve().parent.parent
CPU = min(os.sched_getaffinity(0)); CPUS = len(os.sched_getaffinity(0))
sys.path.insert(0, str(ROOT / "runner")); sys.dont_write_bytecode = True
import bench, host
SUITE = f"""X86 = True
GPU = []; NO_RATTLE = True; RATTLE_COMMIT = ""; FAST = [{CPU}]; RESULTS = "results/results.json"
def wanted(i): return True
LANES = [{{"id": "lean_native", "commit": "x", "kind": "production", "switches": {{}}, "arch": []}}]; EXTRA = False; PUBLISH = False; ONLY = set()
def lanes(): return ["lean_native"]
PROGRAMS = {{"p": (5, 9, True)}}
def cells():
    yield "p", "small-1core", 5, FAST, [("c_naive", 8), ("rust", 8)]
    yield "p", "large-1core", 9, FAST, [("c_naive", 3), ("rust", 3)]
"""
class Base(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, self.d)
        for f in ("bench.py", "compare.py", "pack.py", "build.py", "host.py"): (self.d / "runner").mkdir(exist_ok=True); shutil.copy(ROOT / "runner" / f, self.d / "runner")
        (self.d / "runner/suite.py").write_text(SUITE); (self.d / "build").mkdir()
        for i in ("c_naive", "rust"): self.program(i)
        self.exe("probe", "cat $(dirname $0)/probe.ns"); (self.d / "build/probe.ns").write_text("1000")
        self.record()
    def exe(self, name, body): f = self.d / "build" / name; f.write_text("#!/bin/sh\n" + body + "\n"); f.chmod(0o755)
    def program(self, i, digest=7, ns=1000): self.exe(f"p.{i}", f'echo "$(($1 * $2)) 0 {digest}$1$2 $((({ns} + $$ % 7) * ($2 - 1)))"')
    def record(self):
        self.info = {"versions": {"clang": "1"}, "commands": {}, "target_cpu": "default", "failed": {}, "binaries": {f"p/{i}": hashlib.sha256((self.d / f"build/p.{i}").read_bytes()).hexdigest() for i in ("c_naive", "rust")}}
        (self.d / "build/build.json").write_text(json.dumps(self.info))
    def run_(self, tool, *a, ok=True, **env):
        if tool == "bench" and "--out" not in a: a = ("--out", "results/results.json", *a)  # the tests run on any machine
        r = subprocess.run([sys.executable, f"runner/{tool}.py", *a], cwd=self.d, capture_output=True, text=True, env={**os.environ, "MAX_OTHER_CORES": "999", "QUIET_WAIT": "0", **env}, timeout=300)
        self.assertEqual(r.returncode == 0, ok, r.stdout + r.stderr); return r.stdout + r.stderr
    def read(self, f="results/results.json"): return json.loads((self.d / f).read_text())
class Runner(Base):
    def test_only_whole_runs_go_to_the_published_results_by_default(self):
        (self.d / "runner/host.py").write_text(f"exec(open({str(ROOT / 'runner/host.py')!r}).read()); problem = lambda *a: None\n")
        def go(*a, publish=True, rattle=True):
            (self.d / "runner/suite.py").write_text(SUITE.replace("PUBLISH = False", f"PUBLISH = {publish}").replace("NO_RATTLE = True", f"NO_RATTLE = {not rattle}").replace(f"FAST = [{CPU}]", f"FAST = [{CPU}] * 8"))
            return subprocess.run([sys.executable, "runner/bench.py", *a], cwd=self.d, capture_output=True, text=True, timeout=100).stderr
        for a in (("p",), ("--rounds", "3"), ("--cell", "small-1core"), ("--no-gpu",)): self.assertIn("is for a whole run", go(*a))
        self.assertIn("is for a whole run", go(rattle=False)); (self.d / "results").mkdir(exist_ok=True); (self.d / "results/results.json").write_text("{}")
        for publish in (True, False): self.assertIn("exists: give --resume", go(publish=publish))
    def test_a_run_records_its_binaries_and_a_repeat_agrees(self):
        self.run_("bench", RETRIES="50", QUIET_WAIT="10"); r = self.read()
        self.assertEqual([c["complete"] for c in r["cells"]], [True, True]); self.assertEqual(r["binaries"], self.info["binaries"])
        self.assertEqual({len(v["samples_ns"]) for c in r["cells"] for v in c["results"].values()}, {11})
        self.run_("bench", "--out", "results/again.json", RETRIES="50", QUIET_WAIT="10"); self.run_("compare", "results/results.json", "results/again.json")
        self.run_("pack", "kept", "results/results.json", "results/again.json")
        subprocess.run("sha256sum -c --quiet SHA256SUMS && cat *.part-* | tar xJ", shell=True, check=True, cwd=self.d / "kept")
        self.assertEqual((self.d / "kept/build/p.rust").read_bytes(), (self.d / "build/p.rust").read_bytes())
        self.program("rust", ns=2000); self.assertIn("changed since", self.run_("bench", ok=False)); self.record()
        self.assertIn("binaries differ", self.run_("bench", "--resume", ok=False))
        self.assertIn("other binaries", self.run_("pack", "kept", "results/results.json", ok=False))
    @unittest.skipIf(CPUS < 2, "needs a CPU for the runner")
    def test_the_programs_get_the_pinned_cores_and_the_runner_does_not(self):
        self.exe("p.rust", 'l=; for p in $$ $PPID; do while read -r k v; do [ "$k" != Cpus_allowed_list: ] || l="$l $v"; done < /proc/$p/status; done; echo $l >> "${0%/*}/cpus"; ' + (self.d / "build/p.c_naive").read_text().split("\n", 1)[1]); self.record()
        self.run_("bench", "--cell", "small-1core", RETRIES="200", QUIET_WAIT="1"); seen = {tuple(l.split()) for l in (self.d / "build/cpus").read_text().splitlines()}
        self.assertEqual({own for own, _ in seen}, {str(CPU)}); self.assertEqual(len(seen), 1, seen); runner = seen.pop()[1]
        self.assertFalse(any(int(a) <= CPU <= int(b or a) for a, _, b in (r.partition("-") for r in runner.split(","))), runner)
    def test_a_wrong_answer_stops_the_run(self):
        self.program("rust", digest=8); self.record(); self.assertIn("WRONG ANSWER p/rust", self.run_("bench", ok=False))
    def test_a_slow_probe_discards_the_run_and_an_incomplete_cell_fails(self):
        self.exe("probe", f'f=$(dirname $0)/n; n=$(cat $f 2>/dev/null || echo 0); echo $((n + 1)) > $f; [ $n -lt {6 * CPUS + 5} ] && echo 1000 || echo 1500')
        out = self.run_("bench", "--cell", "small-1core", ok=False, RETRIES="1"); self.assertIn("INCOMPLETE: p/small-1core", out)
        c = self.read()["cells"][0]; self.assertFalse(c["complete"]); self.assertTrue(any("the probe was 50% slow" in d for d in c["dropped"]))
    def test_a_disturbed_case_on_several_cores_is_given_up_after_a_while(self):
        (self.d / "runner/suite.py").write_text(SUITE.replace('"small-1core"', '"large-2core"').replace('    yield "p", "large-1core"', '    return\n    yield "p", "large-1core"'))
        self.exe("probe", f'f=$(dirname $0)/n; n=$(cat $f 2>/dev/null || echo 0); echo $((n + 1)) > $f; [ $n -lt {6 * CPUS + 5} ] && echo 1000 || echo 1500')
        self.assertIn("INCOMPLETE: p/large-2core", self.run_("bench", ok=False, RETRIES="100000", QUIET_WAIT="0", CELL_LIMIT="0.5")); c = self.read()["cells"][0]
        self.assertFalse(c["complete"]); self.assertRegex(c["dropped"][-1], r"given up after 0\.008\d* minutes with \d+ of 11 rounds")
    @unittest.skipIf(CPUS < 2, "needs a second CPU to compare with")
    def test_a_neighbour_that_is_there_from_the_start_is_not_the_baseline(self):
        self.exe("probe", f"[ $1 = {CPU} ] && echo 1500 || echo 1000")
        self.assertIn("INCOMPLETE: p/small-1core", self.run_("bench", "--cell", "small-1core", ok=False, RETRIES="1"))
    def test_cells_accepted_before_the_machine_got_quiet_are_rejected(self):
        self.exe("probe", "[ -e $(dirname $0)/../results/results.json ] && echo 1000 || echo 1500")  # quiet once the first cell is saved
        out = self.run_("bench", ok=False, RETRIES="50", QUIET_WAIT="10"); self.assertIn("REJECTED", out); self.assertIn("INCOMPLETE: p/small-1core", out)
        self.assertEqual([c["complete"] for c in self.read()["cells"]], [False, True])
        self.run_("bench", "--resume", RETRIES="50", QUIET_WAIT="10"); self.assertEqual(sorted(c["complete"] for c in self.read()["cells"]), [True, True])
    def test_several_busy_cpus_are_judged_against_a_single_one(self):
        p = bench.Probe.__new__(bench.Probe); p.best = {1: 1000, 4: 1100}; self.assertEqual(p.slowdown(1100, 4), 1)
        p.best[4] = 1600; self.assertGreater(p.slowdown(1600, 4), bench.PROBE_LIMIT)
    def test_compare_refuses_a_run_that_was_slow_as_a_whole(self):
        self.run_("bench", RETRIES="50", QUIET_WAIT="10"); r = self.read(); r["probe"]["best_ns"]["1"] = 1500; (self.d / "b.json").write_text(json.dumps(r))
        self.assertIn("50% slower during one whole run", self.run_("compare", "results/results.json", "b.json", ok=False))
        r["probe"]["limit"] = 2.0; (self.d / "b.json").write_text(json.dumps(r))
        for order in (("results/results.json", "b.json"), ("b.json", "results/results.json")): self.assertIn("50% slower", self.run_("compare", *order, ok=False))
    def test_a_rejection_is_saved_even_if_nothing_is_measured_after_it(self):
        self.run_("bench", RETRIES="50", QUIET_WAIT="10"); r = self.read(); r["probe"]["best_ns"]["1"] = 1050; r["cells"][0]["probe_max_ns"] = 1140; (self.d / "results/results.json").write_text(json.dumps(r))
        self.assertIn("REJECTED", self.run_("bench", "--resume", "--cell", "large-1core", ok=False)); r = self.read(); self.assertEqual(([c["complete"] for c in r["cells"]], r["probe"]["best_ns"]["1"]), ([False, True], 1000))
    def test_compare_judges_every_cell_against_the_quieter_run(self):
        self.run_("bench", RETRIES="50", QUIET_WAIT="10"); r = self.read(); r["probe"]["best_ns"]["1"] = 1080; r["cells"][0]["probe_max_ns"] = 1180; (self.d / "b.json").write_text(json.dumps(r))
        self.assertRegex(self.run_("compare", "results/results.json", "b.json", ok=False), r"NEIGHBOUR 1\d\.\d%  p/small-1core in b.json")
    def test_resume_keeps_what_it_does_not_measure_again(self):
        self.run_("bench", RETRIES="50", QUIET_WAIT="10"); r = self.read(); r["cells"][0].update(complete=False, dropped=["rust: noise"]); r["cells"].append({"program": "p", "cell": "large-gpu", "n": 9, "complete": False, "failed": "no answer"}); r["extra"] = [1]
        (self.d / "results/results.json").write_text(json.dumps(r)); self.run_("bench", "--resume", "--cell", "large-1core", ok=False); new = self.read()
        self.assertEqual({c["cell"]: c["complete"] for c in new["cells"]}, {"small-1core": False, "large-1core": True, "large-gpu": False}); self.assertEqual((new["cells"][0]["dropped"], new["extra"]), (["rust: noise"], [1]))
        self.assertRegex(new["cells"][1]["ended"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        self.run_("bench", "--resume", "--cell", "small-1core", ok=False, RETRIES="50", QUIET_WAIT="10"); self.assertEqual({c["cell"]: c["complete"] for c in self.read()["cells"]}, {"small-1core": True, "large-1core": True, "large-gpu": False})
    def test_compare_refuses_an_unfinished_run(self):
        self.run_("bench", RETRIES="50", QUIET_WAIT="10"); r = self.read(); r["cells"].pop(); (self.d / "b.json").write_text(json.dumps(r))
        self.assertIn("b.json is incomplete: p/large-1core", self.run_("compare", "results/results.json", "b.json", ok=False))
        r["cells"].append({"program": "p", "cell": "large-gpu", "n": 9, "complete": False, "failed": "no answer"}); r["planned"] = ["p/small-1core"]; (self.d / "b.json").write_text(json.dumps(r))
        self.assertIn("b.json is incomplete: p/large-gpu", self.run_("compare", "b.json", "b.json", ok=False)); self.assertIn("INCOMPLETE: p/large-gpu", self.run_("pack", "kept", "b.json"))
        del r["planned"]; (self.d / "b.json").write_text(json.dumps(r)); self.assertIn("does not say which cells", self.run_("compare", "b.json", "b.json", ok=False))
    def test_a_version_that_was_not_built_is_named_and_nothing_is_measured(self):
        del self.info["binaries"]["p/rust"]; self.info["failed"] = {"p/rust": "error"}; (self.d / "build/build.json").write_text(json.dumps(self.info)); (self.d / "build/p.rust").unlink()
        self.assertIn("not built: p/rust (did not compile)", self.run_("bench", ok=False)); self.assertFalse((self.d / "results").exists())
    def test_a_prototype_that_does_not_compile_is_recorded_and_the_rest_is_measured(self):
        f = self.d / "runner/suite.py"; s = f.read_text(); s = s.replace("PUBLISH = False", "PUBLISH = True").replace('("rust", 8)]', '("rust", 8), ("lean_native_x", 8)]'); f.write_text(s)
        self.info["failed"] = {"p/lean_native_x": "bad thing\nmore"}; (self.d / "build/build.json").write_text(json.dumps(self.info)); self.run_("bench", RETRIES="50", QUIET_WAIT="10"); c = self.read()["cells"][0]
        self.assertEqual(c["unmeasured"], {"lean_native_x": "did not compile: bad thing"}); self.assertEqual(sorted(c["results"]), ["c_naive", "rust"])
    def test_compare_finds_a_moved_median_and_a_different_answer(self):
        self.run_("bench", RETRIES="50", QUIET_WAIT="10"); r = self.read()
        r["cells"][0]["results"]["rust"]["median_ns"] *= 1.2; (self.d / "b.json").write_text(json.dumps(r)); self.assertIn("MOVED  20.0%  p/small-1core/rust", self.run_("compare", "results/results.json", "b.json", ok=False))
        r["cells"][1]["digest"] = "0"; (self.d / "b.json").write_text(json.dumps(r)); self.assertIn("ANSWER DIFFERS  p/large-1core", self.run_("compare", "results/results.json", "b.json", ok=False))
        r["host"]["cpu"] = "other"; (self.d / "b.json").write_text(json.dumps(r)); self.assertIn("different machines", self.run_("compare", "results/results.json", "b.json", ok=False))
class Load(unittest.TestCase):
    """bench.execute, when other work took a second of the pinned cores."""
    def why(self, cpus, preempted, waited_ms=0, impl="rust", ran_ms=1000):
        d = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, d); (d / "p.rust").write_text("#!/bin/sh\necho 1 0 7 5\n"); (d / "p.rust").chmod(0o755); took = iter(((0, 0), (ran_ms * 10 ** 6, waited_ms * 10 ** 6))); wait = os.wait4
        def waited(*a): pid, status, _ = wait(*a); return pid, status, types.SimpleNamespace(ru_utime=0, ru_stime=0, ru_nivcsw=preempted)
        def ran(_): t = next(took); return {c: t if c == cpus[-1] else (0, 0) for c in cpus}
        with mock.patch.multiple(bench, B=d, ran=ran, own=lambda c: 0, stolen=lambda c: 0, busy=lambda: {}, command=lambda *a: [str(d / "p.rust")]), mock.patch.object(os, "sched_setaffinity"), mock.patch.object(os, "wait4", waited), mock.patch.object(bench.time, "monotonic", side_effect=[0, 1]): return bench.execute("p", impl, 5, 8, cpus)[1]
    def test_other_work_counts_only_if_it_could_have_slowed_the_program(self):
        self.assertIsNone(self.why([CPU], 0)); self.assertIn("100% of a pinned core", self.why([CPU], 1)); many = list(range(CPU, CPU + 10))
        self.assertIsNone(self.why(many, 5), "nothing waited for it"); self.assertIsNone(self.why(many, 5, 900, ran_ms=0), "the program waited for its own threads")
        self.assertIn("10% of a pinned core", self.why(many, 0, 100, ran_ms=100), "one core of ten"); self.assertIsNone(self.why(many, 5, 15, ran_ms=100))
    def test_a_gpu_run_is_judged_by_the_average_of_the_cores(self):
        many = list(range(CPU, CPU + 10))
        for impl in ("cuda", "lean_native_gpu"):
            self.assertIsNone(self.why(many, 5, 100, impl, 100)); self.assertIn("30% of the pinned cores", self.why(many, 5, 0, impl, 3000))
            self.assertIn("10% of the pinned cores", self.why([CPU], 0, 0, impl, 100), "a program that waits for the GPU is not forced off its core")
    def test_waiting_for_quiet_uses_the_same_limits(self):
        many = list(range(10))
        def samples(gpu):  # one core of ten is 15% busy in the first sample, idle in the second
            seen = iter((0, 15, 0, 0)); slept = []; clock = iter((0, 0, 0, 1, 1, 1, 2, 2))
            def ran(_): n = next(seen); return {c: (n * 10 ** 7 if c == 3 else 0, 0) for c in many}
            with mock.patch.multiple(bench, ran=ran, busy=lambda: {}), mock.patch.object(bench.time, "sleep", slept.append), mock.patch.object(bench.time, "monotonic", lambda: next(clock)): bench.wait_quiet(many, gpu, 100)
            return len(slept)
        self.assertEqual((samples(False), samples(True)), (2, 1))
    @unittest.skipIf(CPUS < 2, "needs a second CPU for the runner")
    def test_a_program_that_never_leaves_its_core_is_seen(self):
        mine = os.sched_getaffinity(0); self.addCleanup(os.sched_setaffinity, 0, mine)
        spin = subprocess.Popen([sys.executable, "-c", f"import os\nos.sched_setaffinity(0, {{{CPU}}}); print(1, flush=True)\nwhile True: pass"], stdout=subprocess.PIPE); self.addCleanup(spin.stdout.close); self.addCleanup(spin.wait); self.addCleanup(spin.kill)
        spin.stdout.read(1); os.sched_setaffinity(0, mine - {CPU})
        def sample(): a = bench.ran([CPU])[CPU][0]; bench.time.sleep(0.01); return bench.ran([CPU])[CPU][0] - a
        self.assertGreater(sorted(sample() for _ in range(21))[10], 5 * 10 ** 6, "the median, because a hypervisor can take the CPU away")
        self.assertEqual(os.sched_getaffinity(0), mine - {CPU})
    def test_the_runner_counts_as_other_work_only_where_it_can_be_avoided(self):
        with mock.patch.object(os, "sched_getaffinity", return_value={1}): self.assertGreater(bench.own([1, 2]), 0); self.assertEqual(bench.own([2]), 0)
    def test_an_error_does_not_leave_the_runner_on_a_pinned_core(self):
        mine = os.sched_getaffinity(0); self.addCleanup(os.sched_setaffinity, 0, mine); self.assertRaises(OSError, bench.ran, [CPU, 10 ** 5]); self.assertEqual(os.sched_getaffinity(0), mine)
    def test_the_runner_stays_off_the_pinned_cores(self):
        def away(cpus, fast, siblings):
            with mock.patch.multiple(bench, ALL=cpus, FAST=fast), mock.patch.object(Path, "read_text", lambda p: siblings[int(p.parts[-3][3:])]): return bench.away()
        pairs = {0: "0,2\n", 1: "1,3\n", 2: "0,2\n", 3: "1,3\n"}; self.assertEqual(away({0, 1, 2, 3}, [1], pairs), {0, 2}); self.assertEqual(away({1, 3}, [1], pairs), {3}); self.assertEqual(away({1}, [1], pairs), {1})
        self.assertEqual(away({0, 1, 2, 3}, [1], {0: "0-1", 1: "0-1", 2: "2-3", 3: "2-3"}), {2, 3})
class Only(unittest.TestCase):
    """The real suite.py, restricted with ONLY."""
    def cells(self, only):
        code = "import platform; platform.machine = lambda: 'x86_64'; import suite; suite.FAST or suite.FAST.append(0); print([(p, c, [i for i, _ in v]) for p, c, _, _, v in suite.cells()])"
        r = subprocess.run([sys.executable, "-c", code], cwd=ROOT / "runner", capture_output=True, text=True, env={**os.environ, "ONLY": only, "NO_RATTLE": "0", "ACCEPT": "0", "PYTHONDONTWRITEBYTECODE": "1"})
        return eval(r.stdout) if r.returncode == 0 else r.stderr
    def test_only_keeps_these_versions_where_a_reference_answer_exists(self):
        full, some = self.cells(""), self.cells("c_naive,rust,rattle"); self.assertEqual(len(full), 39)
        small = [c for c in some if c[1] == "small-1core"]; self.assertEqual(len(small), 13); self.assertEqual({tuple(c[2]) for c in some}, {("c_naive", "rust", "rattle")})
        self.assertEqual({c[0] for c in some if c[1] == "large-1core"}, {"pipeline", "chacha20", "life", "compaction", "crc32c", "expr_trees"})
        self.assertIn("ONLY needs c_naive", self.cells("rust")); self.assertIn("no such version: lean-native", self.cells("c_naive,lean-native"))
    def test_naive_c_with_leans_allocator_is_only_there_on_request(self):
        self.assertNotIn("c_naive_lean_alloc", {i for c in self.cells("") for i in c[2]}); some = self.cells("c_naive,c_naive_lean_alloc")
        self.assertEqual({tuple(c[2]) for c in some}, {("c_naive", "c_naive_lean_alloc")}); self.assertEqual(len(some), 13 + 6)
    def test_check_all_checks_only_these_versions_and_finds_a_wrong_answer(self):
        d = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, d); (d / "tests").mkdir(); shutil.copy(ROOT / "tests/check_all.sh", d / "tests"); shutil.copytree(ROOT / "runner", d / "runner"); (d / "build").mkdir()
        programs = "divisor_sum walsh_hadamard max_subarray pipeline chacha20 matmul life histogram compaction lower_bound crc32c nqueens expr_trees".split()
        def exe(name, body): f = d / "build" / name; f.write_text("#!/bin/sh\n" + body + "\n"); f.chmod(0o755)
        for p in programs: exe(f"{p}.c_naive", "echo $1 0 $1 5"); exe(f"{p}.rust", "echo $1 0 $1 9")
        def check(**env): return subprocess.run(["bash", "tests/check_all.sh"], cwd=d, capture_output=True, text=True, env={**os.environ, "THREADS_MANY": "1", "NO_RATTLE": "1", **env})
        r = check(ONLY="c_naive,rust"); self.assertEqual((r.returncode, r.stdout.count(" ok\n")), (0, 61), r.stdout + r.stderr)
        self.assertIn("c_expert:not-built", check(ONLY="").stdout)
        for only, why in (("rust", "ONLY needs c_naive"), ("c_naive,lean-native", "no such version: 'lean-native'"), ("c_naive, rust", "no such version: ' rust'"), ("c_naive,*", "no such version: '*'"), ("c_naive,lean_native_typo", "no such version: lean_native_typo"), ("c_naive,lean_native_kernels", "needs PUBLISH=1")): r = check(ONLY=only); self.assertEqual((r.returncode, r.stdout), (1, "")); self.assertIn(why, r.stderr)
        exe("crc32c.rust", "echo $1 0 1 9"); r = check(ONLY="c_naive,rust"); self.assertEqual(r.returncode, 1); self.assertIn("crc32c n=255  rust:MISMATCH", r.stdout)
class Host(unittest.TestCase):
    def test_only_a_lean_ci_vm_is_called_one(self):
        self.assertEqual(host.machine("x86_64", "quiet boost.mode=custom_vm", "hypervisor", ""), host.LEAN_CI)
        self.assertEqual(host.machine("x86_64", "quiet", "avx", ""), "other x86_64 machine")
        self.assertEqual(host.machine("x86_64", "quiet", "avx hypervisor", ""), "other x86_64 virtual machine")
        self.assertEqual(host.machine("aarch64", "", "", "NVIDIA GB10, 580"), host.SPARK)
        self.assertEqual(host.machine("aarch64", "", "", ""), "other aarch64 machine")
    def test_other_machines_and_cpu_targets_are_not_published(self):
        ok = {"host": {"machine": host.LEAN_CI}, "target_cpu": "default"}; self.assertIsNone(host.problem(ok, host.LEAN_CI))
        self.assertTrue(host.problem(ok, host.SPARK)); self.assertTrue(host.problem({**ok, "target_cpu": "native"}))
        why = host.problem({"host": {"machine": "other x86_64 machine"}, "target_cpu": "native"}); self.assertIn("other x86_64", why); self.assertIn("TARGET_CPU=native", why)
    def test_the_published_files_are_of_the_published_machines(self):
        for f, m in (("2026-12-23-lean-ci.json", host.LEAN_CI), ("2026-12-23-spark.json", host.SPARK)): self.assertIsNone(host.problem(json.loads((ROOT / "results/history" / f).read_text()), m))
TOOL = """#!/bin/sh
case "$*" in *version*) echo "Lean (version 4.9.1, fake)"; exit;; *"$BREAK"*) echo "x.c:1: error: unsupported"; seq 2000; echo "18 errors generated."; exit 1;; esac
while [ $# -gt 0 ]; do case $1 in -o|-c) o=$2;; -femit-bin=*) o=${1#*=};; esac; shift; done
echo "$TAG" > "$o"
"""
class Build(Base):
    """build.py with one fake program in place of all the compilers."""
    def setUp(self):
        super().setUp(); d = self.d; shutil.copytree(ROOT / "common", d / "common"); (d / "programs/p").mkdir(parents=True); (d / "programs/p/naive.lean").write_text("")
        (d / "ln/.lake/build/bin").mkdir(parents=True); (d / "bin").mkdir()
        (d / "bin/lake").write_text("#!/bin/sh\n"); (d / "bin/lake").chmod(0o755)
        nat = d / "ln/.lake/build/bin/lean-native"
        for f in ("bin/clang", "bin/rustc", "bin/zig", "bin/lean", "bin/leanc", "ln/.lake/build/bin/lean-native"): (d / f).write_text(TOOL); (d / f).chmod(0o755)
        git = lambda *a: subprocess.run(["git", "-C", d / "ln", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *a], check=True, capture_output=True)
        nat.write_text(TOOL + 'lean --version > "$o.uses"\necho "{}" > "${o%.lean_native}.receipt.json"\n'); (d / "ln/lean-toolchain").write_text("leanprover/lean4:v4.9.1\n"); git("init"); git("add", "lean-toolchain"); git("commit", "-m", "x")
        self.tools = {"CLANG": f"{d}/bin/clang", "RUSTC": f"{d}/bin/rustc", "ZIG": f"{d}/bin/zig", "LEAN_TOOLCHAIN": str(d), "LEAN_NATIVE_DIR": f"{d}/ln", "TARGET_CPU": "native", "TAG": "new", "BREAK": "nothing-breaks"}
    def test_one_failure_is_recorded_and_the_rest_is_built(self):
        out = self.run_("build", ok=False, **{**self.tools, "BREAK": "/expert.c"}); self.assertIn("NOT BUILT p/c_expert: x.c:1: error: unsupported", out)
        info = self.read("build/build.json"); self.assertEqual(list(info["failed"]), ["p/c_expert"]); self.assertEqual(info["target_cpu"], "native")
        self.assertEqual(sorted(info["binaries"]), ["p/c_naive", "p/lean_native", "p/lean_stock", "p/rust", "p/zig"])
    def test_binaries_of_an_earlier_build_are_not_recorded(self):
        self.exe("p.c_expert", "echo old"); self.exe("p.rattle", "echo old"); self.run_("build", ok=False, **{**self.tools, "BREAK": "/expert.c"})
        self.assertFalse((self.d / "build/p.rattle").exists(), "not part of this build, but the checks would run it")
        self.assertFalse((self.d / "build/p.c_expert").exists()); self.assertNotIn("p/c_expert", self.read("build/build.json")["binaries"])
        self.run_("build", **self.tools); info = self.read("build/build.json"); self.assertEqual((len(info["binaries"]), info["failed"]), (6, {}))
        self.assertEqual(info["binaries"]["p/rust"], hashlib.sha256(b"new\n").hexdigest())
    def test_the_production_build_must_not_have_a_kernel(self):
        nat = self.d / "ln/.lake/build/bin/lean-native"; tool = nat.read_text()
        for path, ok in ("ordinary", True), ("kernel", False):
            nat.write_text(tool + 'echo \'{"kernel":{"path":"%s"}}\' > "${o%%.lean_native}.receipt.json"\n' % path); out = self.run_("build", ok=ok, **self.tools); info = self.read("build/build.json")
            self.assertEqual("p/lean_native" in info["binaries"], ok, out); self.assertIn("--no-kernel", info["commands"]["p/lean_native"][0])
        self.assertIn("a loop was replaced by a kernel", info["failed"]["p/lean_native"]); self.assertFalse((self.d / "build/p.lean_native").exists())
    def test_the_production_build_needs_a_receipt(self):
        nat = self.d / "ln/.lake/build/bin/lean-native"; nat.write_text(TOOL); out = self.run_("build", ok=False, **self.tools)
        self.assertIn("NOT BUILT p/lean_native: lean-native wrote no receipt", out); self.assertNotIn("p/lean_native", self.read("build/build.json")["binaries"]); self.assertFalse((self.d / "build/p.lean_native").exists())
    def test_a_stale_lean_native_is_refused_and_switches_are_recorded(self):
        self.run_("build", **self.tools, LEAN_NATIVE_E2="1", LEAN_NATIVE_MARCH="native", LEAN_NATIVE_RULES="1",
                  LEAN_NATIVE_COLAB_TOKEN="secret", LEAN_NATIVE_COLAB_API_URL="https://example.invalid",
                  LEAN_NATIVE_CACHE_DIR="/tmp/cas", LEAN_NATIVE_REMOTE_READONLY="1")
        r = self.read("build/build.json")["lean_native"]
        self.assertEqual((r["switches"], len(r["sha256"])), ({"LEAN_NATIVE_E2": "1", "LEAN_NATIVE_MARCH": "native", "LEAN_NATIVE_RULES": "1"}, 64))
        self.run_("build", **self.tools, LEAN_NATIVE_PRIVATE_KEY="pk-secret", LEAN_NATIVE_S3_SECRET_ACCESS_KEY="s3-secret",
                  LEAN_NATIVE_AUTH_HEADER="Bearer xyz", LEAN_NATIVE_REMOTE_URL="https://user:pass@host/cas")
        sw = self.read("build/build.json")["lean_native"]["switches"]
        self.assertEqual(sw, {k: "<redacted>" for k in ("LEAN_NATIVE_AUTH_HEADER", "LEAN_NATIVE_PRIVATE_KEY", "LEAN_NATIVE_REMOTE_URL", "LEAN_NATIVE_S3_SECRET_ACCESS_KEY")})
        self.assertNotIn("secret", (self.d / "build/build.json").read_text()); self.assertNotIn("Bearer", (self.d / "build/build.json").read_text())
        (self.d / "bin/lake").write_text("#!/bin/sh\n[ \"$*\" = 'build --no-build lean-native' ] && echo 'needs a rebuild'; exit 3\n"); self.assertIn("needs a rebuild", self.run_("build", ok=False, **self.tools))
    def lean(self, folder, version): f = self.d / folder / "bin/lean"; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(TOOL.replace("4.9.1", version)); f.chmod(0o755); return f
    def test_lean_is_the_one_that_lean_native_names(self):
        home = self.d / "elan/toolchains"; home.mkdir(parents=True); (home / "leanprover--lean4---v4.9.1").symlink_to(self.d); found = {**self.tools, "LEAN_TOOLCHAIN": "", "ELAN_HOME": str(home.parent)}
        other = {"PATH": f"{self.lean('other', '4.8.0').parent}:{os.environ['PATH']}"}; self.run_("build", **found, **other); self.assertIn("4.9.1", self.read("build/build.json")["versions"]["lean"])
        self.assertIn("4.9.1", (self.d / "build/p.lean_native.uses").read_text(), "lean-native takes the lean on the PATH"); self.run_("build", **{**self.tools, "LEAN_TOOLCHAIN": "."})
        for only in ("lean_native", "lean_stock"):
            (self.d / "runner/suite.py").write_text(SUITE.replace("return True", f"return i in ('c_naive', '{only}')"))
            for want in ("v4.9.10", "v4.9.1-rc1", "nightly-2026-12-01"):
                (self.d / "ln/lean-toolchain").write_text(f"leanprover/lean4:{want}\n"); name = f"needs Lean {want.removeprefix('v')}, as"
                self.assertIn(name, self.run_("build", ok=False, **self.tools)); self.assertIn("is not there", self.run_("build", ok=False, **found))
        self.lean(".", "4.10.0-nightly-2026-12-01"); self.run_("build", **self.tools)
    def test_an_elan_proxy_is_asked_in_the_folder_where_stock_lean_runs(self):
        f = self.lean(".", "4.9.1"); f.write_text(f.read_text().replace("case ", '[ -e lean-toolchain ] || { echo "Lean (version 4.8.0, fake)"; exit; }\ncase ', 1))
        r = subprocess.run([sys.executable, "../runner/build.py"], cwd=self.d / "ln", capture_output=True, text=True, env={**os.environ, **self.tools}); self.assertNotEqual(r.returncode, 0); self.assertIn("4.8.0", r.stderr)
    def test_without_lean_native_there_is_a_default_version(self):
        shutil.rmtree(self.d / "ln"); self.assertIn("is not a lean-native checkout", self.run_("build", ok=False, **self.tools))
        (self.d / "runner/suite.py").write_text(SUITE.replace("return True", "return i == 'lean_stock'")); self.assertIn("needs Lean 4.36.0", self.run_("build", ok=False, **self.tools)); self.lean(".", "4.36.0"); self.run_("build", **self.tools)
    def test_only_needs_the_tools_of_these_versions(self):
        (self.d / "runner/suite.py").write_text(SUITE.replace("NO_RATTLE = True", "NO_RATTLE = False").replace("return True", "return i in ('c_naive', 'rust')")); (self.d / "bin/zig").unlink(); shutil.rmtree(self.d / "ln")
        self.run_("build", **self.tools); info = self.read("build/build.json"); self.assertEqual((sorted(info["binaries"]), sorted(info["versions"])), (["p/c_naive", "p/rust"], ["clang", "python", "rustc"]))
class Layouts(unittest.TestCase):
    """runner/layouts.py with programs that only name a time per order."""
    def setUp(self):
        import layouts; self.l = layouts; self.wrong = lambda v, s, k: False; self.disturb = 0; self.runs = []
        def execute(p, impl, n, k, cpus):
            v, s = impl.split("."); slow = 1.3 if (v, s) == ("lean_native", "5") else 1; why = "other work" if self.disturb else None; self.disturb = max(0, self.disturb - 1); self.runs.append((impl, k, why))
            return [str(n * k), "0", "bad" if self.wrong(v, s, k) else f"digest{n}.{k}", str(int((1e9 if why else 1e4 * slow) * (k - 1)))], why
        for o, n, f in (bench, "execute", execute), (bench, "wait_quiet", lambda *a: None), (layouts, "reference", lambda p, k: execute(p, "c_naive.0", layouts.PROGRAMS[p][0], k, [])[0][:3]):
            m = mock.patch.object(o, n, f); m.start(); self.addCleanup(m.stop)
    def test_every_order_is_timed_and_a_slow_one_is_seen(self):
        self.disturb = 3; m = self.l.measure("matmul", "lean_native", None); self.assertEqual([len(x) for x in m["samples_ns"]], [self.l.ROUNDS] * 9)
        self.assertEqual((m["factors"], m["spread"], len(m["dropped"])), ([1, 1, 1, 1, 1, 1.3, 1, 1, 1], 1.3, 3))
        self.assertEqual(m["iterations"], 2501, "a disturbed run must not choose the number of iterations")
    def test_a_wrong_answer_in_one_order_stops_the_run(self):
        for s in "0", "7":
            self.wrong = lambda v, x, k: x == s and len(self.runs) % 2
            with self.assertRaisesRegex(SystemExit, "WRONG ANSWER"): self.l.measure("matmul", "lean_native", None)
    def test_naive_c_checks_the_iterations_that_were_timed(self):
        rows = {"matmul": self.l.measure_all("matmul", None)}; self.l.check(rows, 2)
        self.wrong = lambda v, s, k: v == "lean_native" and k > 4  # in every order, and not in the first iterations
        rows = {"matmul": self.l.measure_all("matmul", None)}
        with self.assertRaisesRegex(SystemExit, "another one than naive C: matmul/lean_native$"): self.l.check(rows, 2)
    def test_naive_c_can_check_a_fast_version(self): self.assertEqual(self.l.measure("matmul", "c_expert", None, most=50)["iterations"], 50)
    def test_constant_disturbance_is_an_error(self):
        self.disturb = 10**6
        with self.assertRaisesRegex(SystemExit, "disturbed runs in a row"): self.l.measure("matmul", "c_naive", None)
    def test_a_quieter_probe_later_on_measures_again(self):
        ns = [130]; best = [130]
        class Probe:
            def __call__(self, cpus): best[0] = min(best[0], ns[0]); return ns[0]
            def slowdown(self, x, cpus): return x / best[0]
        p = Probe(); rows = {"matmul": self.l.measure_all("matmul", p)}; self.assertEqual(rows["matmul"]["c_naive"]["probe_max_ns"], 130)
        ns[0] = 100; rows["crc32c"] = self.l.measure_all("crc32c", p); kept = rows["crc32c"]; self.l.recheck(rows, p)
        self.assertEqual([m["probe_max_ns"] for m in rows["matmul"].values()], [100] * 4); self.assertIs(rows["crc32c"], kept)
class CheckAll(unittest.TestCase):
    def check(self, **expert):
        with tempfile.TemporaryDirectory() as d:
            for p in ("divisor_sum walsh_hadamard max_subarray pipeline chacha20 matmul life histogram compaction lower_bound crc32c nqueens expr_trees").split():
                for i in ("c_naive", "c_expert", "rust", "zig", "lean_stock", "lean_native"):
                    body = expert.get(p, "echo $1 0 7 1") if i == "c_expert" else "echo $1 0 7 1"
                    if body: f = Path(d) / f"{p}.{i}"; f.write_text(f"#!/bin/sh\n{body}\n"); f.chmod(0o755)
            r = subprocess.run(["bash", "tests/check_all.sh"], cwd=ROOT, capture_output=True, text=True, env={**os.environ, "BUILD": d, "NO_RATTLE": "1", "THREADS_MANY": "2"})
        return r.returncode, r.stdout
    def test_lean_native_is_checked_on_several_threads(self):
        with tempfile.TemporaryDirectory() as d:
            for p in "divisor_sum walsh_hadamard max_subarray pipeline chacha20 matmul life histogram compaction lower_bound crc32c nqueens expr_trees".split():
                for i, b in (("c_naive", "echo $1 0 7 1"), ("lean_native", "echo $1 0 $((6 + LEAN_NUM_THREADS)) 1")): f = Path(d) / f"{p}.{i}"; f.write_text(f"#!/bin/sh\n{b}\n"); f.chmod(0o755)
            r = subprocess.run(["bash", "tests/check_all.sh"], cwd=ROOT, capture_output=True, text=True, env={**os.environ, "BUILD": d, "NO_RATTLE": "1", "THREADS_MANY": "2", "ONLY": "c_naive,lean_native"})
        self.assertEqual(r.returncode, 1); self.assertIn("life n=64  lean_native-threads:MISMATCH\n", r.stdout)
    def test_all_good(self): code, out = self.check(); self.assertEqual(code, 0, out); self.assertIn("ALL OK", out)
    def test_a_missing_expert_fails_once_and_is_not_a_wrong_answer(self):
        code, out = self.check(life=None); self.assertEqual(code, 1); self.assertIn("life n=64  c_expert:not-built\n", out); self.assertNotIn("MISMATCH", out)
    def test_wrong_answers_and_crashes_are_told_apart(self):
        code, out = self.check(life="echo $1 0 8 1", matmul="kill -ILL $$"); self.assertEqual(code, 1)
        self.assertIn("life n=64  c_expert:MISMATCH c_expert-threads:MISMATCH\n", out); self.assertIn("matmul n=1  c_expert:CRASH(132) c_expert-threads:CRASH(132)\n", out)
class Ablation(unittest.TestCase):
    """runner/ablation.py: times are for one iteration, and the first iteration is not timed."""
    def setUp(self): import ablation; self.a = ablation
    def test_first_iteration_is_not_timed(self):
        self.assertEqual(self.a.per_iteration(3000, 4), 1000); self.assertEqual(self.a.per_iteration(1000, 1), 1000)
    def test_run_reads_the_output_of_a_program(self):
        d = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, d); f = d / "p"; f.write_text('#!/bin/sh\necho "1 0 7 $((1000 * ($2 - 1)))"\n'); f.chmod(0o755)
        with mock.patch.object(self.a, "ONE", [CPU]): self.assertEqual([self.a.run(f, 5, k) for k in (2, 5, 2001)], [("7", 1000)] * 3)
    def test_stored_gains_follow_from_the_samples(self):
        for f in sorted((ROOT / "results/checks").glob("*rewrites-on-off.json")):
            for p, e in json.loads(f.read_text())["programs"].items():
                self.assertEqual(e["same_file"], not e["sizes"], p)
                for s in e["sizes"].values():
                    if "gain" in s: self.assertEqual({k: s[k] for k in ("rounds", "median_ns", "gain", "aa")}, {k: v for k, v in self.a.summary(s["samples_ns"], s["iterations"]).items() if k in ("rounds", "median_ns", "gain", "aa")}, p)

if __name__ == "__main__": unittest.main()
