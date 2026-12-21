# `native-benchmarks`

Reproducible compiler & machine-code performance races comparing **C (`clang -O3`)**, **Rust (`rustc -O`)**, **Zig (`ReleaseFast`)**, **Rattle (`verified -O3`)**, **Stock Lean 4 (`leanc -O3`)**, **`lean-native`**, and **Python 3** on identical hardware using an interleaved `N >= 11` A/A + A/B harness with 64-bit digest validation.

**Interactive Playground:** [veritylabs.dev/lean-native-benchmark](https://veritylabs.dev/lean-native-benchmark)

## Races (Animated Zero-JS SVGs)

Click any race to open the interactive playground (`Bouncing Balls` / `Sprint` / `Linear` vs `Log` / `0.5×–5×` playback / source & flags).

### Act 1 · Math Optimization (`SAME-SPEC`)
[![Sum of Squares benchmark race](./assets/race-math_sum_squares.svg)](https://veritylabs.dev/lean-native-benchmark)

### Act 2 · Programmer Optimization (`EQUAL-WORK`)
[![SplitMix64 Reduction benchmark race](./assets/race-prog_mixsum.svg)](https://veritylabs.dev/lean-native-benchmark)

### Act 3 · Low-Level Optimization (`EQUAL-WORK`)
[![RFC 1950 Adler-32 benchmark race](./assets/race-low_adler32.svg)](https://veritylabs.dev/lean-native-benchmark)

## Methodology

Every benchmark binary implements the identical `<work_units> <error_count> <digest_u64>` contract from [`lean-native/docs/BENCHMARKING.md`](https://github.com/Th0rgal/lean-native/blob/main/docs/BENCHMARKING.md):
- **1 warmup pair** discarded before measurement.
- **`N >= 11` interleaved A/A control pairs** measure floor noise (`aa_spread_permille`).
- **`N >= 11` alternating A/B trials** compute median latency and throughput.
- **Fail-closed digest verification:** any mismatch in `work_units` or `digest_u64`, or any `error_count != 0`, aborts the run.

## Rattle Status

[Rattle](https://github.com/anthropics/rattle) is included as a first-class competitor in `implementations/rattle/` and will be enabled automatically once the `rattle` compiler binary is built on the `lean.ci` runner (`build/bench_rattle`).

## Reproduce Locally

```bash
python3 runner/run_bench.py --runs 11
python3 assets/generate_svg.py
```

Raw validated output is written to [`results/results.json`](./results/results.json).
