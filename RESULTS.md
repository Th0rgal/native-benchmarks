# Results

Written by `runner/publish.py`; do not edit. The suite runs on two machines. Compare versions within one machine, not across them. Every answer was checked.

Only the first lean-native column is the production compiler. The hybrid and the special kernels are prototypes that are not on lean-native's main branch. A dash means no time: the reason is in [`results/dataset.json`](results/dataset.json).

Rattle compiles the Rust source at `-O3` without proofs. Its Rust mode checks every integer operation for overflow at run time, which the Rust build does not. C, Rust, Zig and stock Lean are built for the exact CPU, and so are the lean-native configurations with `LEAN_NATIVE_MARCH=native` below. lean-native's default settings build for a generic CPU, and Rattle uses AVX2 at most.

## lean.ci virtual machine

AMD Ryzen 9 9950X 16-Core Processor. Medians of 11 rounds in microseconds, measured on 2027-01-01 with suite `8e38e05d074d`. All samples, versions, commands and discarded runs are in [`results/runs/2026-12-31-4-lean-ci.json`](results/runs/2026-12-31-4-lean-ci.json).

- lean-native LLVM only: `c04d2ba56070`, production, default settings
- hybrid (experimental): `29876c4e53da`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

The C times are with the allocator of the C library. With the one that Lean programs use, naive C differs clearly by more than 10% only here (measured separately: [data](results/checks/lean-ci-lean-allocator.json)):

- expr_trees, small input: C is 3.49x as fast with it. lean-native LLVM only is 31.33x as fast as C in the table below, and about 8.99x as fast as C with Lean's allocator.
- expr_trees, large input: C is 1.90x as fast with it. lean-native LLVM only is 27.74x as fast as C in the table below, and about 14.57x as fast as C with Lean's allocator.

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 1,104 | 1,101 | 1,104 | 1,108 | 1,110 | 1,103 | 1,158 | 0.10 | 18,032 | 0.09 | 11,668.0x |
| walsh_hadamard | 1,024 | 40.02 | 41.03 | 297 | 279 | 1,611 | 923 | 1,422 | 0.47 | 39,887 | 0.14 | 6,510.4x |
| max_subarray | 2,000 | 570 | 1,095 | 568 | 1,101 | 1,583 | 1,100 | 1,359 | 0.19 | 29,651 | 0.16 | 7,048.1x |
| pipeline | 100,000 | 167 | 181 | 193 | 184 | 424 | 53.82 | 476 | 4.05 | 9,197 | 3.51 | 15.3x |
| chacha20 | 16,384 | 27.15 | 34.03 | 28.63 | 19.82 | 152 | 80.26 | 115 | 1.65 | 11,467 | 1.58 | 50.7x |
| matmul | 96 | 168 | 362 | 149 | 207 | 2,082 | 515 | 2,459 | 12.91 | 50,170 | 9.63 | 53.5x |
| life | 64 | 262 | 340 | 217 | 434 | 1,545 | 617 | 1,306 | 0.27 | 19,116 | 0.11 | 5,591.1x |
| histogram | 16,384 | 119 | 42.07 | 622 | 25.83 | 2,619 | 21.13 | 3,069 | 2.39 | 22,222 | 2.60 | 8.1x |
| compaction | 100,000 | 245 | 237 | 240 | 236 | 307 | 285 | 15.78 | 7.41 | 1,940 | 4.49 | 63.5x |
| lower_bound | 4,096 | 405 | 405 | 404 | 208 | 1,574 | 420 | 1,510 | 4.07 | 22,412 | 3.56 | 117.9x |
| crc32c | 16,384 | 23.65 | 23.59 | 23.53 | 75.23 | 96.22 | 57.10 | 77.50 | 0.25 | 5,192 | 0.21 | 267.6x |
| nqueens | 7 | 4.72 | 4.91 | 4.86 | 6.48 | 9.69 | 9.12 | 10.27 | 0.34 | 267 | 0.34 | 26.5x |
| expr_trees | 10 | 179 | 246 | 198 | 75.91 | 27.60 | 5.71 | 27.64 | 0.78 | 835 | 0.94 | 6.1x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | – | – | 35.70 | 0.78 | – |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | – | 535 | 260 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | – | – | 4,088 | 2,331 | – |
| pipeline | 16,777,216 | 34,332 | 35,436 | 34,769 | 76,054 | 77,409 | 8,904 | 83,425 | 1,429 | 1,442 | 6.2x |
| chacha20 | 67,108,864 | 112,239 | 137,115 | 118,487 | 98,330 | 624,129 | 328,493 | 464,672 | 6,637 | 6,594 | 49.8x |
| matmul | 2,048 | – | – | – | – | – | – | – | 72,789 | 62,963 | – |
| life | 4,096 | 1,033,653 | 1,371,742 | 859,951 | 1,722,155 | 6,275,576 | 2,488,389 | 5,288,662 | 1,218 | 985 | 2,525.1x |
| histogram | 67,108,864 | – | – | – | – | – | 87,354 | – | 9,547 | 9,255 | 9.4x |
| compaction | 16,777,216 | 38,177 | 36,777 | 37,870 | 44,182 | 52,605 | 50,105 | 5,595 | 3,494 | 2,548 | 19.7x |
| lower_bound | 4,194,304 | – | – | – | – | – | – | – | 40,795 | 26,928 | – |
| crc32c | 67,108,864 | 97,202 | 97,243 | 97,135 | 307,412 | 390,643 | 231,570 | 305,451 | 1,792 | 1,351 | 171.5x |
| nqueens | 14 | – | – | – | – | – | 2,714,198 | 2,725,918 | 50,263 | 38,115 | 71.2x |
| expr_trees | 20 | 226,276 | 301,983 | 263,131 | 180,984 | 52,887 | 8,156 | 53,459 | 3,523 | 2,073 | 3.9x |

