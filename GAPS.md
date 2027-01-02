# What lean-native is missing

Measured on 2027-01-02 with lean-native `323bf2d` (LLVM only, no prepared kernels) on the DGX Spark. Gap = lean-native time / expert C time for the small input on one Cortex-X925 core, 11 rounds; every sample is in [`results/runs/2027-01-02-1-spark.json`](results/runs/2027-01-02-1-spark.json). The columns for the earlier dates are from lean-native `258c07f` ([samples](results/runs/2026-12-27-3-spark.json)) and `2c3b3bd` ([samples](results/history/2026-12-23-spark.json)); the expert C of several programs became faster after 23 December, so a gap can grow although lean-native did not get slower.

| Program | Gap | On 27 December | On 23 December | Time against stock Lean | Missing compiler feature |
|:--|--:|--:|--:|--:|:--|
| divisor_sum | 9.3x | 10,390x | 4,330x | 0.0009 | factor n instead of trying divisors; the search already stops at √n |
| walsh_hadamard | 2,033x | 2,042x | 1,654x | 0.41 | factor the double loop into butterflies, n² → n log n |
| max_subarray | 48x | 4,327x | 8,581x | 0.0062 | SIMD and unboxed arrays; the double loop is one pass now |
| pipeline | 5.1x | 47x | 45x | 0.10 | SIMD; the four passes are one loop now |
| chacha20 | 30x | 34x | 56x | 0.65 | compute independent blocks side by side in SIMD |
| matmul | 55x | 56x | 240x | 0.49 | tile and pack the triple loop, SIMD, GPU |
| life | 1,024x | 1,054x | 1,069x | 0.44 | 64 cells per word with bit-sliced adders |
| histogram | 4.8x | 49x | 636x | 0.0075 | private tables; all 256 values are counted in one pass now |
| compaction | 22x | 22x | 9.6x | 1.03 | SIMD filter with packed writes |
| lower_bound | 186x | 210x | 81x | 0.31 | use the sortedness proof to search by halving |
| crc32c | 255x | 558x | 477x | 0.45 | fold many bytes at once with carry-less multiplication |
| nqueens | 27x | 28x | 24x | 1.10 | represent attacked columns as bitmasks |
| expr_trees | 5.1x | 25x | 14.3x | 0.20 | not analysed again; the eight passes are one walk now |

lean-native now changes how five of the 13 programs compute, by rewrite rules that are on by default: it joins the stages of `pipeline` into one loop ([#524](https://github.com/lfglabs-dev/lean-native/pull/524), [#530](https://github.com/lfglabs-dev/lean-native/pull/530)), fills the table of `histogram` in one pass ([#535](https://github.com/lfglabs-dev/lean-native/pull/535)), joins the passes of `expr_trees` into one walk ([#538](https://github.com/lfglabs-dev/lean-native/pull/538)), and since [#560](https://github.com/lfglabs-dev/lean-native/pull/560) looks for the divisors of `divisor_sum` only up to √n and finds the best segment of `max_subarray` in one pass. These five went from 47, 49, 25, 10,390 and 4,327 times the time of expert C to 5.1, 4.8, 5.1, 9.3 and 48 times. Each rule looks for a pattern in the program, not for its name, and Lean's kernel checks a proof of every rewritten function. This suite was known when the rules were written, so it does not show how often such patterns occur in other programs. The other eight still run the algorithm of the source, so most of their gap is the algorithm, SIMD and memory layout.

Against stock Lean, lean-native takes 0.14 of the time over all 13 programs (geometric mean; 0.59 on 27 December), or 0.29 without `divisor_sum` and `max_subarray`. It is slower than stock Lean on `compaction` (1.03) and `nqueens` (1.10). `matmul` takes 995 µs, against 984 µs on 27 December; its time depends much on where the code lies in memory. On `expr_trees`, naive Lean was already 6 times as fast as naive C, probably because it reuses nodes in place where C frees and allocates.

## Features, by programs helped

| Feature | Issue | Programs | Which |
|:--|:--|--:|:--|
| Threads for independent loops and associative folds | [#355](https://github.com/lfglabs-dev/lean-native/issues/355) | 9 | walsh_hadamard, pipeline, life, histogram, compaction, lower_bound, crc32c, nqueens, expr_trees |
| Unboxed arrays: 4-byte words instead of 8-byte slots | [#356](https://github.com/lfglabs-dev/lean-native/issues/356) | 6 | walsh_hadamard, max_subarray, pipeline, matmul, compaction, lower_bound |
| SIMD for independent loop iterations | [#353](https://github.com/lfglabs-dev/lean-native/issues/353) | 6 | chacha20, pipeline, life, histogram, compaction, lower_bound |
| GPU: PTX from the same loops | [#354](https://github.com/lfglabs-dev/lean-native/issues/354) | 5 | chacha20, matmul, life, histogram, compaction |
| Fusion of several passes (on `main` for these two programs) | [#357](https://github.com/lfglabs-dev/lean-native/issues/357) | 2 | pipeline, expr_trees |
| Skipping useless iterations (on `main` for `divisor_sum`) | [#360](https://github.com/lfglabs-dev/lean-native/issues/360) | 2 | divisor_sum, lower_bound |
| Sharing work between repeated scans (on `main` for `histogram`) | [#361](https://github.com/lfglabs-dev/lean-native/issues/361) | 2 | histogram, walsh_hadamard |
| Bit-level data | [#362](https://github.com/lfglabs-dev/lean-native/issues/362) | 2 | life, nqueens |
| Loop tiling | [#358](https://github.com/lfglabs-dev/lean-native/issues/358) | 1 | matmul |
| Segment summaries (on `main` for `max_subarray`) | [#359](https://github.com/lfglabs-dev/lean-native/issues/359) | 1 | max_subarray |
| Linear bit folds | [#363](https://github.com/lfglabs-dev/lean-native/issues/363) | 1 | crc32c |

Threads alone give at most 10x here, and most gaps are far larger, so the algorithm rules matter most per program. The shared features decide how close the result gets to expert C afterwards.

