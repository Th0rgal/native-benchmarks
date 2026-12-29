# Results

Written by `runner/publish.py`; do not edit. The suite runs on two machines. Compare versions within one machine, not across them. Every answer was checked.

Only the first lean-native column is the production compiler. The hybrid and the special kernels are prototypes that are not on lean-native's main branch. A dash means no time: the reason is in [`results/dataset.json`](results/dataset.json).

Rattle compiles the Rust source at `-O3` without proofs. Its Rust mode checks every integer operation for overflow at run time, which the Rust build does not. C, Rust, Zig and stock Lean are built for the exact CPU, and so are the lean-native configurations with `LEAN_NATIVE_MARCH=native` below. lean-native's default settings build for a generic CPU, and Rattle uses AVX2 at most.

## lean.ci virtual machine

AMD Ryzen 9 9950X 16-Core Processor. Medians of 11 rounds in microseconds, measured on 2026-12-29 with suite `45c1db6dccbb`. All samples, versions, commands and discarded runs are in [`results/runs/2026-12-29-2-lean-ci.json`](results/runs/2026-12-29-2-lean-ci.json).

- lean-native LLVM only: `f1d741d72a4f`, production, default settings
- hybrid (experimental): `29876c4e53da`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

The C times are with the allocator of the C library. With the one that Lean programs use, naive C differs clearly by more than 10% only here (measured separately: [data](results/checks/lean-ci-lean-allocator.json)):

- expr_trees, small input: C is 3.49x as fast with it. lean-native LLVM only is 6.19x as fast as C in the table below, and about 1.78x as fast as C with Lean's allocator.
- expr_trees, large input: C is 1.90x as fast with it. lean-native LLVM only is 4.11x as fast as C in the table below, and about 2.16x as fast as C with Lean's allocator.

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 1,095 | 1,091 | 1,089 | 1,097 | 1,100 | 1,095 | 1,151 | 0.10 | 18,334 | 0.09 | 12,144.7x |
| walsh_hadamard | 1,024 | 41.26 | 41.05 | 296 | 275 | 1,606 | 923 | 1,415 | 0.46 | 39,386 | 0.15 | 6,206.1x |
| max_subarray | 2,000 | 571 | 1,096 | 567 | 1,100 | 1,582 | 1,100 | 1,355 | 0.19 | 29,644 | 0.15 | 7,182.4x |
| pipeline | 100,000 | 167 | 177 | 186 | 184 | 432 | 444 | 477 | 3.92 | 9,177 | 3.49 | 127.1x |
| chacha20 | 16,384 | 27.08 | 33.13 | 28.59 | 20.13 | 155 | 89.80 | 115 | 1.65 | 11,555 | 1.56 | 57.6x |
| matmul | 96 | 167 | 367 | 151 | 210 | 2,113 | 529 | 2,491 | 12.69 | 51,058 | 9.47 | 55.9x |
| life | 64 | 262 | 352 | 217 | 429 | 1,533 | 616 | 1,301 | 0.26 | 19,102 | 0.11 | 5,738.2x |
| histogram | 16,384 | 117 | 41.85 | 615 | 24.76 | 2,598 | 253 | 3,049 | 2.36 | 22,220 | 2.60 | 97.3x |
| compaction | 100,000 | 240 | 235 | 240 | 233 | 308 | 299 | 13.45 | 7.47 | 1,936 | 4.09 | 73.1x |
| lower_bound | 4,096 | 405 | 403 | 405 | 206 | 1,566 | 419 | 1,504 | 4.05 | 22,383 | 3.55 | 118.1x |
| crc32c | 16,384 | 23.48 | 23.45 | 23.41 | 75.41 | 95.26 | 73.16 | 80.12 | 0.23 | 5,158 | 0.21 | 346.0x |
| nqueens | 7 | 4.67 | 4.90 | 4.80 | 6.46 | 9.58 | 9.03 | 9.85 | 0.34 | 268 | 0.34 | 26.5x |
| expr_trees | 10 | 177 | 242 | 199 | 76.09 | 26.68 | 28.54 | 28.16 | 0.78 | 834 | 0.93 | 30.8x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | – | – | 35.33 | 0.76 | – |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | – | 557 | 252 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | – | – | 3,799 | 2,614 | – |
| pipeline | 16,777,216 | 34,664 | 35,828 | 35,197 | 67,310 | 89,875 | 90,879 | 96,276 | 1,924 | 1,654 | 54.9x |
| chacha20 | 67,108,864 | 112,822 | 137,835 | 119,121 | 98,216 | 648,294 | 380,832 | 479,765 | 6,730 | 6,735 | 56.5x |
| matmul | 2,048 | – | – | – | – | – | – | – | 78,026 | 63,206 | – |
| life | 4,096 | 1,031,034 | 1,419,473 | 858,317 | 1,716,596 | 6,294,317 | 2,494,264 | 5,290,483 | 1,368 | 1,030 | 2,421.0x |
| histogram | 67,108,864 | – | – | – | – | – | 1,214,777 | – | 9,570 | 10,097 | 120.3x |
| compaction | 16,777,216 | 38,563 | 36,847 | 37,979 | 42,454 | 60,310 | 55,457 | 9,641 | 3,850 | 2,426 | 22.9x |
| lower_bound | 4,194,304 | – | – | – | – | – | – | – | 42,495 | 29,016 | – |
| crc32c | 67,108,864 | 97,184 | 97,051 | 96,936 | 305,644 | 389,588 | 303,282 | 304,587 | 1,894 | 1,811 | 167.4x |
| nqueens | 14 | – | – | – | – | – | 2,678,295 | 2,730,561 | 49,924 | 38,087 | 70.3x |
| expr_trees | 20 | 230,720 | 313,352 | 269,879 | 200,423 | 54,271 | 56,100 | 55,501 | 4,252 | 2,168 | 25.9x |

