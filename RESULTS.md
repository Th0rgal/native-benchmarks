# Results

Written by `runner/publish.py`; do not edit. The suite runs on two machines. Compare versions within one machine, not across them. Every answer was checked.

Only the first lean-native column is the production compiler. The hybrid and the special kernels are prototypes that are not on lean-native's main branch. A dash means no time: the reason is in [`results/dataset.json`](results/dataset.json).

Rattle compiles the Rust source at `-O3` without proofs. Its Rust mode checks every integer operation for overflow at run time, which the Rust build does not. C, Rust, Zig and stock Lean are built for the exact CPU, and so are the lean-native configurations with `LEAN_NATIVE_MARCH=native` below. lean-native's default settings build for a generic CPU, and Rattle uses AVX2 at most.

## lean.ci virtual machine

AMD Ryzen 9 9950X 16-Core Processor. Medians of 11 rounds in microseconds, measured on 2026-12-27 with suite `96da4651b13b`. All samples, versions, commands and discarded runs are in [`results/runs/2026-12-27-2-lean-ci.json`](results/runs/2026-12-27-2-lean-ci.json).

- lean-native LLVM only: `e40691f4bb0b`, production, default settings
- hybrid (experimental): `29876c4e53da`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 1,091 | 1,089 | 1,090 | 1,096 | 1,096 | 1,094 | 1,141 | 0.10 | 17,898 | 0.08 | 13,176.2x |
| walsh_hadamard | 1,024 | 41.11 | 39.98 | 295 | 276 | 1,603 | 921 | 1,409 | 0.46 | 39,406 | 0.14 | 6,496.2x |
| max_subarray | 2,000 | 568 | 1,096 | 569 | 1,101 | 1,582 | 1,359 | 1,359 | 0.19 | 29,552 | 0.15 | 8,873.7x |
| pipeline | 100,000 | 167 | 178 | 188 | 186 | 425 | 451 | 492 | 4.06 | 9,139 | 3.51 | 128.6x |
| chacha20 | 16,384 | 27.15 | 34.39 | 29.53 | 18.98 | 152 | 90.74 | 115 | 1.68 | 11,525 | 1.60 | 56.8x |
| matmul | 96 | 169 | 373 | 151 | 209 | 2,119 | 527 | 2,509 | 12.61 | 50,690 | 9.47 | 55.6x |
| life | 64 | 262 | 345 | 218 | 433 | 1,548 | 623 | 1,311 | 0.27 | 19,235 | 0.11 | 5,795.8x |
| histogram | 16,384 | 119 | 43.10 | 619 | 24.84 | 2,615 | 256 | 2,146 | 2.39 | 22,213 | 2.59 | 98.5x |
| compaction | 100,000 | 243 | 240 | 238 | 235 | 307 | 306 | 12.68 | 7.82 | 1,933 | 4.60 | 66.5x |
| lower_bound | 4,096 | 405 | 434 | 402 | 208 | 1,563 | 431 | 1,541 | 4.04 | 22,341 | 3.55 | 121.5x |
| crc32c | 16,384 | 23.53 | 23.63 | 24.40 | 75.23 | 96.39 | 93.56 | 75.20 | 0.23 | 5,238 | 0.21 | 438.4x |
| nqueens | 7 | 4.64 | 4.61 | 4.79 | 6.41 | 9.68 | 9.07 | 11.22 | 0.33 | 264 | 0.34 | 26.7x |
| expr_trees | 10 | 176 | 244 | 198 | 74.64 | 26.67 | 29.34 | 28.30 | 0.81 | 855 | 0.94 | 31.3x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | – | – | 39.23 | 0.76 | – |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | – | 525 | 255 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | – | – | 4,091 | 2,205 | – |
| pipeline | 16,777,216 | 35,470 | 35,450 | 35,607 | 63,113 | 79,038 | 80,168 | 87,660 | 1,502 | 1,484 | 54.0x |
| chacha20 | 67,108,864 | 112,011 | 136,835 | 118,240 | 95,979 | 624,008 | 368,562 | 460,781 | 6,647 | 6,611 | 55.8x |
| matmul | 2,048 | – | – | – | – | – | – | – | 72,569 | 63,691 | – |
| life | 4,096 | 1,053,244 | 1,419,701 | 881,051 | 1,754,578 | 6,416,615 | 2,581,528 | 5,439,498 | 1,192 | 1,027 | 2,514.1x |
| histogram | 67,108,864 | – | – | – | – | – | 1,098,164 | 8,710,680 | 9,529 | 9,239 | 118.9x |
| compaction | 16,777,216 | 38,120 | 37,689 | 37,795 | 42,430 | 52,288 | 51,055 | 5,573 | 3,519 | 2,533 | 20.2x |
| lower_bound | 4,194,304 | – | – | – | – | – | – | – | 44,382 | 31,270 | – |
| crc32c | 67,108,864 | 97,028 | 96,822 | 96,735 | 305,194 | 389,433 | 376,875 | 304,560 | 1,764 | 1,321 | 285.3x |
| nqueens | 14 | – | – | – | – | – | 2,692,370 | 2,817,165 | 50,322 | 38,227 | 70.4x |
| expr_trees | 20 | 226,212 | 306,256 | 263,145 | 189,134 | 52,256 | 53,652 | 53,967 | 3,552 | 2,052 | 26.2x |

