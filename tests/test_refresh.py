"""Tests of runner/refresh.py (drift status, per-arch/global pinning, and validated integration). Usage: python3 tests/test_refresh.py"""
import datetime, hashlib, json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "runner"))
sys.path.insert(0, str(ROOT / "tests"))
sys.dont_write_bytecode = True

import accept, publish, refresh
from suite import PROGRAMS, lanes_on
import test_publish


def make_layout(key, commit, suite):
    return {
        "schema": "native-benchmarks.layouts.v1",
        "date": "2026-12-29T00:00:00Z",
        "host": {"machine": publish.MACHINES[key][0], "cpu": "cpu"},
        "suite": suite,
        "lean_native": commit,
        "target_cpu": "default",
        "input": "small",
        "cpus": [1],
        "seeds": list(range(9)),
        "programs": {
            p: {
                "c_naive": {"median_ns": 100.0, "factors": [1.0] * 9, "spread": 1.02, "iterations": 4, "answer": ["1", "2", "3"], "dropped": [], "samples_ns": [[100.0] * 7] * 9},
                "c_expert": {"median_ns": 50.0, "factors": [1.0] * 9, "spread": 1.01, "iterations": 4, "answer": ["1", "2", "3"], "dropped": [], "samples_ns": [[50.0] * 7] * 9},
                "lean_stock": {"median_ns": 200.0, "factors": [1.0] * 9, "spread": 1.04, "iterations": 4, "answer": ["1", "2", "3"], "dropped": [], "samples_ns": [[200.0] * 7] * 9},
                "lean_native": {"median_ns": 120.0, "factors": [1.0] * 9, "spread": 1.03, "iterations": 4, "answer": ["1", "2", "3"], "dropped": [], "samples_ns": [[120.0] * 7] * 9},
            }
            for p in PROGRAMS
        },
    }


class RefreshTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.top = Path(tempfile.mkdtemp())
        cls.addClassCleanup(shutil.rmtree, cls.top)
        cls.src = cls.top / "src"
        subprocess.run(["git", "clone", "-q", "--shared", ROOT, cls.src], check=True)
        for k, v in (("user.email", "t@t"), ("user.name", "t"), ("commit.gpgsign", "false")):
            subprocess.run(["git", "-C", cls.src, "config", k, v], check=True)
        cls.ln = cls.top / "ln"
        cls.ln.mkdir()
        subprocess.run(["git", "-C", cls.ln, "init", "-q", "-b", "main"], check=True)
        for k, v in (("user.email", "t@t"), ("user.name", "t"), ("commit.gpgsign", "false")):
            subprocess.run(["git", "-C", cls.ln, "config", k, v], check=True)
        (cls.ln / "f").write_text("0")
        subprocess.run(["git", "-C", cls.ln, "add", "f"], check=True)
        subprocess.run(["git", "-C", cls.ln, "commit", "-q", "-m", "c0"], check=True)
        cls.c0 = subprocess.run(["git", "-C", cls.ln, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        (cls.ln / "f").write_text("1")
        subprocess.run(["git", "-C", cls.ln, "commit", "-qam", "c1"], check=True)
        cls.c1 = subprocess.run(["git", "-C", cls.ln, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()

    def setUp(self):
        self.d = self.src
        subprocess.run(["git", "-C", self.d, "checkout", "-q", "--force", "HEAD"], check=True)
        subprocess.run(["git", "-C", self.d, "clean", "-qfd", "results"], check=True)
        for f in (self.d / "results/runs").glob("*.json"):
            f.unlink()
        for a in (
            mock.patch.object(publish, "ROOT", self.d),
            mock.patch.object(publish, "lanes_on", lambda arch, text=None: lanes_on(arch, text or (self.d / "runner/lanes.json").read_text())),
            mock.patch.object(accept, "kind", lambda c, repo, s=None: "prototype" if s or c in test_publish.PROTOTYPES else "production"),
        ):
            a.start()
            self.addCleanup(a.stop)

    def commit_suite(self, msg="suite"):
        subprocess.run(["git", "-C", self.d, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.d, "commit", "-q", "--allow-empty", "-m", msg], check=True)
        return subprocess.run(["git", "-C", self.d, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()

    def cli(self, *a):
        with mock.patch.object(sys, "argv", ["refresh.py", *a]):
            refresh.main()

    def make_run_for_pinned(self, key, suite, date="2026-12-29T01:00:00Z"):
        arch = "x86_64" if key == "x86" else "aarch64"
        pinned = next(l["commit"] for l in lanes_on(arch, (self.d / "runner/lanes.json").read_text()) if l["id"] == "lean_native")
        r = test_publish.run(key, suite, date=date)
        r["versions"]["lean-native"] = pinned
        r["lanes"]["lean_native"]["commit"] = pinned
        return r

    def test_pin_per_arch_and_collapse_when_equal(self):
        self.cli("pin", self.c0, "--lean-native-dir", str(self.ln))
        self.assertEqual(lanes_on("x86_64", (self.d / "runner/lanes.json").read_text())[0]["commit"], self.c0)
        self.cli("pin", self.c1, "--arch", "aarch64", "--lean-native-dir", str(self.ln))
        self.assertEqual(lanes_on("x86_64", (self.d / "runner/lanes.json").read_text())[0]["commit"], self.c0)
        self.assertEqual(lanes_on("aarch64", (self.d / "runner/lanes.json").read_text())[0]["commit"], self.c1)
        self.cli("pin", self.c1, "--arch", "x86_64", "--lean-native-dir", str(self.ln))
        raw = json.loads((self.d / "runner/lanes.json").read_text())[0]
        self.assertEqual(raw["commit"], self.c1)
        self.assertNotIn("x86_64", raw)
        self.assertNotIn("aarch64", raw)

    def test_pin_rejects_prototype_commit_for_production_lane(self):
        proto = "1" * 40
        with self.assertRaisesRegex(SystemExit, "prototype"):
            self.cli("pin", proto, "--lean-native-dir", str(self.ln))

    def test_integrate_and_status_roundtrip(self):
        self.cli("pin", self.c0, "--lean-native-dir", str(self.ln))
        s0 = self.commit_suite("pin c0")
        staging = self.top / "staging"
        staging.mkdir(exist_ok=True)
        for key in ("x86", "arm"):
            (staging / f"2026-12-28-{key}.json").write_text(json.dumps(self.make_run_for_pinned(key, s0, "2026-12-28T12:00:00Z")))
            (staging / f"{key}-lay0.json").write_text(json.dumps(make_layout(key, self.c0, s0)))
        self.cli(
            "integrate",
            "--x86-run", str(staging / "2026-12-28-x86.json"),
            "--x86-layouts", str(staging / "x86-lay0.json"),
            "--arm-run", str(staging / "2026-12-28-arm.json"),
            "--arm-layouts", str(staging / "arm-lay0.json"),
            "--fresh", "7",
        )
        st0 = refresh.status_data(self.ln, now=datetime.datetime(2026, 12, 29, tzinfo=datetime.timezone.utc))
        self.assertFalse(st0["up_to_date"])
        self.assertEqual(st0["machines"]["x86"]["behind_main"], 1)
        with self.assertRaisesRegex(SystemExit, "STALE"):
            self.cli("status", "--lean-native-dir", str(self.ln), "--require-current")

        self.cli("pin", self.c1, "--lean-native-dir", str(self.ln))
        s1 = self.commit_suite("pin c1")
        for key in ("x86", "arm"):
            (staging / f"2026-12-29-{key}.json").write_text(json.dumps(self.make_run_for_pinned(key, s1, "2026-12-29T01:00:00Z")))
            (staging / f"{key}-lay1.json").write_text(json.dumps(make_layout(key, self.c1, s1)))
        with mock.patch("subprocess.run", wraps=subprocess.run) as sp:
            self.cli(
                "integrate",
                "--x86-run", str(staging / "2026-12-29-x86.json"),
                "--x86-layouts", str(staging / "x86-lay1.json"),
                "--arm-run", str(staging / "2026-12-29-arm.json"),
                "--arm-layouts", str(staging / "arm-lay1.json"),
                "--fresh", "7",
            )
            self.assertFalse(any("benchmark-data.yml" in " ".join(map(str, c.args[0])) for c in sp.call_args_list))
        self.assertTrue((self.d / f"results/checks/lean-ci-code-layouts-{self.c0[:7]}.json").exists())
        self.assertTrue((self.d / f"results/checks/spark-code-layouts-{self.c0[:7]}.json").exists())
        st1 = refresh.status_data(self.ln, now=datetime.datetime(2026, 12, 29, 2, tzinfo=datetime.timezone.utc))
        self.assertTrue(st1["up_to_date"])
        self.cli("status", "--lean-native-dir", str(self.ln), "--require-current", "--max-behind", "0")

    def test_integrate_rejects_mismatched_layout_commit(self):
        self.cli("pin", self.c1, "--lean-native-dir", str(self.ln))
        s1 = self.commit_suite("pin c1")
        bad_lay = self.top / "bad-lay.json"
        bad_lay.write_text(json.dumps(make_layout("arm", self.c0, s1)))
        with self.assertRaisesRegex(SystemExit, "expected " + self.c1):
            self.cli("integrate", "--arm-layouts", str(bad_lay))


if __name__ == "__main__":
    unittest.main()
