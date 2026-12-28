# Scores

Made by `blind/score.py`; the rules are in [PROTOCOL.md](PROTOCOL.md). A speed is (time of the other) / (time of lean-native), as a geometric mean with its 95% interval: above 1, lean-native is faster. "All" counts a program that does not compile with stock Lean's time, and a timeout, crash or wrong answer with 10 times that.

## Wrong answers

None.

## Main result: known programs, x86-64, small input

| | frozen commit | baseline commit |
|:--|--:|--:|
| speed against stock Lean | 1.71 (1.1 to 2.65) | 1.72 (1.12 to 2.66) |
| speed against naive C | 0.502 (0.267 to 0.942) | 0.506 (0.27 to 0.947) |
| speed against expert C | 0.00254 (0.000506 to 0.0128) | 0.00256 (0.00051 to 0.0129) |
| finished | 13 of 13 | 13 of 13 |

Frozen against baseline commit, same programs: **0.992 (0.974 to 1.01)**.

## x86-64, small input, known programs

| configuration | finished | stock Lean, all | stock Lean, finished | stock Lean for the same target CPU, all | naive C, all | naive C with Lean's allocator, all | expert C, all | the same four, finished | within 2x of expert C | 99% of expert C | slower than stock Lean | own functions left to stock Lean's C |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| lean-native, frozen commit | 13 of 13 | 1.71 (1.1 to 2.65) | 1.71 (1.1 to 2.65) | 1.65 (1.07 to 2.53) | 0.502 (0.267 to 0.942) | – | 0.00254 (0.000506 to 0.0128) | 1.65 (1.07 to 2.53); 0.502 (0.267 to 0.942); –; 0.00254 (0.000506 to 0.0128) | 0 of 13 (0% to 23%) | 0 of 13 (0% to 23%) | 1 of 13 (8%), 1 unclear | 13 of 272 |
| lean-native, baseline commit | 13 of 13 | 1.72 (1.12 to 2.66) | 1.72 (1.12 to 2.66) | 1.66 (1.09 to 2.54) | 0.506 (0.27 to 0.947) | – | 0.00256 (0.00051 to 0.0129) | 1.66 (1.09 to 2.54); 0.506 (0.27 to 0.947); –; 0.00256 (0.00051 to 0.0129) | 0 of 13 (0% to 23%) | 0 of 13 (0% to 23%) | 0 of 13 (0%) | 13 of 272 |
| lean-native hybrid, LLVM + proved machine code | 13 of 13 | 1.32 (0.794 to 2.19) | 1.32 (0.794 to 2.19) | 1.27 (0.761 to 2.13) | 0.387 (0.137 to 1.09) | – | 0.00196 (0.000329 to 0.0117) | 1.27 (0.761 to 2.13); 0.387 (0.137 to 1.09); –; 0.00196 (0.000329 to 0.0117) | 0 of 13 (0% to 23%) | 0 of 13 (0% to 23%) | 1 of 13 (8%) | 13 of 272 |
| lean-native, LLVM + specialised kernels | 13 of 13 | 550 (127 to 2.38e+03) | 550 (127 to 2.38e+03) | 550 (127 to 2.38e+03) | 161 (38.2 to 681) | – | 0.818 (0.638 to 1.05) | 550 (127 to 2.38e+03); 161 (38.2 to 681); –; 0.818 (0.638 to 1.05) | 12 of 13 (67% to 99%) | 4 of 13 (13% to 58%) | 0 of 13 (0%) | 33 of 311 |

- lean-native, frozen commit, slower than stock Lean: crc32c 1.11x (unclear)
- lean-native hybrid, LLVM + proved machine code, slower than stock Lean: matmul 1.18x

Over the 13 programs that finish in every configuration, against stock Lean: lean-native, frozen commit 1.71 (1.1 to 2.65), lean-native, baseline commit 1.72 (1.12 to 2.66), lean-native hybrid, LLVM + proved machine code 1.32 (0.794 to 2.19), lean-native, LLVM + specialised kernels 550 (127 to 2.38e+03).

## x86-64, small input: all times in ms

