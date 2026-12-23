# Results

The suite runs on two machines. Compare versions within one machine, not across them. lean-native is commit `2c3b3bd` and Rattle is commit `3237c14`. Every answer was checked.

Rattle compiles the Rust source at `-O3` without proofs. Its Rust mode checks every integer operation for overflow at run time, which the Rust build does not.

C, Rust, Zig and stock Lean are built for the exact CPU. lean-native and Rattle have no option for that: lean-native builds for a generic CPU, and Rattle uses AVX2 at most.

## lean.ci virtual machine

AMD Ryzen 9 9950X 16-Core Processor. Medians of 11 rounds in microseconds, measured on 2026-12-23. All samples, versions and discarded runs are in [`results/results.json`](results/results.json).

### Small inputs, one core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native | Python | expert C | lean-native / expert C |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 1,107 | 1,103 | 1,102 | 1,113 | 1,110 | 1,156 | 18,087 | 0.18 | 6,507.7x |
| walsh_hadamard | 1,024 | 40.96 | 41.77 | 297 | 277 | 1,815 | 1,907 | 39,586 | 0.86 | 2,206.9x |
| max_subarray | 2,000 | 571 | 1,096 | 568 | 1,102 | 1,960 | 2,016 | 29,627 | 0.22 | 8,975.4x |
| pipeline | 100,000 | 168 | 175 | 189 | 182 | 565 | 606 | 9,198 | 5.05 | 119.8x |
| chacha20 | 16,384 | 27.43 | 33.43 | 28.91 | 19.16 | 260 | 244 | 11,595 | 1.62 | 150.8x |
| matmul | 96 | 168 | 368 | 152 | 209 | 3,389 | 3,223 | 50,322 | 9.34 | 344.9x |
| life | 64 | 267 | 347 | 219 | 434 | 1,660 | 1,424 | 19,297 | 0.53 | 2,697.2x |
| histogram | 16,384 | 118 | 42.95 | 623 | 25.28 | 3,661 | 3,526 | 22,392 | 2.62 | 1,347.7x |
| compaction | 100,000 | 242 | 242 | 241 | 235 | 325 | 335 | 1,956 | 6.92 | 48.5x |
| lower_bound | 4,096 | 408 | 435 | 406 | 208 | 2,044 | 2,021 | 22,465 | 36.79 | 54.9x |
| crc32c | 16,384 | 24.04 | 23.90 | 24.02 | 75.23 | 101 | 100 | 5,338 | 0.21 | 470.9x |
| nqueens | 7 | 4.85 | 4.52 | 4.88 | 6.54 | 14.73 | 12.93 | 269 | 0.56 | 23.0x |
| expr_trees | 10 | 179 | 252 | 201 | 77.40 | 29.06 | 28.46 | 848 | 2.12 | 13.4x |

### Large inputs

One core unless the column says otherwise. The naive versions run only where they finish in reasonable time.

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native | expert C | expert C, 8 cores |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | – | 97.17 | 17.45 |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | 1,147 | 264 |
| max_subarray | 16,777,216 | – | – | – | – | – | – | 3,226 | 2,178 |
| pipeline | 16,777,216 | 34,377 | 34,307 | 34,882 | 67,810 | 97,998 | 105,254 | 1,523 | 1,135 |
| chacha20 | 67,108,864 | 111,976 | 136,922 | 118,298 | 96,369 | 1,058,701 | 987,326 | 6,643 | 2,508 |
| matmul | 2,048 | – | – | – | – | – | – | 69,745 | 11,817 |
| life | 4,096 | 1,029,110 | 1,377,818 | 855,226 | 1,713,603 | 6,638,803 | 5,696,585 | 1,912 | 264 |
| histogram | 67,108,864 | – | – | – | – | – | – | 10,725 | 1,543 |
| compaction | 16,777,216 | 38,232 | 37,908 | 37,910 | 43,293 | 54,736 | 54,358 | 3,986 | 3,283 |
| lower_bound | 4,194,304 | – | – | – | – | – | – | 105,916 | 13,007 |
| crc32c | 67,108,864 | 97,040 | 96,925 | 96,967 | 305,663 | 401,538 | 401,170 | 1,696 | 1,268 |
| nqueens | 14 | – | – | – | – | – | – | 58,310 | 8,060 |
| expr_trees | 20 | 224,450 | 308,025 | 262,230 | 181,458 | 53,813 | 52,467 | 8,485 | 2,074 |

