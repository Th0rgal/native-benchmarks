# Progress

Made by `runner/publish.py` from the measured runs; do not edit. Small input, one core, the thirteen known programs.

Every number in the tables is a geometric mean over the programs, with its 95% interval over programs (t-interval of the logarithms); **above 1 is faster**. The interval says how much the mean depends on which programs are in the suite. It is wide because the programs differ a lot, and it is not the noise of the measurement.

Naive C is the same in all runs of a table, and so are the Lean programs, the harness, the inputs and the compiler that builds C; runs with others are not shown. So "against naive C" is the fixed measure, for lean-native and for expert C separately. The change since the run before is the mean over the programs that both runs have. The last two columns compare every run with the same two expert versions: the first one and the latest one of this machine, each by its own speed against naive C. So a change within a column never comes from a new expert C, and the difference between the two columns is the progress of expert C.

"Slower" lists programs whose time is more than 5% longer. Each run times one build, and the place of the code in memory alone can change a short loop by more than that (see the README), so an entry is a reason to look, not a proof. The best run before is the fastest of many, so its entries are partly luck; they show losses that stay over several runs.

## lean.ci (x86-64)

### lean-native, LLVM only (production)

| Run | Commit | Programs | Against naive C | Change since the run before | Against stock Lean | Against latest expert C | Against first expert C |
|:--|:--|--:|--:|--:|--:|--:|--:|
| 2026-12-23 10:03 | `2c3b3bdf` | 13 of 13 | 0.23 (0.0932 to 0.566) |  | 1.02 (0.979 to 1.06) * | 0.00144 (0.000365 to 0.00567) | 0.00287 (0.000779 to 0.0105) |
| 2026-12-26 10:33 | `8954f5bd` | 13 of 13 | 0.29 (0.123 to 0.684) | 1.26 (1.12 to 1.43) | 1.04 (0.949 to 1.13) | 0.00182 (0.000453 to 0.00729) | 0.00362 (0.000976 to 0.0134) |
| 2026-12-26 18:51 | `cabc1177` | 13 of 13 | 0.294 (0.128 to 0.678) | 1.02 (0.957 to 1.08) | 1.06 (0.975 to 1.15) | 0.00184 (0.000463 to 0.00735) | 0.00368 (0.001 to 0.0135) |
| 2026-12-27 13:51 | `e40691f4` | 13 of 13 | 0.481 (0.25 to 0.929) | 1.63 (1.05 to 2.54) | 1.72 (1.1 to 2.7) | 0.00302 (0.000749 to 0.0121) | 0.00601 (0.0016 to 0.0226) |
| 2026-12-27 23:22 | `258c07f6` | 13 of 13 | 0.503 (0.261 to 0.969) | 1.04 (0.993 to 1.1) | 1.8 (1.17 to 2.77) | 0.00315 (0.00079 to 0.0126) | 0.00628 (0.0017 to 0.0232) |
| 2026-12-29 12:24 | `f1d741d7` | 13 of 13 | 0.503 (0.261 to 0.967) | 1 (0.987 to 1.01) | 1.8 (1.17 to 2.79) | 0.00315 (0.000793 to 0.0125) | 0.00627 (0.0017 to 0.0231) |
| 2026-12-31 02:41 | `b790ca12` | 13 of 13 | 0.505 (0.266 to 0.959) | 1 (0.94 to 1.07) | 1.79 (1.17 to 2.75) | 0.00316 (0.000789 to 0.0127) | 0.0063 (0.00172 to 0.023) |
| 2026-12-31 15:46 | `f33b661f` | 13 of 13 | 0.595 (0.29 to 1.22) | 1.18 (0.837 to 1.66) | 2.12 (1.31 to 3.44) | 0.00373 (0.000856 to 0.0162) | 0.00743 (0.00186 to 0.0296) |
| 2026-12-31 20:09 | `924b231d` | 13 of 13 | 0.628 (0.309 to 1.27) | 1.06 (0.955 to 1.17) | 2.25 (1.4 to 3.61) | 0.00393 (0.000904 to 0.0171) | 0.00784 (0.00198 to 0.031) |
| 2027-01-01 01:55 | `c04d2ba5` | 13 of 13 | 0.839 (0.321 to 2.2) | 1.34 (0.818 to 2.18) | 3.01 (1.38 to 6.55) | 0.00526 (0.000999 to 0.0277) | 0.0105 (0.00222 to 0.0494) |
| 2027-01-01 13:03 | `1ad7ed14` | 13 of 13 | 0.861 (0.332 to 2.23) | 1.03 (0.96 to 1.1) | 3.09 (1.43 to 6.7) | 0.00539 (0.00103 to 0.0282) | 0.0107 (0.0023 to 0.0501) |
| 2027-01-01 16:58 | `9ac8e711` | 13 of 13 | 0.869 (0.335 to 2.25) | 1.01 (0.977 to 1.04) | 3.1 (1.43 to 6.74) | 0.00544 (0.00103 to 0.0287) | 0.0108 (0.00232 to 0.0507) |
| 2027-01-02 08:46 | `323bf2d1` | 13 of 13 | 2.18 (0.417 to 11.4) | 2.51 (0.628 to 10) | 7.84 (2.05 to 30) | 0.0136 (0.00358 to 0.0521) | 0.0272 (0.00871 to 0.085) |