| program | naive C | expert C | stock Lean | stock Lean, generic CPU | lean-native, frozen commit | lean-native, baseline commit | lean-native hybrid, LLVM + proved machine code | lean-native, LLVM + specialised kernels |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 10.83 | 0.0001023 | 10.94 | 10.93 | 10.85 | 10.84 | 11.34 | 0.000146 |
| walsh_hadamard | 0.1578 | 0.0002383 | 6.105 | 5.719 | 3.667 | 3.669 | 5.528 | 0.0008494 |
| max_subarray | 2.245 | 0.0002123 | 6.402 | 5.35 | 5.346 | 5.346 | 5.346 | 0.0003383 |
| pipeline | 2.615 | 0.0605 | 7.717 | 7.639 | 7.303 | 7.339 | 7.941 | 0.05767 |
| chacha20 | 1.748 | 0.1009 | 9.865 | 9.409 | 5.785 | 5.788 | 7.252 | 0.1062 |
| matmul | 0.6112 | 0.02082 | 4.942 | 4.929 | 1.398 | 1.401 | 5.815 | 0.02715 |
| life | 1.016 | 0.01054 | 6.149 | 5.932 | 2.486 | 2.486 | 5.204 | 0.006552 |
| histogram | 0.4722 | 0.01045 | 10.36 | 9.465 | 1.022 | 1.025 | 10.39 | 0.009813 |
| compaction | 3.609 | 0.09034 | 4.868 | 4.879 | 4.836 | 4.806 | 0.231 | 0.1017 |
| lower_bound | 1.575 | 0.007677 | 6.227 | 5.974 | 1.702 | 1.702 | 6.002 | 0.009415 |
| crc32c | 1.518 | 0.0125 | 4.882 | 4.876 | 5.424 | 4.863 | 4.865 | 0.01328 |
| nqueens | 11.2 | 0.1863 | 12.78 | 12.58 | 12.45 | 12.44 | 12.58 | 0.3002 |
| expr_trees | 53.12 | 0.3297 | 11.46 | 11.51 | 11.71 | 11.74 | 11.7 | 0.3072 |

## x86-64, large input, known programs

| configuration | finished | stock Lean, all | stock Lean, finished | stock Lean for the same target CPU, all | naive C, all | naive C with Lean's allocator, all | expert C, all | the same four, finished | within 2x of expert C | 99% of expert C | slower than stock Lean | own functions left to stock Lean's C |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| lean-native, frozen commit | 13 of 13 | 1.65 (1.1 to 2.47) | 1.65 (1.1 to 2.47) | 1.59 (1.07 to 2.37) | 0.499 (0.268 to 0.929) | – | 0.00116 (0.000101 to 0.0132) | 1.59 (1.07 to 2.37); 0.499 (0.268 to 0.929); –; 0.00116 (0.000101 to 0.0132) | 0 of 13 (0% to 23%) | 0 of 13 (0% to 23%) | 1 of 13 (8%), 1 unclear | 13 of 272 |
| lean-native, baseline commit | 13 of 13 | 1.68 (1.11 to 2.53) | 1.68 (1.11 to 2.53) | 1.62 (1.08 to 2.42) | 0.507 (0.274 to 0.938) | – | 0.00118 (0.000103 to 0.0135) | 1.62 (1.08 to 2.42); 0.507 (0.274 to 0.938); –; 0.00118 (0.000103 to 0.0135) | 0 of 13 (0% to 23%) | 0 of 13 (0% to 23%) | 0 of 13 (0%) | 13 of 272 |
| lean-native hybrid, LLVM + proved machine code | 13 of 13 | 1.25 (0.849 to 1.83) | 1.25 (0.849 to 1.83) | 1.2 (0.815 to 1.77) | 0.377 (0.149 to 0.952) | – | 0.000874 (6.7e-05 to 0.0114) | 1.2 (0.815 to 1.77); 0.377 (0.149 to 0.952); –; 0.000874 (6.7e-05 to 0.0114) | 0 of 13 (0% to 23%) | 0 of 13 (0% to 23%) | 1 of 13 (8%) | 13 of 272 |
| lean-native, LLVM + specialised kernels | 13 of 13 | 1.03e+03 (102 to 1.05e+04) | 1.03e+03 (102 to 1.05e+04) | 1.03e+03 (102 to 1.05e+04) | 313 (36.1 to 2.71e+03) | – | 0.726 (0.586 to 0.899) | 1.03e+03 (102 to 1.05e+04); 313 (36.1 to 2.71e+03); –; 0.726 (0.586 to 0.899) | 11 of 13 (58% to 96%), 1 unclear | 3 of 13 (8% to 50%), 1 unclear | 0 of 13 (0%) | 33 of 311 |

