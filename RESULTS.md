# Results

Written by `runner/publish.py`; do not edit. The suite runs on two machines. Compare versions within one machine, not across them. Every answer was checked.

Only the first lean-native column is the production compiler. The hybrid and the special kernels are prototypes that are not on lean-native's main branch. A dash means no time: the reason is in [`results/dataset.json`](results/dataset.json).

Rattle compiles the Rust source at `-O3` without proofs. Its Rust mode checks every integer operation for overflow at run time, which the Rust build does not. C, Rust, Zig and stock Lean are built for the exact CPU, and so are the lean-native configurations with `LEAN_NATIVE_MARCH=native` below. lean-native's default settings build for a generic CPU, and Rattle uses AVX2 at most.

## lean.ci virtual machine

AMD Ryzen 9 9950X3D 16-Core Processor. Medians of 11 rounds in microseconds, measured on 2027-01-02 with suite `5819e969f0ef`. All samples, versions, commands and discarded runs are in [`results/runs/2027-01-02-2-lean-ci.json`](results/runs/2027-01-02-2-lean-ci.json).

- lean-native LLVM only: `323bf2d128c1`, production, default settings
- hybrid (experimental): `29876c4e53da`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

The C times are with the allocator of the C library. With the one that Lean programs use, naive C differs clearly by more than 10% only here (measured separately on another CPU, AMD Ryzen 9 9950X 16-Core Processor: [data](results/checks/lean-ci-lean-allocator.json)):

- expr_trees, small input: C is 3.49x as fast with it. lean-native LLVM only is 31.50x as fast as C in the table below, and about 9.04x as fast as C with Lean's allocator.
- expr_trees, large input: C is 1.90x as fast with it. lean-native LLVM only is 26.95x as fast as C in the table below, and about 14.15x as fast as C with Lean's allocator.

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 1,092 | 1,090 | 1,091 | 1,094 | 1,104 | 0.97 | 1,146 | 0.10 | 19,091 | 0.09 | 10.5x |
| walsh_hadamard | 1,024 | 39.82 | 40.66 | 293 | 275 | 1,611 | 923 | 1,417 | 0.46 | 38,715 | 0.14 | 6,510.8x |
| max_subarray | 2,000 | 566 | 1,091 | 565 | 1,092 | 1,574 | 7.64 | 1,351 | 0.18 | 29,815 | 0.15 | 49.9x |
| pipeline | 100,000 | 166 | 181 | 189 | 187 | 427 | 53.07 | 474 | 4.03 | 9,363 | 3.48 | 15.2x |
| chacha20 | 16,384 | 27.00 | 32.91 | 29.46 | 18.88 | 152 | 82.71 | 115 | 1.67 | 11,659 | 1.56 | 53.1x |
| matmul | 96 | 167 | 369 | 152 | 207 | 2,126 | 469 | 2,494 | 12.48 | 50,957 | 9.63 | 48.7x |
| life | 64 | 264 | 341 | 223 | 433 | 1,566 | 627 | 1,314 | 0.34 | 19,482 | 0.11 | 5,690.7x |
| histogram | 16,384 | 117 | 41.83 | 615 | 24.66 | 2,615 | 20.98 | 3,043 | 2.39 | 22,366 | 2.57 | 8.2x |
| compaction | 100,000 | 258 | 248 | 253 | 246 | 327 | 313 | 12.42 | 6.96 | 2,027 | 3.68 | 85.0x |
| lower_bound | 4,096 | 418 | 420 | 417 | 214 | 1,631 | 436 | 1,568 | 4.27 | 22,618 | 3.69 | 118.3x |
| crc32c | 16,384 | 24.41 | 25.45 | 24.48 | 77.94 | 101 | 38.85 | 81.28 | 0.25 | 5,283 | 0.22 | 177.8x |
| nqueens | 7 | 4.73 | 4.88 | 4.85 | 6.54 | 9.72 | 9.06 | 10.06 | 0.34 | 269 | 0.34 | 26.4x |
| expr_trees | 10 | 178 | 246 | 198 | 76.05 | 25.86 | 5.65 | 28.47 | 0.78 | 835 | 0.95 | 6.0x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | 954 | – | 35.31 | 0.79 | 1,213.1x |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | – | 572 | 263 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | 57,005 | – | 3,849 | 2,339 | 24.4x |
| pipeline | 16,777,216 | 33,907 | 35,202 | 34,205 | 79,088 | 79,053 | 9,653 | 84,572 | 1,490 | 1,494 | 6.5x |
| chacha20 | 67,108,864 | 112,095 | 138,120 | 119,217 | 101,506 | 642,279 | 336,775 | 469,735 | 6,705 | 6,779 | 49.7x |
| matmul | 2,048 | – | – | – | – | – | – | – | 73,167 | 64,376 | – |
| life | 4,096 | 1,043,791 | 1,379,213 | 867,836 | 1,747,932 | 6,347,194 | 2,557,357 | 5,328,339 | 1,584 | 1,009 | 2,535.5x |
| histogram | 67,108,864 | – | – | – | – | – | 87,508 | – | 9,535 | 9,993 | 8.8x |
| compaction | 16,777,216 | 41,033 | 39,123 | 40,427 | 47,572 | 55,051 | 52,512 | 5,679 | 3,349 | 2,511 | 20.9x |
| lower_bound | 4,194,304 | – | – | – | – | – | – | – | 48,528 | 31,885 | – |
| crc32c | 67,108,864 | 101,059 | 101,346 | 101,352 | 319,993 | 405,594 | 159,781 | 316,467 | 1,723 | 1,405 | 113.8x |
| nqueens | 14 | – | – | – | – | – | 2,819,555 | 2,807,285 | 51,074 | 39,371 | 71.6x |
| expr_trees | 20 | 234,991 | 314,787 | 273,252 | 194,634 | 54,598 | 8,720 | 55,507 | 3,901 | 1,950 | 4.5x |