\* Stock Lean was built without `-DNDEBUG` in this run, which makes it slower than later.

CPU: AMD Ryzen 9 9950X 16-Core Processor (2026-12-23 10:03, 2026-12-27 13:51, 2026-12-29 12:24, 2026-12-31 02:41, 2026-12-31 15:46, 2026-12-31 20:09, 2027-01-01 01:55, 2027-01-01 13:03, 2027-01-01 16:58); AMD Ryzen 9 9950X3D 16-Core Processor (2026-12-26 10:33, 2026-12-26 18:51, 2026-12-27 23:22, 2027-01-02 08:46).

- Slower than stock Lean in the last run: none.
- Slower than in the run before (on another CPU, AMD Ryzen 9 9950X): `crc32c` 1.05.
- Slower than in the best run before, against naive C: `chacha20` 1.07 (`b790ca12`, on another CPU, AMD Ryzen 9 9950X), `crc32c` 1.05 (`9ac8e711`, on another CPU, AMD Ryzen 9 9950X).
- No time in the last run: none.
- First expert C: the run of 2026-12-23.

### lean-native hybrid, LLVM + proved machine code (experimental)

| Run | Commit | Programs | Against naive C | Change since the run before | Against stock Lean | Against latest expert C | Against first expert C |
|:--|:--|--:|--:|--:|--:|--:|--:|
| 2026-12-26 10:33 | `3ec051da` | 12 of 13 | 0.224 (0.0773 to 0.647) |  | 1.04 (0.588 to 1.84) | 0.00142 (0.000283 to 0.00714) | 0.00281 (0.000605 to 0.013) |
| 2026-12-26 18:51 | `29876c4e` | 13 of 13 | 0.367 (0.122 to 1.1) | 1.3 (1.14 to 1.48) | 1.32 (0.772 to 2.26) | 0.0023 (0.000464 to 0.0114) | 0.00458 (0.000987 to 0.0213) |
| 2026-12-27 13:51 | `29876c4e` | 13 of 13 | 0.374 (0.127 to 1.1) | 1.02 (0.952 to 1.09) | 1.34 (0.786 to 2.28) | 0.00234 (0.00048 to 0.0114) | 0.00467 (0.00103 to 0.0212) |
| 2026-12-27 23:22 | `29876c4e` | 13 of 13 | 0.374 (0.123 to 1.14) | 1 (0.93 to 1.07) | 1.34 (0.765 to 2.33) | 0.00234 (0.000468 to 0.0117) | 0.00467 (0.000995 to 0.0219) |
| 2026-12-29 12:24 | `29876c4e` | 13 of 13 | 0.366 (0.123 to 1.09) | 0.977 (0.944 to 1.01) | 1.31 (0.775 to 2.22) | 0.00229 (0.000466 to 0.0112) | 0.00456 (0.000991 to 0.021) |
| 2026-12-31 02:41 | `29876c4e` | 13 of 13 | 0.365 (0.122 to 1.09) | 0.999 (0.975 to 1.02) | 1.3 (0.763 to 2.21) | 0.00229 (0.000466 to 0.0112) | 0.00456 (0.000993 to 0.021) |
| 2026-12-31 15:46 | `29876c4e` | 13 of 13 | 0.37 (0.123 to 1.11) | 1.01 (0.99 to 1.03) | 1.32 (0.771 to 2.25) | 0.00232 (0.000468 to 0.0115) | 0.00462 (0.000997 to 0.0214) |
| 2026-12-31 20:09 | `29876c4e` | 13 of 13 | 0.365 (0.123 to 1.08) | 0.987 (0.961 to 1.01) | 1.31 (0.781 to 2.19) | 0.00229 (0.000467 to 0.0112) | 0.00456 (0.000994 to 0.0209) |
| 2027-01-01 01:55 | `29876c4e` | 13 of 13 | 0.363 (0.123 to 1.07) | 0.993 (0.977 to 1.01) | 1.3 (0.789 to 2.14) | 0.00227 (0.000467 to 0.0111) | 0.00453 (0.000994 to 0.0206) |
| 2027-01-01 13:03 | `29876c4e` | 13 of 13 | 0.366 (0.122 to 1.1) | 1.01 (0.97 to 1.05) | 1.31 (0.771 to 2.24) | 0.00229 (0.000465 to 0.0113) | 0.00457 (0.00099 to 0.0211) |
| 2027-01-01 16:58 | `29876c4e` | 13 of 13 | 0.37 (0.122 to 1.12) | 1.01 (0.99 to 1.03) | 1.32 (0.769 to 2.28) | 0.00232 (0.000466 to 0.0116) | 0.00463 (0.000993 to 0.0216) |
| 2027-01-02 08:46 | `29876c4e` | 13 of 13 | 0.369 (0.121 to 1.12) | 0.995 (0.983 to 1.01) | 1.33 (0.766 to 2.3) | 0.00231 (0.000463 to 0.0115) | 0.0046 (0.000985 to 0.0215) |

