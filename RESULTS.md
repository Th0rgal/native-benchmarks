# Results

Written by `runner/publish.py`; do not edit. The suite runs on two machines. Compare versions within one machine, not across them. Every answer was checked.

Only the first lean-native column is the production compiler. The hybrid and the special kernels are prototypes that are not on lean-native's main branch. A dash means no time: the reason is in [`results/dataset.json`](results/dataset.json).

Rattle compiles the Rust source at `-O3` without proofs. Its Rust mode checks every integer operation for overflow at run time, which the Rust build does not. C, Rust, Zig and stock Lean are built for the exact CPU, and so are the lean-native configurations with `LEAN_NATIVE_MARCH=native` below. lean-native's default settings build for a generic CPU, and Rattle uses AVX2 at most.

## lean.ci virtual machine

AMD Ryzen 9 9950X 16-Core Processor. Medians of 11 rounds in microseconds, measured on 2026-12-31 with suite `fbc9628766f6`. All samples, versions, commands and discarded runs are in [`results/runs/2026-12-31-2-lean-ci.json`](results/runs/2026-12-31-2-lean-ci.json).

- lean-native LLVM only: `f33b661ffa35`, production, default settings
- hybrid (experimental): `29876c4e53da`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

The C times are with the allocator of the C library. With the one that Lean programs use, naive C differs clearly by more than 10% only here (measured separately: [data](results/checks/lean-ci-lean-allocator.json)):

- expr_trees, small input: C is 3.49x as fast with it. lean-native LLVM only is 6.05x as fast as C in the table below, and about 1.74x as fast as C with Lean's allocator.
- expr_trees, large input: C is 1.90x as fast with it. lean-native LLVM only is 4.11x as fast as C in the table below, and about 2.16x as fast as C with Lean's allocator.

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 1,111 | 1,104 | 1,111 | 1,113 | 1,122 | 1,113 | 1,173 | 0.10 | 18,024 | 0.10 | 11,444.4x |
| walsh_hadamard | 1,024 | 40.52 | 41.24 | 302 | 283 | 1,646 | 957 | 1,447 | 0.47 | 41,521 | 0.14 | 6,620.6x |
| max_subarray | 2,000 | 579 | 1,113 | 579 | 1,119 | 1,607 | 1,119 | 1,381 | 0.19 | 29,730 | 0.16 | 7,110.3x |
| pipeline | 100,000 | 169 | 182 | 191 | 188 | 431 | 55.53 | 481 | 4.04 | 9,469 | 3.54 | 15.7x |
| chacha20 | 16,384 | 27.19 | 33.81 | 28.58 | 19.16 | 153 | 80.51 | 115 | 1.69 | 11,621 | 1.58 | 50.9x |
| matmul | 96 | 168 | 364 | 152 | 210 | 2,115 | 523 | 2,482 | 12.68 | 50,883 | 9.48 | 55.2x |
| life | 64 | 269 | 348 | 220 | 437 | 1,560 | 625 | 1,321 | 0.27 | 19,177 | 0.11 | 5,594.1x |
| histogram | 16,384 | 125 | 46.05 | 640 | 26.05 | 2,689 | 262 | 3,140 | 2.47 | 22,790 | 2.66 | 98.3x |
| compaction | 100,000 | 249 | 244 | 245 | 244 | 314 | 307 | 13.00 | 8.00 | 1,969 | 4.29 | 71.5x |
| lower_bound | 4,096 | 416 | 419 | 414 | 212 | 1,596 | 430 | 1,536 | 4.10 | 22,512 | 3.64 | 118.2x |
| crc32c | 16,384 | 24.76 | 23.84 | 23.80 | 77.52 | 96.59 | 77.37 | 78.39 | 0.24 | 5,245 | 0.21 | 361.0x |
| nqueens | 7 | 4.77 | 4.92 | 4.90 | 6.53 | 9.77 | 9.23 | 10.18 | 0.34 | 282 | 0.34 | 26.8x |
| expr_trees | 10 | 177 | 248 | 204 | 77.15 | 26.82 | 29.26 | 28.61 | 0.80 | 848 | 0.96 | 30.5x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | – | – | 36.03 | 0.80 | – |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | – | 1,092 | 255 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | – | – | 4,690 | 3,289 | – |
| pipeline | 16,777,216 | 35,407 | 36,149 | 35,618 | 77,703 | 77,679 | 9,011 | 85,034 | 1,753 | 1,595 | 5.7x |
| chacha20 | 67,108,864 | 113,369 | 138,291 | 119,833 | 100,529 | 629,097 | 330,241 | 468,832 | 6,678 | 6,670 | 49.5x |
| matmul | 2,048 | – | – | – | – | – | – | – | 72,637 | 61,868 | – |
| life | 4,096 | 1,048,180 | 1,393,691 | 873,742 | 1,750,280 | 6,359,862 | 2,532,755 | 5,374,212 | 1,737 | 1,047 | 2,419.1x |
| histogram | 67,108,864 | – | – | – | – | – | 1,221,694 | – | 9,527 | 9,273 | 131.7x |
| compaction | 16,777,216 | 38,989 | 37,511 | 38,734 | 46,183 | 54,032 | 51,246 | 5,904 | 3,866 | 2,861 | 17.9x |
| lower_bound | 4,194,304 | – | – | – | – | – | – | – | 46,067 | 34,374 | – |
| crc32c | 67,108,864 | 98,491 | 98,534 | 98,586 | 312,331 | 396,632 | 307,729 | 309,577 | 1,883 | 1,421 | 216.5x |
| nqueens | 14 | – | – | – | – | – | 2,718,560 | 2,729,209 | 50,265 | 38,100 | 71.4x |
| expr_trees | 20 | 226,131 | 304,826 | 264,326 | 182,685 | 52,394 | 54,987 | 53,532 | 3,598 | 2,059 | 26.7x |

### Large inputs, 8 cores

No times for pipeline, chacha20, matmul, life, histogram, compaction, crc32c, nqueens, expr_trees: other work on the machine disturbed too many runs.

| Program | n | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | 35.57 | 0.74 | – |
| walsh_hadamard | 1,048,576 | 542 | 211 | – |
| max_subarray | 16,777,216 | 4,059 | 1,284 | – |
| pipeline | 16,777,216 | – | – | – |
| chacha20 | 67,108,864 | – | – | – |
| matmul | 2,048 | – | – | – |
| life | 4,096 | – | – | – |
| histogram | 67,108,864 | – | – | – |
| compaction | 16,777,216 | – | – | – |
| lower_bound | 4,194,304 | 41,001 | 4,010 | – |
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