- lean-native, frozen commit, slower than stock Lean: crc32c 1.11x (unclear)
- lean-native hybrid, LLVM + proved machine code, slower than stock Lean: matmul 1.18x

Over the 13 programs that finish in every configuration, against stock Lean: lean-native, frozen commit 1.65 (1.1 to 2.47), lean-native, baseline commit 1.68 (1.11 to 2.53), lean-native hybrid, LLVM + proved machine code 1.25 (0.849 to 1.83), lean-native, LLVM + specialised kernels 1.03e+03 (102 to 1.05e+04).

## x86-64, large input: all times in ms

| program | naive C | expert C | stock Lean | stock Lean, generic CPU | lean-native, frozen commit | lean-native, baseline commit | lean-native hybrid, LLVM + proved machine code | lean-native, LLVM + specialised kernels |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 1080 | 0.0002863 | 1089 | 1090 | 1080 | 1080 | 1132 | 0.00082 |
| walsh_hadamard | 37.97 | 0.005533 | 1516 | 1420 | 965.7 | 969.4 | 1375 | 0.01036 |
| max_subarray | 320 | 0.001918 | 913.4 | 766.3 | 765.8 | 766.2 | 765.7 | 0.003817 |
| pipeline | 132.6 | 5.937 | 335.1 | 328.3 | 314.6 | 313.8 | 339.9 | 5.897 |
| chacha20 | 113.3 | 6.751 | 635.6 | 605.4 | 372.7 | 370.4 | 469.1 | 6.774 |
| matmul | 215.2 | 3.509 | 1060 | 1079 | 380.5 | 382 | 1248 | 4.081 |
| life | 146.3 | 0.1971 | 891.7 | 859.2 | 360 | 359.8 | 750.4 | 0.1708 |
| histogram | 30.56 | 0.4828 | 670.1 | 612.5 | 83.64 | 75.71 | 670.7 | 0.617 |
| compaction | 611 | 42.96 | 857.9 | 854.9 | 853.8 | 847 | 86.17 | 57.73 |
| lower_bound | 99.35 | 0.1236 | 399.7 | 387.2 | 102.5 | 102.5 | 386 | 0.1317 |
| crc32c | 197.4 | 3.044 | 627.7 | 627.3 | 694.5 | 623.7 | 620.1 | 3.423 |
| nqueens | 411.1 | 6.775 | 445.6 | 439.9 | 438.2 | 438.1 | 441.6 | 9.469 |
| expr_trees | 4122 | 48.18 | 1103 | 1099 | 1126 | 1142 | 1134 | 101 |

## ARM64, small input, known programs