CPU: AMD Ryzen 9 9950X3D 16-Core Processor (2026-12-26 10:33, 2026-12-26 18:51, 2026-12-27 23:22, 2027-01-02 08:46); AMD Ryzen 9 9950X 16-Core Processor (2026-12-27 13:51, 2026-12-29 12:24, 2026-12-31 02:41, 2026-12-31 15:46, 2026-12-31 20:09, 2027-01-01 01:55, 2027-01-01 13:03, 2027-01-01 16:58).

- Slower than stock Lean in the last run: `matmul` 1.17, `histogram` 1.16, `pipeline` 1.11, `expr_trees` 1.10.
- Slower than in the run before (on another CPU, AMD Ryzen 9 9950X): `crc32c` 1.07.
- Slower than in the best run before, against naive C: `histogram` 1.44 (`29876c4e`, on another CPU, AMD Ryzen 9 9950X), `crc32c` 1.07 (`29876c4e`, on another CPU, AMD Ryzen 9 9950X), `compaction` 1.05 (`29876c4e`).
- No time in the last run: none.
- First expert C: the run of 2026-12-23.

### lean-native, LLVM + specialised kernels (specialised)

| Run | Commit | Programs | Against naive C | Change since the run before | Against stock Lean | Against latest expert C | Against first expert C |
|:--|:--|--:|--:|--:|--:|--:|--:|
| 2026-12-26 10:33 | `6c4d90d8` | 13 of 13 | 123 (34.5 to 436) |  | 438 (119 to 1.61e+03) | 0.768 (0.596 to 0.989) | 1.53 (1.03 to 2.27) |
| 2026-12-26 18:51 | `6c4d90d8` | 13 of 13 | 121 (33.8 to 434) | 0.989 (0.973 to 1.01) | 436 (118 to 1.62e+03) | 0.759 (0.593 to 0.971) | 1.51 (1.02 to 2.25) |
| 2026-12-27 13:51 | `6c4d90d8` | 13 of 13 | 122 (34.1 to 435) | 1.01 (0.989 to 1.02) | 436 (118 to 1.62e+03) | 0.763 (0.597 to 0.975) | 1.52 (1.03 to 2.25) |
| 2026-12-27 23:22 | `6c4d90d8` | 13 of 13 | 123 (34.8 to 436) | 1.01 (0.989 to 1.03) | 440 (120 to 1.62e+03) | 0.771 (0.604 to 0.986) | 1.54 (1.04 to 2.28) |
| 2026-12-29 12:24 | `6c4d90d8` | 13 of 13 | 122 (34.4 to 435) | 0.993 (0.973 to 1.01) | 439 (119 to 1.62e+03) | 0.766 (0.6 to 0.979) | 1.53 (1.03 to 2.26) |
| 2026-12-31 02:41 | `6c4d90d8` | 13 of 13 | 122 (34.3 to 432) | 0.995 (0.981 to 1.01) | 433 (117 to 1.59e+03) | 0.763 (0.597 to 0.975) | 1.52 (1.02 to 2.26) |
| 2026-12-31 15:46 | `6c4d90d8` | 13 of 13 | 122 (34.3 to 434) | 1 (0.984 to 1.02) | 435 (118 to 1.61e+03) | 0.764 (0.595 to 0.981) | 1.52 (1.03 to 2.26) |
| 2026-12-31 20:09 | `6c4d90d8` | 13 of 13 | 122 (34.3 to 433) | 0.999 (0.984 to 1.01) | 436 (118 to 1.61e+03) | 0.763 (0.594 to 0.981) | 1.52 (1.03 to 2.26) |
| 2027-01-01 01:55 | `6c4d90d8` | 13 of 13 | 121 (34.1 to 430) | 0.994 (0.974 to 1.01) | 434 (118 to 1.6e+03) | 0.759 (0.591 to 0.974) | 1.51 (1.02 to 2.24) |
| 2027-01-01 13:03 | `6c4d90d8` | 13 of 13 | 121 (33.9 to 434) | 1 (0.982 to 1.02) | 435 (117 to 1.62e+03) | 0.759 (0.592 to 0.974) | 1.51 (1.02 to 2.25) |
| 2027-01-01 16:58 | `6c4d90d8` | 13 of 13 | 122 (34.2 to 433) | 1 (0.989 to 1.02) | 435 (117 to 1.61e+03) | 0.762 (0.591 to 0.983) | 1.52 (1.03 to 2.25) |
| 2027-01-02 08:46 | `6c4d90d8` | 13 of 13 | 121 (34.3 to 424) | 0.991 (0.949 to 1.04) | 434 (120 to 1.57e+03) | 0.755 (0.582 to 0.981) | 1.51 (1.02 to 2.21) |

