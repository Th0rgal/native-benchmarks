# Progress

Made by `runner/publish.py` from the measured runs; do not edit. Small input, one core, the thirteen known programs.

Every number in the tables is a geometric mean over the programs, with its 95% interval over programs (t-interval of the logarithms); **above 1 is faster**. The interval says how much the mean depends on which programs are in the suite. It is wide because the programs differ a lot, and it is not the noise of the measurement.

Naive C is the same in all runs of a table, and so are the Lean programs, the harness, the inputs and the compiler that builds C; runs with others are not shown. So "against naive C" is the fixed measure, for lean-native and for expert C separately. The change since the run before is the mean over the programs that both runs have. The last two columns compare every run with the same two expert versions: the first one and the latest one of this machine, each by its own speed against naive C. So a change within a column never comes from a new expert C, and the difference between the two columns is the progress of expert C.

"Slower" lists programs whose time is more than 5% longer. Each run times one build, and the place of the code in memory alone can change a short loop by more than that (see the README), so an entry is a reason to look, not a proof.

## lean.ci (x86-64)

### lean-native, LLVM only (production)

| Run | Commit | Programs | Against naive C | Change since the run before | Against stock Lean | Against latest expert C | Against first expert C |
|:--|:--|--:|--:|--:|--:|--:|--:|
| 2026-12-23 10:03 | `2c3b3bdf` | 13 of 13 | 0.23 (0.0932 to 0.566) |  | 1.02 (0.979 to 1.06) * | 0.00144 (0.000366 to 0.00564) | 0.00287 (0.000779 to 0.0105) |
| 2026-12-26 10:33 | `8954f5bd` | 13 of 13 | 0.29 (0.123 to 0.684) | 1.26 (1.12 to 1.43) | 1.04 (0.949 to 1.13) | 0.00181 (0.000454 to 0.00725) | 0.00362 (0.000976 to 0.0134) |
| 2026-12-26 18:51 | `cabc1177` | 13 of 13 | 0.294 (0.128 to 0.678) | 1.02 (0.957 to 1.08) | 1.06 (0.975 to 1.15) | 0.00184 (0.000464 to 0.00731) | 0.00368 (0.001 to 0.0135) |
| 2026-12-27 13:51 | `e40691f4` | 13 of 13 | 0.481 (0.25 to 0.929) | 1.63 (1.05 to 2.54) | 1.72 (1.1 to 2.7) | 0.00301 (0.000753 to 0.0121) | 0.00601 (0.0016 to 0.0226) |
| 2026-12-27 23:22 | `258c07f6` | 13 of 13 | 0.503 (0.261 to 0.969) | 1.04 (0.993 to 1.1) | 1.8 (1.17 to 2.77) | 0.00315 (0.000795 to 0.0125) | 0.00628 (0.0017 to 0.0232) |

\* Stock Lean was built without `-DNDEBUG` in this run, which makes it slower than later.

CPU: AMD Ryzen 9 9950X 16-Core Processor (2026-12-23 10:03, 2026-12-27 13:51); AMD Ryzen 9 9950X3D 16-Core Processor (2026-12-26 10:33, 2026-12-26 18:51, 2026-12-27 23:22).

- Slower than stock Lean in the last run: none.
- Slower than in the run before: none.
- No time in the last run: none.
- First expert C: the run of 2026-12-23.

### lean-native hybrid, LLVM + proved machine code (experimental)

| Run | Commit | Programs | Against naive C | Change since the run before | Against stock Lean | Against latest expert C | Against first expert C |
|:--|:--|--:|--:|--:|--:|--:|--:|
| 2026-12-26 10:33 | `3ec051da` | 12 of 13 | 0.224 (0.0773 to 0.647) |  | 1.04 (0.588 to 1.84) | 0.00142 (0.000283 to 0.00712) | 0.00281 (0.000605 to 0.013) |
| 2026-12-26 18:51 | `29876c4e` | 13 of 13 | 0.367 (0.122 to 1.1) | 1.3 (1.14 to 1.48) | 1.32 (0.772 to 2.26) | 0.0023 (0.000464 to 0.0114) | 0.00458 (0.000987 to 0.0213) |
| 2026-12-27 13:51 | `29876c4e` | 13 of 13 | 0.374 (0.127 to 1.1) | 1.02 (0.952 to 1.09) | 1.34 (0.786 to 2.28) | 0.00234 (0.000481 to 0.0114) | 0.00467 (0.00103 to 0.0212) |
| 2026-12-27 23:22 | `29876c4e` | 13 of 13 | 0.374 (0.123 to 1.14) | 1 (0.93 to 1.07) | 1.34 (0.765 to 2.33) | 0.00234 (0.000468 to 0.0117) | 0.00467 (0.000995 to 0.0219) |

CPU: AMD Ryzen 9 9950X3D 16-Core Processor (2026-12-26 10:33, 2026-12-26 18:51, 2026-12-27 23:22); AMD Ryzen 9 9950X 16-Core Processor (2026-12-27 13:51).

