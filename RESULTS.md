# Results

Written by `runner/publish.py`; do not edit. The suite runs on two machines. Compare versions within one machine, not across them. Every answer was checked.

Only the first lean-native column is the production compiler. The hybrid and the special kernels are prototypes that are not on lean-native's main branch. A dash means no time: the reason is in [`results/dataset.json`](results/dataset.json).

Rattle compiles the Rust source at `-O3` without proofs. Its Rust mode checks every integer operation for overflow at run time, which the Rust build does not. C, Rust, Zig and stock Lean are built for the exact CPU, and so are the lean-native configurations with `LEAN_NATIVE_MARCH=native` below. lean-native's default settings build for a generic CPU, and Rattle uses AVX2 at most.

## lean.ci virtual machine

AMD Ryzen 9 9950X3D 16-Core Processor. Medians of 11 rounds in microseconds, measured on 2026-12-27 with suite `a82d640cc788`. All samples, versions, commands and discarded runs are in [`results/runs/2026-12-27-3-lean-ci.json`](results/runs/2026-12-27-3-lean-ci.json).

- lean-native LLVM only: `258c07f661ad`, production, default settings
- hybrid (experimental): `29876c4e53da`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

The C times are with the allocator of the C library. With the one that Lean programs use, naive C differs clearly by more than 10% only here (measured separately on another CPU, AMD Ryzen 9 9950X 16-Core Processor: [data](results/checks/lean-ci-lean-allocator.json)):

- expr_trees, small input: C is 3.49x as fast with it. lean-native LLVM only is 6.28x as fast as C in the table below, and about 1.80x as fast as C with Lean's allocator.
- expr_trees, large input: C is 1.90x as fast with it. lean-native LLVM only is 4.19x as fast as C in the table below, and about 2.20x as fast as C with Lean's allocator.

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 1,095 | 1,097 | 1,095 | 1,096 | 1,106 | 1,099 | 1,157 | 0.10 | 18,247 | 0.10 | 10,654.7x |
| walsh_hadamard | 1,024 | 42.10 | 42.41 | 306 | 287 | 1,665 | 952 | 1,459 | 0.47 | 40,281 | 0.14 | 6,588.2x |
| max_subarray | 2,000 | 589 | 1,126 | 590 | 1,139 | 1,645 | 1,153 | 1,404 | 0.19 | 30,109 | 0.16 | 7,186.1x |
| pipeline | 100,000 | 172 | 187 | 197 | 190 | 424 | 442 | 484 | 3.89 | 9,473 | 3.61 | 122.5x |
| chacha20 | 16,384 | 27.87 | 34.33 | 30.07 | 19.68 | 157 | 94.74 | 119 | 1.74 | 11,765 | 1.64 | 57.8x |
| matmul | 96 | 172 | 377 | 154 | 214 | 2,142 | 533 | 2,492 | 11.99 | 50,974 | 9.33 | 57.1x |
| life | 64 | 276 | 360 | 229 | 451 | 1,603 | 646 | 1,363 | 0.28 | 19,940 | 0.11 | 5,716.8x |
| histogram | 16,384 | 118 | 42.79 | 616 | 24.70 | 2,620 | 257 | 3,049 | 2.40 | 22,338 | 2.59 | 98.9x |
| compaction | 100,000 | 249 | 244 | 248 | 242 | 318 | 308 | 11.44 | 7.83 | 1,982 | 3.65 | 84.2x |
| lower_bound | 4,096 | 428 | 445 | 429 | 219 | 1,667 | 460 | 1,602 | 4.27 | 23,014 | 3.76 | 122.4x |
| crc32c | 16,384 | 25.07 | 24.59 | 24.62 | 76.97 | 98.52 | 78.11 | 80.38 | 0.26 | 5,319 | 0.22 | 359.5x |
| nqueens | 7 | 4.96 | 5.10 | 5.07 | 6.78 | 10.27 | 9.38 | 10.36 | 0.35 | 278 | 0.36 | 26.3x |
| expr_trees | 10 | 186 | 255 | 208 | 78.60 | 28.38 | 29.58 | 29.78 | 0.82 | 864 | 0.99 | 30.0x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | – | – | 35.50 | 0.78 | – |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | – | 575 | 324 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | – | – | 4,008 | 2,240 | – |
| pipeline | 16,777,216 | 34,639 | 35,603 | 34,888 | 79,961 | 79,925 | 80,336 | 84,617 | 1,483 | 1,470 | 54.7x |
| chacha20 | 67,108,864 | 116,232 | 141,988 | 122,825 | 101,712 | 634,155 | 372,665 | 471,105 | 6,731 | 6,796 | 54.8x |
| matmul | 2,048 | – | – | – | – | – | – | – | 72,411 | 64,122 | – |
| life | 4,096 | 1,065,862 | 1,413,375 | 887,109 | 1,776,559 | 6,469,149 | 2,559,601 | 5,448,612 | 1,160 | 1,019 | 2,512.6x |
| histogram | 67,108,864 | – | – | – | – | – | 1,197,560 | – | 9,592 | 10,080 | 118.8x |
| compaction | 16,777,216 | 39,680 | 38,099 | 39,223 | 46,044 | 53,958 | 51,278 | 5,356 | 3,190 | 2,463 | 20.8x |
| lower_bound | 4,194,304 | – | – | – | – | – | – | – | 44,157 | 30,095 | – |
| crc32c | 67,108,864 | 100,866 | 99,962 | 100,543 | 318,686 | 402,729 | 313,786 | 313,387 | 1,571 | 1,276 | 245.9x |
| nqueens | 14 | – | – | – | – | – | 2,755,831 | 2,805,760 | 51,500 | 39,437 | 69.9x |
| expr_trees | 20 | 238,691 | 316,657 | 278,066 | 198,317 | 55,120 | 56,904 | 56,143 | 3,954 | 2,062 | 27.6x |