CPU: AMD Ryzen 9 9950X3D 16-Core Processor (2026-12-26 10:33, 2026-12-26 18:51, 2026-12-27 23:22, 2027-01-02 08:46); AMD Ryzen 9 9950X 16-Core Processor (2026-12-27 13:51, 2026-12-29 12:24, 2026-12-31 02:41, 2026-12-31 15:46, 2026-12-31 20:09, 2027-01-01 01:55, 2027-01-01 13:03, 2027-01-01 16:58).

- Slower than stock Lean in the last run: none.
- Slower than in the run before (on another CPU, AMD Ryzen 9 9950X): `life` 1.20.
- Slower than in the best run before, against naive C: `life` 1.28 (`6c4d90d8`, on another CPU, AMD Ryzen 9 9950X), `pipeline` 1.08 (`6c4d90d8`), `matmul` 1.08 (`6c4d90d8`), `crc32c` 1.06 (`6c4d90d8`, on another CPU, AMD Ryzen 9 9950X).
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
| 2026-12-29 12:24 | 158 (42.6 to 588) |
| 2026-12-31 02:41 | 158 (43 to 584) |
| 2026-12-31 15:46 | 158 (42.9 to 581) |
| 2026-12-31 20:09 | 157 (42.7 to 579) |
| 2027-01-01 01:55 | 156 (42.3 to 578) |
| 2027-01-01 13:03 | 158 (43 to 579) |
| 2027-01-01 16:58 | 158 (42.8 to 586) |
| 2027-01-02 08:46 | 160 (43.3 to 588) |

