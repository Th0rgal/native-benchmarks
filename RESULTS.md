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

10x Cortex-X925 + 10x Cortex-A725. Medians of 11 rounds in microseconds, measured on 2026-12-31 with suite `fa5eec76bac9`. All samples, versions, commands and discarded runs are in [`results/runs/2026-12-30-3-spark.json`](results/runs/2026-12-30-3-spark.json).

- lean-native LLVM only: `b790ca122d25`, production, default settings
- hybrid (experimental): `b5a59fc6cc89`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

The C times are with the allocator of the C library. With the one that Lean programs use, naive C differs clearly by more than 10% only here (measured separately: [data](results/checks/spark-lean-allocator.json)):

- expr_trees, small input: C is 1.64x as fast with it. lean-native LLVM only is 5.97x as fast as C in the table below, and about 3.64x as fast as C with Lean's allocator.
- expr_trees, large input: C is 1.39x as fast with it. lean-native LLVM only is 4.08x as fast as C in the table below, and about 2.94x as fast as C with Lean's allocator.

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 920 | 914 | 1,566 | 1,632 | 1,564 | 1,620 | 0.26 | 32,352 | 0.15 | 10,528.8x |
| walsh_hadamard | 1,024 | 178 | 177 | 463 | 1,253 | 522 | 1,444 | 0.65 | 54,466 | 0.26 | 2,037.8x |
| max_subarray | 2,000 | 1,039 | 1,060 | 1,035 | 1,817 | 1,051 | 2,023 | 0.48 | 53,036 | 0.24 | 4,420.4x |
| pipeline | 100,000 | 111 | 143 | 157 | 488 | 432 | 539 | 14.12 | 13,754 | 9.73 | 44.4x |
| chacha20 | 16,384 | 17.32 | 40.35 | 21.14 | 156 | 104 | 287 | 4.56 | 14,442 | 3.42 | 30.3x |
| matmul | 96 | 162 | 327 | 178 | 2,002 | 873 | 4,216 | 46.04 | 67,979 | 17.60 | 49.6x |
| life | 64 | 288 | 384 | 240 | 1,471 | 730 | 1,517 | 0.92 | 27,523 | 0.63 | 1,152.9x |
| histogram | 16,384 | 550 | 195 | 1,078 | 2,799 | 206 | 3,239 | 4.49 | 29,572 | 4.23 | 48.6x |
| compaction | 100,000 | 158 | 151 | 156 | 246 | 257 | 19.79 | 256 | 2,885 | 11.35 | 22.6x |
| lower_bound | 4,096 | 549 | 545 | 545 | 1,962 | 1,043 | 2,101 | 6.75 | 36,470 | 3.29 | 316.8x |
| crc32c | 16,384 | 29.43 | 29.45 | 29.43 | 108 | 105 | 107 | 1.84 | 6,983 | 0.19 | 554.2x |
| nqueens | 7 | 5.72 | 5.57 | 6.29 | 12.28 | 13.00 | 15.39 | 0.59 | 321 | 0.49 | 26.6x |
| expr_trees | 10 | 161 | 225 | 174 | 26.93 | 26.91 | – | 1.83 | 1,215 | 1.06 | 25.5x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | – | 136 | 0.80 | – |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | 1,365 | 625 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | – | 4,309 | 2,216 | – |
| pipeline | 16,777,216 | 23,612 | 28,873 | 27,858 | 91,296 | 81,192 | 99,501 | 2,848 | 2,220 | 36.6x |
| chacha20 | 67,108,864 | 70,986 | 165,993 | 86,627 | 639,210 | 428,670 | 1,174,711 | 18,932 | 14,019 | 30.6x |
| matmul | 2,048 | – | – | – | – | – | – | 396,696 | 138,547 | – |
| life | 4,096 | 1,136,812 | 1,550,716 | 957,257 | 6,072,285 | 2,985,080 | 6,203,965 | 4,410 | 2,636 | 1,132.4x |
| histogram | 67,108,864 | – | – | – | – | 977,095 | – | 18,403 | 16,162 | 60.5x |
| compaction | 16,777,216 | 25,980 | 25,240 | 26,482 | 43,274 | 45,056 | 5,555 | 45,169 | 2,677 | 16.8x |
| lower_bound | 4,194,304 | – | – | – | – | – | – | 51,878 | 35,469 | – |
| crc32c | 67,108,864 | 120,757 | 120,813 | 120,772 | 438,199 | 431,578 | 437,559 | 6,843 | 2,007 | 215.0x |
| nqueens | 14 | – | – | – | – | 2,936,382 | 3,201,584 | 61,648 | 44,063 | 66.6x |
| expr_trees | 20 | 192,354 | 273,862 | 217,109 | 46,040 | 47,103 | – | 3,095 | 2,645 | 17.8x |

### Large inputs, 10 cores

| Program | n | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | 134 | 0.84 | – |
| walsh_hadamard | 1,048,576 | – | – | 1,065 | 314 | – |
| max_subarray | 16,777,216 | – | – | 4,353 | 416 | – |
| pipeline | 16,777,216 | 80,637 | 98,731 | 2,785 | 493 | 163.5x |
| chacha20 | 67,108,864 | 427,723 | 1,173,357 | 18,933 | 1,869 | 228.8x |
| matmul | 2,048 | – | – | 386,670 | 18,186 | – |
| life | 4,096 | 2,961,178 | 6,148,623 | 4,299 | 344 | 8,613.8x |
| histogram | 67,108,864 | 973,378 | – | 18,294 | 1,634 | 595.6x |
| compaction | 16,777,216 | 44,424 | 5,269 | 44,464 | 1,140 | 39.0x |
| lower_bound | 4,194,304 | – | – | 39,764 | 3,570 | – |
| crc32c | 67,108,864 | 428,321 | 434,173 | 6,781 | 667 | 642.3x |
| nqueens | 14 | 2,918,576 | 3,184,710 | 61,617 | 4,487 | 650.4x |
| expr_trees | 20 | 45,369 | – | 2,704 | 673 | 67.4x |

### Large inputs, GPU

| Program | n | CUDA C | LLVM only / expert |
|:--|--:|--:|--:|
| chacha20 | 67,108,864 | 4,718 | – |
| matmul | 2,048 | 4,411 | – |
| life | 4,096 | 1,771 | – |
| histogram | 67,108,864 | 2,458 | – |
| compaction | 16,777,216 | 2,769 | – |