### Large inputs, 8 cores

No times for divisor_sum, pipeline, chacha20, matmul, life, histogram, compaction, lower_bound, crc32c, nqueens, expr_trees: other work on the machine disturbed too many runs.

| Program | n | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – |
| walsh_hadamard | 1,048,576 | 543 | 189 | – |
| max_subarray | 16,777,216 | 4,039 | 1,274 | – |
| pipeline | 16,777,216 | – | – | – |
| chacha20 | 67,108,864 | – | – | – |
| matmul | 2,048 | – | – | – |
| life | 4,096 | – | – | – |
| histogram | 67,108,864 | – | – | – |
| compaction | 16,777,216 | – | – | – |
| lower_bound | 4,194,304 | – | – | – |
| crc32c | 67,108,864 | – | – | – |
| nqueens | 14 | – | – | – |
| expr_trees | 20 | – | – | – |

## NVIDIA DGX Spark (GB10)

10x Cortex-X925 + 10x Cortex-A725. Medians of 11 rounds in microseconds, measured on 2027-01-01 with suite `8e38e05d074d`. All samples, versions, commands and discarded runs are in [`results/runs/2027-01-01-1-spark.json`](results/runs/2027-01-01-1-spark.json).

- lean-native LLVM only: `c04d2ba56070`, production, default settings
- hybrid (experimental): `b5a59fc6cc89`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

The C times are with the allocator of the C library. With the one that Lean programs use, naive C differs clearly by more than 10% only here (measured separately: [data](results/checks/spark-lean-allocator.json)):