CPU: AMD Ryzen 9 9950X 16-Core Processor (2026-12-23 10:03, 2026-12-27 13:51, 2026-12-29 12:24, 2026-12-31 02:41, 2026-12-31 15:46, 2026-12-31 20:09, 2027-01-01 01:55, 2027-01-01 13:03, 2027-01-01 16:58); AMD Ryzen 9 9950X3D 16-Core Processor (2026-12-26 10:33, 2026-12-26 18:51, 2026-12-27 23:22, 2027-01-02 08:46).

## DGX Spark (ARM64)

### lean-native, LLVM only (production)

| Run | Commit | Programs | Against naive C | Change since the run before | Against stock Lean | Against latest expert C | Against first expert C |
|:--|:--|--:|--:|--:|--:|--:|--:|
| 2026-12-23 09:59 | `2c3b3bdf` † | 13 of 13 | 0.27 (0.132 to 0.553) |  | 1 (0.968 to 1.04) * | 0.00244 (0.000641 to 0.00925) |  |
| 2026-12-26 07:51 | `7cec9879` | 13 of 13 | 0.269 (0.131 to 0.551) | 0.996 (0.985 to 1.01) | 0.998 (0.968 to 1.03) * | 0.00243 (0.000637 to 0.00924) | 0.00246 (0.00065 to 0.00935) |
| 2026-12-26 10:43 | `8954f5bd` | 13 of 13 | 0.336 (0.177 to 0.639) | 1.25 (1.09 to 1.43) | 1.03 (0.985 to 1.07) | 0.00303 (0.00076 to 0.0121) | 0.00308 (0.000776 to 0.0122) |
| 2026-12-26 22:53 | `cabc1177` | 13 of 13 | 0.335 (0.175 to 0.64) | 0.997 (0.987 to 1.01) | 1.02 (0.984 to 1.07) | 0.00302 (0.000754 to 0.0121) | 0.00307 (0.00077 to 0.0122) |
| 2026-12-27 04:45 | `bdb4f526` | 13 of 13 | 0.337 (0.175 to 0.647) | 1.01 (0.983 to 1.03) | 1.03 (0.983 to 1.08) | 0.00304 (0.00075 to 0.0123) | 0.00309 (0.000766 to 0.0124) |
| 2026-12-27 10:56 | `e40691f4` | 13 of 13 | 0.54 (0.288 to 1.01) | 1.6 (1.02 to 2.52) | 1.64 (1.05 to 2.58) | 0.00486 (0.00125 to 0.019) | 0.00494 (0.00126 to 0.0193) |
| 2026-12-27 23:37 | `258c07f6` | 13 of 13 | 0.559 (0.295 to 1.06) | 1.04 (0.941 to 1.14) | 1.7 (1.09 to 2.66) | 0.00504 (0.00135 to 0.0188) | 0.00512 (0.00137 to 0.0191) |
| 2026-12-29 07:59 | `9cde88d7` | 13 of 13 | 0.56 (0.295 to 1.06) | 1 (0.997 to 1.01) | 1.71 (1.1 to 2.66) | 0.00505 (0.00135 to 0.0188) | 0.00513 (0.00137 to 0.0192) |
| 2026-12-29 11:23 | `f1d741d7` | 13 of 13 | 0.566 (0.298 to 1.07) | 1.01 (0.988 to 1.03) | 1.72 (1.1 to 2.69) | 0.0051 (0.00137 to 0.019) | 0.00518 (0.00139 to 0.0194) |
| 2026-12-30 13:09 | `4a3980b1` | 13 of 13 | 0.545 (0.292 to 1.02) | 0.962 (0.875 to 1.06) | 1.66 (1.07 to 2.56) | 0.00491 (0.0013 to 0.0185) | 0.00499 (0.00132 to 0.0188) |
| 2026-12-31 02:51 | `b790ca12` | 13 of 13 | 0.547 (0.295 to 1.02) | 1 (0.985 to 1.03) | 1.67 (1.08 to 2.58) | 0.00493 (0.00131 to 0.0186) | 0.00501 (0.00132 to 0.019) |
| 2027-01-01 02:54 | `f33b661f` | 13 of 13 | 0.662 (0.341 to 1.29) | 1.21 (0.833 to 1.76) | 2.03 (1.2 to 3.44) | 0.00597 (0.00142 to 0.025) | 0.00607 (0.00144 to 0.0255) |
| 2027-01-01 03:12 | `c04d2ba5` | 13 of 13 | 0.916 (0.329 to 2.55) | 1.38 (0.878 to 2.18) | 2.8 (1.23 to 6.37) | 0.00825 (0.00164 to 0.0414) | 0.00839 (0.00166 to 0.0425) |
| 2027-01-02 04:50 | `323bf2d1` | 13 of 13 | 2.34 (0.472 to 11.6) | 2.56 (0.681 to 9.63) | 7.15 (1.84 to 27.8) | 0.0211 (0.00641 to 0.0697) | 0.0215 (0.00642 to 0.0718) |
| 2027-01-02 08:23 | `9e0154f7` | 13 of 13 | 4.93 (1.2 to 20.2) | 2.1 (1.04 to 4.25) | 15 (4.12 to 55) | 0.0444 (0.0188 to 0.105) | 0.0452 (0.0189 to 0.108) |