### Large inputs, 8 cores

No times for max_subarray, pipeline, chacha20, matmul, life, histogram, compaction, lower_bound, crc32c, nqueens, expr_trees: other work on the machine disturbed too many runs.

| Program | n | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | 35.67 | 0.74 | – |
| walsh_hadamard | 1,048,576 | 549 | 164 | – |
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

10x Cortex-X925 + 10x Cortex-A725. Medians of 11 rounds in microseconds, measured on 2026-12-27 with suite `a82d640cc788`. All samples, versions, commands and discarded runs are in [`results/runs/2026-12-27-3-spark.json`](results/runs/2026-12-27-3-spark.json).

- lean-native LLVM only: `258c07f661ad`, production, default settings
- hybrid (experimental): `b5a59fc6cc89`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

The C times are with the allocator of the C library. With the one that Lean programs use, naive C differs clearly by more than 10% only here (measured separately: [data](results/checks/spark-lean-allocator.json)):

- expr_trees, small input: C is 1.64x as fast with it. lean-native LLVM only is 6.14x as fast as C in the table below, and about 3.74x as fast as C with Lean's allocator.
- expr_trees, large input: C is 1.39x as fast with it. lean-native LLVM only is 4.22x as fast as C in the table below, and about 3.04x as fast as C with Lean's allocator.

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 919 | 912 | 1,565 | 1,635 | 1,567 | 1,623 | 0.26 | 32,335 | 0.15 | 10,390.2x |
| walsh_hadamard | 1,024 | 178 | 178 | 467 | 1,252 | 523 | 1,432 | 0.65 | 54,517 | 0.26 | 2,041.9x |
| max_subarray | 2,000 | 1,039 | 1,063 | 1,038 | 1,817 | 1,038 | 2,025 | 0.49 | 53,090 | 0.24 | 4,326.6x |
| pipeline | 100,000 | 111 | 143 | 156 | 493 | 455 | 542 | 14.13 | 13,625 | 9.74 | 46.7x |
| chacha20 | 16,384 | 17.26 | 41.27 | 21.14 | 157 | 117 | 289 | 4.56 | 14,471 | 3.42 | 34.1x |
| matmul | 96 | 162 | 327 | 179 | 2,000 | 984 | 4,217 | 45.98 | 68,013 | 17.66 | 55.7x |
| life | 64 | 288 | 385 | 242 | 1,469 | 672 | 1,515 | 0.92 | 27,525 | 0.64 | 1,054.0x |
| histogram | 16,384 | 552 | 195 | 1,077 | 2,803 | 207 | 3,235 | 4.49 | 29,580 | 4.19 | 49.4x |
| compaction | 100,000 | 157 | 151 | 156 | 245 | 244 | 19.76 | 257 | 2,862 | 11.28 | 21.7x |
| lower_bound | 4,096 | 547 | 549 | 545 | 1,961 | 690 | 2,106 | 6.67 | 36,486 | 3.29 | 209.9x |
| crc32c | 16,384 | 29.42 | 29.44 | 29.43 | 107 | 106 | 107 | 1.84 | 6,985 | 0.19 | 557.8x |
| nqueens | 7 | 5.94 | 5.56 | 6.31 | 12.06 | 13.45 | 15.33 | 0.59 | 329 | 0.48 | 27.9x |
| expr_trees | 10 | 161 | 225 | 174 | 27.24 | 26.21 | – | 1.81 | 1,213 | 1.05 | 24.9x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | – | 136 | 0.81 | – |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | 1,353 | 621 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | – | 4,292 | 2,199 | – |
| pipeline | 16,777,216 | 23,429 | 28,640 | 27,233 | 90,503 | 84,036 | 97,646 | 2,709 | 2,114 | 39.8x |
| chacha20 | 67,108,864 | 70,984 | 166,168 | 86,654 | 639,649 | 479,253 | 1,176,439 | 18,994 | 14,043 | 34.1x |
| matmul | 2,048 | – | – | – | – | – | – | 391,692 | 138,952 | – |
| life | 4,096 | 1,137,456 | 1,551,255 | 957,655 | 6,017,155 | 2,751,571 | 6,176,782 | 4,592 | 2,693 | 1,021.6x |
| histogram | 67,108,864 | – | – | – | – | 949,166 | – | 18,287 | 16,167 | 58.7x |
| compaction | 16,777,216 | 25,964 | 25,222 | 26,493 | 43,403 | 43,337 | 5,673 | 45,358 | 2,668 | 16.2x |
| lower_bound | 4,194,304 | – | – | – | – | – | – | 50,130 | 33,159 | – |
| crc32c | 67,108,864 | 120,856 | 120,929 | 120,856 | 438,405 | 431,777 | 437,583 | 6,873 | 1,945 | 222.0x |
| nqueens | 14 | – | – | – | – | 2,948,316 | 3,201,721 | 61,678 | 44,085 | 66.9x |
| expr_trees | 20 | 192,777 | 274,763 | 216,232 | 45,999 | 45,659 | – | 3,099 | 2,603 | 17.5x |