## NVIDIA DGX Spark (GB10)

10x Cortex-X925 + 10x Cortex-A725. Medians of 11 rounds in microseconds, measured on 2026-12-23. All samples, versions and discarded runs are in [`results/spark.json`](results/spark.json).

### Small inputs, one core

| Program | n | C | Rust | Zig | Lean | lean-native | Python | expert C | lean-native / expert C |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| histogram | 16,384 | 549 | 195 | 1,080 | 3,382 | 3,232 | 29,589 | 5.08 | 636.4x |
| compaction | 100,000 | 158 | 150 | 156 | 286 | 281 | 2,858 | 29.12 | 9.6x |
| lower_bound | 4,096 | 545 | 549 | 549 | 2,200 | 2,103 | 36,473 | 25.85 | 81.4x |
| nqueens | 7 | 5.95 | 5.73 | 6.04 | 17.18 | 15.91 | 322 | 0.67 | 23.8x |
| divisor_sum | 1,000,000 | 921 | 918 | 1,565 | 1,633 | 1,613 | 32,339 | 0.37 | 4,329.7x |
| walsh_hadamard | 1,024 | 178 | 178 | 468 | 1,477 | 1,429 | 54,537 | 0.86 | 1,654.4x |
| max_subarray | 2,000 | 1,038 | 1,062 | 1,037 | 2,019 | 2,020 | 53,074 | 0.24 | 8,581.2x |
| pipeline | 100,000 | 111 | 144 | 156 | 506 | 537 | 13,670 | 11.97 | 44.9x |
| matmul | 96 | 163 | 326 | 179 | 3,579 | 4,226 | 68,082 | 17.62 | 239.9x |
| chacha20 | 16,384 | 17.28 | 40.45 | 21.14 | 291 | 284 | 14,439 | 5.09 | 55.8x |
| crc32c | 16,384 | 29.42 | 29.44 | 29.42 | 109 | 107 | 6,981 | 0.22 | 476.8x |
| expr_trees | 10 | 161 | 224 | 174 | 34.05 | 33.71 | 1,213 | 2.36 | 14.3x |
| life | 64 | 287 | 386 | 241 | 1,511 | 1,512 | 27,501 | 1.41 | 1,068.9x |

### Large inputs

One core unless the column says otherwise. The naive versions run only where they finish in reasonable time.

| Program | n | C | Rust | Zig | Lean | lean-native | expert C | expert C, 10 cores | CUDA C, GPU |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| histogram | 67,108,864 | – | – | – | – | – | 19,827 | 2,009 | 2,512 |
| compaction | 16,777,216 | 25,994 | 25,384 | 26,496 | 49,751 | 49,188 | 5,972 | 1,128 | 3,148 |
| lower_bound | 4,194,304 | – | – | – | – | – | 64,185 | 6,488 | – |
| nqueens | 14 | – | – | – | – | – | 59,915 | 6,272 | – |
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | 292 | 35.69 | – |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | 1,423 | 523 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | 2,559 | 412 | – |
| pipeline | 16,777,216 | 23,604 | 28,870 | 27,491 | 93,180 | 97,837 | 2,407 | 495 | – |
| matmul | 2,048 | – | – | – | – | – | 149,098 | 17,979 | 6,023 |
| chacha20 | 67,108,864 | 70,973 | 169,272 | 86,656 | 1,196,208 | 1,160,300 | 20,923 | 2,458 | 4,778 |
| crc32c | 67,108,864 | 120,841 | 120,927 | 120,898 | 447,293 | 437,800 | 2,003 | 669 | – |
| expr_trees | 20 | 196,699 | 274,216 | 217,349 | 54,095 | 54,227 | 4,228 | 682 | – |
| life | 4,096 | 1,137,678 | 1,551,451 | 958,087 | 6,191,067 | 6,172,025 | 4,245 | 990 | 1,841 |