| configuration | finished | stock Lean, all | stock Lean, finished | stock Lean for the same target CPU, all | naive C, all | naive C with Lean's allocator, all | expert C, all | the same four, finished | within 2x of expert C | 99% of expert C | slower than stock Lean | own functions left to stock Lean's C |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| lean-native, frozen commit | 13 of 13 | 1.64 (1.04 to 2.57) | 1.64 (1.04 to 2.57) | 1.63 (1.04 to 2.55) | 0.549 (0.304 to 0.991) | – | 0.00362 (0.000724 to 0.0181) | 1.63 (1.04 to 2.55); 0.549 (0.304 to 0.991); –; 0.00362 (0.000724 to 0.0181) | 0 of 13 (0% to 23%) | 0 of 13 (0% to 23%) | 0 of 13 (0%) | 13 of 272 |
| lean-native, baseline commit | 13 of 13 | 1.65 (1.05 to 2.59) | 1.65 (1.05 to 2.59) | 1.64 (1.05 to 2.57) | 0.553 (0.308 to 0.994) | – | 0.00364 (0.000727 to 0.0182) | 1.64 (1.05 to 2.57); 0.553 (0.308 to 0.994); –; 0.00364 (0.000727 to 0.0182) | 0 of 13 (0% to 23%) | 0 of 13 (0% to 23%) | 0 of 13 (0%) | 13 of 272 |
| lean-native hybrid, LLVM + proved machine code | 12 of 13 | 1.04 (0.662 to 1.63) | 1.04 (0.636 to 1.7) | 1.04 (0.66 to 1.62) | 0.348 (0.143 to 0.846) | – | 0.00229 (0.00039 to 0.0135) | 1.04 (0.634 to 1.7); 0.281 (0.122 to 0.648); –; 0.00176 (0.000279 to 0.0111) | 1 of 13 (1% to 33%) | 0 of 13 (0% to 23%) | 7 of 12 (58%) | 12 of 248 |
| lean-native, LLVM + specialised kernels | 13 of 13 | 197 (34.7 to 1.12e+03) | 197 (34.7 to 1.12e+03) | 197 (34.7 to 1.12e+03) | 66.1 (11.4 to 382) | – | 0.435 (0.254 to 0.746) | 197 (34.7 to 1.12e+03); 66.1 (11.4 to 382); –; 0.435 (0.254 to 0.746) | 7 of 13 (29% to 77%) | 0 of 13 (0% to 23%) | 1 of 13 (8%), 1 unclear | 59 of 352 |

- lean-native hybrid, LLVM + proved machine code, failures: expr_trees (does not compile)
- lean-native hybrid, LLVM + proved machine code, slower than stock Lean: matmul 2.07x, chacha20 1.82x, histogram 1.15x, walsh_hadamard 1.13x, max_subarray 1.11x, nqueens 1.10x, lower_bound 1.07x
- lean-native, LLVM + specialised kernels, slower than stock Lean: compaction 1.05x (unclear)

Over the 12 programs that finish in every configuration, against stock Lean: lean-native, frozen commit 1.71 (1.05 to 2.77), lean-native, baseline commit 1.72 (1.06 to 2.8), lean-native hybrid, LLVM + proved machine code 1.04 (0.636 to 1.7), lean-native, LLVM + specialised kernels 240 (37.9 to 1.52e+03).

## ARM64, small input: all times in ms

| program | naive C | expert C | stock Lean | stock Lean, generic CPU | lean-native, frozen commit | lean-native, baseline commit | lean-native hybrid, LLVM + proved machine code | lean-native, LLVM + specialised kernels |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 9.173 | 0.0001959 | 16.3 | 15.89 | 15.62 | 15.61 | 15.75 | 0.0004819 |
| walsh_hadamard | 0.7115 | 0.0006015 | 4.989 | 4.949 | 2.087 | 2.082 | 5.651 | 0.001251 |
| max_subarray | 4.148 | 0.000431 | 7.237 | 7.184 | 7.136 | 7.182 | 8.032 | 0.0009236 |
| pipeline | 2.131 | 0.1684 | 8.464 | 8.477 | 7.561 | 7.623 | 8.887 | 0.2311 |
| chacha20 | 1.112 | 0.2191 | 10.11 | 10.53 | 7.323 | 7.484 | 18.35 | 0.2918 |
| matmul | 0.4115 | 0.04123 | 4.819 | 4.717 | 2.548 | 2.305 | 9.998 | 0.1189 |
| life | 1.129 | 0.008314 | 5.869 | 5.864 | 2.638 | 2.634 | 6.046 | 0.00854 |
| histogram | 2.205 | 0.01559 | 11.2 | 10.99 | 0.8218 | 0.8202 | 12.91 | 0.01767 |
| compaction | 2.53 | 0.21 | 4.127 | 4.143 | 4.144 | 4.131 | 0.3794 | 4.343 |
| lower_bound | 2.197 | 0.007026 | 7.919 | 7.741 | 2.777 | 2.774 | 8.482 | 0.01398 |
| crc32c | 1.893 | 0.009455 | 6.851 | 6.845 | 6.797 | 6.796 | 6.84 | 0.09473 |
| nqueens | 10.17 | 0.1848 | 12.95 | 13.29 | 13.53 | 13.37 | 14.24 | 0.3233 |
| expr_trees | 47.75 | 0.5741 | 10.74 | 10.64 | 10.79 | 10.8 | does not compile | 0.5861 |