\* Stock Lean was built without `-DNDEBUG` in this run, which makes it slower than later.

† The checkout had changes that were not committed. Its programs are taken to be those of the commit; that cannot be verified.

- Slower than stock Lean in the last run: `nqueens` 1.07.
- Slower than in the run before: none.
- Slower than in the best run before, against naive C: `histogram` 1.06 (`c04d2ba5`), `compaction` 1.05 (`9cde88d7`).
- No time in the last run: none.
- First expert C: the run of 2026-12-26.

### lean-native hybrid, LLVM + proved machine code (experimental)

| Run | Commit | Programs | Against naive C | Change since the run before | Against stock Lean | Against latest expert C | Against first expert C |
|:--|:--|--:|--:|--:|--:|--:|--:|
| 2026-12-26 07:51 | `2d593361` | left out: this build also had the specialised kernels | | | | | |
| 2026-12-26 10:43 | `2d593361` | left out: this build also had the specialised kernels | | | | | |
| 2026-12-26 22:53 | `b5a59fc6` | 12 of 13 | 0.264 (0.113 to 0.615) |  | 1.03 (0.609 to 1.73) | 0.00244 (0.000471 to 0.0127) | 0.00248 (0.000482 to 0.0128) |
| 2026-12-27 04:45 | `b5a59fc6` | 12 of 13 | 0.265 (0.114 to 0.619) | 1.01 (0.997 to 1.01) | 1.03 (0.613 to 1.74) | 0.00246 (0.000473 to 0.0128) | 0.0025 (0.000484 to 0.0129) |
| 2026-12-27 10:56 | `b5a59fc6` | 12 of 13 | 0.265 (0.114 to 0.619) | 1 (0.997 to 1) | 1.03 (0.61 to 1.73) | 0.00246 (0.000473 to 0.0128) | 0.00249 (0.000483 to 0.0129) |
| 2026-12-27 23:37 | `b5a59fc6` | 12 of 13 | 0.265 (0.114 to 0.619) | 1 (0.997 to 1) | 1.03 (0.611 to 1.73) | 0.00246 (0.000473 to 0.0128) | 0.00249 (0.000483 to 0.0129) |
| 2026-12-29 07:59 | `b5a59fc6` | 12 of 13 | 0.264 (0.114 to 0.614) | 0.997 (0.988 to 1.01) | 1.03 (0.614 to 1.72) | 0.00245 (0.000474 to 0.0126) | 0.00249 (0.000485 to 0.0128) |
| 2026-12-29 11:23 | `b5a59fc6` | 12 of 13 | 0.264 (0.114 to 0.613) | 1 (0.996 to 1) | 1.02 (0.613 to 1.71) | 0.00245 (0.000474 to 0.0126) | 0.00248 (0.000484 to 0.0128) |
| 2026-12-30 13:09 | `b5a59fc6` | 12 of 13 | 0.266 (0.114 to 0.619) | 1 (0.995 to 1.01) | 1.03 (0.612 to 1.73) | 0.00246 (0.000474 to 0.0128) | 0.0025 (0.000484 to 0.0129) |
| 2026-12-31 02:51 | `b5a59fc6` | 12 of 13 | 0.265 (0.113 to 0.618) | 0.996 (0.985 to 1.01) | 1.03 (0.612 to 1.73) | 0.00245 (0.000472 to 0.0127) | 0.00249 (0.000482 to 0.0128) |
| 2027-01-01 02:54 | `b5a59fc6` | 12 of 13 | 0.262 (0.112 to 0.612) | 0.991 (0.979 to 1) | 1.02 (0.609 to 1.71) | 0.00243 (0.000467 to 0.0126) | 0.00246 (0.000478 to 0.0127) |
| 2027-01-01 03:12 | `b5a59fc6` | 12 of 13 | 0.264 (0.113 to 0.616) | 1.01 (0.996 to 1.02) | 1.03 (0.611 to 1.73) | 0.00245 (0.000472 to 0.0127) | 0.00249 (0.000483 to 0.0128) |
| 2027-01-02 04:50 | `b5a59fc6` | 12 of 13 | 0.264 (0.114 to 0.613) | 0.999 (0.994 to 1.01) | 1.02 (0.608 to 1.73) | 0.00245 (0.000473 to 0.0126) | 0.00248 (0.000483 to 0.0128) |
| 2027-01-02 08:23 | `b5a59fc6` | 12 of 13 | 0.265 (0.114 to 0.617) | 1 (0.995 to 1.01) | 1.03 (0.611 to 1.73) | 0.00245 (0.000472 to 0.0127) | 0.00249 (0.000482 to 0.0129) |

