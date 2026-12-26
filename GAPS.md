# What lean-native is missing

This page is from 2026-12-23. The expert C has become faster since; current numbers are in [`RESULTS.md`](RESULTS.md).

Measured with lean-native `2c3b3bd` on the DGX Spark. Gap = lean-native time / expert C time for the small input on one Cortex-X925 core, 11 rounds; every sample is in [`results/history/2026-12-23-spark.json`](results/history/2026-12-23-spark.json). lean-native compiled all 13 programs correctly and rewrote none of them, so these are the gaps of naive code. lean-native also has no option to build for the exact CPU, which the other compilers here do; part of the gaps may come from that.

| Program | Gap | Missing compiler feature |
|:--|--:|:--|
| divisor_sum | 4,330x | search for divisors only up to √n |
| walsh_hadamard | 1,654x | factor the double loop into butterflies, n² → n log n |
| max_subarray | 8,581x | replace all starts × all ends by one pass over segment summaries |
| pipeline | 45x | fuse the four passes, then SIMD |
| chacha20 | 56x | compute independent blocks side by side in SIMD |
| matmul | 240x | tile and pack the triple loop, SIMD, GPU |
| life | 1,069x | 64 cells per word with bit-sliced adders |
| histogram | 636x | count all 256 values in one pass |
| compaction | 9.6x | SIMD filter with packed writes |
| lower_bound | 81x | use the sortedness proof to search by halving |
| crc32c | 477x | fold many bytes at once with carry-less multiplication |
| nqueens | 24x | represent attacked columns as bitmasks |
| expr_trees | 14.3x | compose the eight passes into one |

On `expr_trees`, naive Lean is 4 to 7 times faster than naive C, Rust and Zig, probably because it reuses nodes in place where the others free and allocate. Against stock Lean, lean-native is within 10% everywhere except on `matmul`, where it was 18% slower.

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

