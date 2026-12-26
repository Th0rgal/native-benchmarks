# Results

Written by `runner/publish.py`; do not edit. The suite runs on two machines. Compare versions within one machine, not across them. Every answer was checked.

Only the first lean-native column is the production compiler. The hybrid and the special kernels are prototypes that are not on lean-native's main branch. A dash means no time: the reason is in [`results/dataset.json`](results/dataset.json).

Rattle compiles the Rust source at `-O3` without proofs. Its Rust mode checks every integer operation for overflow at run time, which the Rust build does not. C, Rust, Zig and stock Lean are built for the exact CPU, and so are the lean-native configurations with `LEAN_NATIVE_MARCH=native` below. lean-native's default settings build for a generic CPU, and Rattle uses AVX2 at most.

## lean.ci virtual machine

AMD Ryzen 9 9950X3D 16-Core Processor. Medians of 11 rounds in microseconds, measured on 2026-12-26 with suite `a43ce09934e9`. All samples, versions, commands and discarded runs are in [`results/runs/2026-12-26-lean-ci.json`](results/runs/2026-12-26-lean-ci.json).

- lean-native LLVM only: `8954f5bd48bd`, production, default settings
- hybrid (experimental): `3ec051dadf62`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 1,128 | 1,124 | 1,125 | 1,127 | 1,137 | 1,188 | 1,171 | 0.10 | 18,630 | 0.17 | 7,150.5x |
| walsh_hadamard | 1,024 | 39.75 | 39.61 | 294 | 272 | 1,610 | 1,418 | 1,804 | 0.46 | 39,370 | 0.16 | 8,998.7x |
| max_subarray | 2,000 | 568 | 1,089 | 565 | 1,094 | 1,578 | 1,351 | 2,017 | 0.19 | 29,857 | 0.23 | 5,972.0x |
| pipeline | 100,000 | 175 | 185 | 195 | 194 | 423 | 479 | 609 | 3.91 | 9,311 | 3.61 | 132.9x |
| chacha20 | 16,384 | 29.05 | 35.02 | 29.41 | 19.52 | 157 | 118 | 252 | 1.73 | 11,756 | 1.62 | 72.9x |
| matmul | 96 | 166 | 361 | 149 | 206 | 2,092 | 2,473 | 3,186 | 12.70 | 50,548 | 9.59 | 257.8x |
| life | 64 | 267 | 350 | 221 | 438 | 1,562 | 1,320 | 1,417 | 0.27 | 19,277 | 0.11 | 11,815.5x |
| histogram | 16,384 | 118 | 42.53 | 613 | 24.88 | 2,605 | 3,040 | 3,829 | 2.35 | 22,269 | 2.58 | 1,177.5x |
| compaction | 100,000 | 239 | 233 | 238 | 232 | 308 | 310 | 18.74 | 7.57 | 1,932 | 7.12 | 43.5x |
| lower_bound | 4,096 | 401 | 401 | 400 | 206 | 1,559 | 1,499 | 1,995 | 4.02 | 22,578 | 3.52 | 425.9x |
| crc32c | 16,384 | 23.33 | 23.35 | 23.34 | 74.31 | 94.31 | 75.83 | 74.69 | 0.24 | 5,256 | 0.21 | 365.6x |
| nqueens | 7 | 4.75 | 4.96 | 4.89 | 6.48 | 9.78 | 9.96 | 14.46 | 0.34 | 259 | 0.34 | 29.0x |
| expr_trees | 10 | 179 | 245 | 197 | 76.31 | 27.43 | 28.00 | – | 0.78 | 833 | 1.09 | 25.7x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | – | – | 35.32 | 0.82 | – |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | – | 575 | 1,234 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | – | – | 3,853 | 2,355 | – |
| pipeline | 16,777,216 | 34,810 | 36,081 | 35,307 | 70,907 | 80,334 | 86,086 | 105,980 | 1,462 | 1,450 | 59.4x |
| chacha20 | 67,108,864 | 111,910 | 136,478 | 118,040 | 96,546 | 626,037 | 465,659 | 977,357 | 6,682 | 6,654 | 70.0x |
| matmul | 2,048 | – | – | – | – | – | – | – | 71,974 | 64,258 | – |
| life | 4,096 | 1,029,706 | 1,366,609 | 856,024 | 1,716,857 | 6,282,478 | 5,288,134 | 5,658,398 | 1,239 | 963 | 5,488.9x |
| histogram | 67,108,864 | – | – | – | – | – | – | – | 9,488 | 10,636 | – |
| compaction | 16,777,216 | 37,912 | 36,548 | 37,656 | 42,924 | 52,344 | 50,903 | 5,604 | 3,196 | 3,582 | 14.2x |
| lower_bound | 4,194,304 | – | – | – | – | – | – | – | 44,530 | 30,761 | – |
| crc32c | 67,108,864 | 96,489 | 96,503 | 96,485 | 304,404 | 387,716 | 302,433 | 303,084 | 1,591 | 1,977 | 153.0x |
| nqueens | 14 | – | – | – | – | – | 2,733,075 | 2,919,990 | 50,059 | 54,645 | 50.0x |
| expr_trees | 20 | 230,028 | 308,891 | 268,741 | 192,323 | 54,329 | 55,144 | – | 3,780 | 9,287 | 5.9x |

### Large inputs, 8 cores

| Program | n | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | 38.05 | 0.76 | – |
| walsh_hadamard | 1,048,576 | – | – | – |
| max_subarray | 16,777,216 | – | – | – |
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

10x Cortex-X925 + 10x Cortex-A725. Medians of 11 rounds in microseconds, measured on 2026-12-26 with suite `2a258f30468c`. All samples, versions, commands and discarded runs are in [`results/runs/2026-12-26-spark.json`](results/runs/2026-12-26-spark.json).

