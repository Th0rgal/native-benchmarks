# What lean-native was missing

Measured with the unmodified compiler (`2c3b3bd`) on the DGX Spark, before any work on it. Gap = lean-native time / expert C time on one Cortex-X925 core, 11 rounds; every sample is in [`results/baseline.json`](results/baseline.json). lean-native compiled all 13 programs correctly and rewrote none of them, so these are the gaps of naive code.

| Program | Gap, small | Gap, large | Missing compiler feature |
|:--|--:|--:|:--|
| divisor_sum | 4,352x | – | search for divisors only up to √n |
| walsh_hadamard | 1,658x | – | factor the double loop into butterflies, n² → n log n |
| max_subarray | 1,469x | – | replace all starts × all ends by one pass over segment summaries |
| pipeline | 46x | 33x | fuse the four passes, then SIMD |
| chacha20 | 45x | 44x | compute independent blocks side by side in SIMD |
| matmul | 240x | – | tile and pack the triple loop, SIMD, GPU |
| life | 1,072x | 1,193x | 64 cells per word with bit-sliced adders |
| histogram | 592x | – | count all 256 values in one pass |
| compaction | 9.8x | 6.7x | SIMD filter with packed writes |
| lower_bound | 82x | – | use the sortedness proof to search by halving |
| crc32c | 476x | 129x | fold many bytes at once with carry-less multiplication |
| nqueens | 23x | – | represent attacked columns as bitmasks |
| expr_trees | 14.6x | 9.8x | compose the eight passes into one |

"–": the naive algorithm would take minutes to years at the large size.

On `expr_trees`, naive Lean is 4 to 7 times faster than naive C, Rust and Zig, probably because it reuses nodes in place where the others free and allocate. Against stock Lean, lean-native is within 10% everywhere except on `matmul`, where it was 17% slower.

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

