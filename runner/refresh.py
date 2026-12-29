"""Track lean-native main, pin runner/lanes.json, and integrate validated machine runs.

Usage:
  runner/refresh.py status [--lean-native-dir DIR] [--max-behind N] [--require-current] [--json]
  runner/refresh.py pin COMMIT [--arch x86_64|aarch64] [--lane ID] [--lean-native-dir DIR]
  runner/refresh.py integrate [--x86-run FILE] [--x86-layouts FILE] [--arm-run FILE] [--arm-layouts FILE]
                              [--fresh DAYS] [--sync-website] [--website-repo OWNER/REPO]
"""
import argparse, datetime, json, os, re, shutil, subprocess, sys
from pathlib import Path
import accept, host, publish
from suite import PROGRAMS, lanes_on

ARCH_OF = {"x86": "x86_64", "arm": "aarch64"}
MACHINE_SLUG = {"x86": "lean-ci", "arm": "spark"}


def lean_native_dir(arg=None):
    return Path(arg or os.environ.get("LEAN_NATIVE_DIR") or publish.ROOT.parent / "lean-native").resolve()


def ln_git(ln_dir, *a, ok=(0,)):
    r = subprocess.run(["git", "-C", ln_dir, *a], capture_output=True, text=True)
    if r.returncode not in ok:
        raise SystemExit(f"git -C {ln_dir} {' '.join(a)}: {r.stderr.strip()}")
    return r


def main_head(ln_dir):
    for ref in ("refs/remotes/origin/main", "refs/heads/main", "HEAD"):
        r = ln_git(ln_dir, "rev-parse", "--verify", ref, ok=(0, 128))
        if r.returncode == 0 and re.fullmatch("[0-9a-f]{40}", r.stdout.strip()):
            return r.stdout.strip()
    raise SystemExit(f"{ln_dir}: cannot resolve lean-native main commit")


