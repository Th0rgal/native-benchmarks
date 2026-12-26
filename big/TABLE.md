
## 1000 elements

| program | variant | ns per element, median | lowest | cycles per element | instructions per 16 | time against plan step 7 |
|---|---|---|---|---|---|---|
| compaction | plan step 6 | 0.9582 | 0.9563 | - | - | 1.76 |
| compaction | plan step 7 | 0.5440 | 0.5431 | - | - | 1.00 |
| compaction | C on slots neon | 0.3965 | 0.3855 | - | - | 0.73 |
| compaction | C on slots sve | 0.4049 | 0.3916 | - | - | 0.74 |
| compaction | C on slots native | 0.3898 | 0.3834 | - | - | 0.72 |
| compaction | by hand on slots neon | 0.5020 | 0.5012 | - | - | 0.92 |
| compaction | by hand on slots sve | 0.2016 | 0.2010 | - | - | 0.37 |
| compaction | by hand on slots native | 0.5016 | 0.5011 | - | - | 0.92 |
| compaction | C on own width neon | 0.3898 | 0.3841 | - | - | 0.72 |
| compaction | C on own width sve | 0.3905 | 0.3846 | - | - | 0.72 |
| compaction | C on own width native | 0.3951 | 0.3875 | - | - | 0.73 |
| compaction | by hand on own width sve | 0.1131 | 0.1127 | - | - | 0.21 |
| pipeline | plan step 6 | 1.3665 | 1.3637 | - | - | 3.77 |
| pipeline | plan step 7 | 0.3627 | 0.3623 | - | - | 1.00 |
| pipeline | C on slots neon | 0.2465 | 0.2415 | - | - | 0.68 |
| pipeline | C on slots sve | 0.2850 | 0.2763 | - | - | 0.79 |
| pipeline | C on slots native | 0.2476 | 0.2439 | - | - | 0.68 |
| pipeline | by hand on slots neon | 0.1468 | 0.1439 | - | - | 0.40 |
| pipeline | by hand on slots sve | 0.1491 | 0.1454 | - | - | 0.41 |
| pipeline | by hand on slots native | 0.1470 | 0.1439 | - | - | 0.41 |
| pipeline | C on own width neon | 0.1255 | 0.1231 | - | - | 0.35 |
| pipeline | C on own width sve | 0.2474 | 0.2406 | - | - | 0.68 |
| pipeline | C on own width native | 0.1255 | 0.1221 | - | - | 0.35 |
| pipeline | by hand on own width neon | 0.1013 | 0.0995 | - | - | 0.28 |
| pipeline | by hand on own width sve | 0.1037 | 0.1015 | - | - | 0.29 |
| pipeline | by hand on own width native | 0.1025 | 0.0994 | - | - | 0.28 |
| max | plan step 6 | 0.9931 | 0.9917 | - | - | 4.48 |
| max | plan step 7 | 0.2216 | 0.2213 | - | - | 1.00 |
| max | C on slots neon | 0.0617 | 0.0615 | - | - | 0.28 |
| max | C on slots sve | 0.2429 | 0.2425 | - | - | 1.10 |
| max | C on slots native | 0.0616 | 0.0614 | - | - | 0.28 |
| max | by hand on slots neon | 0.0620 | 0.0615 | - | - | 0.28 |
| max | by hand on slots sve | 0.0531 | 0.0527 | - | - | 0.24 |
| max | by hand on slots native | 0.0623 | 0.0614 | - | - | 0.28 |
| max | C on own width neon | 0.0478 | 0.0476 | - | - | 0.22 |
| max | C on own width sve | 0.0482 | 0.0481 | - | - | 0.22 |
| max | C on own width native | 0.0467 | 0.0465 | - | - | 0.21 |
| max | by hand on own width neon | 0.0338 | 0.0336 | - | - | 0.15 |
| max | by hand on own width sve | 0.0325 | 0.0321 | - | - | 0.15 |
| max | by hand on own width native | 0.0341 | 0.0337 | - | - | 0.15 |
| sum | plan step 6 | 0.4720 | 0.4714 | - | - | 6.17 |
| sum | plan step 7 | 0.0765 | 0.0763 | - | - | 1.00 |
| sum | C on slots neon | 0.1247 | 0.1244 | - | - | 1.63 |
| sum | C on slots sve | 0.1192 | 0.1188 | - | - | 1.56 |
| sum | C on slots native | 0.1248 | 0.1245 | - | - | 1.63 |
| sum | by hand on slots neon | 0.0500 | 0.0498 | - | - | 0.65 |
| sum | by hand on slots sve | 0.0516 | 0.0510 | - | - | 0.67 |
| sum | by hand on slots native | 0.0509 | 0.0506 | - | - | 0.67 |
| sum | C on own width neon | 0.0582 | 0.0580 | - | - | 0.76 |
| sum | C on own width sve | 0.1096 | 0.1093 | - | - | 1.43 |
| sum | C on own width native | 0.0582 | 0.0581 | - | - | 0.76 |
| sum | by hand on own width neon | 0.0344 | 0.0343 | - | - | 0.45 |
| sum | by hand on own width sve | 0.0350 | 0.0349 | - | - | 0.46 |
| sum | by hand on own width native | 0.0343 | 0.0343 | - | - | 0.45 |
| xor | plan step 6 | 0.4721 | 0.4715 | - | - | 7.33 |
| xor | plan step 7 | 0.0644 | 0.0642 | - | - | 1.00 |
| xor | C on slots neon | 0.0615 | 0.0613 | - | - | 0.95 |
| xor | C on slots sve | 0.1196 | 0.1191 | - | - | 1.86 |
| xor | C on slots native | 0.0616 | 0.0614 | - | - | 0.96 |
| xor | by hand on slots neon | 0.0511 | 0.0505 | - | - | 0.79 |
| xor | by hand on slots sve | 0.0520 | 0.0518 | - | - | 0.81 |
| xor | by hand on slots native | 0.0513 | 0.0510 | - | - | 0.80 |
| xor | C on own width neon | 0.0481 | 0.0481 | - | - | 0.75 |
| xor | C on own width sve | 0.0482 | 0.0481 | - | - | 0.75 |
| xor | C on own width native | 0.0482 | 0.0481 | - | - | 0.75 |
| xor | by hand on own width neon | 0.0326 | 0.0325 | - | - | 0.51 |
| xor | by hand on own width sve | 0.0328 | 0.0326 | - | - | 0.51 |
| xor | by hand on own width native | 0.0330 | 0.0326 | - | - | 0.51 |
| map | plan step 6 | 0.5010 | 0.4998 | - | - | 5.69 |
| map | plan step 7 | 0.0881 | 0.0879 | - | - | 1.00 |
| map | C on slots neon | 0.1066 | 0.1057 | - | - | 1.21 |
| map | C on slots sve | 0.1067 | 0.1061 | - | - | 1.21 |
| map | C on slots native | 0.1072 | 0.1068 | - | - | 1.22 |
| map | by hand on slots neon | 0.0729 | 0.0725 | - | - | 0.83 |
| map | by hand on slots sve | 0.0722 | 0.0718 | - | - | 0.82 |
| map | by hand on slots native | 0.0720 | 0.0718 | - | - | 0.82 |
| map | C on own width neon | 0.0379 | 0.0377 | - | - | 0.43 |
| map | C on own width sve | 0.0400 | 0.0398 | - | - | 0.45 |
| map | C on own width native | 0.0371 | 0.0370 | - | - | 0.42 |
| map | by hand on own width neon | 0.0357 | 0.0357 | - | - | 0.41 |
| map | by hand on own width sve | 0.0357 | 0.0357 | - | - | 0.41 |
| map | by hand on own width native | 0.0354 | 0.0353 | - | - | 0.40 |
| bytes | plan step 6 | 0.4723 | 0.4716 | - | - | 6.17 |
| bytes | plan step 7 | 0.0765 | 0.0763 | - | - | 1.00 |
| bytes | C on slots neon | 0.0615 | 0.0613 | - | - | 0.80 |
| bytes | C on slots sve | 0.1275 | 0.1273 | - | - | 1.67 |
| bytes | C on slots native | 0.0617 | 0.0614 | - | - | 0.81 |
| bytes | by hand on slots neon | 0.0503 | 0.0501 | - | - | 0.66 |
| bytes | by hand on slots sve | 0.0509 | 0.0508 | - | - | 0.67 |
| bytes | by hand on slots native | 0.0502 | 0.0501 | - | - | 0.66 |
| bytes | C on own width neon | 0.0227 | 0.0225 | - | - | 0.30 |
| bytes | C on own width sve | 0.0477 | 0.0476 | - | - | 0.62 |
| bytes | C on own width native | 0.0225 | 0.0224 | - | - | 0.29 |
| bytes | by hand on own width neon | 0.0149 | 0.0147 | - | - | 0.19 |
| bytes | by hand on own width sve | 0.0145 | 0.0143 | - | - | 0.19 |
| bytes | by hand on own width native | 0.0149 | 0.0147 | - | - | 0.19 |
| squares | plan step 6 | 0.3925 | 0.3910 | - | - | 1.20 |
| squares | plan step 7 | 0.3282 | 0.3279 | - | - | 1.00 |
| squares | C on slots neon | 0.2523 | 0.2385 | - | - | 0.77 |
| squares | C on slots sve | 0.1332 | 0.1328 | - | - | 0.41 |
| squares | C on slots native | 0.2391 | 0.2381 | - | - | 0.73 |
| squares | C on own width neon | 0.0676 | 0.0675 | - | - | 0.21 |
| squares | C on own width sve | 0.1275 | 0.1274 | - | - | 0.39 |
| squares | C on own width native | 0.0676 | 0.0675 | - | - | 0.21 |
| tenths | plan step 6 | 0.5443 | 0.5434 | - | - | 1.64 |
| tenths | plan step 7 | 0.3313 | 0.3310 | - | - | 1.00 |
| tenths | C on slots neon | 0.2613 | 0.2610 | - | - | 0.79 |
| tenths | C on slots sve | 0.1360 | 0.1356 | - | - | 0.41 |
| tenths | C on slots native | 0.2622 | 0.2616 | - | - | 0.79 |
| tenths | C on own width neon | 0.0841 | 0.0840 | - | - | 0.25 |
| tenths | C on own width sve | 0.1202 | 0.1199 | - | - | 0.36 |
| tenths | C on own width native | 0.0850 | 0.0848 | - | - | 0.26 |
| thirds | plan step 6 | 0.7777 | 0.7769 | - | - | 2.19 |
| thirds | plan step 7 | 0.3557 | 0.3552 | - | - | 1.00 |
| thirds | C on slots neon | 0.2144 | 0.2142 | - | - | 0.60 |
| thirds | C on slots sve | 0.1656 | 0.1654 | - | - | 0.47 |
| thirds | C on slots native | 0.2139 | 0.2135 | - | - | 0.60 |
| thirds | C on own width neon | 0.0707 | 0.0706 | - | - | 0.20 |
| thirds | C on own width sve | 0.1463 | 0.1460 | - | - | 0.41 |
| thirds | C on own width native | 0.0707 | 0.0706 | - | - | 0.20 |
| odd | plan step 6 | 0.8332 | 0.8326 | - | - | 1.49 |
| odd | plan step 7 | 0.5593 | 0.5587 | - | - | 1.00 |
| odd | plan step 7 without SVE | 0.5664 | 0.5658 | - | - | 1.01 |
| odd | C on slots neon | 0.4730 | 0.4352 | - | - | 0.85 |
| odd | C on slots sve | 0.4869 | 0.4251 | - | - | 0.87 |
| odd | C on slots native | 0.4802 | 0.4389 | - | - | 0.86 |
| odd | C on own width neon | 0.4828 | 0.4412 | - | - | 0.86 |
| odd | C on own width sve | 0.4648 | 0.4397 | - | - | 0.83 |
| odd | C on own width native | 0.4793 | 0.4278 | - | - | 0.86 |