- lean-native LLVM only: `8954f5bd48bd`, production, default settings
- hybrid (experimental): `2d593361cf10`, experimental, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 919 | 914 | 1,564 | 1,632 | 1,580 | 0.26 | 0.26 | 32,365 | 0.14 | 10,970.0x |
| walsh_hadamard | 1,024 | 178 | 178 | 467 | 1,253 | 1,233 | 0.65 | 0.65 | 54,483 | 0.26 | 4,816.2x |
| max_subarray | 2,000 | 1,037 | 1,063 | 1,036 | 1,815 | 1,823 | 0.49 | 0.49 | 53,120 | 0.24 | 7,669.0x |
| pipeline | 100,000 | 111 | 143 | 156 | 488 | 439 | 14.14 | 14.14 | 13,665 | 9.76 | 45.0x |
| chacha20 | 16,384 | 17.35 | 40.63 | 21.15 | 156 | 139 | 4.56 | 4.57 | 14,491 | 3.42 | 40.5x |
| matmul | 96 | 162 | 329 | 179 | 1,999 | 1,989 | 46.19 | 46.06 | 68,047 | 17.64 | 112.8x |
| life | 64 | 287 | 391 | 241 | 1,472 | 1,233 | 0.92 | 0.92 | 27,415 | 0.64 | 1,940.4x |
| histogram | 16,384 | 552 | 195 | 1,079 | 2,804 | 2,805 | 4.49 | 4.49 | 29,566 | 5.09 | 550.7x |
| compaction | 100,000 | 157 | 149 | 156 | 246 | 254 | 19.41 | 256 | 2,838 | 11.29 | 22.5x |
| lower_bound | 4,096 | 547 | 548 | 545 | 1,962 | 1,907 | 6.70 | 6.65 | 36,471 | 3.29 | 580.1x |
| crc32c | 16,384 | 29.44 | 29.44 | 29.43 | 107 | 107 | 1.85 | 1.84 | 6,982 | 0.19 | 562.1x |
| nqueens | 7 | 5.85 | 5.68 | 6.38 | 12.46 | 13.80 | 0.59 | 0.58 | 322 | 0.49 | 28.0x |
| expr_trees | 10 | 161 | 225 | 174 | 27.18 | 26.88 | 1.81 | 1.82 | 1,222 | 1.06 | 25.3x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | 136 | 135 | 0.80 | – |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | 1,397 | 1,386 | 624 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | 4,311 | 4,319 | 2,231 | – |
| pipeline | 16,777,216 | 23,548 | 28,894 | 27,446 | 91,003 | 83,263 | 2,755 | 2,759 | 2,198 | 37.9x |
| chacha20 | 67,108,864 | 70,947 | 166,238 | 86,668 | 639,428 | 569,820 | 19,001 | 18,983 | 14,022 | 40.6x |
| matmul | 2,048 | – | – | – | – | – | 391,888 | 392,223 | 138,931 | – |
| life | 4,096 | 1,137,833 | 1,551,426 | 957,295 | 6,023,248 | 5,021,831 | 4,612 | 4,611 | 2,676 | 1,876.4x |
| histogram | 67,108,864 | – | – | – | – | – | 18,344 | 18,309 | 19,802 | – |
| compaction | 16,777,216 | 25,955 | 25,255 | 26,458 | 43,272 | 44,817 | 5,323 | 45,188 | 2,662 | 16.8x |
| lower_bound | 4,194,304 | – | – | – | – | – | 52,073 | 53,230 | 34,760 | – |
| crc32c | 67,108,864 | 120,786 | 120,890 | 120,841 | 438,308 | 435,985 | 6,841 | 6,859 | 1,957 | 222.8x |
| nqueens | 14 | – | – | – | – | 3,039,160 | 61,677 | 61,684 | 56,135 | 54.1x |
| expr_trees | 20 | 193,725 | 275,140 | 216,446 | 45,869 | 46,198 | 3,076 | 3,028 | 3,527 | 13.1x |

### Large inputs, 10 cores

| Program | n | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | 135 | 135 | 0.82 | – |
| walsh_hadamard | 1,048,576 | – | 1,077 | 1,090 | 319 | – |
| max_subarray | 16,777,216 | – | 4,334 | 4,288 | 417 | – |
| pipeline | 16,777,216 | 82,928 | 2,765 | 2,766 | 484 | 171.4x |
| chacha20 | 67,108,864 | 568,893 | 18,902 | 18,932 | 1,864 | 305.3x |
| matmul | 2,048 | – | 391,877 | 387,341 | 18,165 | – |
| life | 4,096 | 5,025,869 | 4,284 | 4,447 | 344 | 14,620.9x |
| histogram | 67,108,864 | – | 18,278 | 18,532 | 1,975 | – |
| compaction | 16,777,216 | 44,878 | 5,305 | 45,172 | 1,141 | 39.3x |
| lower_bound | 4,194,304 | – | 40,667 | 39,756 | 3,656 | – |
| crc32c | 67,108,864 | 434,060 | 6,789 | 6,809 | 645 | 672.5x |
| nqueens | 14 | 3,040,955 | 61,624 | 61,703 | 5,702 | 533.4x |
| expr_trees | 20 | 43,992 | 2,687 | 2,677 | 661 | 66.6x |

### Large inputs, GPU

| Program | n | CUDA C | LLVM only / expert |
|:--|--:|--:|--:|
| chacha20 | 67,108,864 | 4,568 | – |
| matmul | 2,048 | 5,831 | – |
| life | 4,096 | 1,680 | – |
| histogram | 67,108,864 | 2,298 | – |
| compaction | 16,777,216 | 3,021 | – |
