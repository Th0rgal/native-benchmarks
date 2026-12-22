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

| Feature | Programs | Which |
|:--|--:|:--|
| **Threads for independent work**: loop iterations that do not depend on each other, and associative folds | 9 | walsh_hadamard, pipeline, life, histogram, compaction, lower_bound, crc32c, nqueens, expr_trees |
| **Unboxed arrays**: store `Array UInt32` as 4-byte words, not 8-byte boxed objects | 6 | walsh_hadamard, max_subarray, pipeline, matmul, compaction, lower_bound |
| **SIMD for whole-array operations**: `map`, `filter`, folds and array-building loops, through the word programs that ChaCha20 now uses | 5 | pipeline, life, histogram, compaction, lower_bound |
| **GPU for the same operations** | 4 | chacha20, life, histogram, compaction |
| **Composing passes**: one traversal in place of several | 2 | pipeline, expr_trees |
| One algorithm rule each | 1 | divisor search (divisor_sum), segment summaries (max_subarray), counter-mode blocks (chacha20), tiled contraction (matmul), butterflies (walsh_hadamard), one pass for all buckets (histogram), search in sorted arrays (lower_bound), linear folds over GF(2) (crc32c), bit-sliced neighbours (life), bitmask sets (nqueens) |

Threads alone give at most 10x here, and most gaps are far larger, so the algorithm rules matter most per program. The shared features decide how close the result gets to expert C afterwards.