def commits_behind(ln_dir, older, newer):
    if older == newer:
        return 0
    r = ln_git(ln_dir, "rev-list", "--count", f"{older}..{newer}", ok=(0, 128))
    return int(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip().isdigit() else None


def status_data(ln_dir, now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc)
    head = main_head(ln_dir)
    lanes_path = publish.ROOT / "runner/lanes.json"
    lanes_text = lanes_path.read_text()
    dataset = json.loads((publish.ROOT / "results/dataset.json").read_text())
    machines = {}
    for key, arch in ARCH_OF.items():
        pinned = next(l["commit"] for l in lanes_on(arch, lanes_text) if l["id"] == "lean_native")
        m = dataset["machines"][key]
        published_commit = m["lanes"]["lean_native"]["commit"]
        lay = dataset.get("layouts", {}).get(key, {})
        age_days = round((now - datetime.datetime.fromisoformat(m["date"])).total_seconds() / 86400, 2)
        machines[key] = {
            "arch": arch,
            "host": m["host"]["machine"],
            "file": m["file"],
            "date": m["date"],
            "age_days": age_days,
            "lanes_pinned_commit": pinned,
            "published_commit": published_commit,
            "layouts_commit": lay.get("commit"),
            "layouts_missing": lay.get("missing"),
            "behind_main": commits_behind(ln_dir, published_commit, head),
            "pinned_behind_main": commits_behind(ln_dir, pinned, head),
        }
    return {
        "lean_native_main": head,
        "up_to_date": all(m["published_commit"] == head and m["lanes_pinned_commit"] == head and m["layouts_commit"] == head for m in machines.values()),
        "machines": machines,
    }


def cmd_status(a):
    info = status_data(lean_native_dir(a.lean_native_dir))
    if a.json:
        print(json.dumps(info, indent=2))
    else:
        print(f"lean-native main: {info['lean_native_main']}")
        for key, m in info["machines"].items():
            behind = "?" if m["behind_main"] is None else f"{m['behind_main']} commits"
            lay = "ok" if m["layouts_commit"] == m["published_commit"] else (m["layouts_missing"] or "mismatch")
            print(f"  {key:3} ({m['arch']:7}): published {m['published_commit'][:12]} ({behind} behind, {m['age_days']}d old), pinned {m['lanes_pinned_commit'][:12]}, layouts {lay}")
    bad = []
    if a.require_current and not info["up_to_date"]:
        bad.append("published dataset is behind lean-native main")
    if a.max_behind is not None:
        for key, m in info["machines"].items():
            if m["behind_main"] is None or m["behind_main"] > a.max_behind:
                bad.append(f"{key} is {m['behind_main']} commits behind lean-native main (limit {a.max_behind})")
    if bad:
        raise SystemExit("STALE:\n  " + "\n  ".join(bad))


def cmd_pin(a):
    if not re.fullmatch("[0-9a-f]{40}", a.commit):
        raise SystemExit(f"expected a 40-character commit hash, got: {a.commit}")
    ln_dir = lean_native_dir(a.lean_native_dir)
    if a.lane == "lean_native" and ln_dir.exists():
        k = accept.kind(a.commit, str(ln_dir), {})
        if k != "production":
            raise SystemExit(f"{a.commit[:12]} is {k}, not a production commit on lean-native main")
    lanes_path = publish.ROOT / "runner/lanes.json"
    entries = json.loads(lanes_path.read_text())
    entry = next((e for e in entries if e["id"] == a.lane), None)
    if not entry:
        raise SystemExit(f"no lane named {a.lane} in runner/lanes.json")
    if a.arch:
        other = "aarch64" if a.arch == "x86_64" else "x86_64"
        base_commit = entry.get("commit")
        if base_commit and other not in entry:
            entry[other] = {**entry.get(other, {}), "commit": base_commit}
        entry[a.arch] = {**entry.get(a.arch, {}), "commit": a.commit}
        if entry.get("x86_64", {}).get("commit") == entry.get("aarch64", {}).get("commit") == a.commit:
            for side in ("x86_64", "aarch64"):
                entry[side].pop("commit", None)
                if not entry[side]:
                    entry.pop(side)
            entry["commit"] = a.commit
        else:
            entry.pop("commit", None)
    else:
        for side in ("x86_64", "aarch64"):
            if side in entry:
                entry[side].pop("commit", None)
                if not entry[side]:
                    entry.pop(side)
        entry["commit"] = a.commit
    lanes_path.write_text(json.dumps(entries, indent=1) + "\n")
    print(f"pinned {a.lane}" + (f" ({a.arch})" if a.arch else "") + f" -> {a.commit}")


def check_layout_file(path, key, expected_commit):
    r = json.loads(Path(path).read_text())
    want_machine = publish.MACHINES[key][0]
    if r.get("schema") != "native-benchmarks.layouts.v1":
        raise SystemExit(f"{path}: unexpected layout schema {r.get('schema')}")
    if r.get("host", {}).get("machine") != want_machine:
        raise SystemExit(f"{path}: measured on {r.get('host', {}).get('machine')}, expected {want_machine}")
    if r.get("lean_native") != expected_commit:
        raise SystemExit(f"{path}: measured lean-native {r.get('lean_native')}, expected {expected_commit}")
    if len(r.get("seeds", [])) < 9 or set(r.get("programs", {})) != set(PROGRAMS):
        raise SystemExit(f"{path}: incomplete seeds or programs")
    return r


def archive_previous_layout(dest):
    if not dest.exists():
        return
    old = json.loads(dest.read_text())
    old_commit = old.get("lean_native", "")[:7]
    if not old_commit:
        return
    archive = dest.with_name(f"{dest.stem}-{old_commit}.json")
    if not archive.exists():
        shutil.copyfile(dest, archive)


def cmd_integrate(a):
    pairs = [("x86", a.x86_run, a.x86_layouts), ("arm", a.arm_run, a.arm_layouts)]
    if not any(run_f or lay_f for _, run_f, lay_f in pairs):
        raise SystemExit("give at least one --x86-run/--arm-run or --x86-layouts/--arm-layouts file")
    staged_runs = []
    for key, run_f, lay_f in pairs:
        expected_commit = None
        if run_f:
            src = Path(run_f)
            r = json.loads(src.read_text())
            probs = list(publish.invalid(r, key))
            if probs:
                raise SystemExit(f"{src} is invalid for {key}:\n  " + "\n  ".join(probs))
            expected_commit = r["lanes"]["lean_native"]["commit"]
            dest = publish.ROOT / "results/runs" / src.name
            dest.parent.mkdir(parents=True, exist_ok=True)
            if src.resolve() != dest.resolve():
                shutil.copyfile(src, dest)
            staged_runs.append((key, dest))
        if lay_f:
            if expected_commit is None:
                arch = ARCH_OF[key]
                expected_commit = next(l["commit"] for l in lanes_on(arch, (publish.ROOT / "runner/lanes.json").read_text()) if l["id"] == "lean_native")
            check_layout_file(lay_f, key, expected_commit)
            dest = publish.ROOT / publish.LAYOUTS[key]
            dest.parent.mkdir(parents=True, exist_ok=True)
            if Path(lay_f).resolve() != dest.resolve():
                archive_previous_layout(dest)
                shutil.copyfile(lay_f, dest)
    with _argv(["publish.py", "write"]):
        publish.main()
    with _argv(["publish.py", "check", "--fresh", str(a.fresh)]):
        publish.main()
    if a.sync_website:
        subprocess.run(["gh", "workflow", "run", "benchmark-data.yml", "-R", a.website_repo], check=True)
        print(f"dispatched benchmark-data.yml on {a.website_repo}")


class _argv:
    def __init__(self, argv):
        self.argv = argv
    def __enter__(self):
        self.old = sys.argv
        sys.argv = self.argv
    def __exit__(self, *exc):
        sys.argv = self.old


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    st = sub.add_parser("status", help="compare published dataset and lanes.json against lean-native main")
    st.add_argument("--lean-native-dir")
    st.add_argument("--max-behind", type=int)
    st.add_argument("--require-current", action="store_true")
    st.add_argument("--json", action="store_true")
    st.set_defaults(fn=cmd_status)

    pn = sub.add_parser("pin", help="advance a lane commit in runner/lanes.json")
    pn.add_argument("commit")
    pn.add_argument("--arch", choices=["x86_64", "aarch64"])
    pn.add_argument("--lane", default="lean_native")
    pn.add_argument("--lean-native-dir")
    pn.set_defaults(fn=cmd_pin)

    ig = sub.add_parser("integrate", help="validate run/layout artifacts, rewrite dataset.json/RESULTS.md/PROGRESS.md, and check freshness")
    ig.add_argument("--x86-run")
    ig.add_argument("--x86-layouts")
    ig.add_argument("--arm-run")
    ig.add_argument("--arm-layouts")
    ig.add_argument("--fresh", type=int, default=7)
    ig.add_argument("--sync-website", action="store_true")
    ig.add_argument("--website-repo", default="lfglabs-dev/lfg_marketing")
    ig.set_defaults(fn=cmd_integrate)

    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
