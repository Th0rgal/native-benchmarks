"""Tests of the publisher with made-up results in a copy of this repository; needs no compiler. Usage: python3 tests/test_publish.py"""
import copy, datetime, json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "runner")); sys.dont_write_bytecode = True
import accept, host, publish
from suite import LANES, PROGRAMS, contents, lanes, lanes_on
def run(key, suite, date="2026-12-26T00:00:00Z"):
    """A complete run in which every version is twice as slow as the one before it."""
    x86 = key == "x86"; ids = lanes("x86_64" if x86 else "aarch64"); cells = []; bins = {}
    for p, cell, impls in contents(x86, ids):
        gone = {i: "did not open the GPU: it ran on the CPU" for i in impls if i.endswith("_gpu")}; impls = [i for i in impls if i not in gone]
        cells.append({"program": p, "cell": cell, "n": PROGRAMS[p][0 if cell.startswith("small") else 1], "threads": 1 if cell.endswith("-1core") else 8 if x86 else 10, "complete": True, "max_other_cores": 4.0, "aa_noise": 0.01,
            "digest": f"{p}{cell}", "dropped": [], "unmeasured": gone, "results": {i: {"median_ns": 100.0 * 2 ** k, "samples_ns": [100.0 * 2 ** k] * 11} for k, i in enumerate(impls)}})
        for i in impls: bins[f"{p}/{i}"] = f"{p}{i}"
    main = LANES[0]["commit"]
    return {"schema": "native-benchmarks.v2", "date": date, "rounds": 11, "host": {"machine": publish.MACHINES[key][0], "cpu": "cpu"}, "planned": [f"{c['program']}/{c['cell']}" for c in cells], "suite": suite, "target_cpu": "default", "failed": {},
            "probe": {"limit": 1.1, "best_ns": {"1": 1}}, "versions": {"lean-native": main, "clang": "1"}, "lanes": {l["id"]: {"commit": l["commit"], "kind": l["kind"], "switches": l["switches"], "sha256": "0"} for l in lanes_on("x86_64" if x86 else "aarch64") if l["id"] in ids},
            "binaries": bins, "commands": {k: [f"cc {k}"] for k in bins}, "cells": cells}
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
        for a in (mock.patch.object(publish, "ROOT", self.d), mock.patch.object(accept, "kind", lambda c, repo, s=None: "production" if c == LANES[0]["commit"] and not s else "prototype")): a.start(); self.addCleanup(a.stop)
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
        self.assertIn("too long", c["large-1core"]["missing"]["c_naive"]); self.assertEqual([d["machines"][k]["lanes"]["lean_native_hybrid"]["commit"][:7] for k in ("x86", "arm")], ["3ec051d", "2d59336"])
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
                       ("impossible times", lambda r: r["cells"][0]["results"]["rust"]["samples_ns"].__setitem__(0, 0)), ("is called production, but", lambda r: r["lanes"]["lean_native"].update(switches={"LEAN_NATIVE_E2": "1"})),
                       ("is called production, but", lambda r: r["lanes"]["lean_native_kernels"].update(kind="production")), ("TARGET_CPU", lambda r: r.update(target_cpu="native")), ("did not compile", lambda r: r.update(failed={"a/b": "x"})), ("loose limit", lambda r: r["probe"].update(limit=9)),
                       ("rust has no time", lambda r: (r["cells"][0]["results"].pop("rust"), r["cells"][0]["unmeasured"].update(rust="slow"))), ("another answer", lambda r: r["cells"][0].update(digest="8"))):
            with self.subTest(why): change(f); self.refused(why)
    def test_a_disturbed_case_on_many_cores_and_an_uncompiled_prototype_have_reasons(self):
        r = self.r["x86"]; c = next(c for c in r["cells"] if (c["program"], c["cell"]) == ("matmul", "large-8core")); c.clear(); c.update(program="matmul", cell="large-8core", n=PROGRAMS["matmul"][1], complete=False, dropped=["noise"])
        r["failed"] = {"expr_trees/lean_native_hybrid": "unexpected"}; del r["binaries"]["expr_trees/lean_native_hybrid"]
        for c in r["cells"]:
            if c["program"] == "expr_trees": del c["results"]["lean_native_hybrid"]; c["unmeasured"]["lean_native_hybrid"] = "did not compile: unexpected"
        self.save(); self.cli("write"); self.cli("check"); m = json.loads((self.d / "results/dataset.json").read_text())["machines"]["x86"]["programs"]
        c = m["matmul"]["large-8core"]; self.assertEqual(c["times"], {}); self.assertEqual({c["missing"][i] for i in ("c_expert", "lean_native", "lean_native_hybrid")}, {publish.DISTURBED}); self.assertEqual(c["missing"]["rust"], "uses one core only")
        self.assertEqual(m["expr_trees"]["small-1core"]["missing"]["lean_native_hybrid"], "did not compile: unexpected")
    def test_only_the_newest_run_counts_and_files_are_not_mixed(self):
        old = run("x86", self.head, "2026-12-24T00:00:00Z")
        for c in old["cells"]:
            for v in c["results"].values(): v["samples_ns"] = [7.0] * 11
        (self.d / "results/runs/older.json").write_text(json.dumps(old)); d = publish.make()[0]
        self.assertEqual(d["machines"]["x86"]["file"], "results/runs/x86.json"); self.assertNotIn('"ns":[7.0', json.dumps(d["machines"], separators=(",", ":"))); self.assertIn("results/runs/older.json", [h["file"] for h in d["history"]])
        self.assertEqual([h["date"] for h in d["history"]], sorted(h["date"] for h in d["history"])); self.assertIn("results/history/2026-12-23-spark.json", [h["file"] for h in d["history"]])
    def test_a_changed_expert_is_outdated_and_gets_no_ratio(self):
        f = self.d / "programs/life/expert.c"; f.write_text(f.read_text() + "\n"); d = publish.make()[0]; m = d["machines"]
        self.assertEqual(m["arm"]["outdated"], {"life": ["c_expert"]}); self.assertEqual(m["x86"]["outdated"], {})
        t = m["arm"]["programs"]["life"]["small-1core"]["times"]; self.assertNotIn("vs_expert", t["lean_native"]); self.assertIn("vs_naive", t["lean_native"]); self.assertIn("vs_expert", m["x86"]["programs"]["life"]["small-1core"]["times"]["lean_native"])
        self.cli("write"); self.cli("check")
        with self.assertRaises(SystemExit) as e: self.cli("check", "--fresh", "100000")
        self.assertIn("life has changed", str(e.exception))
    def test_an_old_run_is_stale(self):
        d = publish.make()[0]; day = lambda n: datetime.datetime(2026, 12, 26, 1, tzinfo=datetime.timezone.utc) + datetime.timedelta(n)
        self.assertEqual(list(publish.stale(d, 30, day(30))), []); self.assertEqual(len(list(publish.stale(d, 30, day(31)))), 2)
if __name__ == "__main__": unittest.main()
