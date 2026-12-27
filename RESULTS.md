# Results

Written by `runner/publish.py`; do not edit. The suite runs on two machines. Compare versions within one machine, not across them. Every answer was checked.

Only the first lean-native column is the production compiler. The hybrid and the special kernels are prototypes that are not on lean-native's main branch. A dash means no time: the reason is in [`results/dataset.json`](results/dataset.json).

Rattle compiles the Rust source at `-O3` without proofs. Its Rust mode checks every integer operation for overflow at run time, which the Rust build does not. C, Rust, Zig and stock Lean are built for the exact CPU, and so are the lean-native configurations with `LEAN_NATIVE_MARCH=native` below. lean-native's default settings build for a generic CPU, and Rattle uses AVX2 at most.

## lean.ci virtual machine

AMD Ryzen 9 9950X3D 16-Core Processor. Medians of 11 rounds in microseconds, measured on 2026-12-26 with suite `d1787a4feaec`. All samples, versions, commands and discarded runs are in [`results/runs/2026-12-26-2-lean-ci.json`](results/runs/2026-12-26-2-lean-ci.json).

- lean-native LLVM only: `cabc1177cecb`, production, default settings
- hybrid (experimental): `29876c4e53da`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 1,091 | 1,090 | 1,088 | 1,091 | 1,097 | 1,135 | 1,149 | 0.10 | 18,512 | 0.16 | 7,083.8x |
| walsh_hadamard | 1,024 | 39.78 | 41.01 | 294 | 275 | 1,614 | 1,419 | 1,421 | 0.46 | 40,069 | 0.16 | 9,005.6x |
| max_subarray | 2,000 | 569 | 1,093 | 566 | 1,093 | 1,574 | 1,355 | 1,351 | 0.18 | 30,013 | 0.23 | 5,993.6x |
| pipeline | 100,000 | 167 | 177 | 187 | 186 | 422 | 476 | 477 | 4.05 | 9,240 | 3.50 | 136.2x |
| chacha20 | 16,384 | 27.11 | 33.94 | 29.48 | 19.19 | 154 | 115 | 114 | 1.68 | 11,747 | 1.59 | 72.1x |
| matmul | 96 | 165 | 360 | 148 | 207 | 2,090 | 2,426 | 2,476 | 12.82 | 50,717 | 9.58 | 253.2x |
| life | 64 | 261 | 338 | 218 | 430 | 1,541 | 1,332 | 1,300 | 0.26 | 19,197 | 0.11 | 12,094.0x |
| histogram | 16,384 | 117 | 41.84 | 616 | 24.77 | 2,613 | 2,144 | 3,046 | 2.40 | 22,355 | 2.60 | 824.9x |
| compaction | 100,000 | 240 | 233 | 239 | 232 | 306 | 314 | 12.54 | 7.46 | 1,942 | 7.75 | 40.5x |
| lower_bound | 4,096 | 402 | 400 | 400 | 205 | 1,558 | 1,533 | 1,499 | 4.04 | 22,515 | 3.51 | 437.1x |
| crc32c | 16,384 | 23.34 | 23.48 | 23.34 | 74.70 | 94.91 | 76.47 | 76.99 | 0.24 | 5,269 | 0.21 | 368.7x |
| nqueens | 7 | 4.70 | 4.85 | 4.82 | 6.42 | 9.72 | 9.74 | 9.82 | 0.33 | 271 | 0.34 | 28.8x |
| expr_trees | 10 | 177 | 242 | 198 | 74.84 | 26.69 | 28.20 | 28.75 | 0.79 | 851 | 1.08 | 26.0x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | – | – | 35.30 | 0.76 | – |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | – | 547 | 888 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | – | – | 4,077 | 2,189 | – |
| pipeline | 16,777,216 | 33,725 | 34,844 | 33,964 | 69,576 | 78,178 | 83,514 | 84,022 | 1,553 | 1,535 | 54.4x |
| chacha20 | 67,108,864 | 111,811 | 136,765 | 118,153 | 96,657 | 623,755 | 457,461 | 467,225 | 6,661 | 6,699 | 68.3x |
| matmul | 2,048 | – | – | – | – | – | – | – | 71,656 | 62,219 | – |
| life | 4,096 | 1,030,884 | 1,367,777 | 857,404 | 1,719,154 | 6,286,705 | 5,415,792 | 5,291,218 | 1,305 | 1,002 | 5,407.6x |
| histogram | 67,108,864 | – | – | – | – | – | 8,720,395 | – | 9,522 | 10,731 | 812.6x |
| compaction | 16,777,216 | 38,248 | 36,642 | 37,778 | 43,342 | 52,136 | 52,759 | 5,358 | 3,235 | 3,722 | 14.2x |
| lower_bound | 4,194,304 | – | – | – | – | – | – | – | 42,762 | 27,955 | – |
| crc32c | 67,108,864 | 96,643 | 96,593 | 96,488 | 304,926 | 387,725 | 302,912 | 302,812 | 1,561 | 1,771 | 171.0x |
| nqueens | 14 | – | – | – | – | – | 2,749,743 | 2,739,057 | 50,416 | 54,677 | 50.3x |
| expr_trees | 20 | 232,430 | 311,672 | 271,366 | 194,269 | 53,697 | 55,400 | 55,054 | 3,922 | 9,277 | 6.0x |

### Large inputs, 8 cores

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

10x Cortex-X925 + 10x Cortex-A725. Medians of 11 rounds in microseconds, measured on 2026-12-26 with suite `d1787a4feaec`. All samples, versions, commands and discarded runs are in [`results/runs/2026-12-26-2-spark.json`](results/runs/2026-12-26-2-spark.json).