- expr_trees, small input: C is 1.64x as fast with it. lean-native LLVM only is 29.77x as fast as C in the table below, and about 18.12x as fast as C with Lean's allocator.
- expr_trees, large input: C is 1.39x as fast with it. lean-native LLVM only is 30.79x as fast as C in the table below, and about 22.18x as fast as C with Lean's allocator.

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 919 | 915 | 1,565 | 1,633 | 1,566 | 1,627 | 0.27 | 32,292 | 0.15 | 10,379.0x |
| walsh_hadamard | 1,024 | 178 | 177 | 470 | 1,253 | 528 | 1,416 | 0.65 | 54,445 | 0.26 | 2,063.5x |
| max_subarray | 2,000 | 1,039 | 1,060 | 1,041 | 1,819 | 1,036 | 2,020 | 0.48 | 53,013 | 0.24 | 4,356.5x |
| pipeline | 100,000 | 111 | 143 | 157 | 488 | 49.55 | 546 | 14.16 | 13,682 | 9.76 | 5.1x |
| chacha20 | 16,384 | 17.34 | 41.37 | 21.14 | 157 | 103 | 288 | 4.57 | 14,439 | 3.46 | 29.8x |
| matmul | 96 | 163 | 332 | 179 | 2,000 | 1,205 | 4,220 | 46.07 | 68,011 | 17.78 | 67.8x |
| life | 64 | 289 | 385 | 241 | 1,472 | 672 | 1,520 | 0.92 | 27,494 | 0.63 | 1,061.8x |
| histogram | 16,384 | 549 | 195 | 1,080 | 2,808 | 19.66 | 3,241 | 4.50 | 29,571 | 4.22 | 4.7x |
| compaction | 100,000 | 157 | 149 | 156 | 246 | 257 | 19.84 | 257 | 2,857 | 11.35 | 22.6x |
| lower_bound | 4,096 | 545 | 547 | 546 | 1,962 | 607 | 2,108 | 6.94 | 36,475 | 3.29 | 184.7x |
| crc32c | 16,384 | 29.43 | 29.44 | 29.43 | 107 | 80.28 | 107 | 1.90 | 6,988 | 0.19 | 428.3x |
| nqueens | 7 | 5.76 | 5.45 | 6.64 | 12.03 | 13.16 | 15.55 | 0.59 | 321 | 0.49 | 26.9x |
| expr_trees | 10 | 161 | 225 | 174 | 27.12 | 5.40 | – | 1.82 | 1,220 | 1.06 | 5.1x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | – | 136 | 0.81 | – |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | 1,350 | 619 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | – | 4,300 | 2,188 | – |
| pipeline | 16,777,216 | 23,387 | 28,622 | 27,361 | 90,419 | 9,564 | 97,695 | 2,704 | 2,096 | 4.6x |
| chacha20 | 67,108,864 | 71,024 | 165,638 | 86,585 | 639,204 | 422,844 | 1,174,460 | 18,975 | 14,022 | 30.2x |
| matmul | 2,048 | – | – | – | – | – | – | 392,325 | 138,497 | – |
| life | 4,096 | 1,136,924 | 1,549,766 | 957,688 | 6,079,776 | 2,751,949 | 6,206,029 | 4,448 | 2,632 | 1,045.7x |
| histogram | 67,108,864 | – | – | – | – | 83,039 | – | 18,322 | 16,134 | 5.1x |
| compaction | 16,777,216 | 25,990 | 25,317 | 26,517 | 43,306 | 45,063 | 5,562 | 45,245 | 2,678 | 16.8x |
| lower_bound | 4,194,304 | – | – | – | – | – | – | 54,258 | 36,122 | – |
| crc32c | 67,108,864 | 120,767 | 120,799 | 120,778 | 438,143 | 327,673 | 437,404 | 6,926 | 2,086 | 157.1x |
| nqueens | 14 | – | – | – | – | 2,936,564 | 3,200,711 | 61,656 | 44,082 | 66.6x |
| expr_trees | 20 | 192,121 | 272,706 | 215,741 | 45,866 | 6,240 | – | 3,004 | 2,556 | 2.4x |

### Large inputs, 10 cores

| Program | n | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | 134 | 0.83 | – |
| walsh_hadamard | 1,048,576 | – | – | 1,047 | 317 | – |
| max_subarray | 16,777,216 | – | – | 4,179 | 407 | – |
| pipeline | 16,777,216 | 9,294 | 95,879 | 2,649 | 473 | 19.6x |
| chacha20 | 67,108,864 | 418,168 | 1,164,295 | 18,777 | 1,876 | 222.9x |
| matmul | 2,048 | – | – | 383,203 | 17,914 | – |
| life | 4,096 | 2,710,311 | 6,143,470 | 4,272 | 345 | 7,863.7x |
| histogram | 67,108,864 | 82,331 | – | 18,105 | 1,620 | 50.8x |
| compaction | 16,777,216 | 44,274 | 5,224 | 44,510 | 1,113 | 39.8x |
| lower_bound | 4,194,304 | – | – | 39,441 | 3,550 | – |
| crc32c | 67,108,864 | 324,472 | 433,086 | 6,636 | 637 | 509.6x |
| nqueens | 14 | 2,887,839 | 3,148,043 | 60,929 | 4,488 | 643.4x |
| expr_trees | 20 | 5,904 | – | 2,647 | 659 | 9.0x |

### Large inputs, GPU

| Program | n | CUDA C | LLVM only / expert |
|:--|--:|--:|--:|
| chacha20 | 67,108,864 | 5,292 | – |
| matmul | 2,048 | 4,610 | – |
| life | 4,096 | 1,962 | – |
| histogram | 67,108,864 | 2,812 | – |
| compaction | 16,777,216 | 3,358 | – |