### Large inputs, 8 cores

| Program | n | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | 35.74 | 0.74 | – |
| walsh_hadamard | 1,048,576 | 548 | 163 | – |
| max_subarray | 16,777,216 | 4,043 | 1,222 | – |
| pipeline | 16,777,216 | – | – | – |
| chacha20 | 67,108,864 | – | – | – |
| matmul | 2,048 | – | – | – |
| life | 4,096 | – | – | – |
| histogram | 67,108,864 | – | – | – |
| compaction | 16,777,216 | – | – | – |
| lower_bound | 4,194,304 | 41,698 | 4,141 | – |
| crc32c | 67,108,864 | – | – | – |
| nqueens | 14 | – | – | – |
| expr_trees | 20 | – | – | – |

## NVIDIA DGX Spark (GB10)

10x Cortex-X925 + 10x Cortex-A725. Medians of 11 rounds in microseconds, measured on 2026-12-27 with suite `96da4651b13b`. All samples, versions, commands and discarded runs are in [`results/runs/2026-12-27-2-spark.json`](results/runs/2026-12-27-2-spark.json).

- lean-native LLVM only: `e40691f4bb0b`, production, default settings
- hybrid (experimental): `b5a59fc6cc89`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 919 | 917 | 1,562 | 1,633 | 1,564 | 1,621 | 0.25 | 32,312 | 0.15 | 10,688.3x |
| walsh_hadamard | 1,024 | 178 | 178 | 466 | 1,253 | 522 | 1,431 | 0.65 | 54,463 | 0.26 | 2,037.9x |
| max_subarray | 2,000 | 1,038 | 1,061 | 1,037 | 1,817 | 1,815 | 2,021 | 0.49 | 53,142 | 0.24 | 7,634.9x |
| pipeline | 100,000 | 112 | 143 | 157 | 487 | 440 | 544 | 14.13 | 13,722 | 9.73 | 45.2x |
| chacha20 | 16,384 | 17.36 | 40.65 | 21.18 | 156 | 117 | 289 | 4.57 | 14,481 | 3.42 | 34.2x |
| matmul | 96 | 162 | 331 | 179 | 2,000 | 987 | 4,220 | 46.12 | 68,099 | 17.66 | 55.9x |
| life | 64 | 289 | 386 | 241 | 1,473 | 658 | 1,513 | 0.92 | 27,528 | 0.63 | 1,039.9x |
| histogram | 16,384 | 551 | 195 | 1,081 | 2,804 | 207 | 3,231 | 4.49 | 29,589 | 4.21 | 49.3x |
| compaction | 100,000 | 157 | 151 | 156 | 247 | 244 | 19.76 | 256 | 3,086 | 11.27 | 21.6x |
| lower_bound | 4,096 | 545 | 549 | 545 | 1,958 | 690 | 2,101 | 6.93 | 36,506 | 3.28 | 210.2x |
| crc32c | 16,384 | 29.42 | 29.44 | 29.44 | 107 | 107 | 107 | 1.89 | 6,992 | 0.19 | 565.0x |
| nqueens | 7 | 5.96 | 5.70 | 6.55 | 12.02 | 12.80 | 15.52 | 0.59 | 323 | 0.49 | 26.2x |
| expr_trees | 10 | 161 | 225 | 174 | 27.09 | 26.26 | – | 1.81 | 1,209 | 1.05 | 25.1x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | – | 136 | 0.81 | – |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | 1,360 | 623 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | – | 4,323 | 2,247 | – |
| pipeline | 16,777,216 | 23,479 | 28,769 | 27,303 | 90,416 | 81,115 | 97,565 | 2,727 | 2,183 | 37.2x |
| chacha20 | 67,108,864 | 70,964 | 166,776 | 86,750 | 639,524 | 477,542 | 1,175,716 | 19,025 | 14,028 | 34.0x |
| matmul | 2,048 | – | – | – | – | – | – | 396,413 | 139,323 | – |
| life | 4,096 | 1,137,572 | 1,551,486 | 957,770 | 6,021,733 | 2,700,393 | 6,181,614 | 4,543 | 2,672 | 1,010.5x |
| histogram | 67,108,864 | – | – | – | – | 952,665 | – | 18,288 | 16,130 | 59.1x |
| compaction | 16,777,216 | 25,944 | 25,309 | 26,448 | 43,359 | 43,178 | 5,636 | 45,316 | 2,667 | 16.2x |
| lower_bound | 4,194,304 | – | – | – | – | – | – | 51,349 | 33,435 | – |
| crc32c | 67,108,864 | 120,882 | 120,887 | 120,923 | 438,317 | 435,170 | 437,581 | 6,817 | 1,924 | 226.1x |
| nqueens | 14 | – | – | – | – | 2,908,980 | 3,201,546 | 61,707 | 44,070 | 66.0x |
| expr_trees | 20 | 194,018 | 274,312 | 217,171 | 45,916 | 46,001 | – | 3,088 | 2,627 | 17.5x |

