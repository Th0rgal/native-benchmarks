# Results

Written by `runner/publish.py`; do not edit. The suite runs on two machines. Compare versions within one machine, not across them. Every answer was checked.

Only the first lean-native column is the production compiler. The hybrid and the special kernels are prototypes that are not on lean-native's main branch. A dash means no time: the reason is in [`results/dataset.json`](results/dataset.json).

Rattle compiles the Rust source at `-O3` without proofs. Its Rust mode checks every integer operation for overflow at run time, which the Rust build does not. C, Rust, Zig and stock Lean are built for the exact CPU, and so are the lean-native configurations with `LEAN_NATIVE_MARCH=native` below. lean-native's default settings build for a generic CPU, and Rattle uses AVX2 at most.

## lean.ci virtual machine

AMD Ryzen 9 9950X 16-Core Processor. Medians of 11 rounds in microseconds, measured on 2026-12-31 with suite `fa5eec76bac9`. All samples, versions, commands and discarded runs are in [`results/runs/2026-12-30-2-lean-ci.json`](results/runs/2026-12-30-2-lean-ci.json).

- lean-native LLVM only: `b790ca122d25`, production, default settings
- hybrid (experimental): `29876c4e53da`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

The C times are with the allocator of the C library. With the one that Lean programs use, naive C differs clearly by more than 10% only here (measured separately: [data](results/checks/lean-ci-lean-allocator.json)):

- expr_trees, small input: C is 3.49x as fast with it. lean-native LLVM only is 6.14x as fast as C in the table below, and about 1.76x as fast as C with Lean's allocator.
- expr_trees, large input: C is 1.90x as fast with it. lean-native LLVM only is 4.07x as fast as C in the table below, and about 2.14x as fast as C with Lean's allocator.

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 1,094 | 1,093 | 1,095 | 1,103 | 1,102 | 1,096 | 1,153 | 0.10 | 18,186 | 0.09 | 11,588.3x |
| walsh_hadamard | 1,024 | 41.02 | 41.13 | 299 | 279 | 1,620 | 927 | 1,422 | 0.46 | 39,246 | 0.14 | 6,539.0x |
| max_subarray | 2,000 | 571 | 1,097 | 569 | 1,103 | 1,584 | 1,103 | 1,358 | 0.19 | 29,685 | 0.15 | 7,144.5x |
| pipeline | 100,000 | 170 | 180 | 187 | 185 | 426 | 423 | 489 | 4.03 | 9,269 | 3.50 | 121.0x |
| chacha20 | 16,384 | 28.24 | 33.29 | 28.60 | 19.38 | 152 | 80.66 | 116 | 1.68 | 11,531 | 1.60 | 50.4x |
| matmul | 96 | 168 | 363 | 150 | 208 | 2,095 | 463 | 2,471 | 12.95 | 51,441 | 9.59 | 48.3x |
| life | 64 | 262 | 345 | 219 | 433 | 1,545 | 620 | 1,311 | 0.27 | 19,359 | 0.11 | 5,691.3x |
| histogram | 16,384 | 121 | 42.94 | 619 | 25.84 | 2,610 | 254 | 3,061 | 2.45 | 22,187 | 2.59 | 98.3x |
| compaction | 100,000 | 244 | 237 | 241 | 237 | 305 | 293 | 13.17 | 7.49 | 1,947 | 4.26 | 68.6x |
| lower_bound | 4,096 | 405 | 424 | 406 | 210 | 1,570 | 571 | 1,545 | 4.05 | 22,376 | 3.54 | 161.4x |
| crc32c | 16,384 | 23.64 | 24.70 | 23.52 | 74.96 | 96.89 | 75.32 | 77.45 | 0.25 | 5,190 | 0.21 | 353.9x |
| nqueens | 7 | 4.72 | 4.82 | 4.79 | 6.41 | 9.77 | 9.16 | 11.17 | 0.34 | 264 | 0.34 | 26.8x |
| expr_trees | 10 | 179 | 246 | 199 | 75.13 | 26.60 | 29.14 | 28.29 | 0.78 | 842 | 0.94 | 30.9x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | – | – | 35.62 | 0.79 | – |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | – | 545 | 253 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | – | – | 4,071 | 2,203 | – |
| pipeline | 16,777,216 | 34,352 | 35,453 | 34,909 | 76,203 | 77,651 | 76,639 | 86,285 | 1,642 | 1,512 | 50.7x |
| chacha20 | 67,108,864 | 112,467 | 137,928 | 118,824 | 99,711 | 633,640 | 335,359 | 474,794 | 6,713 | 6,620 | 50.7x |
| matmul | 2,048 | – | – | – | – | – | – | – | 72,702 | 63,792 | – |
| life | 4,096 | 1,035,862 | 1,387,086 | 860,416 | 1,724,509 | 6,274,353 | 2,524,471 | 5,340,886 | 1,775 | 1,025 | 2,461.8x |
| histogram | 67,108,864 | – | – | – | – | – | 1,490,993 | – | 9,579 | 9,375 | 159.0x |
| compaction | 16,777,216 | 38,587 | 36,816 | 37,921 | 44,046 | 52,607 | 50,203 | 5,718 | 3,627 | 2,597 | 19.3x |
| lower_bound | 4,194,304 | – | – | – | – | – | – | – | 40,689 | 27,584 | – |
| crc32c | 67,108,864 | 98,879 | 98,737 | 98,414 | 308,337 | 392,946 | 305,416 | 305,805 | 1,919 | 1,341 | 227.8x |
| nqueens | 14 | – | – | – | – | – | 2,728,613 | 2,827,605 | 50,666 | 38,362 | 71.1x |
| expr_trees | 20 | 223,056 | 307,774 | 262,624 | 182,480 | 52,449 | 54,808 | 53,427 | 3,747 | 2,039 | 26.9x |