- lean-native LLVM only: `cabc1177cecb`, production, default settings
- hybrid (experimental): `b5a59fc6cc89`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 921 | 914 | 1,568 | 1,640 | 1,579 | 1,627 | 0.27 | 34,136 | 0.18 | 8,971.3x |
| walsh_hadamard | 1,024 | 178 | 178 | 463 | 1,254 | 1,246 | 1,435 | 0.65 | 55,702 | 0.26 | 4,868.3x |
| max_subarray | 2,000 | 1,039 | 1,058 | 1,037 | 1,823 | 1,825 | 2,036 | 0.48 | 54,959 | 0.23 | 7,829.9x |
| pipeline | 100,000 | 112 | 143 | 157 | 490 | 447 | 548 | 14.27 | 14,815 | 9.73 | 45.9x |
| chacha20 | 16,384 | 17.31 | 40.71 | 21.13 | 157 | 139 | 288 | 4.56 | 14,749 | 3.42 | 40.5x |
| matmul | 96 | 164 | 328 | 179 | 2,006 | 2,002 | 4,243 | 45.97 | 70,138 | 17.65 | 113.4x |
| life | 64 | 288 | 386 | 241 | 1,473 | 1,280 | 1,519 | 0.92 | 27,759 | 0.63 | 2,029.7x |
| histogram | 16,384 | 551 | 195 | 1,081 | 2,804 | 2,795 | 3,244 | 4.49 | 30,120 | 5.08 | 550.2x |
| compaction | 100,000 | 158 | 151 | 156 | 247 | 254 | 19.96 | 257 | 3,114 | 11.27 | 22.5x |
| lower_bound | 4,096 | 549 | 548 | 545 | 1,967 | 1,970 | 2,114 | 6.91 | 37,509 | 3.28 | 600.3x |
| crc32c | 16,384 | 29.42 | 29.45 | 29.43 | 108 | 107 | 107 | 1.92 | 7,138 | 0.19 | 578.6x |
| nqueens | 7 | 5.71 | 5.71 | 6.40 | 11.98 | 13.37 | 15.60 | 0.59 | 323 | 0.49 | 27.3x |
| expr_trees | 10 | 161 | 225 | 173 | 27.08 | 26.18 | – | 1.81 | 1,214 | 1.07 | 24.4x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | – | 136 | 0.80 | – |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | 1,358 | 623 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | – | 4,305 | 2,295 | – |
| pipeline | 16,777,216 | 23,561 | 28,689 | 27,298 | 90,708 | 82,922 | 97,765 | 2,725 | 2,158 | 38.4x |
| chacha20 | 67,108,864 | 70,992 | 166,181 | 86,651 | 640,560 | 568,851 | 1,175,890 | 19,014 | 14,026 | 40.6x |
| matmul | 2,048 | – | – | – | – | – | – | 391,770 | 138,837 | – |
| life | 4,096 | 1,137,076 | 1,552,608 | 957,985 | 6,025,041 | 5,217,312 | 6,178,110 | 4,544 | 2,677 | 1,948.7x |
| histogram | 67,108,864 | – | – | – | – | – | – | 18,279 | 19,758 | – |
| compaction | 16,777,216 | 25,959 | 25,330 | 26,411 | 43,454 | 44,963 | 5,759 | 45,302 | 2,679 | 16.8x |
| lower_bound | 4,194,304 | – | – | – | – | – | – | 50,588 | 33,302 | – |
| crc32c | 67,108,864 | 120,835 | 120,897 | 120,841 | 438,335 | 435,483 | 437,491 | 6,854 | 1,967 | 221.4x |
| nqueens | 14 | – | – | – | – | 3,074,172 | 3,202,856 | 61,692 | 56,126 | 54.8x |
| expr_trees | 20 | 193,131 | 274,546 | 216,428 | 46,021 | 45,911 | – | 3,013 | 3,456 | 13.3x |

### Large inputs, 10 cores

| Program | n | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | 134 | 0.83 | – |
| walsh_hadamard | 1,048,576 | – | – | 1,308 | 328 | – |
| max_subarray | 16,777,216 | – | – | 4,283 | 410 | – |
| pipeline | 16,777,216 | 81,191 | 98,378 | 2,681 | 486 | 167.2x |
| chacha20 | 67,108,864 | 568,830 | 1,174,812 | 18,990 | 1,871 | 304.0x |
| matmul | 2,048 | – | – | 390,897 | 18,028 | – |
| life | 4,096 | – | – | – | – | – |
| histogram | 67,108,864 | – | – | 18,285 | 1,986 | – |
| compaction | 16,777,216 | 44,904 | 5,545 | 45,252 | 1,144 | 39.3x |
| lower_bound | 4,194,304 | – | – | 42,197 | 3,721 | – |
| crc32c | 67,108,864 | 435,904 | 437,391 | 6,841 | 637 | 684.4x |
| nqueens | 14 | 3,054,141 | 3,179,400 | 61,672 | 5,699 | 535.9x |
| expr_trees | 20 | 45,868 | – | 2,794 | 682 | 67.3x |

### Large inputs, GPU

| Program | n | CUDA C | LLVM only / expert |
|:--|--:|--:|--:|
| chacha20 | 67,108,864 | 4,870 | – |
| matmul | 2,048 | 5,973 | – |
| life | 4,096 | 1,764 | – |
| histogram | 67,108,864 | 2,496 | – |
| compaction | 16,777,216 | 2,966 | – |