### Large inputs, 8 cores

No times for max_subarray, pipeline, chacha20: other work on the machine disturbed too many runs.

No times for matmul, life, histogram, compaction, lower_bound, crc32c, nqueens, expr_trees: shared lean.ci host neighbour contention exceeded 10% 8-core probe limit.

| Program | n | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | 34.73 | 0.73 | – |
| walsh_hadamard | 1,048,576 | 553 | 179 | – |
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

10x Cortex-X925 + 10x Cortex-A725. Medians of 11 rounds in microseconds, measured on 2026-12-29 with suite `45c1db6dccbb`. All samples, versions, commands and discarded runs are in [`results/runs/2026-12-29-2-spark.json`](results/runs/2026-12-29-2-spark.json).

- lean-native LLVM only: `f1d741d72a4f`, production, default settings
- hybrid (experimental): `b5a59fc6cc89`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

The C times are with the allocator of the C library. With the one that Lean programs use, naive C differs clearly by more than 10% only here (measured separately: [data](results/checks/spark-lean-allocator.json)):

- expr_trees, small input: C is 1.64x as fast with it. lean-native LLVM only is 6.11x as fast as C in the table below, and about 3.72x as fast as C with Lean's allocator.
- expr_trees, large input: C is 1.39x as fast with it. lean-native LLVM only is 4.29x as fast as C in the table below, and about 3.09x as fast as C with Lean's allocator.

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 921 | 916 | 1,564 | 1,630 | 1,563 | 1,621 | 0.27 | 32,290 | 0.15 | 10,208.4x |
| walsh_hadamard | 1,024 | 178 | 178 | 468 | 1,252 | 524 | 1,424 | 0.65 | 54,441 | 0.26 | 2,045.2x |
| max_subarray | 2,000 | 1,041 | 1,061 | 1,040 | 1,818 | 1,039 | 2,028 | 0.48 | 53,162 | 0.24 | 4,415.2x |
| pipeline | 100,000 | 111 | 144 | 157 | 491 | 444 | 541 | 14.19 | 13,708 | 9.73 | 45.6x |
| chacha20 | 16,384 | 17.28 | 40.23 | 21.14 | 156 | 117 | 288 | 4.56 | 14,463 | 3.42 | 34.2x |
| matmul | 96 | 163 | 328 | 179 | 2,000 | 989 | 4,215 | 46.00 | 67,944 | 17.76 | 55.7x |
| life | 64 | 289 | 389 | 241 | 1,469 | 674 | 1,517 | 0.91 | 27,507 | 0.63 | 1,069.1x |
| histogram | 16,384 | 550 | 195 | 1,078 | 2,803 | 207 | 3,235 | 4.49 | 29,564 | 4.19 | 49.5x |
| compaction | 100,000 | 158 | 150 | 155 | 246 | 247 | 20.57 | 257 | 2,850 | 11.32 | 21.8x |
| lower_bound | 4,096 | 547 | 548 | 546 | 1,951 | 607 | 2,103 | 6.64 | 36,466 | 3.30 | 183.8x |
| crc32c | 16,384 | 29.42 | 29.47 | 29.42 | 107 | 105 | 107 | 1.77 | 6,994 | 0.19 | 555.9x |
| nqueens | 7 | 5.79 | 5.65 | 6.43 | 12.02 | 12.97 | 15.47 | 0.58 | 322 | 0.50 | 26.2x |
| expr_trees | 10 | 162 | 228 | 221 | 27.04 | 26.47 | – | 1.79 | 1,219 | 1.05 | 25.2x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | – | 137 | 0.81 | – |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | 1,286 | 623 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | – | 4,347 | 2,233 | – |
| pipeline | 16,777,216 | 23,551 | 28,700 | 27,199 | 102,996 | 94,782 | 110,166 | 2,719 | 2,133 | 44.4x |
| chacha20 | 67,108,864 | 70,979 | 165,235 | 86,626 | 644,842 | 484,563 | 1,180,987 | 18,953 | 14,036 | 34.5x |
| matmul | 2,048 | – | – | – | – | – | – | 402,482 | 139,185 | – |
| life | 4,096 | 1,137,521 | 1,550,865 | 957,130 | 6,078,859 | 2,749,827 | 6,206,654 | 4,462 | 2,640 | 1,041.4x |
| histogram | 67,108,864 | – | – | – | – | 957,516 | – | 18,355 | 16,166 | 59.2x |
| compaction | 16,777,216 | 25,954 | 25,315 | 26,455 | 50,776 | 51,314 | 10,080 | 52,732 | 2,780 | 18.5x |
| lower_bound | 4,194,304 | – | – | – | – | – | – | 52,006 | 32,577 | – |
| crc32c | 67,108,864 | 120,933 | 120,934 | 120,947 | 438,400 | 431,937 | 437,850 | 6,804 | 1,992 | 216.9x |
| nqueens | 14 | – | – | – | – | 2,948,560 | 3,200,945 | 61,654 | 44,054 | 66.9x |
| expr_trees | 20 | 193,687 | 278,025 | 265,050 | 45,624 | 45,194 | – | 3,031 | 2,635 | 17.1x |