### Large inputs, 8 cores

No times for walsh_hadamard, max_subarray, pipeline, chacha20, matmul, life, histogram, compaction, crc32c, nqueens, expr_trees: other work on the machine disturbed too many runs.

| Program | n | lean-native LLVM only | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | 890 | 34.67 | 0.73 | 1,220.4x |
| walsh_hadamard | 1,048,576 | – | – | – | – |
| max_subarray | 16,777,216 | – | – | – | – |
| pipeline | 16,777,216 | – | – | – | – |
| chacha20 | 67,108,864 | – | – | – | – |
| matmul | 2,048 | – | – | – | – |
| life | 4,096 | – | – | – | – |
| histogram | 67,108,864 | – | – | – | – |
| compaction | 16,777,216 | – | – | – | – |
| lower_bound | 4,194,304 | – | 44,634 | 4,092 | – |
| crc32c | 67,108,864 | – | – | – | – |
| nqueens | 14 | – | – | – | – |
| expr_trees | 20 | – | – | – | – |

## NVIDIA DGX Spark (GB10)

10x Cortex-X925 + 10x Cortex-A725. Medians of 11 rounds in microseconds, measured on 2027-01-02 with suite `7c859c3151d4`. All samples, versions, commands and discarded runs are in [`results/runs/2027-01-02-3-spark.json`](results/runs/2027-01-02-3-spark.json).

- lean-native LLVM only: `9e0154f7de8c`, production, default settings
- hybrid (experimental): `b5a59fc6cc89`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

The C times are with the allocator of the C library. With the one that Lean programs use, naive C differs clearly by more than 10% only here (measured separately: [data](results/checks/spark-lean-allocator.json)):

