# Results

Written by `runner/publish.py`; do not edit. The suite runs on two machines. Compare versions within one machine, not across them. Every answer was checked.

Only the first lean-native column is the production compiler. The hybrid and the special kernels are prototypes that are not on lean-native's main branch. A dash means no time: the reason is in [`results/dataset.json`](results/dataset.json).

Rattle compiles the Rust source at `-O3` without proofs. Its Rust mode checks every integer operation for overflow at run time, which the Rust build does not. C, Rust, Zig and stock Lean are built for the exact CPU, and so are the lean-native configurations with `LEAN_NATIVE_MARCH=native` below. lean-native's default settings build for a generic CPU, and Rattle uses AVX2 at most.

## lean.ci virtual machine

AMD Ryzen 9 9950X 16-Core Processor. Medians of 11 rounds in microseconds, measured on 2027-01-01 with suite `09d904c18217`. All samples, versions, commands and discarded runs are in [`results/runs/2027-01-01-5-lean-ci.json`](results/runs/2027-01-01-5-lean-ci.json).

- lean-native LLVM only: `9ac8e711d6b5`, production, default settings
- hybrid (experimental): `29876c4e53da`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

The C times are with the allocator of the C library. With the one that Lean programs use, naive C differs clearly by more than 10% only here (measured separately: [data](results/checks/lean-ci-lean-allocator.json)):

- expr_trees, small input: C is 3.49x as fast with it. lean-native LLVM only is 30.47x as fast as C in the table below, and about 8.74x as fast as C with Lean's allocator.
- expr_trees, large input: C is 1.90x as fast with it. lean-native LLVM only is 25.68x as fast as C in the table below, and about 13.49x as fast as C with Lean's allocator.

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 1,133 | 1,131 | 1,133 | 1,135 | 1,139 | 1,138 | 1,197 | 0.10 | 18,704 | 0.09 | 12,049.9x |
| walsh_hadamard | 1,024 | 40.58 | 40.38 | 302 | 281 | 1,653 | 959 | 1,442 | 0.46 | 40,580 | 0.14 | 6,640.5x |
| max_subarray | 2,000 | 590 | 1,135 | 582 | 1,117 | 1,625 | 1,133 | 1,401 | 0.19 | 29,755 | 0.16 | 7,134.5x |
| pipeline | 100,000 | 169 | 182 | 189 | 188 | 434 | 53.85 | 483 | 4.06 | 9,374 | 3.55 | 15.2x |
| chacha20 | 16,384 | 28.05 | 35.34 | 30.51 | 19.63 | 158 | 88.72 | 118 | 1.74 | 11,768 | 1.63 | 54.6x |
| matmul | 96 | 168 | 369 | 152 | 211 | 2,105 | 464 | 2,470 | 12.52 | 50,671 | 9.55 | 48.6x |
| life | 64 | 269 | 348 | 222 | 443 | 1,574 | 640 | 1,332 | 0.29 | 19,409 | 0.11 | 5,733.2x |
| histogram | 16,384 | 116 | 42.01 | 612 | 24.80 | 2,591 | 20.75 | 3,050 | 2.33 | 22,074 | 2.59 | 8.0x |
| compaction | 100,000 | 257 | 251 | 254 | 250 | 317 | 297 | 12.64 | 8.19 | 2,206 | 4.21 | 70.4x |
| lower_bound | 4,096 | 426 | 426 | 426 | 217 | 1,640 | 441 | 1,589 | 4.25 | 23,112 | 3.71 | 118.8x |
| crc32c | 16,384 | 24.56 | 25.12 | 23.71 | 75.75 | 98.48 | 37.14 | 76.58 | 0.24 | 5,239 | 0.22 | 172.2x |
| nqueens | 7 | 4.88 | 5.00 | 4.98 | 6.68 | 9.98 | 9.52 | 10.42 | 0.34 | 277 | 0.35 | 27.3x |
| expr_trees | 10 | 176 | 241 | 197 | 75.20 | 26.04 | 5.77 | 28.38 | 0.78 | 828 | 0.97 | 6.0x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | – | – | 35.41 | 0.78 | – |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | – | 600 | 266 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | – | – | 3,893 | 1,999 | – |
| pipeline | 16,777,216 | 34,748 | 35,800 | 35,125 | 75,864 | 78,186 | 9,002 | 84,217 | 1,629 | 1,526 | 5.9x |
| chacha20 | 67,108,864 | 116,004 | 141,231 | 122,499 | 101,333 | 631,809 | 336,905 | 472,108 | 6,695 | 6,738 | 50.0x |
| matmul | 2,048 | – | – | – | – | – | – | – | 79,114 | 71,768 | – |
| life | 4,096 | 1,052,305 | 1,377,009 | 868,273 | 1,751,853 | 6,375,334 | 2,566,412 | 5,386,812 | 1,527 | 1,060 | 2,422.0x |
| histogram | 67,108,864 | – | – | – | – | – | 87,953 | – | 9,730 | 9,401 | 9.4x |
| compaction | 16,777,216 | 38,981 | 37,492 | 38,536 | 46,227 | 53,897 | 48,951 | 6,077 | 3,911 | 2,833 | 17.3x |
| lower_bound | 4,194,304 | – | – | – | – | – | – | – | 43,682 | 31,813 | – |
| crc32c | 67,108,864 | 98,013 | 97,610 | 98,319 | 312,098 | 397,373 | 154,495 | 309,294 | 1,925 | 1,393 | 110.9x |
| nqueens | 14 | – | – | – | – | – | 2,764,205 | 2,760,344 | 51,106 | 39,082 | 70.7x |
| expr_trees | 20 | 230,995 | 309,862 | 269,614 | 189,588 | 55,690 | 8,994 | 57,106 | 4,421 | 2,503 | 3.6x |

### Large inputs, 8 cores

No times for any program: other work on the machine disturbed too many runs.

| Program | n | LLVM only / expert |
|:--|--:|--:|
| divisor_sum | 1,000,000,000,000 | – |
| walsh_hadamard | 1,048,576 | – |
| max_subarray | 16,777,216 | – |
| pipeline | 16,777,216 | – |
| chacha20 | 67,108,864 | – |
| matmul | 2,048 | – |
| life | 4,096 | – |
| histogram | 67,108,864 | – |
| compaction | 16,777,216 | – |
| lower_bound | 4,194,304 | – |
| crc32c | 67,108,864 | – |
| nqueens | 14 | – |
| expr_trees | 20 | – |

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