## 4096 elements

| program | variant | ns per element, median | lowest | cycles per element | instructions per 16 | time against plan step 7 |
|---|---|---|---|---|---|---|
| compaction | plan step 6 | 0.9496 | 0.9482 | - | - | 1.74 |
| compaction | plan step 7 | 0.5450 | 0.5444 | - | - | 1.00 |
| compaction | C on slots neon | 0.4150 | 0.4106 | - | - | 0.76 |
| compaction | C on slots sve | 0.4237 | 0.4194 | - | - | 0.78 |
| compaction | C on slots native | 0.4110 | 0.4089 | - | - | 0.75 |
| compaction | by hand on slots neon | 0.5125 | 0.5120 | - | - | 0.94 |
| compaction | by hand on slots sve | 0.2017 | 0.2009 | - | - | 0.37 |
| compaction | by hand on slots native | 0.5125 | 0.5118 | - | - | 0.94 |
| compaction | C on own width neon | 0.4108 | 0.4082 | - | - | 0.75 |
| compaction | C on own width sve | 0.4127 | 0.4105 | - | - | 0.76 |
| compaction | C on own width native | 0.4135 | 0.4092 | - | - | 0.76 |
| compaction | by hand on own width sve | 0.1107 | 0.1103 | - | - | 0.20 |
| pipeline | plan step 6 | 1.3620 | 1.3537 | - | - | 3.86 |
| pipeline | plan step 7 | 0.3524 | 0.3515 | - | - | 1.00 |
| pipeline | C on slots neon | 0.2403 | 0.2387 | - | - | 0.68 |
| pipeline | C on slots sve | 0.2813 | 0.2759 | - | - | 0.80 |
| pipeline | C on slots native | 0.2452 | 0.2392 | - | - | 0.70 |
| pipeline | by hand on slots neon | 0.1442 | 0.1415 | - | - | 0.41 |
| pipeline | by hand on slots sve | 0.1458 | 0.1425 | - | - | 0.41 |
| pipeline | by hand on slots native | 0.1449 | 0.1415 | - | - | 0.41 |
| pipeline | C on own width neon | 0.1248 | 0.1213 | - | - | 0.35 |
| pipeline | C on own width sve | 0.2454 | 0.2380 | - | - | 0.70 |
| pipeline | C on own width native | 0.1253 | 0.1219 | - | - | 0.36 |
| pipeline | by hand on own width neon | 0.0986 | 0.0974 | - | - | 0.28 |
| pipeline | by hand on own width sve | 0.1004 | 0.0985 | - | - | 0.28 |
| pipeline | by hand on own width native | 0.0998 | 0.0978 | - | - | 0.28 |
| max | plan step 6 | 1.0198 | 1.0191 | - | - | 4.67 |
| max | plan step 7 | 0.2185 | 0.2182 | - | - | 1.00 |
| max | C on slots neon | 0.0645 | 0.0643 | - | - | 0.30 |
| max | C on slots sve | 0.2535 | 0.2533 | - | - | 1.16 |
| max | C on slots native | 0.0644 | 0.0642 | - | - | 0.29 |
| max | by hand on slots neon | 0.0582 | 0.0573 | - | - | 0.27 |
| max | by hand on slots sve | 0.0492 | 0.0490 | - | - | 0.23 |
| max | by hand on slots native | 0.0596 | 0.0587 | - | - | 0.27 |
| max | C on own width neon | 0.0599 | 0.0598 | - | - | 0.27 |
| max | C on own width sve | 0.0599 | 0.0599 | - | - | 0.27 |
| max | C on own width native | 0.0598 | 0.0598 | - | - | 0.27 |
| max | by hand on own width neon | 0.0316 | 0.0315 | - | - | 0.14 |
| max | by hand on own width sve | 0.0317 | 0.0315 | - | - | 0.15 |
| max | by hand on own width native | 0.0319 | 0.0316 | - | - | 0.15 |
| sum | plan step 6 | 0.5037 | 0.5032 | - | - | 6.88 |
| sum | plan step 7 | 0.0732 | 0.0730 | - | - | 1.00 |
| sum | C on slots neon | 0.1300 | 0.1274 | - | - | 1.78 |
| sum | C on slots sve | 0.1265 | 0.1261 | - | - | 1.73 |
| sum | C on slots native | 0.1282 | 0.1274 | - | - | 1.75 |
| sum | by hand on slots neon | 0.0489 | 0.0482 | - | - | 0.67 |
| sum | by hand on slots sve | 0.0490 | 0.0486 | - | - | 0.67 |
| sum | by hand on slots native | 0.0492 | 0.0489 | - | - | 0.67 |
| sum | C on own width neon | 0.0640 | 0.0631 | - | - | 0.87 |
| sum | C on own width sve | 0.1242 | 0.1240 | - | - | 1.70 |
| sum | C on own width native | 0.0631 | 0.0630 | - | - | 0.86 |
| sum | by hand on own width neon | 0.0364 | 0.0364 | - | - | 0.50 |
| sum | by hand on own width sve | 0.0365 | 0.0364 | - | - | 0.50 |
| sum | by hand on own width native | 0.0365 | 0.0364 | - | - | 0.50 |
| xor | plan step 6 | 0.5043 | 0.5033 | - | - | 7.89 |
| xor | plan step 7 | 0.0639 | 0.0637 | - | - | 1.00 |
| xor | C on slots neon | 0.0657 | 0.0646 | - | - | 1.03 |
| xor | C on slots sve | 0.1275 | 0.1262 | - | - | 2.00 |
| xor | C on slots native | 0.0653 | 0.0645 | - | - | 1.02 |
| xor | by hand on slots neon | 0.0492 | 0.0484 | - | - | 0.77 |
| xor | by hand on slots sve | 0.0494 | 0.0489 | - | - | 0.77 |
| xor | by hand on slots native | 0.0491 | 0.0489 | - | - | 0.77 |
| xor | C on own width neon | 0.0602 | 0.0598 | - | - | 0.94 |
| xor | C on own width sve | 0.0598 | 0.0597 | - | - | 0.94 |
| xor | C on own width native | 0.0602 | 0.0601 | - | - | 0.94 |
| xor | by hand on own width neon | 0.0317 | 0.0314 | - | - | 0.50 |
| xor | by hand on own width sve | 0.0321 | 0.0317 | - | - | 0.50 |
| xor | by hand on own width native | 0.0322 | 0.0319 | - | - | 0.50 |
| map | plan step 6 | 0.4935 | 0.4927 | - | - | 5.95 |
| map | plan step 7 | 0.0830 | 0.0826 | - | - | 1.00 |
| map | C on slots neon | 0.1030 | 0.1017 | - | - | 1.24 |
| map | C on slots sve | 0.1034 | 0.1023 | - | - | 1.25 |
| map | C on slots native | 0.1034 | 0.1030 | - | - | 1.25 |
| map | by hand on slots neon | 0.0743 | 0.0738 | - | - | 0.90 |
| map | by hand on slots sve | 0.0751 | 0.0745 | - | - | 0.90 |
| map | by hand on slots native | 0.0756 | 0.0750 | - | - | 0.91 |
| map | C on own width neon | 0.0366 | 0.0361 | - | - | 0.44 |
| map | C on own width sve | 0.0392 | 0.0389 | - | - | 0.47 |
| map | C on own width native | 0.0363 | 0.0361 | - | - | 0.44 |
| map | by hand on own width neon | 0.0364 | 0.0363 | - | - | 0.44 |
| map | by hand on own width sve | 0.0363 | 0.0361 | - | - | 0.44 |
| map | by hand on own width native | 0.0363 | 0.0362 | - | - | 0.44 |
| bytes | plan step 6 | 0.5043 | 0.5034 | - | - | 6.90 |
| bytes | plan step 7 | 0.0731 | 0.0729 | - | - | 1.00 |
| bytes | C on slots neon | 0.0645 | 0.0644 | - | - | 0.88 |
| bytes | C on slots sve | 0.1347 | 0.1345 | - | - | 1.84 |
| bytes | C on slots native | 0.0645 | 0.0643 | - | - | 0.88 |
| bytes | by hand on slots neon | 0.0480 | 0.0480 | - | - | 0.66 |
| bytes | by hand on slots sve | 0.0481 | 0.0480 | - | - | 0.66 |
| bytes | by hand on slots native | 0.0481 | 0.0480 | - | - | 0.66 |
| bytes | C on own width neon | 0.0193 | 0.0193 | - | - | 0.26 |
| bytes | C on own width sve | 0.0597 | 0.0596 | - | - | 0.82 |
| bytes | C on own width native | 0.0192 | 0.0192 | - | - | 0.26 |
| bytes | by hand on own width neon | 0.0094 | 0.0094 | - | - | 0.13 |
| bytes | by hand on own width sve | 0.0092 | 0.0092 | - | - | 0.13 |
| bytes | by hand on own width native | 0.0093 | 0.0092 | - | - | 0.13 |
| squares | plan step 6 | 0.3875 | 0.3866 | - | - | 1.18 |
| squares | plan step 7 | 0.3290 | 0.3286 | - | - | 1.00 |
| squares | C on slots neon | 0.2449 | 0.2436 | - | - | 0.74 |
| squares | C on slots sve | 0.1338 | 0.1336 | - | - | 0.41 |
| squares | C on slots native | 0.2342 | 0.2338 | - | - | 0.71 |
| squares | C on own width neon | 0.0709 | 0.0706 | - | - | 0.22 |
| squares | C on own width sve | 0.1348 | 0.1345 | - | - | 0.41 |
| squares | C on own width native | 0.0707 | 0.0706 | - | - | 0.21 |
| tenths | plan step 6 | 0.5381 | 0.5377 | - | - | 1.63 |
| tenths | plan step 7 | 0.3298 | 0.3295 | - | - | 1.00 |
| tenths | C on slots neon | 0.2580 | 0.2578 | - | - | 0.78 |
| tenths | C on slots sve | 0.1338 | 0.1335 | - | - | 0.41 |
| tenths | C on slots native | 0.2583 | 0.2581 | - | - | 0.78 |
| tenths | C on own width neon | 0.0837 | 0.0835 | - | - | 0.25 |
| tenths | C on own width sve | 0.1245 | 0.1244 | - | - | 0.38 |
| tenths | C on own width native | 0.0844 | 0.0842 | - | - | 0.26 |
| thirds | plan step 6 | 0.7721 | 0.7715 | - | - | 2.20 |
| thirds | plan step 7 | 0.3506 | 0.3502 | - | - | 1.00 |
| thirds | C on slots neon | 0.2133 | 0.2130 | - | - | 0.61 |
| thirds | C on slots sve | 0.1623 | 0.1620 | - | - | 0.46 |
| thirds | C on slots native | 0.2130 | 0.2106 | - | - | 0.61 |
| thirds | C on own width neon | 0.0700 | 0.0699 | - | - | 0.20 |
| thirds | C on own width sve | 0.1424 | 0.1421 | - | - | 0.41 |
| thirds | C on own width native | 0.0700 | 0.0699 | - | - | 0.20 |
| odd | plan step 6 | 0.8265 | 0.8252 | - | - | 1.51 |
| odd | plan step 7 | 0.5469 | 0.5461 | - | - | 1.00 |
| odd | plan step 7 without SVE | 0.5691 | 0.5683 | - | - | 1.04 |
| odd | C on slots neon | 0.4957 | 0.4872 | - | - | 0.91 |
| odd | C on slots sve | 0.5094 | 0.4940 | - | - | 0.93 |
| odd | C on slots native | 0.5068 | 0.4943 | - | - | 0.93 |
| odd | C on own width neon | 0.5068 | 0.4937 | - | - | 0.93 |
| odd | C on own width sve | 0.4964 | 0.4912 | - | - | 0.91 |
| odd | C on own width native | 0.4819 | 0.4793 | - | - | 0.88 |

