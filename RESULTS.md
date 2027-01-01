# Results

Written by `runner/publish.py`; do not edit. The suite runs on two machines. Compare versions within one machine, not across them. Every answer was checked.

Only the first lean-native column is the production compiler. The hybrid and the special kernels are prototypes that are not on lean-native's main branch. A dash means no time: the reason is in [`results/dataset.json`](results/dataset.json).

Rattle compiles the Rust source at `-O3` without proofs. Its Rust mode checks every integer operation for overflow at run time, which the Rust build does not. C, Rust, Zig and stock Lean are built for the exact CPU, and so are the lean-native configurations with `LEAN_NATIVE_MARCH=native` below. lean-native's default settings build for a generic CPU, and Rattle uses AVX2 at most.

## lean.ci virtual machine

AMD Ryzen 9 9950X 16-Core Processor. Medians of 11 rounds in microseconds, measured on 2027-01-01 with suite `aa52402aaa09`. All samples, versions, commands and discarded runs are in [`results/runs/2027-01-01-3-lean-ci.json`](results/runs/2027-01-01-3-lean-ci.json).

- lean-native LLVM only: `1ad7ed14b93d`, production, default settings
- hybrid (experimental): `29876c4e53da`, experimental, default settings
- special kernels (prototype): `6c4d90d8921e`, specialised, built with `LEAN_NATIVE_E2=1` `LEAN_NATIVE_MARCH=native` `LEAN_NATIVE_RULES=1`

The C times are with the allocator of the C library. With the one that Lean programs use, naive C differs clearly by more than 10% only here (measured separately: [data](results/checks/lean-ci-lean-allocator.json)):

- expr_trees, small input: C is 3.49x as fast with it. lean-native LLVM only is 30.94x as fast as C in the table below, and about 8.88x as fast as C with Lean's allocator.
- expr_trees, large input: C is 1.90x as fast with it. lean-native LLVM only is 27.35x as fast as C in the table below, and about 14.37x as fast as C with Lean's allocator.

### Small inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | Python | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000 | 1,091 | 1,095 | 1,090 | 1,099 | 1,099 | 1,095 | 1,153 | 0.10 | 18,667 | 0.10 | 11,093.8x |
| walsh_hadamard | 1,024 | 40.91 | 40.97 | 296 | 278 | 1,608 | 916 | 1,413 | 0.46 | 39,860 | 0.14 | 6,537.1x |
| max_subarray | 2,000 | 570 | 1,091 | 567 | 1,097 | 1,580 | 1,093 | 1,354 | 0.18 | 29,396 | 0.15 | 7,073.1x |
| pipeline | 100,000 | 165 | 180 | 188 | 187 | 425 | 55.19 | 474 | 3.92 | 9,198 | 3.49 | 15.8x |
| chacha20 | 16,384 | 27.11 | 33.05 | 28.49 | 19.05 | 151 | 80.59 | 115 | 1.71 | 11,724 | 1.57 | 51.2x |
| matmul | 96 | 167 | 364 | 152 | 209 | 2,100 | 523 | 2,461 | 12.67 | 50,456 | 9.63 | 54.3x |
| life | 64 | 263 | 345 | 220 | 436 | 1,556 | 620 | 1,312 | 0.27 | 19,374 | 0.11 | 5,706.9x |
| histogram | 16,384 | 126 | 45.04 | 652 | 26.81 | 2,765 | 22.16 | 3,191 | 2.51 | 23,236 | 2.72 | 8.1x |
| compaction | 100,000 | 251 | 243 | 246 | 242 | 311 | 301 | 12.98 | 8.15 | 2,296 | 4.10 | 73.5x |
| lower_bound | 4,096 | 427 | 427 | 427 | 218 | 1,658 | 440 | 1,591 | 4.28 | 23,513 | 3.76 | 117.0x |
| crc32c | 16,384 | 23.84 | 23.77 | 23.77 | 77.42 | 99.39 | 39.15 | 80.87 | 0.25 | 5,303 | 0.22 | 182.0x |
| nqueens | 7 | 4.88 | 5.02 | 4.97 | 6.63 | 9.87 | 9.38 | 11.22 | 0.35 | 271 | 0.35 | 27.1x |
| expr_trees | 10 | 185 | 255 | 211 | 78.81 | 29.34 | 5.99 | 29.50 | 0.84 | 935 | 1.01 | 5.9x |

### Large inputs, 1 core

| Program | n | C | Rust | Zig | Rattle | Lean | lean-native LLVM only | hybrid (experimental) | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | – | – | – | – | – | – | – | 35.28 | 0.77 | – |
| walsh_hadamard | 1,048,576 | – | – | – | – | – | – | – | 574 | 267 | – |
| max_subarray | 16,777,216 | – | – | – | – | – | – | – | 3,767 | 2,202 | – |
| pipeline | 16,777,216 | 34,425 | 35,460 | 34,754 | 75,800 | 76,512 | 8,995 | 83,260 | 1,413 | 1,403 | 6.4x |
| chacha20 | 67,108,864 | 111,862 | 136,658 | 118,046 | 98,170 | 622,490 | 328,171 | 466,153 | 6,634 | 6,582 | 49.9x |
| matmul | 2,048 | – | – | – | – | – | – | – | 78,155 | 68,114 | – |
| life | 4,096 | 1,027,505 | 1,362,566 | 854,417 | 1,713,275 | 6,250,650 | 2,481,710 | 5,271,195 | 1,166 | 954 | 2,601.9x |
| histogram | 67,108,864 | – | – | – | – | – | 87,170 | – | 9,530 | 9,201 | 9.5x |
| compaction | 16,777,216 | 38,126 | 36,643 | 37,809 | 43,914 | 52,437 | 50,035 | 5,685 | 3,619 | 2,546 | 19.7x |
| lower_bound | 4,194,304 | – | – | – | – | – | – | – | 44,304 | 29,890 | – |
| crc32c | 67,108,864 | 96,843 | 96,769 | 96,730 | 306,022 | 388,500 | 152,975 | 303,495 | 1,708 | 1,288 | 118.8x |
| nqueens | 14 | – | – | – | – | – | 2,707,838 | 2,729,085 | 50,222 | 38,050 | 71.2x |
| expr_trees | 20 | 224,890 | 305,327 | 264,145 | 182,717 | 52,252 | 8,222 | 53,696 | 3,399 | 2,022 | 4.1x |

### Large inputs, 8 cores

No times for pipeline, chacha20, matmul, life, histogram, compaction, lower_bound, crc32c, nqueens, expr_trees: other work on the machine disturbed too many runs.

| Program | n | special kernels (prototype) | expert C | LLVM only / expert |
|:--|--:|--:|--:|--:|
| divisor_sum | 1,000,000,000,000 | 36.25 | 0.76 | – |
| walsh_hadamard | 1,048,576 | 563 | 183 | – |
| max_subarray | 16,777,216 | 3,831 | 1,232 | – |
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