## ARM64, large input, known programs

| configuration | finished | stock Lean, all | stock Lean, finished | stock Lean for the same target CPU, all | naive C, all | naive C with Lean's allocator, all | expert C, all | the same four, finished | within 2x of expert C | 99% of expert C | slower than stock Lean | own functions left to stock Lean's C |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| lean-native, frozen commit | 13 of 13 | 1.62 (1.04 to 2.55) | 1.62 (1.04 to 2.55) | 1.62 (1.04 to 2.53) | 0.588 (0.34 to 1.01) | – | 0.00172 (0.000159 to 0.0187) | 1.62 (1.04 to 2.53); 0.588 (0.34 to 1.01); –; 0.00172 (0.000159 to 0.0187) | 0 of 13 (0% to 23%) | 0 of 13 (0% to 23%) | 0 of 13 (0%) | 13 of 272 |
| lean-native, baseline commit | 13 of 13 | 1.63 (1.04 to 2.56) | 1.63 (1.04 to 2.56) | 1.63 (1.04 to 2.54) | 0.591 (0.342 to 1.02) | – | 0.00173 (0.00016 to 0.0188) | 1.63 (1.04 to 2.54); 0.591 (0.342 to 1.02); –; 0.00173 (0.00016 to 0.0188) | 0 of 13 (0% to 23%) | 0 of 13 (0% to 23%) | 0 of 13 (0%) | 13 of 272 |
| lean-native hybrid, LLVM + proved machine code | 12 of 13 | 1.01 (0.681 to 1.5) | 1.01 (0.656 to 1.56) | 1.01 (0.678 to 1.5) | 0.366 (0.167 to 0.801) | – | 0.00107 (8.95e-05 to 0.0129) | 1.01 (0.653 to 1.56); 0.298 (0.147 to 0.606); –; 0.000771 (5.66e-05 to 0.0105) | 0 of 13 (0% to 23%) | 0 of 13 (0% to 23%) | 7 of 12 (58%) | 12 of 248 |
| lean-native, LLVM + specialised kernels | 13 of 13 | 426 (40.1 to 4.52e+03) | 426 (40.1 to 4.52e+03) | 426 (40.1 to 4.52e+03) | 154 (15 to 1.58e+03) | – | 0.452 (0.279 to 0.733) | 426 (40.1 to 4.52e+03); 154 (15 to 1.58e+03); –; 0.452 (0.279 to 0.733) | 8 of 13 (36% to 82%) | 0 of 13 (0% to 23%) | 1 of 13 (8%), 1 unclear | 59 of 352 |

- lean-native hybrid, LLVM + proved machine code, failures: expr_trees (does not compile)
- lean-native hybrid, LLVM + proved machine code, slower than stock Lean: matmul 2.08x, chacha20 1.82x, histogram 1.16x, walsh_hadamard 1.12x, max_subarray 1.11x, lower_bound 1.09x, nqueens 1.09x
- lean-native, LLVM + specialised kernels, slower than stock Lean: compaction 1.05x (unclear)

Over the 12 programs that finish in every configuration, against stock Lean: lean-native, frozen commit 1.69 (1.04 to 2.75), lean-native, baseline commit 1.7 (1.05 to 2.76), lean-native hybrid, LLVM + proved machine code 1.01 (0.656 to 1.56), lean-native, LLVM + specialised kernels 565 (46.1 to 6.91e+03).

## ARM64, large input: all times in ms