- Slower than stock Lean in the last run: `matmul` 2.11, `chacha20` 1.83, `nqueens` 1.27, `histogram` 1.15, `walsh_hadamard` 1.15, `max_subarray` 1.12, `pipeline` 1.11, `lower_bound` 1.07.
- Slower than in the run before: none.
- Slower than in the best run before, against naive C: none.
- No time in the last run: `expr_trees` (did not compile).
- First expert C: the run of 2026-12-26.

### lean-native, LLVM + specialised kernels (specialised)

| Run | Commit | Programs | Against naive C | Change since the run before | Against stock Lean | Against latest expert C | Against first expert C |
|:--|:--|--:|--:|--:|--:|--:|--:|
| 2026-12-26 07:51 | `6c4d90d8` | 13 of 13 | 47.2 (9.91 to 225) |  | 175 (38.2 to 802) * | 0.425 (0.25 to 0.725) | 0.432 (0.251 to 0.743) |
| 2026-12-26 10:43 | `6c4d90d8` | 13 of 13 | 47.4 (9.93 to 226) | 1 (0.996 to 1.01) | 145 (30.4 to 693) | 0.427 (0.251 to 0.729) | 0.434 (0.252 to 0.747) |
| 2026-12-26 22:53 | `6c4d90d8` | 13 of 13 | 46.9 (9.86 to 224) | 0.99 (0.978 to 1) | 143 (30 to 685) | 0.423 (0.248 to 0.722) | 0.43 (0.25 to 0.741) |
| 2026-12-27 04:45 | `6c4d90d8` | 13 of 13 | 47.2 (9.9 to 225) | 1.01 (0.994 to 1.02) | 144 (30.3 to 689) | 0.426 (0.25 to 0.726) | 0.432 (0.251 to 0.745) |
| 2026-12-27 10:56 | `6c4d90d8` | 13 of 13 | 47.2 (9.89 to 226) | 1 (0.995 to 1.01) | 144 (30 to 689) | 0.426 (0.249 to 0.728) | 0.433 (0.251 to 0.746) |
| 2026-12-27 23:37 | `6c4d90d8` | 13 of 13 | 47.3 (9.91 to 226) | 1 (0.991 to 1.01) | 144 (30.2 to 690) | 0.426 (0.25 to 0.727) | 0.433 (0.252 to 0.746) |
| 2026-12-29 07:59 | `6c4d90d8` | 13 of 13 | 47.3 (9.98 to 225) | 1 (0.99 to 1.01) | 145 (30.4 to 687) | 0.427 (0.252 to 0.724) | 0.434 (0.253 to 0.743) |
| 2026-12-29 11:23 | `6c4d90d8` | 13 of 13 | 47.5 (9.98 to 226) | 1 (0.997 to 1.01) | 145 (30.3 to 688) | 0.428 (0.252 to 0.726) | 0.435 (0.254 to 0.745) |
| 2026-12-30 13:09 | `6c4d90d8` | 13 of 13 | 47.1 (9.86 to 225) | 0.992 (0.972 to 1.01) | 143 (29.9 to 686) | 0.424 (0.248 to 0.727) | 0.431 (0.249 to 0.745) |
| 2026-12-31 02:51 | `6c4d90d8` | 13 of 13 | 47.2 (9.89 to 225) | 1 (0.989 to 1.02) | 144 (30.2 to 690) | 0.426 (0.25 to 0.724) | 0.432 (0.252 to 0.743) |
| 2027-01-01 02:54 | `6c4d90d8` | 13 of 13 | 46.6 (9.79 to 222) | 0.987 (0.964 to 1.01) | 143 (29.9 to 680) | 0.42 (0.244 to 0.723) | 0.427 (0.246 to 0.741) |
| 2027-01-01 03:12 | `6c4d90d8` | 13 of 13 | 46.8 (9.84 to 223) | 1.01 (0.989 to 1.02) | 143 (30 to 683) | 0.422 (0.248 to 0.72) | 0.429 (0.249 to 0.739) |
| 2027-01-02 04:50 | `6c4d90d8` | 13 of 13 | 47.3 (9.95 to 225) | 1.01 (1 to 1.02) | 144 (30.3 to 686) | 0.426 (0.25 to 0.725) | 0.433 (0.252 to 0.744) |
| 2027-01-02 08:23 | `6c4d90d8` | 13 of 13 | 47.2 (9.9 to 225) | 0.999 (0.99 to 1.01) | 144 (30.1 to 689) | 0.425 (0.25 to 0.725) | 0.432 (0.251 to 0.744) |

\* Stock Lean was built without `-DNDEBUG` in this run, which makes it slower than later.

- Slower than stock Lean in the last run: none.
- Slower than in the run before: none.
- Slower than in the best run before, against naive C: `crc32c` 1.05 (`6c4d90d8`).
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
| 2026-12-29 07:59 | 111 (27 to 458) |
| 2026-12-29 11:23 | 111 (27 to 455) |
| 2026-12-30 13:09 | 111 (27.1 to 459) |
| 2026-12-31 02:51 | 111 (26.9 to 455) |
| 2027-01-01 02:54 | 108 (27.2 to 430) |
| 2027-01-01 03:12 | 111 (26.9 to 455) |
| 2027-01-02 04:50 | 110 (27 to 449) |
| 2027-01-02 08:23 | 111 (26.9 to 457) |

No row for 2026-12-23 09:59: the checkout had changes that were not committed, so its expert C is not identified.
