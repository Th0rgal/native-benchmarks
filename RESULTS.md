# Results

Written by `runner/publish.py`; do not edit. The suite runs on two machines. Compare versions within one machine, not across them. Every answer was checked.

Only the first lean-native column is the production compiler. The hybrid and the special kernels are prototypes that are not on lean-native's main branch. A dash means no time: the reason is in [`results/dataset.json`](results/dataset.json).

Rattle compiles the Rust source at `-O3` without proofs. Its Rust mode checks every integer operation for overflow at run time, which the Rust build does not. C, Rust, Zig and stock Lean are built for the exact CPU, and so are the lean-native configurations with `LEAN_NATIVE_MARCH=native` below. lean-native's default settings build for a generic CPU, and Rattle uses AVX2 at most.

## lean.ci virtual machine

AMD Ryzen 9 9950X 16-Core Processor. Medians of 11 rounds in microseconds, measured on 2026-12-31 with suite `e5f9347b008b`. All samples, versions, commands and discarded runs are in [`results/runs/2026-12-31-3-lean-ci.json`](results/runs/2026-12-31-3-lean-ci.json).

- lean-native LLVM only: `924b231d41df`, production, default settings
- hybrid (experimental): `29876c4e53da`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

The C times are with the allocator of the C library. With the one that Lean programs use, naive C differs clearly by more than 10% only here (measured separately: [data](results/checks/lean-ci-lean-allocator.json)):

- expr_trees, small input: C is 3.49x as fast with it. lean-native LLVM only is 6.10x as fast as C in the table below, and about 1.75x as fast as C with Lean's allocator.
- expr_trees, large input: C is 1.90x as fast with it. lean-native LLVM only is 4.06x as fast as C in the table below, and about 2.13x as fast as C with Lean's allocator.

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 1,090 | 1,091 | 1,089 | 1,094 | 1,101 | 1,092 | 1,148 | 0.10 | 17,879 | 0.09 | 11,545.1x |
| walsh_hadamard | 1,024 | 40.90 | 41.28 | 295 | 281 | 1,611 | 920 | 1,413 | 0.46 | 39,607 | 0.14 | 6,361.3x |
| max_subarray | 2,000 | 570 | 1,104 | 567 | 1,143 | 1,595 | 1,099 | 1,365 | 0.19 | 29,658 | 0.16 | 7,043.1x |
| pipeline | 100,000 | 171 | 184 | 195 | 187 | 424 | 53.45 | 484 | 4.04 | 9,369 | 3.58 | 14.9x |
| chacha20 | 16,384 | 27.06 | 33.05 | 28.49 | 18.94 | 153 | 80.94 | 118 | 1.67 | 11,489 | 1.58 | 51.3x |
| matmul | 96 | 170 | 371 | 152 | 209 | 2,146 | 530 | 2,512 | 12.41 | 51,889 | 9.50 | 55.8x |
| life | 64 | 265 | 357 | 219 | 438 | 1,564 | 619 | 1,314 | 0.27 | 19,181 | 0.11 | 5,533.6x |
| histogram | 16,384 | 119 | 42.59 | 620 | 24.92 | 2,624 | 257 | 3,070 | 2.37 | 22,327 | 2.62 | 98.4x |
| compaction | 100,000 | 240 | 234 | 240 | 233 | 306 | 284 | 14.34 | 7.79 | 1,956 | 4.18 | 67.9x |
| lower_bound | 4,096 | 405 | 401 | 402 | 208 | 1,567 | 421 | 1,506 | 4.11 | 22,380 | 3.55 | 118.5x |
| crc32c | 16,384 | 23.47 | 24.39 | 23.41 | 73.93 | 97.43 | 40.23 | 78.71 | 0.24 | 5,084 | 0.21 | 188.5x |
| nqueens | 7 | 4.73 | 4.92 | 4.81 | 6.46 | 9.56 | 9.09 | 9.87 | 0.33 | 258 | 0.34 | 26.6x |
| expr_trees | 10 | 178 | 244 | 199 | 76.71 | 26.50 | 29.15 | 27.68 | 0.77 | 838 | 0.93 | 31.4x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | – | – | 36.43 | 0.83 | – |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | – | 590 | 251 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | – | – | 3,688 | 2,326 | – |
| pipeline | 16,777,216 | 36,042 | 37,211 | 36,448 | 72,759 | 93,695 | 10,036 | 98,220 | 2,165 | 1,934 | 5.2x |
| chacha20 | 67,108,864 | 112,076 | 136,886 | 118,131 | 97,209 | 628,088 | 337,139 | 474,965 | 6,722 | 6,710 | 50.2x |
| matmul | 2,048 | – | – | – | – | – | – | – | 77,743 | 63,067 | – |
| life | 4,096 | 1,048,166 | 1,438,026 | 871,489 | 1,742,818 | 6,356,552 | 2,526,193 | 5,370,800 | 1,993 | 1,209 | 2,089.3x |
| histogram | 67,108,864 | – | – | – | – | – | 1,188,714 | – | 9,655 | 10,543 | 112.7x |
| compaction | 16,777,216 | 38,624 | 36,933 | 38,074 | 42,949 | 61,675 | 58,841 | 10,242 | 3,895 | 2,502 | 23.5x |
| lower_bound | 4,194,304 | – | – | – | – | – | – | – | 44,162 | 32,475 | – |
| crc32c | 67,108,864 | 97,021 | 97,078 | 96,869 | 305,606 | 390,566 | 167,150 | 304,330 | 1,952 | 1,711 | 97.7x |
| nqueens | 14 | – | – | – | – | – | 2,743,390 | 2,761,481 | 50,826 | 38,508 | 71.2x |
| expr_trees | 20 | 230,386 | 311,911 | 270,923 | 201,639 | 53,943 | 56,679 | 54,832 | 4,235 | 2,164 | 26.2x |

### Large inputs, 8 cores

No times for max_subarray, pipeline, chacha20, matmul, life, histogram, compaction, crc32c, nqueens, expr_trees: other work on the machine disturbed too many runs.

| Program | n | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | 35.13 | 0.78 | – |
| walsh_hadamard | 1,048,576 | 553 | 191 | – |
| max_subarray | 16,777,216 | – | – | – |
| pipeline | 16,777,216 | – | – | – |
| chacha20 | 67,108,864 | – | – | – |
| matmul | 2,048 | – | – | – |
| life | 4,096 | – | – | – |
| histogram | 67,108,864 | – | – | – |
| compaction | 16,777,216 | – | – | – |
| lower_bound | 4,194,304 | 44,218 | 4,084 | – |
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