| program | naive C | expert C | stock Lean | stock Lean, generic CPU | lean-native, frozen commit | lean-native, baseline commit | lean-native hybrid, LLVM + proved machine code | lean-native, LLVM + specialised kernels |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| divisor_sum | 916.4 | 0.0004417 | 1629 | 1586 | 1560 | 1559 | 1571 | 0.003278 |
| walsh_hadamard | 181 | 0.01567 | 1257 | 1242 | 532.7 | 530.3 | 1409 | 0.02468 |
| max_subarray | 595.7 | 0.004671 | 1043 | 1040 | 1040 | 1039 | 1153 | 0.01077 |
| pipeline | 95.66 | 9.187 | 376.2 | 375.7 | 340.1 | 341.2 | 392.6 | 11.28 |
| chacha20 | 70.96 | 14.03 | 645.1 | 673.6 | 467.2 | 479.2 | 1175 | 18.96 |
| matmul | 239.7 | 7.766 | 1035 | 1007 | 547.1 | 505.8 | 2156 | 20.5 |
| life | 174.3 | 0.3738 | 862.5 | 861.1 | 420.5 | 420.6 | 886.9 | 0.5726 |
| histogram | 140.6 | 0.9968 | 716.6 | 705.2 | 52.36 | 52.35 | 832.5 | 1.127 |
| compaction | 418.3 | 45.61 | 720.7 | 722.7 | 721.1 | 721.5 | 93.75 | 757.4 |
| lower_bound | 138.6 | 0.1084 | 497.3 | 488.6 | 175.8 | 175.8 | 542.1 | 0.1556 |
| crc32c | 241.7 | 4.152 | 876.7 | 876.1 | 870 | 870 | 875.5 | 13.87 |
| nqueens | 369.8 | 7.348 | 458.6 | 464.9 | 472.6 | 469.7 | 498.2 | 11.28 |
| expr_trees | 3134 | 41.88 | 737.3 | 741.4 | 742.5 | 741.3 | does not compile | 51.09 |

## The machines compared

Each row over the programs that this configuration finishes on both machines.

| input | programs | configuration | number | x86-64, against stock Lean | x86-64, against naive C | ARM64, against stock Lean | ARM64, against naive C |
|:--|:--|:--|--:|--:|--:|--:|--:|
| small | known programs | lean-native, frozen commit | 13 | 1.71 (1.1 to 2.65) | 0.502 (0.267 to 0.942) | 1.64 (1.04 to 2.57) | 0.549 (0.304 to 0.991) |
| small | known programs | lean-native, baseline commit | 13 | 1.72 (1.12 to 2.66) | 0.506 (0.27 to 0.947) | 1.65 (1.05 to 2.59) | 0.553 (0.308 to 0.994) |
| small | known programs | lean-native hybrid, LLVM + proved machine code | 12 | 1.35 (0.777 to 2.36) | 0.315 (0.113 to 0.88) | 1.04 (0.636 to 1.7) | 0.281 (0.122 to 0.648) |
| small | known programs | lean-native, LLVM + specialised kernels | 13 | 550 (127 to 2.38e+03) | 161 (38.2 to 681) | 197 (34.7 to 1.12e+03) | 66.1 (11.4 to 382) |
| large | known programs | lean-native, frozen commit | 13 | 1.65 (1.1 to 2.47) | 0.499 (0.268 to 0.929) | 1.62 (1.04 to 2.55) | 0.588 (0.34 to 1.01) |
| large | known programs | lean-native, baseline commit | 13 | 1.68 (1.11 to 2.53) | 0.507 (0.274 to 0.938) | 1.63 (1.04 to 2.56) | 0.591 (0.342 to 1.02) |
| large | known programs | lean-native hybrid, LLVM + proved machine code | 12 | 1.27 (0.837 to 1.93) | 0.312 (0.126 to 0.776) | 1.01 (0.656 to 1.56) | 0.298 (0.147 to 0.606) |
| large | known programs | lean-native, LLVM + specialised kernels | 13 | 1.03e+03 (102 to 1.05e+04) | 313 (36.1 to 2.71e+03) | 426 (40.1 to 4.52e+03) | 154 (15 to 1.58e+03) |