- expr_trees, small input: C is 1.64x as fast with it. lean-native LLVM only is 29.04x as fast as C in the table below, and about 17.67x as fast as C with Lean's allocator.
- expr_trees, large input: C is 1.39x as fast with it. lean-native LLVM only is 30.62x as fast as C in the table below, and about 22.06x as fast as C with Lean's allocator.

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 918 | 915 | 1,562 | 1,633 | 1.50 | 1,624 | 0.26 | 32,280 | 0.15 | 10.3x |
| walsh_hadamard | 1,024 | 178 | 177 | 467 | 1,251 | 13.79 | 1,439 | 0.65 | 54,480 | 0.26 | 53.9x |
| max_subarray | 2,000 | 1,037 | 1,061 | 1,038 | 1,817 | 11.25 | 2,026 | 0.49 | 53,111 | 0.24 | 47.8x |
| pipeline | 100,000 | 111 | 143 | 157 | 488 | 49.74 | 540 | 14.14 | 13,707 | 9.77 | 5.1x |
| chacha20 | 16,384 | 17.27 | 41.09 | 21.14 | 157 | 55.99 | 288 | 4.56 | 14,439 | 3.42 | 16.4x |
| matmul | 96 | 166 | 327 | 179 | 1,999 | 168 | 4,220 | 46.07 | 68,050 | 17.74 | 9.5x |
| life | 64 | 288 | 388 | 241 | 1,471 | 644 | 1,517 | 0.92 | 27,500 | 0.64 | 1,013.8x |
| histogram | 16,384 | 549 | 195 | 1,077 | 2,808 | 20.92 | 3,236 | 4.49 | 29,574 | 4.28 | 4.9x |
| compaction | 100,000 | 157 | 150 | 156 | 247 | 256 | 19.83 | 257 | 2,871 | 11.28 | 22.7x |
| lower_bound | 4,096 | 546 | 547 | 546 | 1,960 | 99.87 | 2,103 | 6.92 | 36,451 | 3.28 | 30.4x |
| crc32c | 16,384 | 29.43 | 29.49 | 29.49 | 107 | 7.26 | 107 | 1.86 | 6,984 | 0.19 | 38.3x |
| nqueens | 7 | 5.83 | 5.49 | 6.56 | 12.23 | 13.06 | 15.52 | 0.58 | 322 | 0.50 | 26.3x |
| expr_trees | 10 | 161 | 225 | 174 | 26.97 | 5.54 | – | 1.83 | 1,220 | 1.05 | 5.3x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | 1,945 | – | 136 | 0.75 | 2,586.3x |
| walsh_hadamard | 1,048,576 | – | – | – | – | 24,194 | – | 1,362 | 621 | 38.9x |
| max_subarray | 16,777,216 | – | – | – | – | 86,154 | – | 4,288 | 2,176 | 39.6x |
| pipeline | 16,777,216 | 23,382 | 28,605 | 27,421 | 89,512 | 9,527 | 97,466 | 2,702 | 2,102 | 4.5x |
| chacha20 | 67,108,864 | 71,005 | 166,552 | 86,640 | 639,043 | 230,060 | 1,174,590 | 18,956 | 14,020 | 16.4x |
| matmul | 2,048 | – | – | – | – | 2,025,945 | – | 392,110 | 138,510 | 14.6x |
| life | 4,096 | 1,136,925 | 1,549,835 | 957,349 | 6,078,483 | 2,627,752 | 6,199,641 | 4,389 | 2,657 | 989.0x |
| histogram | 67,108,864 | – | – | – | – | 82,954 | – | 18,308 | 16,070 | 5.2x |
| compaction | 16,777,216 | 25,974 | 25,298 | 26,502 | 43,302 | 45,227 | 5,673 | 45,289 | 2,666 | 17.0x |
| lower_bound | 4,194,304 | – | – | – | – | 484,560 | – | 49,478 | 31,622 | 15.3x |
| crc32c | 67,108,864 | 120,801 | 120,869 | 120,872 | 438,190 | 30,080 | 437,525 | 6,848 | 1,945 | 15.5x |
| nqueens | 14 | – | – | – | – | 2,936,429 | 3,201,279 | 61,723 | 44,079 | 66.6x |
| expr_trees | 20 | 191,712 | 273,101 | 215,834 | 45,876 | 6,260 | – | 3,020 | 2,610 | 2.4x |

### Large inputs, 10 cores

| Program | n | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | 1,814 | – | 134 | 0.81 | 2,240.3x |
| walsh_hadamard | 1,048,576 | 23,930 | – | 1,051 | 315 | 76.0x |
| max_subarray | 16,777,216 | 84,367 | – | 4,177 | 408 | 206.6x |
| pipeline | 16,777,216 | 9,366 | 95,764 | 2,646 | 479 | 19.5x |
| chacha20 | 67,108,864 | 227,631 | 1,164,565 | 18,675 | 1,864 | 122.1x |
| matmul | 2,048 | 1,780,945 | – | 385,581 | 18,013 | 98.9x |
| life | 4,096 | 2,618,984 | 6,155,685 | 4,277 | 336 | 7,797.7x |
| histogram | 67,108,864 | 82,092 | – | 18,306 | 1,624 | 50.5x |
| compaction | 16,777,216 | 44,007 | 5,203 | 44,158 | 1,120 | 39.3x |
| lower_bound | 4,194,304 | 396,882 | – | 39,942 | 3,671 | 108.1x |
| crc32c | 67,108,864 | 30,076 | 435,629 | 6,831 | 673 | 44.7x |
| nqueens | 14 | 2,918,877 | 3,203,812 | 61,791 | 4,497 | 649.0x |
| expr_trees | 20 | 6,015 | – | 2,695 | 666 | 9.0x |

### Large inputs, GPU

| Program | n | CUDA C | LLVM only / expert |
|:--|--:|--:|--:|
| chacha20 | 67,108,864 | 4,849 | – |
| matmul | 2,048 | 4,934 | – |
| life | 4,096 | 1,658 | – |
| histogram | 67,108,864 | 2,362 | – |
| compaction | 16,777,216 | 3,203 | – |