### Large inputs, 8 cores

No times for max_subarray, pipeline, chacha20, matmul, life, histogram, compaction, crc32c, nqueens, expr_trees: other work on the machine disturbed too many runs.

| Program | n | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | 35.72 | 0.76 | – |
| walsh_hadamard | 1,048,576 | 552 | 198 | – |
| max_subarray | 16,777,216 | – | – | – |
| pipeline | 16,777,216 | – | – | – |
| chacha20 | 67,108,864 | – | – | – |
| matmul | 2,048 | – | – | – |
| life | 4,096 | – | – | – |
| histogram | 67,108,864 | – | – | – |
| compaction | 16,777,216 | – | – | – |
| lower_bound | 4,194,304 | 42,314 | 4,041 | – |
| crc32c | 67,108,864 | – | – | – |
| nqueens | 14 | – | – | – |
| expr_trees | 20 | – | – | – |

## NVIDIA DGX Spark (GB10)

10x Cortex-X925 + 10x Cortex-A725. Medians of 11 rounds in microseconds, measured on 2026-12-30 with suite `9cf52aacdb4d`. All samples, versions, commands and discarded runs are in [`results/runs/2026-12-30-1-spark.json`](results/runs/2026-12-30-1-spark.json).

- lean-native LLVM only: `4a3980b11fce`, production, default settings
- hybrid (experimental): `b5a59fc6cc89`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

The C times are with the allocator of the C library. With the one that Lean programs use, naive C differs clearly by more than 10% only here (measured separately: [data](results/checks/spark-lean-allocator.json)):

