# What lean-native is missing

Measured on 2027-01-01 with lean-native `c04d2ba` (LLVM only, no prepared kernels) on the DGX Spark. Gap = lean-native time / expert C time for the small input on one Cortex-X925 core, 11 rounds; every sample is in [`results/runs/2027-01-01-1-spark.json`](results/runs/2027-01-01-1-spark.json). The columns for the earlier dates are from lean-native `258c07f` ([samples](results/runs/2026-12-27-3-spark.json)) and `2c3b3bd` ([samples](results/history/2026-12-23-spark.json)); the expert C of several programs became faster after 23 December, so a gap can grow although lean-native did not get slower.

| Program | Gap | On 27 December | On 23 December | Time against stock Lean | Missing compiler feature |
|:--|--:|--:|--:|--:|:--|
| divisor_sum | 10,379x | 10,390x | 4,330x | 0.96 | search for divisors only up to √n |
| walsh_hadamard | 2,063x | 2,042x | 1,654x | 0.42 | factor the double loop into butterflies, n² → n log n |
| max_subarray | 4,356x | 4,327x | 8,581x | 0.57 | replace all starts × all ends by one pass over segment summaries |
| pipeline | 5.1x | 47x | 45x | 0.10 | SIMD; the four passes are one loop now |
| chacha20 | 30x | 34x | 56x | 0.66 | compute independent blocks side by side in SIMD |
| matmul | 68x | 56x | 240x | 0.60 | tile and pack the triple loop, SIMD, GPU |
| life | 1,062x | 1,054x | 1,069x | 0.46 | 64 cells per word with bit-sliced adders |
| histogram | 4.7x | 49x | 636x | 0.01 | private tables; all 256 values are counted in one pass now |
| compaction | 23x | 22x | 9.6x | 1.04 | SIMD filter with packed writes |
| lower_bound | 185x | 210x | 81x | 0.31 | use the sortedness proof to search by halving |
| crc32c | 428x | 558x | 477x | 0.75 | fold many bytes at once with carry-less multiplication |
| nqueens | 27x | 28x | 24x | 1.09 | represent attacked columns as bitmasks |
| expr_trees | 5.1x | 25x | 14.3x | 0.20 | not analysed again; the eight passes are one walk now |

lean-native now changes how three of the 13 programs compute, by general rewrite rules that are on by default: it joins the stages of `pipeline` into one loop ([#524](https://github.com/lfglabs-dev/lean-native/pull/524), [#530](https://github.com/lfglabs-dev/lean-native/pull/530)), fills the table of `histogram` in one pass ([#535](https://github.com/lfglabs-dev/lean-native/pull/535)) and joins the passes of `expr_trees` into one walk ([#538](https://github.com/lfglabs-dev/lean-native/pull/538)). These three went from 47, 49 and 25 times the time of expert C to 5.1, 4.7 and 5.1 times. The other ten still run the algorithm of the source, so most of their gap is the algorithm, SIMD and memory layout.

Against stock Lean, lean-native takes 0.36 of the time over all 13 programs (geometric mean; 0.59 on 27 December). It is slower than stock Lean on `compaction` (1.04) and `nqueens` (1.09). `matmul` lost ground: 1,205 µs, against 984 µs on 27 December. Its time depends much on where the code lies in memory, but over random code layouts it also takes 1.24 times as long as with `b790ca1` of 30 December. The loss came with a repair of range loops ([#532](https://github.com/lfglabs-dev/lean-native/pull/532)), which made `lower_bound` faster again. On `expr_trees`, naive Lean was already 6 times as fast as naive C, probably because it reuses nodes in place where C frees and allocates.

## Features, by programs helped

| Feature | Issue | Programs | Which |
|:--|:--|--:|:--|
| Threads for independent loops and associative folds | [#355](https://github.com/lfglabs-dev/lean-native/issues/355) | 9 | walsh_hadamard, pipeline, life, histogram, compaction, lower_bound, crc32c, nqueens, expr_trees |
| Unboxed arrays: 4-byte words instead of 8-byte slots | [#356](https://github.com/lfglabs-dev/lean-native/issues/356) | 6 | walsh_hadamard, max_subarray, pipeline, matmul, compaction, lower_bound |
| SIMD for independent loop iterations | [#353](https://github.com/lfglabs-dev/lean-native/issues/353) | 6 | chacha20, pipeline, life, histogram, compaction, lower_bound |
| GPU: PTX from the same loops | [#354](https://github.com/lfglabs-dev/lean-native/issues/354) | 5 | chacha20, matmul, life, histogram, compaction |
| Fusion of several passes (on `main` for these two programs) | [#357](https://github.com/lfglabs-dev/lean-native/issues/357) | 2 | pipeline, expr_trees |
| Skipping useless iterations | [#360](https://github.com/lfglabs-dev/lean-native/issues/360) | 2 | divisor_sum, lower_bound |
| Sharing work between repeated scans (on `main` for `histogram`) | [#361](https://github.com/lfglabs-dev/lean-native/issues/361) | 2 | histogram, walsh_hadamard |
| Bit-level data | [#362](https://github.com/lfglabs-dev/lean-native/issues/362) | 2 | life, nqueens |
| Loop tiling | [#358](https://github.com/lfglabs-dev/lean-native/issues/358) | 1 | matmul |
| Segment summaries | [#359](https://github.com/lfglabs-dev/lean-native/issues/359) | 1 | max_subarray |
| Linear bit folds | [#363](https://github.com/lfglabs-dev/lean-native/issues/363) | 1 | crc32c |

Threads alone give at most 10x here, and most gaps are far larger, so the algorithm rules matter most per program. The shared features decide how close the result gets to expert C afterwards.