## 100000 elements

| program | variant | ns per element, median | lowest | cycles per element | instructions per 16 | time against plan step 7 |
|---|---|---|---|---|---|---|
| compaction | plan step 6 | 0.9481 | 0.9463 | - | - | 1.74 |
| compaction | plan step 7 | 0.5463 | 0.5457 | - | - | 1.00 |
| compaction | C on slots neon | 1.5535 | 1.4577 | - | - | 2.84 |
| compaction | C on slots sve | 1.4768 | 1.3756 | - | - | 2.70 |
| compaction | C on slots native | 1.5174 | 1.4407 | - | - | 2.78 |
| compaction | by hand on slots neon | 0.5152 | 0.5142 | - | - | 0.94 |
| compaction | by hand on slots sve | 0.2015 | 0.2010 | - | - | 0.37 |
| compaction | by hand on slots native | 0.5146 | 0.5140 | - | - | 0.94 |
| compaction | C on own width neon | 1.5353 | 1.4735 | - | - | 2.81 |
| compaction | C on own width sve | 1.3806 | 1.3104 | - | - | 2.53 |
| compaction | C on own width native | 1.3702 | 1.2739 | - | - | 2.51 |
| compaction | by hand on own width sve | 0.1109 | 0.1106 | - | - | 0.20 |
| pipeline | plan step 6 | 1.3545 | 1.3507 | - | - | 3.84 |
| pipeline | plan step 7 | 0.3530 | 0.3523 | - | - | 1.00 |
| pipeline | C on slots neon | 0.2413 | 0.2391 | - | - | 0.68 |
| pipeline | C on slots sve | 0.2817 | 0.2772 | - | - | 0.80 |
| pipeline | C on slots native | 0.2441 | 0.2398 | - | - | 0.69 |
| pipeline | by hand on slots neon | 0.1450 | 0.1426 | - | - | 0.41 |
| pipeline | by hand on slots sve | 0.1466 | 0.1448 | - | - | 0.42 |
| pipeline | by hand on slots native | 0.1466 | 0.1449 | - | - | 0.42 |
| pipeline | C on own width neon | 0.1239 | 0.1218 | - | - | 0.35 |
| pipeline | C on own width sve | 0.2441 | 0.2413 | - | - | 0.69 |
| pipeline | C on own width native | 0.1244 | 0.1214 | - | - | 0.35 |
| pipeline | by hand on own width neon | 0.0995 | 0.0974 | - | - | 0.28 |
| pipeline | by hand on own width sve | 0.1003 | 0.0976 | - | - | 0.28 |
| pipeline | by hand on own width native | 0.1002 | 0.0981 | - | - | 0.28 |
| max | plan step 6 | 1.0289 | 1.0280 | - | - | 4.68 |
| max | plan step 7 | 0.2198 | 0.2195 | - | - | 1.00 |
| max | C on slots neon | 0.0816 | 0.0813 | - | - | 0.37 |
| max | C on slots sve | 0.2571 | 0.2566 | - | - | 1.17 |
| max | C on slots native | 0.0814 | 0.0812 | - | - | 0.37 |
| max | by hand on slots neon | 0.0826 | 0.0810 | - | - | 0.38 |
| max | by hand on slots sve | 0.0814 | 0.0808 | - | - | 0.37 |
| max | by hand on slots native | 0.0825 | 0.0813 | - | - | 0.38 |
| max | C on own width neon | 0.0643 | 0.0641 | - | - | 0.29 |
| max | C on own width sve | 0.0642 | 0.0641 | - | - | 0.29 |
| max | C on own width native | 0.0642 | 0.0641 | - | - | 0.29 |
| max | by hand on own width neon | 0.0399 | 0.0359 | - | - | 0.18 |
| max | by hand on own width sve | 0.0403 | 0.0364 | - | - | 0.18 |
| max | by hand on own width native | 0.0405 | 0.0399 | - | - | 0.18 |
| sum | plan step 6 | 0.5147 | 0.5131 | - | - | 5.82 |
| sum | plan step 7 | 0.0884 | 0.0876 | - | - | 1.00 |
| sum | C on slots neon | 0.1295 | 0.1285 | - | - | 1.46 |
| sum | C on slots sve | 0.1289 | 0.1284 | - | - | 1.46 |
| sum | C on slots native | 0.1292 | 0.1284 | - | - | 1.46 |
| sum | by hand on slots neon | 0.0805 | 0.0802 | - | - | 0.91 |
| sum | by hand on slots sve | 0.0806 | 0.0802 | - | - | 0.91 |
| sum | by hand on slots native | 0.0805 | 0.0802 | - | - | 0.91 |
| sum | C on own width neon | 0.0645 | 0.0643 | - | - | 0.73 |
| sum | C on own width sve | 0.1287 | 0.1283 | - | - | 1.46 |
| sum | C on own width native | 0.0645 | 0.0642 | - | - | 0.73 |
| sum | by hand on own width neon | 0.0405 | 0.0403 | - | - | 0.46 |
| sum | by hand on own width sve | 0.0405 | 0.0403 | - | - | 0.46 |
| sum | by hand on own width native | 0.0405 | 0.0403 | - | - | 0.46 |
| xor | plan step 6 | 0.5137 | 0.5134 | - | - | 6.30 |
| xor | plan step 7 | 0.0815 | 0.0813 | - | - | 1.00 |
| xor | C on slots neon | 0.0816 | 0.0813 | - | - | 1.00 |
| xor | C on slots sve | 0.1286 | 0.1284 | - | - | 1.58 |
| xor | C on slots native | 0.0820 | 0.0815 | - | - | 1.01 |
| xor | by hand on slots neon | 0.0806 | 0.0801 | - | - | 0.99 |
| xor | by hand on slots sve | 0.0802 | 0.0727 | - | - | 0.98 |
| xor | by hand on slots native | 0.0802 | 0.0716 | - | - | 0.98 |
| xor | C on own width neon | 0.0641 | 0.0641 | - | - | 0.79 |
| xor | C on own width sve | 0.0641 | 0.0641 | - | - | 0.79 |
| xor | C on own width native | 0.0641 | 0.0641 | - | - | 0.79 |
| xor | by hand on own width neon | 0.0398 | 0.0397 | - | - | 0.49 |
| xor | by hand on own width sve | 0.0400 | 0.0398 | - | - | 0.49 |
| xor | by hand on own width native | 0.0403 | 0.0399 | - | - | 0.49 |
| map | plan step 6 | 0.4983 | 0.4963 | - | - | 5.43 |
| map | plan step 7 | 0.0918 | 0.0866 | - | - | 1.00 |
| map | C on slots neon | 0.1058 | 0.1023 | - | - | 1.15 |
| map | C on slots sve | 0.1073 | 0.1032 | - | - | 1.17 |
| map | C on slots native | 0.1051 | 0.1023 | - | - | 1.14 |
| map | by hand on slots neon | 0.0880 | 0.0828 | - | - | 0.96 |
| map | by hand on slots sve | 0.0837 | 0.0758 | - | - | 0.91 |
| map | by hand on slots native | 0.0856 | 0.0787 | - | - | 0.93 |
| map | C on own width neon | 0.0433 | 0.0388 | - | - | 0.47 |
| map | C on own width sve | 0.0466 | 0.0401 | - | - | 0.51 |
| map | C on own width native | 0.0458 | 0.0384 | - | - | 0.50 |
| map | by hand on own width neon | 0.0465 | 0.0381 | - | - | 0.51 |
| map | by hand on own width sve | 0.0467 | 0.0382 | - | - | 0.51 |
| map | by hand on own width native | 0.0466 | 0.0381 | - | - | 0.51 |
| bytes | plan step 6 | 0.5139 | 0.5131 | - | - | 6.70 |
| bytes | plan step 7 | 0.0767 | 0.0760 | - | - | 1.00 |
| bytes | C on slots neon | 0.0715 | 0.0714 | - | - | 0.93 |
| bytes | C on slots sve | 0.1366 | 0.1365 | - | - | 1.78 |
| bytes | C on slots native | 0.0716 | 0.0714 | - | - | 0.93 |
| bytes | by hand on slots neon | 0.0708 | 0.0706 | - | - | 0.92 |
| bytes | by hand on slots sve | 0.0707 | 0.0706 | - | - | 0.92 |
| bytes | by hand on slots native | 0.0708 | 0.0707 | - | - | 0.92 |
| bytes | C on own width neon | 0.0191 | 0.0190 | - | - | 0.25 |
| bytes | C on own width sve | 0.0641 | 0.0640 | - | - | 0.84 |
| bytes | C on own width native | 0.0190 | 0.0190 | - | - | 0.25 |
| bytes | by hand on own width neon | 0.0094 | 0.0093 | - | - | 0.12 |
| bytes | by hand on own width sve | 0.0094 | 0.0093 | - | - | 0.12 |
| bytes | by hand on own width native | 0.0094 | 0.0094 | - | - | 0.12 |
| squares | plan step 6 | 0.3914 | 0.3905 | - | - | 1.19 |
| squares | plan step 7 | 0.3300 | 0.3289 | - | - | 1.00 |
| squares | C on slots neon | 0.2384 | 0.2378 | - | - | 0.72 |
| squares | C on slots sve | 0.1339 | 0.1336 | - | - | 0.41 |
| squares | C on slots native | 0.2389 | 0.2383 | - | - | 0.72 |
| squares | C on own width neon | 0.0709 | 0.0708 | - | - | 0.21 |
| squares | C on own width sve | 0.1367 | 0.1366 | - | - | 0.41 |
| squares | C on own width native | 0.0709 | 0.0708 | - | - | 0.21 |
| tenths | plan step 6 | 0.5365 | 0.5359 | - | - | 1.63 |
| tenths | plan step 7 | 0.3296 | 0.3293 | - | - | 1.00 |
| tenths | C on slots neon | 0.2589 | 0.2577 | - | - | 0.79 |
| tenths | C on slots sve | 0.1336 | 0.1334 | - | - | 0.41 |
| tenths | C on slots native | 0.2593 | 0.2583 | - | - | 0.79 |
| tenths | C on own width neon | 0.0835 | 0.0833 | - | - | 0.25 |
| tenths | C on own width sve | 0.1263 | 0.1261 | - | - | 0.38 |
| tenths | C on own width native | 0.0841 | 0.0840 | - | - | 0.26 |
| thirds | plan step 6 | 0.7715 | 0.7703 | - | - | 2.19 |
| thirds | plan step 7 | 0.3524 | 0.3521 | - | - | 1.00 |
| thirds | C on slots neon | 0.2135 | 0.2132 | - | - | 0.61 |
| thirds | C on slots sve | 0.1622 | 0.1620 | - | - | 0.46 |
| thirds | C on slots native | 0.2117 | 0.2112 | - | - | 0.60 |
| thirds | C on own width neon | 0.0699 | 0.0697 | - | - | 0.20 |
| thirds | C on own width sve | 0.1413 | 0.1412 | - | - | 0.40 |
| thirds | C on own width native | 0.0698 | 0.0697 | - | - | 0.20 |
| odd | plan step 6 | 0.8282 | 0.8261 | - | - | 1.51 |
| odd | plan step 7 | 0.5481 | 0.5470 | - | - | 1.00 |
| odd | plan step 7 without SVE | 0.5781 | 0.5683 | - | - | 1.05 |
| odd | C on slots neon | 1.7318 | 1.7110 | - | - | 3.16 |
| odd | C on slots sve | 1.7453 | 1.7227 | - | - | 3.18 |
| odd | C on slots native | 1.7204 | 1.6954 | - | - | 3.14 |
| odd | C on own width neon | 1.7316 | 1.7024 | - | - | 3.16 |
| odd | C on own width sve | 1.7261 | 1.7107 | - | - | 3.15 |
| odd | C on own width native | 1.7206 | 1.6973 | - | - | 3.14 |