- expr_trees, small input: C is 1.64x as fast with it. lean-native LLVM only is 5.96x as fast as C in the table below, and about 3.63x as fast as C with Lean's allocator.
- expr_trees, large input: C is 1.39x as fast with it. lean-native LLVM only is 4.10x as fast as C in the table below, and about 2.95x as fast as C with Lean's allocator.

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 920 | 912 | 1,565 | 1,630 | 1,563 | 1,623 | 0.26 | 32,281 | 0.14 | 10,856.3x |
| walsh_hadamard | 1,024 | 178 | 178 | 469 | 1,255 | 522 | 1,416 | 0.65 | 54,491 | 0.26 | 2,037.6x |
| max_subarray | 2,000 | 1,040 | 1,061 | 1,039 | 1,817 | 1,052 | 2,018 | 0.48 | 53,054 | 0.24 | 4,424.7x |
| pipeline | 100,000 | 111 | 144 | 157 | 490 | 422 | 545 | 14.15 | 13,685 | 9.75 | 43.3x |
| chacha20 | 16,384 | 17.30 | 40.95 | 21.14 | 156 | 116 | 287 | 4.57 | 14,432 | 3.43 | 33.8x |
| matmul | 96 | 162 | 329 | 179 | 1,999 | 874 | 4,215 | 46.10 | 68,010 | 17.69 | 49.4x |
| life | 64 | 288 | 386 | 242 | 1,471 | 732 | 1,519 | 0.92 | 27,496 | 0.64 | 1,151.7x |
| histogram | 16,384 | 549 | 196 | 1,079 | 2,803 | 206 | 3,236 | 4.49 | 29,578 | 4.23 | 48.8x |
| compaction | 100,000 | 156 | 150 | 156 | 246 | 256 | 19.89 | 256 | 2,824 | 11.34 | 22.6x |
| lower_bound | 4,096 | 547 | 548 | 548 | 1,958 | 1,043 | 2,099 | 6.95 | 36,448 | 3.31 | 314.8x |
| crc32c | 16,384 | 29.54 | 29.46 | 29.44 | 107 | 105 | 107 | 1.94 | 6,980 | 0.19 | 562.7x |
| nqueens | 7 | 6.03 | 5.41 | 6.57 | 12.04 | 13.24 | 15.44 | 0.58 | 322 | 0.49 | 27.1x |
| expr_trees | 10 | 161 | 225 | 174 | 27.13 | 26.98 | – | 1.83 | 1,217 | 1.05 | 25.6x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | – | 136 | 0.79 | – |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | 1,356 | 621 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | – | 4,288 | 2,179 | – |
| pipeline | 16,777,216 | 23,369 | 28,550 | 27,485 | 90,124 | 79,858 | 97,380 | 2,690 | 2,103 | 38.0x |
| chacha20 | 67,108,864 | 70,999 | 165,869 | 86,600 | 639,210 | 473,905 | 1,174,375 | 18,935 | 14,021 | 33.8x |
| matmul | 2,048 | – | – | – | – | – | – | 392,139 | 138,505 | – |
| life | 4,096 | 1,137,134 | 1,549,757 | 957,461 | 6,082,171 | 2,986,867 | 6,206,151 | 4,384 | 2,634 | 1,133.8x |
| histogram | 67,108,864 | – | – | – | – | 947,674 | – | 18,274 | 16,129 | 58.8x |
| compaction | 16,777,216 | 25,946 | 25,286 | 26,402 | 43,228 | 45,054 | 5,522 | 45,162 | 2,649 | 17.0x |
| lower_bound | 4,194,304 | – | – | – | – | – | – | 49,139 | 30,796 | – |
| crc32c | 67,108,864 | 120,861 | 120,861 | 120,854 | 438,472 | 431,542 | 437,609 | 6,769 | 1,872 | 230.5x |
| nqueens | 14 | – | – | – | – | 2,936,599 | 3,201,419 | 61,641 | 44,069 | 66.6x |
| expr_trees | 20 | 192,106 | 273,553 | 215,732 | 45,883 | 46,889 | – | 3,076 | 2,589 | 18.1x |

### Large inputs, 10 cores

| Program | n | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | 134 | 0.83 | – |
| walsh_hadamard | 1,048,576 | – | – | 1,057 | 315 | – |
| max_subarray | 16,777,216 | – | – | 4,144 | 410 | – |
| pipeline | 16,777,216 | 78,187 | 95,640 | 2,642 | 483 | 161.9x |
| chacha20 | 67,108,864 | 468,300 | 1,161,752 | 18,765 | 1,866 | 250.9x |
| matmul | 2,048 | – | – | 382,447 | 17,913 | – |
| life | 4,096 | 2,948,625 | 6,134,555 | 4,200 | 343 | 8,608.5x |
| histogram | 67,108,864 | 931,885 | – | 18,033 | 1,624 | 574.0x |
| compaction | 16,777,216 | 44,048 | 5,154 | 43,915 | 1,112 | 39.6x |
| lower_bound | 4,194,304 | – | – | 38,562 | 3,647 | – |
| crc32c | 67,108,864 | 429,479 | 431,549 | 6,666 | 654 | 656.9x |
| nqueens | 14 | 2,911,445 | 3,170,655 | 61,056 | 4,488 | 648.7x |
| expr_trees | 20 | 44,665 | – | 2,633 | 661 | 67.6x |

### Large inputs, GPU

| Program | n | CUDA C | LLVM only / expert |
|:--|--:|--:|--:|
| chacha20 | 67,108,864 | 4,782 | – |
| matmul | 2,048 | 5,421 | – |
| life | 4,096 | 1,901 | – |
| histogram | 67,108,864 | 2,659 | – |
| compaction | 16,777,216 | 3,486 | – |