### Large inputs, 10 cores

| Program | n | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | 134 | 0.83 | – |
| walsh_hadamard | 1,048,576 | – | – | 1,087 | 306 | – |
| max_subarray | 16,777,216 | – | – | 4,300 | 438 | – |
| pipeline | 16,777,216 | 97,806 | 113,543 | 2,710 | 502 | 194.7x |
| chacha20 | 67,108,864 | 476,304 | 1,167,299 | 18,635 | 1,871 | 254.5x |
| matmul | 2,048 | – | – | 390,609 | 18,274 | – |
| life | 4,096 | 2,717,712 | 6,148,682 | 4,240 | 346 | 7,845.7x |
| histogram | 67,108,864 | 943,210 | – | 18,166 | 1,626 | 580.2x |
| compaction | 16,777,216 | 50,730 | 7,585 | 51,401 | 1,128 | 45.0x |
| lower_bound | 4,194,304 | – | – | 41,334 | 3,749 | – |
| crc32c | 67,108,864 | 427,978 | 434,363 | 6,724 | 689 | 621.2x |
| nqueens | 14 | 2,924,759 | 3,181,099 | 61,034 | 4,491 | 651.3x |
| expr_trees | 20 | 43,777 | – | 2,695 | 663 | 66.1x |

### Large inputs, GPU

| Program | n | CUDA C | LLVM only / expert |
|:--|--:|--:|--:|
| chacha20 | 67,108,864 | 5,112 | – |
| matmul | 2,048 | 4,818 | – |
| life | 4,096 | 2,074 | – |
| histogram | 67,108,864 | 2,882 | – |
| compaction | 16,777,216 | 3,214 | – |