## 1000000 elements

| program | variant | ns per element, median | lowest | cycles per element | instructions per 16 | time against plan step 7 |
|---|---|---|---|---|---|---|
| compaction | plan step 6 | 1.1910 | 1.0994 | - | - | 1.51 |
| compaction | plan step 7 | 0.7900 | 0.7408 | - | - | 1.00 |
| compaction | C on slots neon | 1.8749 | 1.7451 | - | - | 2.37 |
| compaction | C on slots sve | 1.8577 | 1.6718 | - | - | 2.35 |
| compaction | C on slots native | 1.8688 | 1.7003 | - | - | 2.37 |
| compaction | by hand on slots neon | 0.7537 | 0.7261 | - | - | 0.95 |
| compaction | by hand on slots sve | 0.3750 | 0.2650 | - | - | 0.47 |
| compaction | by hand on slots native | 0.7592 | 0.7051 | - | - | 0.96 |
| compaction | C on own width neon | 1.7072 | 1.6226 | - | - | 2.16 |
| compaction | C on own width sve | 1.6846 | 1.6169 | - | - | 2.13 |
| compaction | C on own width native | 1.6465 | 1.5941 | - | - | 2.08 |
| compaction | by hand on own width sve | 0.1402 | 0.1290 | - | - | 0.18 |
| pipeline | plan step 6 | 1.6334 | 1.5577 | - | - | 2.70 |
| pipeline | plan step 7 | 0.6057 | 0.5552 | - | - | 1.00 |
| pipeline | C on slots neon | 0.4296 | 0.3683 | - | - | 0.71 |
| pipeline | C on slots sve | 0.4866 | 0.4436 | - | - | 0.80 |
| pipeline | C on slots native | 0.4137 | 0.3458 | - | - | 0.68 |
| pipeline | by hand on slots neon | 0.3077 | 0.1932 | - | - | 0.51 |
| pipeline | by hand on slots sve | 0.3008 | 0.2311 | - | - | 0.50 |
| pipeline | by hand on slots native | 0.3076 | 0.2643 | - | - | 0.51 |
| pipeline | C on own width neon | 0.2221 | 0.1832 | - | - | 0.37 |
| pipeline | C on own width sve | 0.2927 | 0.2421 | - | - | 0.48 |
| pipeline | C on own width native | 0.1349 | 0.1217 | - | - | 0.22 |
| pipeline | by hand on own width neon | 0.1021 | 0.0971 | - | - | 0.17 |
| pipeline | by hand on own width sve | 0.1014 | 0.0994 | - | - | 0.17 |
| pipeline | by hand on own width native | 0.1005 | 0.0984 | - | - | 0.17 |
| max | plan step 6 | 1.1917 | 1.1492 | - | - | 2.94 |
| max | plan step 7 | 0.4053 | 0.3389 | - | - | 1.00 |
| max | C on slots neon | 0.2244 | 0.1913 | - | - | 0.55 |
| max | C on slots sve | 0.3838 | 0.3464 | - | - | 0.95 |
| max | C on slots native | 0.1881 | 0.1665 | - | - | 0.46 |
| max | by hand on slots neon | 0.1851 | 0.1627 | - | - | 0.46 |
| max | by hand on slots sve | 0.1795 | 0.1604 | - | - | 0.44 |
| max | by hand on slots native | 0.1841 | 0.1589 | - | - | 0.45 |
| max | C on own width neon | 0.1121 | 0.0952 | - | - | 0.28 |
| max | C on own width sve | 0.0672 | 0.0650 | - | - | 0.17 |
| max | C on own width native | 0.0657 | 0.0643 | - | - | 0.16 |
| max | by hand on own width neon | 0.0522 | 0.0460 | - | - | 0.13 |
| max | by hand on own width sve | 0.0499 | 0.0461 | - | - | 0.12 |
| max | by hand on own width native | 0.0493 | 0.0460 | - | - | 0.12 |
| sum | plan step 6 | 0.6975 | 0.6416 | - | - | 2.77 |
| sum | plan step 7 | 0.2516 | 0.2036 | - | - | 1.00 |
| sum | C on slots neon | 0.2647 | 0.1733 | - | - | 1.05 |
| sum | C on slots sve | 0.2499 | 0.2103 | - | - | 0.99 |
| sum | C on slots native | 0.2711 | 0.2474 | - | - | 1.08 |
| sum | by hand on slots neon | 0.2058 | 0.1372 | - | - | 0.82 |
| sum | by hand on slots sve | 0.2006 | 0.1741 | - | - | 0.80 |
| sum | by hand on slots native | 0.1958 | 0.1431 | - | - | 0.78 |
| sum | C on own width neon | 0.1327 | 0.1088 | - | - | 0.53 |
| sum | C on own width sve | 0.1453 | 0.1296 | - | - | 0.58 |
| sum | C on own width native | 0.0702 | 0.0647 | - | - | 0.28 |
| sum | by hand on own width neon | 0.0523 | 0.0465 | - | - | 0.21 |
| sum | by hand on own width sve | 0.0504 | 0.0472 | - | - | 0.20 |
| sum | by hand on own width native | 0.0503 | 0.0471 | - | - | 0.20 |
| xor | plan step 6 | 0.6553 | 0.5391 | - | - | 3.06 |
| xor | plan step 7 | 0.2141 | 0.1386 | - | - | 1.00 |
| xor | C on slots neon | 0.1789 | 0.1299 | - | - | 0.84 |
| xor | C on slots sve | 0.2129 | 0.1615 | - | - | 0.99 |
| xor | C on slots native | 0.1792 | 0.1304 | - | - | 0.84 |
| xor | by hand on slots neon | 0.1750 | 0.1278 | - | - | 0.82 |
| xor | by hand on slots sve | 0.1746 | 0.1262 | - | - | 0.82 |
| xor | by hand on slots native | 0.1763 | 0.1241 | - | - | 0.82 |
| xor | C on own width neon | 0.1071 | 0.0762 | - | - | 0.50 |
| xor | C on own width sve | 0.0693 | 0.0653 | - | - | 0.32 |
| xor | C on own width native | 0.0662 | 0.0645 | - | - | 0.31 |
| xor | by hand on own width neon | 0.0513 | 0.0461 | - | - | 0.24 |
| xor | by hand on own width sve | 0.0497 | 0.0458 | - | - | 0.23 |
| xor | by hand on own width native | 0.0491 | 0.0462 | - | - | 0.23 |
| map | plan step 6 | 0.7696 | 0.6272 | - | - | 1.94 |
| map | plan step 7 | 0.3966 | 0.2943 | - | - | 1.00 |
| map | C on slots neon | 0.3616 | 0.2591 | - | - | 0.91 |
| map | C on slots sve | 0.3349 | 0.2404 | - | - | 0.84 |
| map | C on slots native | 0.3516 | 0.2369 | - | - | 0.89 |
| map | by hand on slots neon | 0.3456 | 0.2339 | - | - | 0.87 |
| map | by hand on slots sve | 0.3304 | 0.2149 | - | - | 0.83 |
| map | by hand on slots native | 0.3410 | 0.2251 | - | - | 0.86 |
| map | C on own width neon | 0.1424 | 0.1163 | - | - | 0.36 |
| map | C on own width sve | 0.1011 | 0.0836 | - | - | 0.25 |
| map | C on own width native | 0.0868 | 0.0778 | - | - | 0.22 |
| map | by hand on own width neon | 0.0871 | 0.0790 | - | - | 0.22 |
| map | by hand on own width sve | 0.0848 | 0.0774 | - | - | 0.21 |
| map | by hand on own width native | 0.0843 | 0.0811 | - | - | 0.21 |
| bytes | plan step 6 | 0.5345 | 0.5285 | - | - | 3.91 |
| bytes | plan step 7 | 0.1367 | 0.1260 | - | - | 1.00 |
| bytes | C on slots neon | 0.1251 | 0.1175 | - | - | 0.92 |
| bytes | C on slots sve | 0.1665 | 0.1600 | - | - | 1.22 |
| bytes | C on slots native | 0.1256 | 0.1174 | - | - | 0.92 |
| bytes | by hand on slots neon | 0.1223 | 0.1162 | - | - | 0.89 |
| bytes | by hand on slots sve | 0.1222 | 0.1159 | - | - | 0.89 |
| bytes | by hand on slots native | 0.1229 | 0.1162 | - | - | 0.90 |
| bytes | C on own width neon | 0.0195 | 0.0194 | - | - | 0.14 |
| bytes | C on own width sve | 0.0644 | 0.0643 | - | - | 0.47 |
| bytes | C on own width native | 0.0192 | 0.0191 | - | - | 0.14 |
| bytes | by hand on own width neon | 0.0096 | 0.0096 | - | - | 0.07 |
| bytes | by hand on own width sve | 0.0096 | 0.0095 | - | - | 0.07 |
| bytes | by hand on own width native | 0.0096 | 0.0095 | - | - | 0.07 |
| squares | plan step 6 | 0.4416 | 0.4308 | - | - | 1.19 |
| squares | plan step 7 | 0.3716 | 0.3570 | - | - | 1.00 |
| squares | C on slots neon | 0.2951 | 0.2779 | - | - | 0.79 |
| squares | C on slots sve | 0.1763 | 0.1576 | - | - | 0.47 |
| squares | C on slots native | 0.2940 | 0.2765 | - | - | 0.79 |
| squares | C on own width neon | 0.0936 | 0.0818 | - | - | 0.25 |
| squares | C on own width sve | 0.1473 | 0.1366 | - | - | 0.40 |
| squares | C on own width native | 0.0758 | 0.0710 | - | - | 0.20 |
| tenths | plan step 6 | 0.5964 | 0.5894 | - | - | 1.61 |
| tenths | plan step 7 | 0.3695 | 0.3540 | - | - | 1.00 |
| tenths | C on slots neon | 0.3057 | 0.2922 | - | - | 0.83 |
| tenths | C on slots sve | 0.1797 | 0.1771 | - | - | 0.49 |
| tenths | C on slots native | 0.3073 | 0.2984 | - | - | 0.83 |
| tenths | C on own width neon | 0.1049 | 0.0924 | - | - | 0.28 |
| tenths | C on own width sve | 0.1332 | 0.1263 | - | - | 0.36 |
| tenths | C on own width native | 0.0858 | 0.0839 | - | - | 0.23 |
| thirds | plan step 6 | 0.8373 | 0.8280 | - | - | 2.17 |
| thirds | plan step 7 | 0.3861 | 0.3789 | - | - | 1.00 |
| thirds | C on slots neon | 0.2535 | 0.2463 | - | - | 0.66 |
| thirds | C on slots sve | 0.2050 | 0.2024 | - | - | 0.53 |
| thirds | C on slots native | 0.2544 | 0.2499 | - | - | 0.66 |
| thirds | C on own width neon | 0.0974 | 0.0801 | - | - | 0.25 |
| thirds | C on own width sve | 0.1555 | 0.1416 | - | - | 0.40 |
| thirds | C on own width native | 0.0758 | 0.0697 | - | - | 0.20 |
| odd | plan step 6 | 0.9248 | 0.9130 | - | - | 1.48 |
| odd | plan step 7 | 0.6231 | 0.6124 | - | - | 1.00 |
| odd | plan step 7 without SVE | 0.6327 | 0.6269 | - | - | 1.02 |
| odd | C on slots neon | 1.7965 | 1.7775 | - | - | 2.88 |
| odd | C on slots sve | 1.7842 | 1.7701 | - | - | 2.86 |
| odd | C on slots native | 1.8201 | 1.8098 | - | - | 2.92 |
| odd | C on own width neon | 1.7872 | 1.7698 | - | - | 2.87 |
| odd | C on own width sve | 1.8113 | 1.8024 | - | - | 2.91 |
| odd | C on own width native | 1.7678 | 1.7548 | - | - | 2.84 |