### Large inputs, 10 cores

| Program | n | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | 135 | 0.83 | – |
| walsh_hadamard | 1,048,576 | – | – | 1,089 | 323 | – |
| max_subarray | 16,777,216 | – | – | 4,326 | 413 | – |
| pipeline | 16,777,216 | 80,293 | 96,918 | 2,675 | 479 | 167.6x |
| chacha20 | 67,108,864 | 476,134 | 1,171,561 | 18,971 | 1,869 | 254.7x |
| matmul | 2,048 | – | – | 392,921 | 18,012 | – |
| life | 4,096 | – | – | – | – | – |
| histogram | 67,108,864 | 963,766 | – | 18,263 | 1,633 | 590.0x |
| compaction | 16,777,216 | 43,341 | 5,737 | 44,721 | 1,148 | 37.8x |
| lower_bound | 4,194,304 | – | – | 49,701 | 3,680 | – |
| crc32c | 67,108,864 | 435,218 | 437,616 | 6,831 | 644 | 676.0x |
| nqueens | 14 | 2,897,867 | 3,197,375 | 61,680 | 4,491 | 645.3x |
| expr_trees | 20 | 45,943 | – | 2,821 | 685 | 67.1x |

### Large inputs, GPU

| Program | n | CUDA C | LLVM only / expert |
|:--|--:|--:|--:|
| chacha20 | 67,108,864 | 4,556 | – |
| matmul | 2,048 | 5,621 | – |
| life | 4,096 | 1,651 | – |
| histogram | 67,108,864 | 2,361 | – |
| compaction | 16,777,216 | 3,030 | – |
