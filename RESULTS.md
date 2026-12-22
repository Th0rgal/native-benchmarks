# Results

Medians of 11 rounds in microseconds, on a NVIDIA DGX Spark (GB10). lean-native is commit `2c3b3bd`. Every answer was checked. All samples, versions and discarded runs are in [`results/results.json`](results/results.json).

## Small inputs, one Cortex-X925 core

| Program | n | C | Rust | Zig | Lean | lean-native | Python | expert C | lean-native / expert C |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 918 | 913 | 1,564 | 1,634 | 1,621 | 33,756 | 0.37 | 4,351.5x |
| walsh_hadamard | 1,024 | 178 | 178 | 464 | 1,480 | 1,428 | 55,210 | 0.86 | 1,657.6x |
| max_subarray | 2,000 | 1,037 | 1,066 | 1,040 | 2,025 | – | 53,111 | 0.23 | – |
| pipeline | 100,000 | 112 | 144 | 156 | 522 | 553 | 16,566 | 11.99 | 46.1x |
| chacha20 | 16,384 | 17.33 | 40.76 | 21.12 | 291 | – | 14,464 | 5.07 | – |
| matmul | 96 | 163 | 327 | 179 | 3,616 | 4,229 | 69,185 | 17.64 | 239.7x |
| life | 64 | 287 | 386 | 240 | 1,511 | 1,511 | 27,753 | 1.41 | 1,071.7x |
| histogram | 16,384 | 549 | 195 | 1,077 | 3,433 | 3,265 | 30,243 | 5.52 | 591.7x |
| compaction | 100,000 | 157 | 150 | 157 | 291 | 290 | 3,345 | 29.51 | 9.8x |
| lower_bound | 4,096 | 545 | 550 | 545 | 2,196 | 2,101 | 37,431 | 25.52 | 82.3x |
| crc32c | 16,384 | 29.42 | 29.44 | 29.43 | 109 | 107 | 7,064 | 0.22 | 476.5x |
| nqueens | 7 | 5.84 | 5.51 | 5.93 | 17.49 | 15.85 | 322 | 0.68 | 23.4x |
| expr_trees | 10 | 161 | 225 | 174 | 34.14 | 34.24 | 1,244 | 2.35 | 14.6x |

Small inputs only. The lean-native cells of chacha20 and max_subarray and all large inputs are still to be measured.
