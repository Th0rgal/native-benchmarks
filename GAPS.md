# What lean-native is missing

Measured on 2027-01-02 with lean-native `9e0154f` (LLVM only, no prepared kernels) on the DGX Spark. Gap = lean-native time / expert C time for the small input on one Cortex-X925 core, 11 rounds; every sample is in [`results/runs/2027-01-02-3-spark.json`](results/runs/2027-01-02-3-spark.json). The columns for the earlier dates are from lean-native `258c07f` ([samples](results/runs/2026-12-27-3-spark.json)) and `2c3b3bd` ([samples](results/history/2026-12-23-spark.json)); the expert C of several programs became faster after 23 December, so a gap can grow although lean-native did not get slower.

| Program | Gap | On 27 December | On 23 December | Time against stock Lean | Missing compiler feature |
|:--|--:|--:|--:|--:|:--|
| divisor_sum | 10.3x | 10,390x | 4,330x | 0.0009 | factor n instead of trying divisors; the search already stops at √n |
| walsh_hadamard | 54x | 2,042x | 1,654x | 0.01 | SIMD and unboxed arrays; the double loop is an n log n butterfly now |
| max_subarray | 48x | 4,327x | 8,581x | 0.0062 | SIMD and unboxed arrays; the double loop is one pass now |
| pipeline | 5.1x | 47x | 45x | 0.10 | SIMD; the four passes are one loop now |
| chacha20 | 16.4x | 34x | 56x | 0.36 | compute independent blocks side by side in SIMD; the small vectors stay in registers now |
| matmul | 9.5x | 56x | 240x | 0.08 | tile and pack the triple loop, SIMD, GPU; one matrix is transposed first now |
| life | 1,014x | 1,054x | 1,069x | 0.44 | 64 cells per word with bit-sliced adders |
| histogram | 4.9x | 49x | 636x | 0.0075 | private tables; all 256 values are counted in one pass now |
| compaction | 23x | 22x | 9.6x | 1.04 | SIMD filter with packed writes |
| lower_bound | 30x | 210x | 81x | 0.05 | interleave the searches, unboxed arrays; each search halves now |
| crc32c | 38x | 558x | 477x | 0.07 | fold many bytes at once with carry-less multiplication; it looks up eight bytes at once now |
| nqueens | 26x | 28x | 24x | 1.07 | represent attacked columns as bitmasks |
| expr_trees | 5.3x | 25x | 14.3x | 0.21 | not analysed again; the eight passes are one walk now |

lean-native now changes ten of the 13 programs by rewrite rules that are on by default. In the order of the pull requests: it joins the stages of `pipeline` into one loop ([#524](https://github.com/lfglabs-dev/lean-native/pull/524), [#530](https://github.com/lfglabs-dev/lean-native/pull/530)), fills the table of `histogram` in one pass ([#535](https://github.com/lfglabs-dev/lean-native/pull/535)) and joins the passes of `expr_trees` into one walk ([#538](https://github.com/lfglabs-dev/lean-native/pull/538)). [#560](https://github.com/lfglabs-dev/lean-native/pull/560) looks for the divisors of `divisor_sum` only up to √n and finds the best segment of `max_subarray` in one pass. [#598](https://github.com/lfglabs-dev/lean-native/pull/598) turns `walsh_hadamard` into butterflies, searches by halving in `lower_bound`, looks up eight bytes at once in `crc32c`, transposes a matrix in `matmul` and keeps the vectors of `chacha20` in registers.

Each rule looks for a pattern in the program, not for its name, and Lean's kernel checks a proof of every rewritten function. But the rules put in prepared algorithms for known patterns, and this suite was known when they were written, so it does not show how often such patterns occur in other programs. `compaction`, `life` and `nqueens` still run the code of the source.

Against stock Lean, lean-native takes 0.07 of the time over all 13 programs (geometric mean; 0.59 on 27 December), but 0.79 over the three that no rule changes. It is slower than stock Lean on `compaction` (1.04) and `nqueens` (1.07). On `expr_trees`, naive Lean was already 6 times as fast as naive C, probably because it reuses nodes in place where C frees and allocates.

## Features, by programs helped

| Feature | Issue | Programs | Which |
|:--|:--|--:|:--|
| Threads for independent loops and associative folds | [#355](https://github.com/lfglabs-dev/lean-native/issues/355) | 9 | walsh_hadamard, pipeline, life, histogram, compaction, lower_bound, crc32c, nqueens, expr_trees |
| Unboxed arrays: 4-byte words instead of 8-byte slots | [#356](https://github.com/lfglabs-dev/lean-native/issues/356) | 6 | walsh_hadamard, max_subarray, pipeline, matmul, compaction, lower_bound |
| SIMD for independent loop iterations | [#353](https://github.com/lfglabs-dev/lean-native/issues/353) | 6 | chacha20, pipeline, life, histogram, compaction, lower_bound |
| GPU: PTX from the same loops | [#354](https://github.com/lfglabs-dev/lean-native/issues/354) | 5 | chacha20, matmul, life, histogram, compaction |
| Fusion of several passes (on `main` for these two programs) | [#357](https://github.com/lfglabs-dev/lean-native/issues/357) | 2 | pipeline, expr_trees |
| Skipping useless iterations (on `main` for both) | [#360](https://github.com/lfglabs-dev/lean-native/issues/360) | 2 | divisor_sum, lower_bound |
| Sharing work between repeated scans (on `main` for both) | [#361](https://github.com/lfglabs-dev/lean-native/issues/361) | 2 | histogram, walsh_hadamard |
| Bit-level data | [#362](https://github.com/lfglabs-dev/lean-native/issues/362) | 2 | life, nqueens |
| Loop tiling | [#358](https://github.com/lfglabs-dev/lean-native/issues/358) | 1 | matmul |
| Segment summaries (on `main` for `max_subarray`) | [#359](https://github.com/lfglabs-dev/lean-native/issues/359) | 1 | max_subarray |
| Linear bit folds (on `main` with tables) | [#363](https://github.com/lfglabs-dev/lean-native/issues/363) | 1 | crc32c |

Threads alone give at most 10x here, and most gaps are far larger, so the algorithm rules matter most per program. The shared features decide how close the result gets to expert C afterwards.