- Slower than stock Lean in the last run: `histogram` 1.16, `matmul` 1.16, `pipeline` 1.14.
- Slower than in the run before: `histogram` 1.44.
- No time in the last run: none.
- First expert C: the run of 2026-12-23.

### lean-native, LLVM + specialised kernels (specialised)

| Run | Commit | Programs | Against naive C | Change since the run before | Against stock Lean | Against latest expert C | Against first expert C |
|:--|:--|--:|--:|--:|--:|--:|--:|
| 2026-12-26 10:33 | `6c4d90d8` | 13 of 13 | 123 (34.5 to 436) |  | 438 (119 to 1.61e+03) | 0.767 (0.591 to 0.995) | 1.53 (1.03 to 2.27) |
| 2026-12-26 18:51 | `6c4d90d8` | 13 of 13 | 121 (33.8 to 434) | 0.989 (0.973 to 1.01) | 436 (118 to 1.62e+03) | 0.758 (0.588 to 0.978) | 1.51 (1.02 to 2.25) |
| 2026-12-27 13:51 | `6c4d90d8` | 13 of 13 | 122 (34.1 to 435) | 1.01 (0.989 to 1.02) | 436 (118 to 1.62e+03) | 0.762 (0.593 to 0.981) | 1.52 (1.03 to 2.25) |
| 2026-12-27 23:22 | `6c4d90d8` | 13 of 13 | 123 (34.8 to 436) | 1.01 (0.989 to 1.03) | 440 (120 to 1.62e+03) | 0.771 (0.6 to 0.991) | 1.54 (1.04 to 2.28) |

CPU: AMD Ryzen 9 9950X3D 16-Core Processor (2026-12-26 10:33, 2026-12-26 18:51, 2026-12-27 23:22); AMD Ryzen 9 9950X 16-Core Processor (2026-12-27 13:51).

- Slower than stock Lean in the last run: none.
- Slower than in the run before: none.
- No time in the last run: none.
- First expert C: the run of 2026-12-23.

### Expert C

| Run | Against naive C |
|:--|--:|
| 2026-12-23 10:03 | 80.1 (23.3 to 275) |
| 2026-12-26 10:33 | 138 (40.2 to 477) |
| 2026-12-26 18:51 | 137 (39.4 to 474) |
| 2026-12-27 13:51 | 158 (42.1 to 594) |
| 2026-12-27 23:22 | 160 (43.9 to 582) |

CPU: AMD Ryzen 9 9950X 16-Core Processor (2026-12-23 10:03, 2026-12-27 13:51); AMD Ryzen 9 9950X3D 16-Core Processor (2026-12-26 10:33, 2026-12-26 18:51, 2026-12-27 23:22).

## DGX Spark (ARM64)

### lean-native, LLVM only (production)

| Run | Commit | Programs | Against naive C | Change since the run before | Against stock Lean | Against latest expert C | Against first expert C |
|:--|:--|--:|--:|--:|--:|--:|--:|
| 2026-12-23 09:59 | `2c3b3bdf` † | 13 of 13 | 0.27 (0.132 to 0.553) |  | 1 (0.968 to 1.04) * | 0.00243 (0.000644 to 0.00919) |  |
| 2026-12-26 07:51 | `7cec9879` | 13 of 13 | 0.269 (0.131 to 0.551) | 0.996 (0.985 to 1.01) | 0.998 (0.968 to 1.03) * | 0.00242 (0.00064 to 0.00919) | 0.00246 (0.00065 to 0.00935) |
| 2026-12-26 10:43 | `8954f5bd` | 13 of 13 | 0.336 (0.177 to 0.639) | 1.25 (1.09 to 1.43) | 1.03 (0.985 to 1.07) | 0.00303 (0.000763 to 0.012) | 0.00308 (0.000776 to 0.0122) |
| 2026-12-26 22:53 | `cabc1177` | 13 of 13 | 0.335 (0.175 to 0.64) | 0.997 (0.987 to 1.01) | 1.02 (0.984 to 1.07) | 0.00302 (0.000757 to 0.012) | 0.00307 (0.00077 to 0.0122) |
| 2026-12-27 04:45 | `bdb4f526` | 13 of 13 | 0.337 (0.175 to 0.647) | 1.01 (0.983 to 1.03) | 1.03 (0.983 to 1.08) | 0.00303 (0.000753 to 0.0122) | 0.00309 (0.000766 to 0.0124) |
| 2026-12-27 10:56 | `e40691f4` | 13 of 13 | 0.54 (0.288 to 1.01) | 1.6 (1.02 to 2.52) | 1.64 (1.05 to 2.58) | 0.00486 (0.00125 to 0.0188) | 0.00494 (0.00126 to 0.0193) |
| 2026-12-27 23:37 | `258c07f6` | 13 of 13 | 0.559 (0.295 to 1.06) | 1.04 (0.941 to 1.14) | 1.7 (1.09 to 2.66) | 0.00504 (0.00136 to 0.0186) | 0.00512 (0.00137 to 0.0191) |

\* Stock Lean was built without `-DNDEBUG` in this run, which makes it slower than later.