## 10000000 elements

| program | variant | ns per element, median | lowest | cycles per element | instructions per 16 | time against plan step 7 |
|---|---|---|---|---|---|---|
| compaction | plan step 6 | 1.1981 | 1.0853 | - | - | 1.56 |
| compaction | plan step 7 | 0.7679 | 0.6606 | - | - | 1.00 |
| compaction | C on slots neon | 1.7705 | 1.6735 | - | - | 2.31 |
| compaction | C on slots sve | 1.7404 | 1.6987 | - | - | 2.27 |
| compaction | C on slots native | 1.7566 | 1.6744 | - | - | 2.29 |
| compaction | by hand on slots neon | 0.7227 | 0.6059 | - | - | 0.94 |
| compaction | by hand on slots sve | 0.5131 | 0.3500 | - | - | 0.67 |
| compaction | by hand on slots native | 0.7270 | 0.6078 | - | - | 0.95 |
| compaction | C on own width neon | 1.6928 | 1.6432 | - | - | 2.20 |
| compaction | C on own width sve | 1.6340 | 1.5957 | - | - | 2.13 |
| compaction | C on own width native | 1.6101 | 1.5665 | - | - | 2.10 |
| compaction | by hand on own width sve | 0.2410 | 0.1600 | - | - | 0.31 |
| pipeline | plan step 6 | 1.5587 | 1.5397 | - | - | 2.63 |
| pipeline | plan step 7 | 0.5927 | 0.5288 | - | - | 1.00 |
| pipeline | C on slots neon | 0.4978 | 0.4518 | - | - | 0.84 |
| pipeline | C on slots sve | 0.5184 | 0.4278 | - | - | 0.87 |
| pipeline | C on slots native | 0.4806 | 0.4354 | - | - | 0.81 |
| pipeline | by hand on slots neon | 0.4569 | 0.4298 | - | - | 0.77 |
| pipeline | by hand on slots sve | 0.4514 | 0.4128 | - | - | 0.76 |
| pipeline | by hand on slots native | 0.4559 | 0.3285 | - | - | 0.77 |
| pipeline | C on own width neon | 0.2475 | 0.2290 | - | - | 0.42 |
| pipeline | C on own width sve | 0.3443 | 0.3236 | - | - | 0.58 |
| pipeline | C on own width native | 0.2421 | 0.2293 | - | - | 0.41 |
| pipeline | by hand on own width neon | 0.2366 | 0.2031 | - | - | 0.40 |
| pipeline | by hand on own width sve | 0.2354 | 0.2092 | - | - | 0.40 |
| pipeline | by hand on own width native | 0.2237 | 0.1406 | - | - | 0.38 |
| max | plan step 6 | 1.2015 | 1.1598 | - | - | 2.58 |
| max | plan step 7 | 0.4657 | 0.3713 | - | - | 1.00 |
| max | C on slots neon | 0.3999 | 0.3489 | - | - | 0.86 |
| max | C on slots sve | 0.4580 | 0.3619 | - | - | 0.98 |
| max | C on slots native | 0.3967 | 0.3372 | - | - | 0.85 |
| max | by hand on slots neon | 0.3981 | 0.3276 | - | - | 0.85 |
| max | by hand on slots sve | 0.3890 | 0.3201 | - | - | 0.84 |
| max | by hand on slots native | 0.3930 | 0.3170 | - | - | 0.84 |
| max | C on own width neon | 0.2026 | 0.1677 | - | - | 0.44 |
| max | C on own width sve | 0.2013 | 0.1583 | - | - | 0.43 |
| max | C on own width native | 0.1942 | 0.1624 | - | - | 0.42 |
| max | by hand on own width neon | 0.2008 | 0.1649 | - | - | 0.43 |
| max | by hand on own width sve | 0.1918 | 0.1555 | - | - | 0.41 |
| max | by hand on own width native | 0.1913 | 0.1539 | - | - | 0.41 |
| sum | plan step 6 | 0.6870 | 0.6365 | - | - | 1.51 |
| sum | plan step 7 | 0.4564 | 0.3075 | - | - | 1.00 |
| sum | C on slots neon | 0.4769 | 0.3682 | - | - | 1.04 |
| sum | C on slots sve | 0.4591 | 0.3574 | - | - | 1.01 |
| sum | C on slots native | 0.4776 | 0.4504 | - | - | 1.05 |
| sum | by hand on slots neon | 0.4376 | 0.3400 | - | - | 0.96 |
| sum | by hand on slots sve | 0.4315 | 0.2675 | - | - | 0.95 |
| sum | by hand on slots native | 0.4246 | 0.3882 | - | - | 0.93 |
| sum | C on own width neon | 0.2371 | 0.1628 | - | - | 0.52 |
| sum | C on own width sve | 0.2465 | 0.1813 | - | - | 0.54 |
| sum | C on own width native | 0.2335 | 0.1555 | - | - | 0.51 |
| sum | by hand on own width neon | 0.2229 | 0.1282 | - | - | 0.49 |
| sum | by hand on own width sve | 0.2244 | 0.1515 | - | - | 0.49 |
| sum | by hand on own width native | 0.2238 | 0.2036 | - | - | 0.49 |
| xor | plan step 6 | 0.6660 | 0.5673 | - | - | 1.67 |
| xor | plan step 7 | 0.3997 | 0.2572 | - | - | 1.00 |
| xor | C on slots neon | 0.3884 | 0.2553 | - | - | 0.97 |
| xor | C on slots sve | 0.4121 | 0.2706 | - | - | 1.03 |
| xor | C on slots native | 0.4012 | 0.2581 | - | - | 1.00 |
| xor | by hand on slots neon | 0.3871 | 0.2606 | - | - | 0.97 |
| xor | by hand on slots sve | 0.3775 | 0.2531 | - | - | 0.94 |
| xor | by hand on slots native | 0.3885 | 0.2555 | - | - | 0.97 |
| xor | C on own width neon | 0.2044 | 0.1732 | - | - | 0.51 |
| xor | C on own width sve | 0.1999 | 0.1323 | - | - | 0.50 |
| xor | C on own width native | 0.1987 | 0.1362 | - | - | 0.50 |
| xor | by hand on own width neon | 0.1941 | 0.1485 | - | - | 0.49 |
| xor | by hand on own width sve | 0.1902 | 0.1695 | - | - | 0.48 |
| xor | by hand on own width native | 0.1866 | 0.1190 | - | - | 0.47 |
| map | plan step 6 | 0.6238 | 0.6056 | - | - | 1.81 |
| map | plan step 7 | 0.3453 | 0.3349 | - | - | 1.00 |
| map | C on slots neon | 0.3466 | 0.3344 | - | - | 1.00 |
| map | C on slots sve | 0.3469 | 0.3370 | - | - | 1.00 |
| map | C on slots native | 0.3502 | 0.3375 | - | - | 1.01 |
| map | by hand on slots neon | 0.3508 | 0.3296 | - | - | 1.02 |
| map | by hand on slots sve | 0.3487 | 0.3292 | - | - | 1.01 |
| map | by hand on slots native | 0.3493 | 0.3312 | - | - | 1.01 |
| map | C on own width neon | 0.1723 | 0.1661 | - | - | 0.50 |
| map | C on own width sve | 0.1702 | 0.1660 | - | - | 0.49 |
| map | C on own width native | 0.1686 | 0.1635 | - | - | 0.49 |
| map | by hand on own width neon | 0.1694 | 0.1622 | - | - | 0.49 |
| map | by hand on own width sve | 0.1694 | 0.1607 | - | - | 0.49 |
| map | by hand on own width native | 0.1686 | 0.1609 | - | - | 0.49 |
| bytes | plan step 6 | 0.5674 | 0.5574 | - | - | 2.08 |
| bytes | plan step 7 | 0.2722 | 0.2663 | - | - | 1.00 |
| bytes | C on slots neon | 0.2619 | 0.2564 | - | - | 0.96 |
| bytes | C on slots sve | 0.2690 | 0.2651 | - | - | 0.99 |
| bytes | C on slots native | 0.2593 | 0.2543 | - | - | 0.95 |
| bytes | by hand on slots neon | 0.2519 | 0.2482 | - | - | 0.93 |
| bytes | by hand on slots sve | 0.2497 | 0.2450 | - | - | 0.92 |
| bytes | by hand on slots native | 0.2482 | 0.2439 | - | - | 0.91 |
| bytes | C on own width neon | 0.0320 | 0.0291 | - | - | 0.12 |
| bytes | C on own width sve | 0.0681 | 0.0670 | - | - | 0.25 |
| bytes | C on own width native | 0.0261 | 0.0244 | - | - | 0.10 |
| bytes | by hand on own width neon | 0.0211 | 0.0196 | - | - | 0.08 |
| bytes | by hand on own width sve | 0.0204 | 0.0190 | - | - | 0.07 |
| bytes | by hand on own width native | 0.0197 | 0.0188 | - | - | 0.07 |
| squares | plan step 6 | 0.4791 | 0.4718 | - | - | 1.21 |
| squares | plan step 7 | 0.3958 | 0.3927 | - | - | 1.00 |
| squares | C on slots neon | 0.3158 | 0.3118 | - | - | 0.80 |
| squares | C on slots sve | 0.2686 | 0.2637 | - | - | 0.68 |
| squares | C on slots native | 0.3150 | 0.3117 | - | - | 0.80 |
| squares | C on own width neon | 0.1358 | 0.1302 | - | - | 0.34 |
| squares | C on own width sve | 0.1659 | 0.1636 | - | - | 0.42 |
| squares | C on own width native | 0.1317 | 0.1279 | - | - | 0.33 |
| tenths | plan step 6 | 0.6300 | 0.6227 | - | - | 1.61 |
| tenths | plan step 7 | 0.3919 | 0.3869 | - | - | 1.00 |
| tenths | C on slots neon | 0.3294 | 0.3243 | - | - | 0.84 |
| tenths | C on slots sve | 0.2680 | 0.2641 | - | - | 0.68 |
| tenths | C on slots native | 0.3262 | 0.3216 | - | - | 0.83 |
| tenths | C on own width neon | 0.1352 | 0.1312 | - | - | 0.34 |
| tenths | C on own width sve | 0.1522 | 0.1506 | - | - | 0.39 |
| tenths | C on own width native | 0.1321 | 0.1297 | - | - | 0.34 |
| thirds | plan step 6 | 0.8722 | 0.8649 | - | - | 2.09 |
| thirds | plan step 7 | 0.4166 | 0.4096 | - | - | 1.00 |
| thirds | C on slots neon | 0.2884 | 0.2853 | - | - | 0.69 |
| thirds | C on slots sve | 0.2773 | 0.2738 | - | - | 0.67 |
| thirds | C on slots native | 0.2873 | 0.2843 | - | - | 0.69 |
| thirds | C on own width neon | 0.1363 | 0.1317 | - | - | 0.33 |
| thirds | C on own width sve | 0.1766 | 0.1734 | - | - | 0.42 |
| thirds | C on own width native | 0.1325 | 0.1293 | - | - | 0.32 |
| odd | plan step 6 | 0.9478 | 0.9398 | - | - | 1.41 |
| odd | plan step 7 | 0.6727 | 0.6655 | - | - | 1.00 |
| odd | plan step 7 without SVE | 0.6729 | 0.6615 | - | - | 1.00 |
| odd | C on slots neon | 1.8121 | 1.8070 | - | - | 2.69 |
| odd | C on slots sve | 1.8083 | 1.7979 | - | - | 2.69 |
| odd | C on slots native | 1.8451 | 1.8379 | - | - | 2.74 |
| odd | C on own width neon | 1.7791 | 1.7636 | - | - | 2.64 |
| odd | C on own width sve | 1.8222 | 1.8172 | - | - | 2.71 |
| odd | C on own width native | 1.7743 | 1.7671 | - | - | 2.64 |