### Large inputs, 10 cores

| Program | n | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | 135 | 0.83 | – |
| walsh_hadamard | 1,048,576 | – | – | 1,072 | 324 | – |
| max_subarray | 16,777,216 | – | – | 4,211 | 408 | – |
| pipeline | 16,777,216 | 83,236 | 96,340 | 2,686 | 487 | 170.8x |
| chacha20 | 67,108,864 | 474,707 | 1,171,525 | 18,898 | 1,860 | 255.2x |
| matmul | 2,048 | – | – | 387,577 | 18,077 | – |
| life | 4,096 | 2,734,422 | 6,155,399 | 4,501 | 343 | 7,965.3x |
| histogram | 67,108,864 | 944,538 | – | 18,248 | 1,625 | 581.4x |
| compaction | 16,777,216 | 42,611 | 5,244 | 44,505 | 1,125 | 37.9x |
| lower_bound | 4,194,304 | – | – | 40,315 | 3,646 | – |
| crc32c | 67,108,864 | 431,522 | 437,043 | 6,817 | 639 | 675.7x |
| nqueens | 14 | 2,946,054 | 3,188,124 | 61,026 | 4,491 | 656.0x |
| expr_trees | 20 | 43,723 | – | 2,710 | 677 | 64.6x |

### Large inputs, GPU

| Program | n | CUDA C | LLVM only / expert |
|:--|--:|--:|--:|
| chacha20 | 67,108,864 | 4,526 | – |
| matmul | 2,048 | 5,956 | – |
| life | 4,096 | 1,784 | – |
| histogram | 67,108,864 | 2,494 | – |
| compaction | 16,777,216 | 3,275 | – |
