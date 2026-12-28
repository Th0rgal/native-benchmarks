# What lean-native is missing

Measured on 2026-12-27 with lean-native `258c07f` (LLVM only, no prepared kernels) on the DGX Spark. Gap = lean-native time / expert C time for the small input on one Cortex-X925 core, 11 rounds; every sample is in [`results/runs/2026-12-27-3-spark.json`](results/runs/2026-12-27-3-spark.json). lean-native still changes none of the 13 algorithms, so most of the gap is the algorithm, SIMD and memory layout. The column for 23 December is from lean-native `2c3b3bd` ([samples](results/history/2026-12-23-spark.json)); the expert C of several programs has become faster since, so a gap can grow although lean-native did not get slower.

| Program | Gap | On 23 December | Time against stock Lean | Missing compiler feature |
|:--|--:|--:|--:|:--|
| divisor_sum | 10,390x | 4,330x | 0.96 | search for divisors only up to √n |
| walsh_hadamard | 2,042x | 1,654x | 0.42 | factor the double loop into butterflies, n² → n log n |
| max_subarray | 4,327x | 8,581x | 0.57 | replace all starts × all ends by one pass over segment summaries |
| pipeline | 47x | 45x | 0.92 | fuse the four passes, then SIMD |
| chacha20 | 34x | 56x | 0.75 | compute independent blocks side by side in SIMD |
| matmul | 56x | 240x | 0.49 | tile and pack the triple loop, SIMD, GPU |
| life | 1,054x | 1,069x | 0.46 | 64 cells per word with bit-sliced adders |
| histogram | 49x | 636x | 0.07 | count all 256 values in one pass |
| compaction | 22x | 9.6x | 0.99 | SIMD filter with packed writes |
| lower_bound | 210x | 81x | 0.35 | use the sortedness proof to search by halving |
| crc32c | 558x | 477x | 0.99 | fold many bytes at once with carry-less multiplication |
| nqueens | 28x | 24x | 1.12 | represent attacked columns as bitmasks |
| expr_trees | 25x | 14.3x | 0.96 | compose the eight passes into one |

On `expr_trees`, naive Lean is 6 times as fast as naive C, probably because it reuses nodes in place where C frees and allocates. Against stock Lean, lean-native takes 0.59 of the time over all 13 programs (geometric mean); the gains are in `histogram` (0.07), `lower_bound` (0.35), `walsh_hadamard` (0.42), `life` (0.46), `matmul` (0.49), `max_subarray` (0.57), `chacha20` (0.75). `nqueens` takes 1.12 of the time of stock Lean, 1.11 as the median over random code layouts. `max_subarray` became 1.75 times as fast as in `e40691f`, with the same algorithm. Most of the other gains came with loops over small numbers on machine words ([#433](https://github.com/lfglabs-dev/lean-native/pull/433)), which helps many programs a little to a lot but closes no gap: none of the features below is replaced by it.

## Features, by programs helped

| Feature | Issue | Programs | Which |
|:--|:--|--:|:--|
| Threads for independent loops and associative folds | [#355](https://github.com/lfglabs-dev/lean-native/issues/355) | 9 | walsh_hadamard, pipeline, life, histogram, compaction, lower_bound, crc32c, nqueens, expr_trees |
| Unboxed arrays: 4-byte words instead of 8-byte slots | [#356](https://github.com/lfglabs-dev/lean-native/issues/356) | 6 | walsh_hadamard, max_subarray, pipeline, matmul, compaction, lower_bound |
| SIMD for independent loop iterations | [#353](https://github.com/lfglabs-dev/lean-native/issues/353) | 6 | chacha20, pipeline, life, histogram, compaction, lower_bound |
| GPU: PTX from the same loops | [#354](https://github.com/lfglabs-dev/lean-native/issues/354) | 5 | chacha20, matmul, life, histogram, compaction |
| Fusion of several passes | [#357](https://github.com/lfglabs-dev/lean-native/issues/357) | 2 | pipeline, expr_trees |
| Skipping useless iterations | [#360](https://github.com/lfglabs-dev/lean-native/issues/360) | 2 | divisor_sum, lower_bound |
| Sharing work between repeated scans | [#361](https://github.com/lfglabs-dev/lean-native/issues/361) | 2 | histogram, walsh_hadamard |
| Bit-level data | [#362](https://github.com/lfglabs-dev/lean-native/issues/362) | 2 | life, nqueens |
| Loop tiling | [#358](https://github.com/lfglabs-dev/lean-native/issues/358) | 1 | matmul |
| Segment summaries | [#359](https://github.com/lfglabs-dev/lean-native/issues/359) | 1 | max_subarray |
| Linear bit folds | [#363](https://github.com/lfglabs-dev/lean-native/issues/363) | 1 | crc32c |

Threads alone give at most 10x here, and most gaps are far larger, so the algorithm rules matter most per program. The shared features decide how close the result gets to expert C afterwards.

