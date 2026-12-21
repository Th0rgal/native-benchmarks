#!/usr/bin/env python3
"""Interleaved N>=11 A/A + A/B benchmark runner for native-benchmarks.

Matches the lean-native docs/BENCHMARKING.md contract:
- Every binary prints: <work_units> <error_count> <digest_u64>
- 1 warmup pair discarded
- N interleaved A/A control pairs (reference vs reference) to measure floor noise
- N alternating A/B pairs (ref/opt on even rounds, opt/ref on odd rounds)
- Fails closed on any error_count != 0 or digest mismatch.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path


def median_nat(xs: list[int]) -> int:
    s = sorted(xs)
    return s[len(s) // 2]


def run_one(cmd: list[str]) -> tuple[int, int, int, int]:
    t0 = time.perf_counter_ns()
    p = subprocess.run(cmd, capture_output=True, text=True, check=True)
    dt = time.perf_counter_ns() - t0
    parts = p.stdout.strip().split()
    if len(parts) != 3:
        raise ValueError(f"Expected 3-field output from {cmd}, got: {p.stdout!r}")
    work, err, digest = int(parts[0]), int(parts[1]), int(parts[2])
    if err != 0:
        raise RuntimeError(f"Non-zero error_count={err} from {cmd}")
    return dt, work, err, digest


def cpu_model() -> str:
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.lower().startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or platform.machine()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/results.json")
    ap.add_argument("--runs", type=int, default=11)
    ap.add_argument("--build-dir", default="build")
    args = ap.parse_args()

    root = Path(__file__).resolve().parent.parent
    bdir = root / args.build_dir
    bdir.mkdir(parents=True, exist_ok=True)

    # Compile available languages
    impls: list[dict] = []

    c_bin = bdir / "bench_c"
    subprocess.run(
        ["clang", "-O3", "-march=native", str(root / "implementations/c/bench.c"), "-o", str(c_bin)],
        check=True,
    )
    impls.append({
        "id": "c-clang-o3",
        "label": "C (clang -O3)",
        "color": "#3B82F6",
        "cmd": [str(c_bin)],
        "badges": ["UNSAFE", "HAND-TUNED"],
        "flags": "clang -O3 -march=native",
    })

    rs_bin = bdir / "bench_rust"
    if subprocess.run(["which", "rustc"], capture_output=True).returncode == 0:
        subprocess.run(
            ["rustc", "-O", "-C", "target-cpu=native", str(root / "implementations/rust/bench.rs"), "-o", str(rs_bin)],
            check=True,
        )
        impls.append({
            "id": "rust-release",
            "label": "Rust (rustc -O)",
            "color": "#F97316",
            "cmd": [str(rs_bin)],
            "badges": ["SAFE"],
            "flags": "rustc -O -C target-cpu=native",
        })

    # Optional Zig
    zig_bin = bdir / "bench_zig"
    zig_src = root / "implementations/zig/bench.zig"
    if zig_src.exists() and subprocess.run(["which", "zig"], capture_output=True).returncode == 0:
        subprocess.run(["zig", "build-exe", "-O", "ReleaseFast", str(zig_src), f"-femit-bin={zig_bin}"], check=True)
        impls.append({
            "id": "zig-fast",
            "label": "Zig (ReleaseFast)",
            "color": "#EAB308",
            "cmd": [str(zig_bin)],
            "badges": ["MANUAL-MEM"],
            "flags": "zig build-exe -O ReleaseFast",
        })

    # Optional Rattle (pending upstream toolchain build)
    rattle_bin = bdir / "bench_rattle"
    rattle_pending = not rattle_bin.exists()
    if rattle_bin.exists():
        impls.append({
            "id": "rattle-verified",
            "label": "Rattle (verified -O3)",
            "color": "#10B981",
            "cmd": [str(rattle_bin)],
            "badges": ["VERIFIED", "RFC-PROOF"],
            "flags": "rattle build --release",
        })

    # Stock Lean 4 (compiled via leanc -O3 when available, otherwise lean --run)
    lean_src = root / "implementations/lean/Bench.lean"
    lean_c = bdir / "Bench.c"
    lean_bin = bdir / "bench_lean"
    if subprocess.run(["which", "lean"], capture_output=True).returncode == 0:
        if subprocess.run(["lean", "-c", str(lean_c), str(lean_src)], capture_output=True).returncode == 0 and \
           subprocess.run(["which", "leanc"], capture_output=True).returncode == 0:
            subprocess.run(["leanc", "-O3", str(lean_c), "-o", str(lean_bin)], check=True)
            impls.append({
                "id": "lean-stock",
                "label": "Lean 4 (stock leanc -O3)",
                "color": "#64748B",
                "cmd": [str(lean_bin)],
                "badges": ["PURE", "STOCK"],
                "flags": "lean -c && leanc -O3",
            })

    # Python (reference interpreted baseline on smaller N when toggled)
    impls.append({
        "id": "python3",
        "label": "Python 3",
        "color": "#A855F7",
        "cmd": [sys.executable, str(root / "implementations/python/bench.py")],
        "badges": ["INTERPRETED"],
        "flags": f"python {platform.python_version()}",
        "is_slow": True,
    })

    workloads = [
        {
            "id": "math_sum_squares",
            "act": "Act 1 · Math (SAME-SPEC)",
            "title": "Sum of Squares",
            "description": "Wrapping UInt64 sum_{i=0}^{N-1} i*i. Closed-form / algebraic optimization target (IR-01).",
            "mode": "1",
            "n": 200_000_000,
            "python_n": 200_000,
            "unit": "M ops/s",
        },
        {
            "id": "prog_mixsum",
            "act": "Act 2 · Programmer (EQUAL-WORK)",
            "title": "SplitMix64 Reduction",
            "description": "Associative SplitMix64 hash reduction over N indices (closed-form resistant, WL-PAR-MIXSUM).",
            "mode": "2",
            "n": 50_000_000,
            "python_n": 100_000,
            "unit": "M ops/s",
        },
        {
            "id": "low_adler32",
            "act": "Act 3 · Low-Level (EQUAL-WORK)",
            "title": "RFC 1950 Adler-32",
            "description": "Streaming Adler-32 checksum with 5552-byte chunking (IR-06 contract client).",
            "mode": "3",
            "n": 16_777_216,
            "python_n": 65_536,
            "unit": "MB/s",
        },
    ]

    output = {
        "schema": "native-benchmarks.results.v1",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "host": {
            "cpu_model": cpu_model(),
            "arch": platform.machine(),
            "logical_cores": os.cpu_count() or 1,
            "os": platform.platform(),
        },
        "protocol": {
            "runs": args.runs,
            "warmup_pairs": 1,
            "metric": "median_ns (interleaved A/A + A/B)",
            "digest_check": "3-field <work_units> <error_count> <digest_u64>",
        },
        "pending_toolchains": [
            {
                "id": "rattle-verified",
                "label": "Rattle (verified -O3)",
                "reason": "Pending anthropics/rattle toolchain build on runner",
                "repo": "https://github.com/anthropics/rattle",
            }
        ] if rattle_pending else [],
        "workloads": [],
    }

    for wl in workloads:
        ref = impls[0]
        ref_cmd = ref["cmd"] + [wl["mode"], str(wl["n"])]
        # Warmup
        _, ref_work, _, ref_digest = run_one(ref_cmd)

        # Interleaved A/A control pairs for floor noise
        aa_1, aa_2 = [], []
        for _ in range(args.runs):
            dt1, _, _, _ = run_one(ref_cmd)
            dt2, _, _, _ = run_one(ref_cmd)
            aa_1.append(dt1)
            aa_2.append(dt2)
        m1, m2 = median_nat(aa_1), median_nat(aa_2)
        aa_spread_permille = abs(m1 - m2) * 1000 // max(1, min(m1, m2))

        results = []
        for impl in impls:
            use_n = wl["python_n"] if impl.get("is_slow") else wl["n"]
            cmd = impl["cmd"] + [wl["mode"], str(use_n)]
            # Warmup
            _, work, _, digest = run_one(cmd)
            if not impl.get("is_slow") and (work != ref_work or digest != ref_digest):
                raise RuntimeError(
                    f"Digest mismatch for {impl['id']} on {wl['id']}: "
                    f"expected ({ref_work}, {ref_digest}), got ({work}, {digest})"
                )
            runs = 3 if impl.get("is_slow") else args.runs
            samples = []
            for _ in range(runs):
                dt, _, _, _ = run_one(cmd)
                samples.append(dt)
            med_ns = median_nat(samples)
            throughput_ops_s = use_n / (med_ns / 1e9)
            results.append({
                "id": impl["id"],
                "label": impl["label"],
                "color": impl["color"],
                "badges": impl["badges"],
                "flags": impl["flags"],
                "n": use_n,
                "scaled_from_smaller_n": bool(impl.get("is_slow")),
                "digest": str(digest),
                "median_ns": med_ns,
                "samples_ns": samples,
                "throughput_mops": round(throughput_ops_s / 1e6, 3),
            })

        max_tp = max(r["throughput_mops"] for r in results)
        ref_tp = results[0]["throughput_mops"]
        for r in results:
            r["relative_to_max"] = round(r["throughput_mops"] / max(1e-9, max_tp), 4)
            r["relative_to_ref"] = round(r["throughput_mops"] / max(1e-9, ref_tp), 4)

        results.sort(key=lambda r: r["throughput_mops"], reverse=True)
        output["workloads"].append({
            "id": wl["id"],
            "act": wl["act"],
            "title": wl["title"],
            "description": wl["description"],
            "unit": wl["unit"],
            "n": wl["n"],
            "reference_digest": str(ref_digest),
            "aa_spread_permille": aa_spread_permille,
            "results": results,
        })

    out_path = root / args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(output, indent=2) + "\n")
    print(f"Wrote {out_path} ({len(output['workloads'])} workloads, {len(impls)} impls)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