† The checkout had changes that were not committed. Its programs are taken to be those of the commit; that cannot be verified.

- Slower than stock Lean in the last run: `nqueens` 1.12.
- Slower than in the run before: `nqueens` 1.05.
- No time in the last run: none.
- First expert C: the run of 2026-12-26.

### lean-native hybrid, LLVM + proved machine code (experimental)

| Run | Commit | Programs | Against naive C | Change since the run before | Against stock Lean | Against latest expert C | Against first expert C |
|:--|:--|--:|--:|--:|--:|--:|--:|
| 2026-12-26 07:51 | `2d593361` | left out: this build also had the specialised kernels | | | | | |
| 2026-12-26 10:43 | `2d593361` | left out: this build also had the specialised kernels | | | | | |
| 2026-12-26 22:53 | `b5a59fc6` | 12 of 13 | 0.264 (0.113 to 0.615) |  | 1.03 (0.609 to 1.73) | 0.00244 (0.000473 to 0.0126) | 0.00248 (0.000482 to 0.0128) |
| 2026-12-27 04:45 | `b5a59fc6` | 12 of 13 | 0.265 (0.114 to 0.619) | 1.01 (0.997 to 1.01) | 1.03 (0.613 to 1.74) | 0.00246 (0.000475 to 0.0127) | 0.0025 (0.000484 to 0.0129) |
| 2026-12-27 10:56 | `b5a59fc6` | 12 of 13 | 0.265 (0.114 to 0.619) | 1 (0.997 to 1) | 1.03 (0.61 to 1.73) | 0.00246 (0.000475 to 0.0127) | 0.00249 (0.000483 to 0.0129) |
| 2026-12-27 23:37 | `b5a59fc6` | 12 of 13 | 0.265 (0.114 to 0.619) | 1 (0.997 to 1) | 1.03 (0.611 to 1.73) | 0.00245 (0.000475 to 0.0127) | 0.00249 (0.000483 to 0.0129) |

- Slower than stock Lean in the last run: `matmul` 2.11, `chacha20` 1.84, `nqueens` 1.27, `histogram` 1.15, `walsh_hadamard` 1.14, `max_subarray` 1.11, `pipeline` 1.10, `lower_bound` 1.07.
- Slower than in the run before: none.
- No time in the last run: `expr_trees` (did not compile).
- First expert C: the run of 2026-12-26.

### lean-native, LLVM + specialised kernels (specialised)

| Run | Commit | Programs | Against naive C | Change since the run before | Against stock Lean | Against latest expert C | Against first expert C |
|:--|:--|--:|--:|--:|--:|--:|--:|
| 2026-12-26 07:51 | `6c4d90d8` | 13 of 13 | 47.2 (9.91 to 225) |  | 175 (38.2 to 802) * | 0.425 (0.25 to 0.722) | 0.432 (0.251 to 0.743) |
| 2026-12-26 10:43 | `6c4d90d8` | 13 of 13 | 47.4 (9.93 to 226) | 1 (0.996 to 1.01) | 145 (30.4 to 693) | 0.427 (0.251 to 0.726) | 0.434 (0.252 to 0.747) |
| 2026-12-26 22:53 | `6c4d90d8` | 13 of 13 | 46.9 (9.86 to 224) | 0.99 (0.978 to 1) | 143 (30 to 685) | 0.423 (0.249 to 0.72) | 0.43 (0.25 to 0.741) |
| 2026-12-27 04:45 | `6c4d90d8` | 13 of 13 | 47.2 (9.9 to 225) | 1.01 (0.994 to 1.02) | 144 (30.3 to 689) | 0.425 (0.25 to 0.724) | 0.432 (0.251 to 0.745) |
| 2026-12-27 10:56 | `6c4d90d8` | 13 of 13 | 47.2 (9.89 to 226) | 1 (0.995 to 1.01) | 144 (30 to 689) | 0.426 (0.25 to 0.725) | 0.433 (0.251 to 0.746) |
| 2026-12-27 23:37 | `6c4d90d8` | 13 of 13 | 47.3 (9.91 to 226) | 1 (0.991 to 1.01) | 144 (30.2 to 690) | 0.426 (0.251 to 0.725) | 0.433 (0.252 to 0.746) |

\* Stock Lean was built without `-DNDEBUG` in this run, which makes it slower than later.

- Slower than stock Lean in the last run: none.
- Slower than in the run before: none.
- No time in the last run: none.
- First expert C: the run of 2026-12-26.

### Expert C

| Run | Against naive C |
|:--|--:|
| 2026-12-26 07:51 | 109 (26.6 to 448) |
| 2026-12-26 10:43 | 109 (26.6 to 451) |
| 2026-12-26 22:53 | 108 (26.7 to 439) |
| 2026-12-27 04:45 | 111 (26.9 to 459) |
| 2026-12-27 10:56 | 111 (27.1 to 458) |
| 2026-12-27 23:37 | 111 (27.1 to 455) |

No row for 2026-12-23 09:59: the checkout had changes that were not committed, so its expert C is not identified.
