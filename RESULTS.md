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

10x Cortex-X925 + 10x Cortex-A725. Medians of 11 rounds in microseconds, measured on 2027-01-02 with suite `5819e969f0ef`. All samples, versions, commands and discarded runs are in [`results/runs/2027-01-02-1-spark.json`](results/runs/2027-01-02-1-spark.json).

- lean-native LLVM only: `323bf2d128c1`, production, default settings
- hybrid (experimental): `b5a59fc6cc89`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

The C times are with the allocator of the C library. With the one that Lean programs use, naive C differs clearly by more than 10% only here (measured separately: [data](results/checks/spark-lean-allocator.json)):

- expr_trees, small input: C is 1.64x as fast with it. lean-native LLVM only is 29.68x as fast as C in the table below, and about 18.07x as fast as C with Lean's allocator.
- expr_trees, large input: C is 1.39x as fast with it. lean-native LLVM only is 30.69x as fast as C in the table below, and about 22.11x as fast as C with Lean's allocator.

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 922 | 913 | 1,561 | 1,634 | 1.50 | 1,632 | 0.27 | 33,412 | 0.16 | 9.3x |
| walsh_hadamard | 1,024 | 178 | 178 | 463 | 1,257 | 520 | 1,418 | 0.65 | 55,603 | 0.26 | 2,032.7x |
| max_subarray | 2,000 | 1,039 | 1,061 | 1,039 | 1,816 | 11.23 | 2,028 | 0.48 | 54,603 | 0.24 | 47.7x |
| pipeline | 100,000 | 112 | 144 | 157 | 496 | 49.70 | 547 | 14.34 | 13,983 | 9.81 | 5.1x |
| chacha20 | 16,384 | 17.74 | 40.89 | 21.19 | 158 | 103 | 293 | 4.58 | 14,739 | 3.47 | 29.8x |
| matmul | 96 | 167 | 332 | 182 | 2,019 | 995 | 4,274 | 46.55 | 70,372 | 18.03 | 55.1x |
| life | 64 | 291 | 388 | 243 | 1,491 | 655 | 1,545 | 0.93 | 27,969 | 0.64 | 1,023.8x |
| histogram | 16,384 | 560 | 198 | 1,090 | 2,829 | 21.16 | 3,278 | 4.54 | 30,191 | 4.40 | 4.8x |
| compaction | 100,000 | 157 | 150 | 156 | 249 | 256 | 20.13 | 256 | 2,929 | 11.41 | 22.4x |
| lower_bound | 4,096 | 548 | 549 | 546 | 1,962 | 610 | 2,109 | 6.95 | 37,672 | 3.28 | 185.7x |
| crc32c | 16,384 | 29.43 | 29.44 | 29.51 | 107 | 48.37 | 107 | 1.82 | 7,135 | 0.19 | 254.9x |
| nqueens | 7 | 5.78 | 5.60 | 6.95 | 12.00 | 13.22 | 15.88 | 0.58 | 323 | 0.49 | 27.2x |
| expr_trees | 10 | 160 | 225 | 174 | 27.25 | 5.40 | – | 1.82 | 1,216 | 1.06 | 5.1x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | 1,944 | – | 135 | 0.83 | 2,336.6x |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | 1,375 | 619 | – |
| max_subarray | 16,777,216 | – | – | – | – | 86,810 | – | 4,389 | 2,238 | 38.8x |
| pipeline | 16,777,216 | 23,497 | 28,693 | 27,726 | 90,610 | 9,831 | 98,437 | 2,775 | 2,160 | 4.6x |
| chacha20 | 67,108,864 | 70,976 | 166,067 | 86,648 | 639,212 | 420,687 | 1,175,285 | 18,977 | 14,029 | 30.0x |
| matmul | 2,048 | – | – | – | – | – | – | 392,738 | 138,750 | – |
| life | 4,096 | 1,136,878 | 1,549,162 | 957,272 | 6,071,231 | 2,626,972 | 6,200,636 | 4,455 | 2,648 | 992.0x |
| histogram | 67,108,864 | – | – | – | – | 82,920 | – | 18,322 | 16,051 | 5.2x |
| compaction | 16,777,216 | 25,953 | 25,210 | 26,417 | 43,247 | 45,017 | 5,530 | 45,171 | 2,640 | 17.1x |
| lower_bound | 4,194,304 | – | – | – | – | – | – | 48,996 | 30,634 | – |
| crc32c | 67,108,864 | 120,885 | 120,872 | 120,873 | 438,296 | 198,329 | 437,718 | 6,777 | 1,879 | 105.5x |
| nqueens | 14 | – | – | – | – | 2,936,717 | 3,200,219 | 61,667 | 44,083 | 66.6x |
| expr_trees | 20 | 191,798 | 272,468 | 215,939 | 45,849 | 6,249 | – | 3,004 | 2,551 | 2.4x |

### Large inputs, 10 cores

| Program | n | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | 1,814 | – | 134 | 0.84 | 2,172.2x |
| walsh_hadamard | 1,048,576 | – | – | 1,076 | 318 | – |
| max_subarray | 16,777,216 | 85,337 | – | 4,246 | 411 | 207.5x |
| pipeline | 16,777,216 | 9,845 | 99,412 | 2,790 | 484 | 20.4x |
| chacha20 | 67,108,864 | 416,241 | 1,167,933 | 18,913 | 1,863 | 223.4x |
| matmul | 2,048 | – | – | 384,347 | 18,181 | – |
| life | 4,096 | 2,602,801 | 6,205,324 | 4,212 | 341 | 7,621.8x |
| histogram | 67,108,864 | 82,237 | – | 18,176 | 1,621 | 50.7x |
| compaction | 16,777,216 | 44,093 | 5,209 | 44,396 | 1,118 | 39.5x |
| lower_bound | 4,194,304 | – | – | 38,444 | 3,650 | – |
| crc32c | 67,108,864 | 195,547 | 433,017 | 6,639 | 652 | 300.1x |
| nqueens | 14 | 2,907,839 | 3,155,832 | 61,289 | 4,487 | 648.1x |
| expr_trees | 20 | 5,879 | – | 2,659 | 660 | 8.9x |

### Large inputs, GPU

| Program | n | CUDA C | LLVM only / expert |
|:--|--:|--:|--:|
| chacha20 | 67,108,864 | 4,387 | – |
| matmul | 2,048 | 4,702 | – |
| life | 4,096 | 1,841 | – |
| histogram | 67,108,864 | 2,693 | – |
| compaction | 16,777,216 | 3,098 | – |
