
## 1000 elements

| program | variant | ns per element, median | lowest | cycles per element | instructions per 16 | time against plan step 7 |
|---|---|---|---|---|---|---|
| compaction | plan step 6 | 1.8121 | 1.8112 | - | - | 2.25 |
| compaction | plan step 7 | 0.8046 | 0.8038 | - | - | 1.00 |
| compaction | C on slots neon | 0.8290 | 0.8283 | - | - | 1.03 |
| compaction | C on slots sve | 0.8289 | 0.8280 | - | - | 1.03 |
| compaction | C on slots native | 0.8293 | 0.8285 | - | - | 1.03 |
| compaction | by hand on slots neon | 0.7317 | 0.7313 | - | - | 0.91 |
| compaction | by hand on slots sve | 0.4697 | 0.4671 | - | - | 0.58 |
| compaction | by hand on slots native | 0.7312 | 0.7303 | - | - | 0.91 |
| compaction | C on own width neon | 0.7029 | 0.7019 | - | - | 0.87 |
| compaction | C on own width sve | 0.7235 | 0.7231 | - | - | 0.90 |
| compaction | C on own width native | 0.7235 | 0.7228 | - | - | 0.90 |
| compaction | by hand on own width sve | 0.1889 | 0.1869 | - | - | 0.23 |
| pipeline | plan step 6 | 2.8092 | 2.8053 | - | - | 2.52 |
| pipeline | plan step 7 | 1.1153 | 1.1142 | - | - | 1.00 |
| pipeline | C on slots neon | 0.8169 | 0.8155 | - | - | 0.73 |
| pipeline | C on slots sve | 0.9724 | 0.9688 | - | - | 0.87 |
| pipeline | C on slots native | 0.8164 | 0.8153 | - | - | 0.73 |
| pipeline | by hand on slots neon | 0.5237 | 0.5229 | - | - | 0.47 |
| pipeline | by hand on slots sve | 0.5211 | 0.5207 | - | - | 0.47 |
| pipeline | by hand on slots native | 0.5235 | 0.5232 | - | - | 0.47 |
| pipeline | C on own width neon | 0.4284 | 0.4279 | - | - | 0.38 |
| pipeline | C on own width sve | 0.8054 | 0.8014 | - | - | 0.72 |
| pipeline | C on own width native | 0.4265 | 0.4260 | - | - | 0.38 |
| pipeline | by hand on own width neon | 0.3180 | 0.3174 | - | - | 0.29 |
| pipeline | by hand on own width sve | 0.3219 | 0.3214 | - | - | 0.29 |
| pipeline | by hand on own width native | 0.3176 | 0.3169 | - | - | 0.28 |
| max | plan step 6 | 1.1059 | 1.1048 | - | - | 2.17 |
| max | plan step 7 | 0.5088 | 0.5078 | - | - | 1.00 |
| max | C on slots neon | 0.1876 | 0.1864 | - | - | 0.37 |
| max | C on slots sve | 0.3697 | 0.3693 | - | - | 0.73 |
| max | C on slots native | 0.1875 | 0.1864 | - | - | 0.37 |
| max | by hand on slots neon | 0.1880 | 0.1874 | - | - | 0.37 |
| max | by hand on slots sve | 0.1273 | 0.1271 | - | - | 0.25 |
| max | by hand on slots native | 0.1896 | 0.1894 | - | - | 0.37 |
| max | C on own width neon | 0.0898 | 0.0897 | - | - | 0.18 |
| max | C on own width sve | 0.0921 | 0.0920 | - | - | 0.18 |
| max | C on own width native | 0.0899 | 0.0897 | - | - | 0.18 |
| max | by hand on own width neon | 0.0677 | 0.0676 | - | - | 0.13 |
| max | by hand on own width sve | 0.0642 | 0.0640 | - | - | 0.13 |
| max | by hand on own width native | 0.0677 | 0.0675 | - | - | 0.13 |
| sum | plan step 6 | 0.4798 | 0.4789 | - | - | 2.37 |
| sum | plan step 7 | 0.2024 | 0.2023 | - | - | 1.00 |
| sum | C on slots neon | 0.2766 | 0.2760 | - | - | 1.37 |
| sum | C on slots sve | 0.1892 | 0.1885 | - | - | 0.93 |
| sum | C on slots native | 0.2829 | 0.2825 | - | - | 1.40 |
| sum | by hand on slots neon | 0.1052 | 0.1050 | - | - | 0.52 |
| sum | by hand on slots sve | 0.1080 | 0.1078 | - | - | 0.53 |
| sum | by hand on slots native | 0.1087 | 0.1078 | - | - | 0.54 |
| sum | C on own width neon | 0.0977 | 0.0973 | - | - | 0.48 |
| sum | C on own width sve | 0.1799 | 0.1797 | - | - | 0.89 |
| sum | C on own width native | 0.0977 | 0.0975 | - | - | 0.48 |
| sum | by hand on own width neon | 0.0936 | 0.0935 | - | - | 0.46 |
| sum | by hand on own width sve | 0.0928 | 0.0927 | - | - | 0.46 |
| sum | by hand on own width native | 0.0933 | 0.0932 | - | - | 0.46 |
| xor | plan step 6 | 0.4796 | 0.4788 | - | - | 3.32 |
| xor | plan step 7 | 0.1445 | 0.1443 | - | - | 1.00 |
| xor | C on slots neon | 0.1849 | 0.1848 | - | - | 1.28 |
| xor | C on slots sve | 0.1910 | 0.1902 | - | - | 1.32 |
| xor | C on slots native | 0.1849 | 0.1848 | - | - | 1.28 |
| xor | by hand on slots neon | 0.1073 | 0.1072 | - | - | 0.74 |
| xor | by hand on slots sve | 0.1093 | 0.1092 | - | - | 0.76 |
| xor | by hand on slots native | 0.1073 | 0.1072 | - | - | 0.74 |
| xor | C on own width neon | 0.0889 | 0.0888 | - | - | 0.62 |
| xor | C on own width sve | 0.0915 | 0.0913 | - | - | 0.63 |
| xor | C on own width native | 0.0890 | 0.0889 | - | - | 0.62 |
| xor | by hand on own width neon | 0.0613 | 0.0612 | - | - | 0.42 |
| xor | by hand on own width sve | 0.0617 | 0.0616 | - | - | 0.43 |
| xor | by hand on own width native | 0.0613 | 0.0611 | - | - | 0.42 |
| map | plan step 6 | 1.1270 | 1.1261 | - | - | 4.02 |
| map | plan step 7 | 0.2804 | 0.2801 | - | - | 1.00 |
| map | C on slots neon | 0.3216 | 0.3200 | - | - | 1.15 |
| map | C on slots sve | 0.3646 | 0.3643 | - | - | 1.30 |
| map | C on slots native | 0.3206 | 0.3195 | - | - | 1.14 |
| map | by hand on slots neon | 0.2268 | 0.2265 | - | - | 0.81 |
| map | by hand on slots sve | 0.2264 | 0.2262 | - | - | 0.81 |
| map | by hand on slots native | 0.2265 | 0.2263 | - | - | 0.81 |
| map | C on own width neon | 0.0856 | 0.0848 | - | - | 0.31 |
| map | C on own width sve | 0.0992 | 0.0991 | - | - | 0.35 |
| map | C on own width native | 0.0854 | 0.0853 | - | - | 0.30 |
| map | by hand on own width neon | 0.0725 | 0.0724 | - | - | 0.26 |
| map | by hand on own width sve | 0.0725 | 0.0724 | - | - | 0.26 |
| map | by hand on own width native | 0.0725 | 0.0724 | - | - | 0.26 |
| bytes | plan step 6 | 0.4797 | 0.4794 | - | - | 2.37 |
| bytes | plan step 7 | 0.2024 | 0.2021 | - | - | 1.00 |
| bytes | C on slots neon | 0.1868 | 0.1863 | - | - | 0.92 |
| bytes | C on slots sve | 0.1881 | 0.1878 | - | - | 0.93 |
| bytes | C on slots native | 0.1880 | 0.1865 | - | - | 0.93 |
| bytes | by hand on slots neon | 0.1052 | 0.1051 | - | - | 0.52 |
| bytes | by hand on slots sve | 0.1079 | 0.1078 | - | - | 0.53 |
| bytes | by hand on slots native | 0.1052 | 0.1051 | - | - | 0.52 |
| bytes | C on own width neon | 0.0728 | 0.0728 | - | - | 0.36 |
| bytes | C on own width sve | 0.0908 | 0.0907 | - | - | 0.45 |
| bytes | C on own width native | 0.0728 | 0.0728 | - | - | 0.36 |
| bytes | by hand on own width neon | 0.0406 | 0.0405 | - | - | 0.20 |
| bytes | by hand on own width sve | 0.0401 | 0.0398 | - | - | 0.20 |
| bytes | by hand on own width native | 0.0406 | 0.0406 | - | - | 0.20 |
| squares | plan step 6 | 0.9775 | 0.9765 | - | - | 1.61 |
| squares | plan step 7 | 0.6069 | 0.6061 | - | - | 1.00 |
| squares | C on slots neon | 0.3703 | 0.3699 | - | - | 0.61 |
| squares | C on slots sve | 0.5349 | 0.5345 | - | - | 0.88 |
| squares | C on slots native | 0.3704 | 0.3698 | - | - | 0.61 |
| squares | C on own width neon | 0.1819 | 0.1817 | - | - | 0.30 |
| squares | C on own width sve | 0.5349 | 0.5344 | - | - | 0.88 |
| squares | C on own width native | 0.1821 | 0.1819 | - | - | 0.30 |
| tenths | plan step 6 | 1.1165 | 1.1155 | - | - | 1.86 |
| tenths | plan step 7 | 0.5998 | 0.5994 | - | - | 1.00 |
| tenths | C on slots neon | 0.5540 | 0.5537 | - | - | 0.92 |
| tenths | C on slots sve | 0.3707 | 0.3703 | - | - | 0.62 |
| tenths | C on slots native | 0.5540 | 0.5536 | - | - | 0.92 |
| tenths | C on own width neon | 0.2769 | 0.2767 | - | - | 0.46 |
| tenths | C on own width sve | 0.3573 | 0.3570 | - | - | 0.60 |
| tenths | C on own width native | 0.2760 | 0.2759 | - | - | 0.46 |
| thirds | plan step 6 | 1.7887 | 1.7866 | - | - | 2.27 |
| thirds | plan step 7 | 0.7874 | 0.7841 | - | - | 1.00 |
| thirds | C on slots neon | 0.7243 | 0.7237 | - | - | 0.92 |
| thirds | C on slots sve | 0.5947 | 0.5906 | - | - | 0.76 |
| thirds | C on slots native | 0.7289 | 0.7285 | - | - | 0.93 |
| thirds | C on own width neon | 0.2322 | 0.2320 | - | - | 0.29 |
| thirds | C on own width sve | 0.5429 | 0.5426 | - | - | 0.69 |
| thirds | C on own width native | 0.2320 | 0.2318 | - | - | 0.29 |
| odd | plan step 6 | 1.4388 | 1.4315 | - | - | 1.53 |
| odd | plan step 7 | 0.9409 | 0.9397 | - | - | 1.00 |
| odd | plan step 7 without SVE | 0.7146 | 0.7138 | - | - | 0.76 |
| odd | C on slots neon | 0.7823 | 0.7814 | - | - | 0.83 |
| odd | C on slots sve | 0.7823 | 0.7816 | - | - | 0.83 |
| odd | C on slots native | 0.7843 | 0.7817 | - | - | 0.83 |
| odd | C on own width neon | 0.7820 | 0.7812 | - | - | 0.83 |
| odd | C on own width sve | 0.7843 | 0.7834 | - | - | 0.83 |
| odd | C on own width native | 0.7235 | 0.7226 | - | - | 0.77 |

## 4096 elements

| program | variant | ns per element, median | lowest | cycles per element | instructions per 16 | time against plan step 7 |
|---|---|---|---|---|---|---|
| compaction | plan step 6 | 1.7970 | 1.7960 | - | - | 2.25 |
| compaction | plan step 7 | 0.7988 | 0.7983 | - | - | 1.00 |
| compaction | C on slots neon | 0.8272 | 0.8259 | - | - | 1.04 |
| compaction | C on slots sve | 0.8279 | 0.8268 | - | - | 1.04 |
| compaction | C on slots native | 0.8286 | 0.8271 | - | - | 1.04 |
| compaction | by hand on slots neon | 0.7252 | 0.7247 | - | - | 0.91 |
| compaction | by hand on slots sve | 0.4656 | 0.4582 | - | - | 0.58 |
| compaction | by hand on slots native | 0.7251 | 0.7245 | - | - | 0.91 |
| compaction | C on own width neon | 0.7017 | 0.7006 | - | - | 0.88 |
| compaction | C on own width sve | 0.7149 | 0.7143 | - | - | 0.89 |
| compaction | C on own width native | 0.7071 | 0.7062 | - | - | 0.89 |
| compaction | by hand on own width sve | 0.1895 | 0.1850 | - | - | 0.24 |
| pipeline | plan step 6 | 2.7697 | 2.7653 | - | - | 2.51 |
| pipeline | plan step 7 | 1.1015 | 1.1000 | - | - | 1.00 |
| pipeline | C on slots neon | 0.8148 | 0.8143 | - | - | 0.74 |
| pipeline | C on slots sve | 0.9509 | 0.9483 | - | - | 0.86 |
| pipeline | C on slots native | 0.8151 | 0.8145 | - | - | 0.74 |
| pipeline | by hand on slots neon | 0.5219 | 0.5215 | - | - | 0.47 |
| pipeline | by hand on slots sve | 0.5158 | 0.5154 | - | - | 0.47 |
| pipeline | by hand on slots native | 0.5218 | 0.5216 | - | - | 0.47 |
| pipeline | C on own width neon | 0.4264 | 0.4256 | - | - | 0.39 |
| pipeline | C on own width sve | 0.7891 | 0.7887 | - | - | 0.72 |
| pipeline | C on own width native | 0.4259 | 0.4255 | - | - | 0.39 |
| pipeline | by hand on own width neon | 0.3157 | 0.3153 | - | - | 0.29 |
| pipeline | by hand on own width sve | 0.3164 | 0.3160 | - | - | 0.29 |
| pipeline | by hand on own width native | 0.3163 | 0.3160 | - | - | 0.29 |
| max | plan step 6 | 1.1090 | 1.1082 | - | - | 2.20 |
| max | plan step 7 | 0.5031 | 0.5027 | - | - | 1.00 |
| max | C on slots neon | 0.1842 | 0.1840 | - | - | 0.37 |
| max | C on slots sve | 0.3710 | 0.3704 | - | - | 0.74 |
| max | C on slots native | 0.1841 | 0.1838 | - | - | 0.37 |
| max | by hand on slots neon | 0.1829 | 0.1827 | - | - | 0.36 |
| max | by hand on slots sve | 0.1228 | 0.1225 | - | - | 0.24 |
| max | by hand on slots native | 0.1857 | 0.1855 | - | - | 0.37 |
| max | C on own width neon | 0.0945 | 0.0944 | - | - | 0.19 |
| max | C on own width sve | 0.0918 | 0.0917 | - | - | 0.18 |
| max | C on own width native | 0.0945 | 0.0943 | - | - | 0.19 |
| max | by hand on own width neon | 0.0615 | 0.0610 | - | - | 0.12 |
| max | by hand on own width sve | 0.0615 | 0.0613 | - | - | 0.12 |
| max | by hand on own width native | 0.0614 | 0.0612 | - | - | 0.12 |
| sum | plan step 6 | 0.4816 | 0.4811 | - | - | 2.43 |
| sum | plan step 7 | 0.1984 | 0.1980 | - | - | 1.00 |
| sum | C on slots neon | 0.2709 | 0.2703 | - | - | 1.37 |
| sum | C on slots sve | 0.1848 | 0.1843 | - | - | 0.93 |
| sum | C on slots native | 0.2804 | 0.2800 | - | - | 1.41 |
| sum | by hand on slots neon | 0.1028 | 0.1027 | - | - | 0.52 |
| sum | by hand on slots sve | 0.1028 | 0.1027 | - | - | 0.52 |
| sum | by hand on slots native | 0.1029 | 0.1027 | - | - | 0.52 |
| sum | C on own width neon | 0.0973 | 0.0972 | - | - | 0.49 |
| sum | C on own width sve | 0.1793 | 0.1791 | - | - | 0.90 |
| sum | C on own width native | 0.0969 | 0.0968 | - | - | 0.49 |
| sum | by hand on own width neon | 0.0931 | 0.0928 | - | - | 0.47 |
| sum | by hand on own width sve | 0.0930 | 0.0928 | - | - | 0.47 |
| sum | by hand on own width native | 0.0931 | 0.0929 | - | - | 0.47 |
| xor | plan step 6 | 0.4812 | 0.4808 | - | - | 3.46 |
| xor | plan step 7 | 0.1390 | 0.1389 | - | - | 1.00 |
| xor | C on slots neon | 0.1800 | 0.1798 | - | - | 1.29 |
| xor | C on slots sve | 0.1820 | 0.1813 | - | - | 1.31 |
| xor | C on slots native | 0.1799 | 0.1798 | - | - | 1.29 |
| xor | by hand on slots neon | 0.1033 | 0.1032 | - | - | 0.74 |
| xor | by hand on slots sve | 0.1033 | 0.1032 | - | - | 0.74 |
| xor | by hand on slots native | 0.1033 | 0.1032 | - | - | 0.74 |
| xor | C on own width neon | 0.0943 | 0.0941 | - | - | 0.68 |
| xor | C on own width sve | 0.0919 | 0.0918 | - | - | 0.66 |
| xor | C on own width native | 0.0942 | 0.0941 | - | - | 0.68 |
| xor | by hand on own width neon | 0.0572 | 0.0571 | - | - | 0.41 |
| xor | by hand on own width sve | 0.0572 | 0.0570 | - | - | 0.41 |
| xor | by hand on own width native | 0.0572 | 0.0571 | - | - | 0.41 |
| map | plan step 6 | 1.1189 | 1.1179 | - | - | 4.08 |
| map | plan step 7 | 0.2744 | 0.2741 | - | - | 1.00 |
| map | C on slots neon | 0.3170 | 0.3166 | - | - | 1.16 |
| map | C on slots sve | 0.3596 | 0.3593 | - | - | 1.31 |
| map | C on slots native | 0.3170 | 0.3167 | - | - | 1.16 |
| map | by hand on slots neon | 0.2261 | 0.2257 | - | - | 0.82 |
| map | by hand on slots sve | 0.2262 | 0.2260 | - | - | 0.82 |
| map | by hand on slots native | 0.2261 | 0.2258 | - | - | 0.82 |
| map | C on own width neon | 0.0805 | 0.0802 | - | - | 0.29 |
| map | C on own width sve | 0.0935 | 0.0934 | - | - | 0.34 |
| map | C on own width native | 0.0805 | 0.0803 | - | - | 0.29 |
| map | by hand on own width neon | 0.0725 | 0.0724 | - | - | 0.26 |
| map | by hand on own width sve | 0.0728 | 0.0725 | - | - | 0.27 |
| map | by hand on own width native | 0.0725 | 0.0723 | - | - | 0.26 |
| bytes | plan step 6 | 0.4813 | 0.4809 | - | - | 2.43 |
| bytes | plan step 7 | 0.1983 | 0.1980 | - | - | 1.00 |
| bytes | C on slots neon | 0.1842 | 0.1840 | - | - | 0.93 |
| bytes | C on slots sve | 0.1880 | 0.1878 | - | - | 0.95 |
| bytes | C on slots native | 0.1840 | 0.1837 | - | - | 0.93 |
| bytes | by hand on slots neon | 0.1029 | 0.1028 | - | - | 0.52 |
| bytes | by hand on slots sve | 0.1029 | 0.1027 | - | - | 0.52 |
| bytes | by hand on slots native | 0.1029 | 0.1027 | - | - | 0.52 |
| bytes | C on own width neon | 0.0692 | 0.0691 | - | - | 0.35 |
| bytes | C on own width sve | 0.0896 | 0.0895 | - | - | 0.45 |
| bytes | C on own width native | 0.0692 | 0.0691 | - | - | 0.35 |
| bytes | by hand on own width neon | 0.0241 | 0.0241 | - | - | 0.12 |
| bytes | by hand on own width sve | 0.0241 | 0.0241 | - | - | 0.12 |
| bytes | by hand on own width native | 0.0241 | 0.0241 | - | - | 0.12 |
| squares | plan step 6 | 0.9720 | 0.9711 | - | - | 1.61 |
| squares | plan step 7 | 0.6041 | 0.6033 | - | - | 1.00 |
| squares | C on slots neon | 0.3658 | 0.3654 | - | - | 0.61 |
| squares | C on slots sve | 0.5356 | 0.5349 | - | - | 0.89 |
| squares | C on slots native | 0.3657 | 0.3653 | - | - | 0.61 |
| squares | C on own width neon | 0.1847 | 0.1846 | - | - | 0.31 |
| squares | C on own width sve | 0.5355 | 0.5351 | - | - | 0.89 |
| squares | C on own width native | 0.1854 | 0.1853 | - | - | 0.31 |
| tenths | plan step 6 | 1.1079 | 1.1065 | - | - | 1.86 |
| tenths | plan step 7 | 0.5956 | 0.5952 | - | - | 1.00 |
| tenths | C on slots neon | 0.5507 | 0.5500 | - | - | 0.92 |
| tenths | C on slots sve | 0.3691 | 0.3688 | - | - | 0.62 |
| tenths | C on slots native | 0.5504 | 0.5498 | - | - | 0.92 |
| tenths | C on own width neon | 0.2751 | 0.2749 | - | - | 0.46 |
| tenths | C on own width sve | 0.3573 | 0.3571 | - | - | 0.60 |
| tenths | C on own width native | 0.2752 | 0.2750 | - | - | 0.46 |
| thirds | plan step 6 | 1.7779 | 1.7742 | - | - | 2.28 |
| thirds | plan step 7 | 0.7811 | 0.7801 | - | - | 1.00 |
| thirds | C on slots neon | 0.7184 | 0.7179 | - | - | 0.92 |
| thirds | C on slots sve | 0.6042 | 0.6019 | - | - | 0.77 |
| thirds | C on slots native | 0.7276 | 0.7270 | - | - | 0.93 |
| thirds | C on own width neon | 0.2302 | 0.2301 | - | - | 0.29 |
| thirds | C on own width sve | 0.5375 | 0.5371 | - | - | 0.69 |
| thirds | C on own width native | 0.2303 | 0.2300 | - | - | 0.29 |
| odd | plan step 6 | 1.4256 | 1.4244 | - | - | 1.52 |
| odd | plan step 7 | 0.9378 | 0.9322 | - | - | 1.00 |
| odd | plan step 7 without SVE | 0.7147 | 0.7141 | - | - | 0.76 |
| odd | C on slots neon | 0.7733 | 0.7720 | - | - | 0.82 |
| odd | C on slots sve | 0.7747 | 0.7737 | - | - | 0.83 |
| odd | C on slots native | 0.7743 | 0.7732 | - | - | 0.83 |
| odd | C on own width neon | 0.7729 | 0.7719 | - | - | 0.82 |
| odd | C on own width sve | 0.7745 | 0.7736 | - | - | 0.83 |
| odd | C on own width native | 0.7354 | 0.7320 | - | - | 0.78 |

## 100000 elements

| program | variant | ns per element, median | lowest | cycles per element | instructions per 16 | time against plan step 7 |
|---|---|---|---|---|---|---|
| compaction | plan step 6 | 1.7990 | 1.7957 | - | - | 2.25 |
| compaction | plan step 7 | 0.8008 | 0.7987 | - | - | 1.00 |
| compaction | C on slots neon | 2.7985 | 2.7746 | - | - | 3.49 |
| compaction | C on slots sve | 2.6553 | 2.5285 | - | - | 3.32 |
| compaction | C on slots native | 2.7425 | 2.7331 | - | - | 3.42 |
| compaction | by hand on slots neon | 0.7255 | 0.7243 | - | - | 0.91 |
| compaction | by hand on slots sve | 0.4746 | 0.4683 | - | - | 0.59 |
| compaction | by hand on slots native | 0.7257 | 0.7247 | - | - | 0.91 |
| compaction | C on own width neon | 2.6483 | 2.6365 | - | - | 3.31 |
| compaction | C on own width sve | 2.4892 | 2.3918 | - | - | 3.11 |
| compaction | C on own width native | 2.5172 | 2.5010 | - | - | 3.14 |
| compaction | by hand on own width sve | 0.1880 | 0.1873 | - | - | 0.23 |
| pipeline | plan step 6 | 2.7838 | 2.7498 | - | - | 2.52 |
| pipeline | plan step 7 | 1.1050 | 1.1028 | - | - | 1.00 |
| pipeline | C on slots neon | 0.8289 | 0.8247 | - | - | 0.75 |
| pipeline | C on slots sve | 0.9229 | 0.9208 | - | - | 0.84 |
| pipeline | C on slots native | 0.8282 | 0.8252 | - | - | 0.75 |
| pipeline | by hand on slots neon | 0.5291 | 0.5275 | - | - | 0.48 |
| pipeline | by hand on slots sve | 0.5234 | 0.5220 | - | - | 0.47 |
| pipeline | by hand on slots native | 0.5261 | 0.5239 | - | - | 0.48 |
| pipeline | C on own width neon | 0.4274 | 0.4263 | - | - | 0.39 |
| pipeline | C on own width sve | 0.7984 | 0.7934 | - | - | 0.72 |
| pipeline | C on own width native | 0.4257 | 0.4248 | - | - | 0.39 |
| pipeline | by hand on own width neon | 0.3145 | 0.3143 | - | - | 0.28 |
| pipeline | by hand on own width sve | 0.3152 | 0.3150 | - | - | 0.29 |
| pipeline | by hand on own width native | 0.3152 | 0.3149 | - | - | 0.29 |
| max | plan step 6 | 1.1146 | 1.1127 | - | - | 2.19 |
| max | plan step 7 | 0.5093 | 0.5084 | - | - | 1.00 |
| max | C on slots neon | 0.1883 | 0.1875 | - | - | 0.37 |
| max | C on slots sve | 0.3740 | 0.3733 | - | - | 0.73 |
| max | C on slots native | 0.1884 | 0.1874 | - | - | 0.37 |
| max | by hand on slots neon | 0.1845 | 0.1837 | - | - | 0.36 |
| max | by hand on slots sve | 0.1766 | 0.1760 | - | - | 0.35 |
| max | by hand on slots native | 0.1867 | 0.1861 | - | - | 0.37 |
| max | C on own width neon | 0.0973 | 0.0970 | - | - | 0.19 |
| max | C on own width sve | 0.0909 | 0.0906 | - | - | 0.18 |
| max | C on own width native | 0.0971 | 0.0969 | - | - | 0.19 |
| max | by hand on own width neon | 0.0817 | 0.0816 | - | - | 0.16 |
| max | by hand on own width sve | 0.0816 | 0.0815 | - | - | 0.16 |
| max | by hand on own width native | 0.0817 | 0.0816 | - | - | 0.16 |
| sum | plan step 6 | 0.4837 | 0.4816 | - | - | 2.26 |
| sum | plan step 7 | 0.2143 | 0.2134 | - | - | 1.00 |
| sum | C on slots neon | 0.2777 | 0.2758 | - | - | 1.30 |
| sum | C on slots sve | 0.2025 | 0.2016 | - | - | 0.94 |
| sum | C on slots native | 0.2867 | 0.2859 | - | - | 1.34 |
| sum | by hand on slots neon | 0.1702 | 0.1687 | - | - | 0.79 |
| sum | by hand on slots sve | 0.1704 | 0.1691 | - | - | 0.80 |
| sum | by hand on slots native | 0.1701 | 0.1688 | - | - | 0.79 |
| sum | C on own width neon | 0.0981 | 0.0978 | - | - | 0.46 |
| sum | C on own width sve | 0.1788 | 0.1785 | - | - | 0.83 |
| sum | C on own width native | 0.0967 | 0.0965 | - | - | 0.45 |
| sum | by hand on own width neon | 0.0931 | 0.0929 | - | - | 0.43 |
| sum | by hand on own width sve | 0.0931 | 0.0929 | - | - | 0.43 |
| sum | by hand on own width native | 0.0932 | 0.0929 | - | - | 0.43 |
| xor | plan step 6 | 0.4820 | 0.4816 | - | - | 2.66 |
| xor | plan step 7 | 0.1809 | 0.1801 | - | - | 1.00 |
| xor | C on slots neon | 0.1854 | 0.1850 | - | - | 1.02 |
| xor | C on slots sve | 0.2011 | 0.2004 | - | - | 1.11 |
| xor | C on slots native | 0.1854 | 0.1850 | - | - | 1.02 |
| xor | by hand on slots neon | 0.1702 | 0.1691 | - | - | 0.94 |
| xor | by hand on slots sve | 0.1700 | 0.1689 | - | - | 0.94 |
| xor | by hand on slots native | 0.1703 | 0.1688 | - | - | 0.94 |
| xor | C on own width neon | 0.0972 | 0.0970 | - | - | 0.54 |
| xor | C on own width sve | 0.0908 | 0.0906 | - | - | 0.50 |
| xor | C on own width native | 0.0970 | 0.0969 | - | - | 0.54 |
| xor | by hand on own width neon | 0.0816 | 0.0814 | - | - | 0.45 |
| xor | by hand on own width sve | 0.0816 | 0.0813 | - | - | 0.45 |
| xor | by hand on own width native | 0.0817 | 0.0814 | - | - | 0.45 |
| map | plan step 6 | 1.1277 | 1.1249 | - | - | 3.99 |
| map | plan step 7 | 0.2829 | 0.2820 | - | - | 1.00 |
| map | C on slots neon | 0.3215 | 0.3207 | - | - | 1.14 |
| map | C on slots sve | 0.3606 | 0.3599 | - | - | 1.27 |
| map | C on slots native | 0.3213 | 0.3204 | - | - | 1.14 |
| map | by hand on slots neon | 0.2338 | 0.2327 | - | - | 0.83 |
| map | by hand on slots sve | 0.2340 | 0.2330 | - | - | 0.83 |
| map | by hand on slots native | 0.2338 | 0.2328 | - | - | 0.83 |
| map | C on own width neon | 0.1067 | 0.0994 | - | - | 0.38 |
| map | C on own width sve | 0.1123 | 0.1039 | - | - | 0.40 |
| map | C on own width native | 0.1112 | 0.1104 | - | - | 0.39 |
| map | by hand on own width neon | 0.1110 | 0.1072 | - | - | 0.39 |
| map | by hand on own width sve | 0.1108 | 0.1060 | - | - | 0.39 |
| map | by hand on own width native | 0.1108 | 0.1064 | - | - | 0.39 |
| bytes | plan step 6 | 0.4818 | 0.4814 | - | - | 2.25 |
| bytes | plan step 7 | 0.2141 | 0.2131 | - | - | 1.00 |
| bytes | C on slots neon | 0.1882 | 0.1873 | - | - | 0.88 |
| bytes | C on slots sve | 0.1963 | 0.1956 | - | - | 0.92 |
| bytes | C on slots native | 0.1880 | 0.1868 | - | - | 0.88 |
| bytes | by hand on slots neon | 0.1703 | 0.1686 | - | - | 0.80 |
| bytes | by hand on slots sve | 0.1699 | 0.1688 | - | - | 0.79 |
| bytes | by hand on slots native | 0.1699 | 0.1691 | - | - | 0.79 |
| bytes | C on own width neon | 0.0682 | 0.0682 | - | - | 0.32 |
| bytes | C on own width sve | 0.0894 | 0.0893 | - | - | 0.42 |
| bytes | C on own width native | 0.0688 | 0.0688 | - | - | 0.32 |
| bytes | by hand on own width neon | 0.0233 | 0.0233 | - | - | 0.11 |
| bytes | by hand on own width sve | 0.0233 | 0.0233 | - | - | 0.11 |
| bytes | by hand on own width native | 0.0233 | 0.0233 | - | - | 0.11 |
| squares | plan step 6 | 0.9829 | 0.9812 | - | - | 1.62 |
| squares | plan step 7 | 0.6059 | 0.6052 | - | - | 1.00 |
| squares | C on slots neon | 0.3862 | 0.3849 | - | - | 0.64 |
| squares | C on slots sve | 0.5366 | 0.5361 | - | - | 0.89 |
| squares | C on slots native | 0.3857 | 0.3842 | - | - | 0.64 |
| squares | C on own width neon | 0.1860 | 0.1856 | - | - | 0.31 |
| squares | C on own width sve | 0.5360 | 0.5353 | - | - | 0.88 |
| squares | C on own width native | 0.1866 | 0.1863 | - | - | 0.31 |
| tenths | plan step 6 | 1.1178 | 1.1163 | - | - | 1.87 |
| tenths | plan step 7 | 0.5989 | 0.5982 | - | - | 1.00 |
| tenths | C on slots neon | 0.5557 | 0.5515 | - | - | 0.93 |
| tenths | C on slots sve | 0.3719 | 0.3713 | - | - | 0.62 |
| tenths | C on slots native | 0.5504 | 0.5442 | - | - | 0.92 |
| tenths | C on own width neon | 0.2747 | 0.2742 | - | - | 0.46 |
| tenths | C on own width sve | 0.3574 | 0.3569 | - | - | 0.60 |
| tenths | C on own width native | 0.2741 | 0.2738 | - | - | 0.46 |
| thirds | plan step 6 | 1.7915 | 1.7566 | - | - | 2.29 |
| thirds | plan step 7 | 0.7826 | 0.7806 | - | - | 1.00 |
| thirds | C on slots neon | 0.7421 | 0.7382 | - | - | 0.95 |
| thirds | C on slots sve | 0.6083 | 0.6062 | - | - | 0.78 |
| thirds | C on slots native | 0.7494 | 0.7446 | - | - | 0.96 |
| thirds | C on own width neon | 0.2305 | 0.2301 | - | - | 0.29 |
| thirds | C on own width sve | 0.5351 | 0.5346 | - | - | 0.68 |
| thirds | C on own width native | 0.2300 | 0.2295 | - | - | 0.29 |
| odd | plan step 6 | 1.4342 | 1.4218 | - | - | 1.51 |
| odd | plan step 7 | 0.9471 | 0.9413 | - | - | 1.00 |
| odd | plan step 7 without SVE | 0.7173 | 0.7159 | - | - | 0.76 |
| odd | C on slots neon | 3.1136 | 3.0160 | - | - | 3.29 |
| odd | C on slots sve | 3.0677 | 3.0548 | - | - | 3.24 |
| odd | C on slots native | 3.0273 | 2.9522 | - | - | 3.20 |
| odd | C on own width neon | 2.9532 | 2.9306 | - | - | 3.12 |
| odd | C on own width sve | 2.9718 | 2.9045 | - | - | 3.14 |
| odd | C on own width native | 2.9832 | 2.9007 | - | - | 3.15 |

## 1000000 elements

| program | variant | ns per element, median | lowest | cycles per element | instructions per 16 | time against plan step 7 |
|---|---|---|---|---|---|---|
| compaction | plan step 6 | 1.8007 | 1.7966 | - | - | 2.24 |
| compaction | plan step 7 | 0.8032 | 0.8020 | - | - | 1.00 |
| compaction | C on slots neon | 2.9324 | 2.9107 | - | - | 3.65 |
| compaction | C on slots sve | 2.9115 | 2.8607 | - | - | 3.62 |
| compaction | C on slots native | 2.9187 | 2.8794 | - | - | 3.63 |
| compaction | by hand on slots neon | 0.7312 | 0.7278 | - | - | 0.91 |
| compaction | by hand on slots sve | 0.4765 | 0.4680 | - | - | 0.59 |
| compaction | by hand on slots native | 0.7317 | 0.7296 | - | - | 0.91 |
| compaction | C on own width neon | 2.7710 | 2.7347 | - | - | 3.45 |
| compaction | C on own width sve | 2.6972 | 2.6754 | - | - | 3.36 |
| compaction | C on own width native | 2.8279 | 2.7890 | - | - | 3.52 |
| compaction | by hand on own width sve | 0.2659 | 0.2310 | - | - | 0.33 |
| pipeline | plan step 6 | 2.7998 | 2.7346 | - | - | 2.52 |
| pipeline | plan step 7 | 1.1114 | 1.1028 | - | - | 1.00 |
| pipeline | C on slots neon | 0.8221 | 0.8150 | - | - | 0.74 |
| pipeline | C on slots sve | 0.9253 | 0.9205 | - | - | 0.83 |
| pipeline | C on slots native | 0.8210 | 0.8140 | - | - | 0.74 |
| pipeline | by hand on slots neon | 0.5235 | 0.5194 | - | - | 0.47 |
| pipeline | by hand on slots sve | 0.5217 | 0.5171 | - | - | 0.47 |
| pipeline | by hand on slots native | 0.5224 | 0.5177 | - | - | 0.47 |
| pipeline | C on own width neon | 0.4807 | 0.4562 | - | - | 0.43 |
| pipeline | C on own width sve | 0.8427 | 0.8315 | - | - | 0.76 |
| pipeline | C on own width native | 0.4869 | 0.4497 | - | - | 0.44 |
| pipeline | by hand on own width neon | 0.3678 | 0.3304 | - | - | 0.33 |
| pipeline | by hand on own width sve | 0.3631 | 0.3298 | - | - | 0.33 |
| pipeline | by hand on own width native | 0.3595 | 0.3295 | - | - | 0.32 |
| max | plan step 6 | 1.1164 | 1.1114 | - | - | 2.19 |
| max | plan step 7 | 0.5105 | 0.5071 | - | - | 1.00 |
| max | C on slots neon | 0.2247 | 0.2185 | - | - | 0.44 |
| max | C on slots sve | 0.3786 | 0.3735 | - | - | 0.74 |
| max | C on slots native | 0.2153 | 0.2105 | - | - | 0.42 |
| max | by hand on slots neon | 0.2131 | 0.2070 | - | - | 0.42 |
| max | by hand on slots sve | 0.2120 | 0.2048 | - | - | 0.42 |
| max | by hand on slots native | 0.2115 | 0.2063 | - | - | 0.41 |
| max | C on own width neon | 0.1168 | 0.1074 | - | - | 0.23 |
| max | C on own width sve | 0.0992 | 0.0927 | - | - | 0.19 |
| max | C on own width native | 0.0987 | 0.0972 | - | - | 0.19 |
| max | by hand on own width neon | 0.0839 | 0.0823 | - | - | 0.16 |
| max | by hand on own width sve | 0.0835 | 0.0823 | - | - | 0.16 |
| max | by hand on own width native | 0.0837 | 0.0826 | - | - | 0.16 |
| sum | plan step 6 | 0.4916 | 0.4840 | - | - | 2.27 |
| sum | plan step 7 | 0.2163 | 0.2112 | - | - | 1.00 |
| sum | C on slots neon | 0.2810 | 0.2769 | - | - | 1.30 |
| sum | C on slots sve | 0.2119 | 0.2083 | - | - | 0.98 |
| sum | C on slots native | 0.2842 | 0.2793 | - | - | 1.31 |
| sum | by hand on slots neon | 0.2122 | 0.2077 | - | - | 0.98 |
| sum | by hand on slots sve | 0.2122 | 0.2035 | - | - | 0.98 |
| sum | by hand on slots native | 0.2130 | 0.2040 | - | - | 0.98 |
| sum | C on own width neon | 0.1250 | 0.1155 | - | - | 0.58 |
| sum | C on own width sve | 0.1975 | 0.1791 | - | - | 0.91 |
| sum | C on own width native | 0.1043 | 0.0994 | - | - | 0.48 |
| sum | by hand on own width neon | 0.0955 | 0.0941 | - | - | 0.44 |
| sum | by hand on own width sve | 0.0965 | 0.0938 | - | - | 0.45 |
| sum | by hand on own width native | 0.0951 | 0.0938 | - | - | 0.44 |
| xor | plan step 6 | 0.4862 | 0.4841 | - | - | 2.20 |
| xor | plan step 7 | 0.2205 | 0.2147 | - | - | 1.00 |
| xor | C on slots neon | 0.2162 | 0.2117 | - | - | 0.98 |
| xor | C on slots sve | 0.2096 | 0.2048 | - | - | 0.95 |
| xor | C on slots native | 0.2123 | 0.2070 | - | - | 0.96 |
| xor | by hand on slots neon | 0.2064 | 0.2009 | - | - | 0.94 |
| xor | by hand on slots sve | 0.2061 | 0.2028 | - | - | 0.93 |
| xor | by hand on slots native | 0.2051 | 0.2031 | - | - | 0.93 |
| xor | C on own width neon | 0.1143 | 0.1079 | - | - | 0.52 |
| xor | C on own width sve | 0.0989 | 0.0947 | - | - | 0.45 |
| xor | C on own width native | 0.0985 | 0.0973 | - | - | 0.45 |
| xor | by hand on own width neon | 0.0833 | 0.0823 | - | - | 0.38 |
| xor | by hand on own width sve | 0.0836 | 0.0820 | - | - | 0.38 |
| xor | by hand on own width native | 0.0835 | 0.0824 | - | - | 0.38 |
| map | plan step 6 | 1.1248 | 1.1184 | - | - | 3.91 |
| map | plan step 7 | 0.2875 | 0.2810 | - | - | 1.00 |
| map | C on slots neon | 0.3270 | 0.3231 | - | - | 1.14 |
| map | C on slots sve | 0.3727 | 0.3662 | - | - | 1.30 |
| map | C on slots native | 0.3339 | 0.3286 | - | - | 1.16 |
| map | by hand on slots neon | 0.2905 | 0.2841 | - | - | 1.01 |
| map | by hand on slots sve | 0.2898 | 0.2844 | - | - | 1.01 |
| map | by hand on slots native | 0.2872 | 0.2813 | - | - | 1.00 |
| map | C on own width neon | 0.1324 | 0.1230 | - | - | 0.46 |
| map | C on own width sve | 0.1072 | 0.1035 | - | - | 0.37 |
| map | C on own width native | 0.0943 | 0.0917 | - | - | 0.33 |
| map | by hand on own width neon | 0.0928 | 0.0905 | - | - | 0.32 |
| map | by hand on own width sve | 0.0922 | 0.0910 | - | - | 0.32 |
| map | by hand on own width native | 0.0937 | 0.0912 | - | - | 0.33 |
| bytes | plan step 6 | 0.4987 | 0.4867 | - | - | 2.20 |
| bytes | plan step 7 | 0.2265 | 0.2140 | - | - | 1.00 |
| bytes | C on slots neon | 0.2160 | 0.2092 | - | - | 0.95 |
| bytes | C on slots sve | 0.2198 | 0.2102 | - | - | 0.97 |
| bytes | C on slots native | 0.2161 | 0.2104 | - | - | 0.95 |
| bytes | by hand on slots neon | 0.2024 | 0.1988 | - | - | 0.89 |
| bytes | by hand on slots sve | 0.2013 | 0.1981 | - | - | 0.89 |
| bytes | by hand on slots native | 0.2028 | 0.1982 | - | - | 0.90 |
| bytes | C on own width neon | 0.0727 | 0.0721 | - | - | 0.32 |
| bytes | C on own width sve | 0.0900 | 0.0899 | - | - | 0.40 |
| bytes | C on own width native | 0.0709 | 0.0707 | - | - | 0.31 |
| bytes | by hand on own width neon | 0.0252 | 0.0250 | - | - | 0.11 |
| bytes | by hand on own width sve | 0.0251 | 0.0250 | - | - | 0.11 |
| bytes | by hand on own width native | 0.0251 | 0.0250 | - | - | 0.11 |
| squares | plan step 6 | 0.9765 | 0.9732 | - | - | 1.58 |
| squares | plan step 7 | 0.6161 | 0.6047 | - | - | 1.00 |
| squares | C on slots neon | 0.3737 | 0.3675 | - | - | 0.61 |
| squares | C on slots sve | 0.5450 | 0.5394 | - | - | 0.88 |
| squares | C on slots native | 0.3751 | 0.3672 | - | - | 0.61 |
| squares | C on own width neon | 0.2549 | 0.2234 | - | - | 0.41 |
| squares | C on own width sve | 0.5602 | 0.5392 | - | - | 0.91 |
| squares | C on own width native | 0.2456 | 0.1961 | - | - | 0.40 |
| tenths | plan step 6 | 1.1084 | 1.1068 | - | - | 1.82 |
| tenths | plan step 7 | 0.6086 | 0.6011 | - | - | 1.00 |
| tenths | C on slots neon | 0.5440 | 0.4984 | - | - | 0.89 |
| tenths | C on slots sve | 0.3770 | 0.3721 | - | - | 0.62 |
| tenths | C on slots native | 0.5164 | 0.4868 | - | - | 0.85 |
| tenths | C on own width neon | 0.3365 | 0.3078 | - | - | 0.55 |
| tenths | C on own width sve | 0.3952 | 0.3742 | - | - | 0.65 |
| tenths | C on own width native | 0.3310 | 0.3100 | - | - | 0.54 |
| thirds | plan step 6 | 1.7298 | 1.6038 | - | - | 2.17 |
| thirds | plan step 7 | 0.7955 | 0.7830 | - | - | 1.00 |
| thirds | C on slots neon | 0.7280 | 0.7206 | - | - | 0.92 |
| thirds | C on slots sve | 0.6135 | 0.6089 | - | - | 0.77 |
| thirds | C on slots native | 0.7341 | 0.7276 | - | - | 0.92 |
| thirds | C on own width neon | 0.2927 | 0.2504 | - | - | 0.37 |
| thirds | C on own width sve | 0.5750 | 0.5396 | - | - | 0.72 |
| thirds | C on own width native | 0.2833 | 0.2394 | - | - | 0.36 |
| odd | plan step 6 | 1.4289 | 1.4258 | - | - | 1.51 |
| odd | plan step 7 | 0.9459 | 0.9416 | - | - | 1.00 |
| odd | plan step 7 without SVE | 0.7213 | 0.7185 | - | - | 0.76 |
| odd | C on slots neon | 3.2404 | 3.2357 | - | - | 3.43 |
| odd | C on slots sve | 3.2426 | 3.2378 | - | - | 3.43 |
| odd | C on slots native | 3.2257 | 3.2194 | - | - | 3.41 |
| odd | C on own width neon | 3.2394 | 3.2354 | - | - | 3.42 |
| odd | C on own width sve | 3.2309 | 3.2262 | - | - | 3.42 |
| odd | C on own width native | 3.2200 | 3.2147 | - | - | 3.40 |

## 10000000 elements

| program | variant | ns per element, median | lowest | cycles per element | instructions per 16 | time against plan step 7 |
|---|---|---|---|---|---|---|
| compaction | plan step 6 | 1.8013 | 1.7974 | - | - | 2.24 |
| compaction | plan step 7 | 0.8031 | 0.8017 | - | - | 1.00 |
| compaction | C on slots neon | 2.9703 | 2.9279 | - | - | 3.70 |
| compaction | C on slots sve | 2.9122 | 2.8817 | - | - | 3.63 |
| compaction | C on slots native | 2.9389 | 2.8749 | - | - | 3.66 |
| compaction | by hand on slots neon | 0.7303 | 0.7261 | - | - | 0.91 |
| compaction | by hand on slots sve | 0.4747 | 0.4726 | - | - | 0.59 |
| compaction | by hand on slots native | 0.7299 | 0.7283 | - | - | 0.91 |
| compaction | C on own width neon | 2.7545 | 2.7388 | - | - | 3.43 |
| compaction | C on own width sve | 2.7338 | 2.6808 | - | - | 3.40 |
| compaction | C on own width native | 2.7945 | 2.7646 | - | - | 3.48 |
| compaction | by hand on own width sve | 0.1942 | 0.1933 | - | - | 0.24 |
| pipeline | plan step 6 | 2.7787 | 2.7542 | - | - | 2.52 |
| pipeline | plan step 7 | 1.1038 | 1.1005 | - | - | 1.00 |
| pipeline | C on slots neon | 0.8136 | 0.8117 | - | - | 0.74 |
| pipeline | C on slots sve | 0.9218 | 0.9128 | - | - | 0.84 |
| pipeline | C on slots native | 0.8140 | 0.8128 | - | - | 0.74 |
| pipeline | by hand on slots neon | 0.5201 | 0.5172 | - | - | 0.47 |
| pipeline | by hand on slots sve | 0.5162 | 0.5134 | - | - | 0.47 |
| pipeline | by hand on slots native | 0.5197 | 0.5159 | - | - | 0.47 |
| pipeline | C on own width neon | 0.4269 | 0.4260 | - | - | 0.39 |
| pipeline | C on own width sve | 0.8011 | 0.7904 | - | - | 0.73 |
| pipeline | C on own width native | 0.4299 | 0.4270 | - | - | 0.39 |
| pipeline | by hand on own width neon | 0.3183 | 0.3153 | - | - | 0.29 |
| pipeline | by hand on own width sve | 0.3192 | 0.3151 | - | - | 0.29 |
| pipeline | by hand on own width native | 0.3191 | 0.3146 | - | - | 0.29 |
| max | plan step 6 | 1.1938 | 1.1102 | - | - | 2.10 |
| max | plan step 7 | 0.5692 | 0.5072 | - | - | 1.00 |
| max | C on slots neon | 0.2819 | 0.2164 | - | - | 0.50 |
| max | C on slots sve | 0.4266 | 0.3721 | - | - | 0.75 |
| max | C on slots native | 0.2812 | 0.2189 | - | - | 0.49 |
| max | by hand on slots neon | 0.2805 | 0.2184 | - | - | 0.49 |
| max | by hand on slots sve | 0.3128 | 0.2448 | - | - | 0.55 |
| max | by hand on slots native | 0.2804 | 0.2150 | - | - | 0.49 |
| max | C on own width neon | 0.1389 | 0.1048 | - | - | 0.24 |
| max | C on own width sve | 0.1420 | 0.1128 | - | - | 0.25 |
| max | C on own width native | 0.1366 | 0.1038 | - | - | 0.24 |
| max | by hand on own width neon | 0.1581 | 0.1240 | - | - | 0.28 |
| max | by hand on own width sve | 0.1583 | 0.1215 | - | - | 0.28 |
| max | by hand on own width native | 0.1603 | 0.1232 | - | - | 0.28 |
| sum | plan step 6 | 0.4844 | 0.4832 | - | - | 2.26 |
| sum | plan step 7 | 0.2139 | 0.2093 | - | - | 1.00 |
| sum | C on slots neon | 0.2817 | 0.2797 | - | - | 1.32 |
| sum | C on slots sve | 0.2079 | 0.2027 | - | - | 0.97 |
| sum | C on slots native | 0.2827 | 0.2801 | - | - | 1.32 |
| sum | by hand on slots neon | 0.2577 | 0.2516 | - | - | 1.20 |
| sum | by hand on slots sve | 0.2596 | 0.2501 | - | - | 1.21 |
| sum | by hand on slots native | 0.2567 | 0.2479 | - | - | 1.20 |
| sum | C on own width neon | 0.1057 | 0.1033 | - | - | 0.49 |
| sum | C on own width sve | 0.1803 | 0.1793 | - | - | 0.84 |
| sum | C on own width native | 0.1079 | 0.1042 | - | - | 0.50 |
| sum | by hand on own width neon | 0.1130 | 0.1078 | - | - | 0.53 |
| sum | by hand on own width sve | 0.1128 | 0.1080 | - | - | 0.53 |
| sum | by hand on own width native | 0.1131 | 0.1084 | - | - | 0.53 |
| xor | plan step 6 | 0.4838 | 0.4824 | - | - | 1.97 |
| xor | plan step 7 | 0.2455 | 0.2379 | - | - | 1.00 |
| xor | C on slots neon | 0.2291 | 0.2194 | - | - | 0.93 |
| xor | C on slots sve | 0.2070 | 0.2043 | - | - | 0.84 |
| xor | C on slots native | 0.2253 | 0.2151 | - | - | 0.92 |
| xor | by hand on slots neon | 0.2544 | 0.2473 | - | - | 1.04 |
| xor | by hand on slots sve | 0.2566 | 0.2504 | - | - | 1.05 |
| xor | by hand on slots native | 0.2580 | 0.2476 | - | - | 1.05 |
| xor | C on own width neon | 0.1063 | 0.1029 | - | - | 0.43 |
| xor | C on own width sve | 0.1139 | 0.1097 | - | - | 0.46 |
| xor | C on own width native | 0.1080 | 0.1032 | - | - | 0.44 |
| xor | by hand on own width neon | 0.1249 | 0.1226 | - | - | 0.51 |
| xor | by hand on own width sve | 0.1252 | 0.1220 | - | - | 0.51 |
| xor | by hand on own width native | 0.1254 | 0.1194 | - | - | 0.51 |
| map | plan step 6 | 1.1210 | 1.1146 | - | - | 3.45 |
| map | plan step 7 | 0.3252 | 0.3047 | - | - | 1.00 |
| map | C on slots neon | 0.3221 | 0.3187 | - | - | 0.99 |
| map | C on slots sve | 0.3739 | 0.3605 | - | - | 1.15 |
| map | C on slots native | 0.3233 | 0.3191 | - | - | 0.99 |
| map | by hand on slots neon | 0.3625 | 0.3316 | - | - | 1.11 |
| map | by hand on slots sve | 0.3577 | 0.3326 | - | - | 1.10 |
| map | by hand on slots native | 0.3556 | 0.3330 | - | - | 1.09 |
| map | C on own width neon | 0.1849 | 0.1749 | - | - | 0.57 |
| map | C on own width sve | 0.1819 | 0.1706 | - | - | 0.56 |
| map | C on own width native | 0.1816 | 0.1727 | - | - | 0.56 |
| map | by hand on own width neon | 0.1778 | 0.1697 | - | - | 0.55 |
| map | by hand on own width sve | 0.1793 | 0.1706 | - | - | 0.55 |
| map | by hand on own width native | 0.1810 | 0.1710 | - | - | 0.56 |
| bytes | plan step 6 | 0.4853 | 0.4837 | - | - | 2.27 |
| bytes | plan step 7 | 0.2135 | 0.2089 | - | - | 1.00 |
| bytes | C on slots neon | 0.2271 | 0.2168 | - | - | 1.06 |
| bytes | C on slots sve | 0.2132 | 0.2080 | - | - | 1.00 |
| bytes | C on slots native | 0.2244 | 0.2160 | - | - | 1.05 |
| bytes | by hand on slots neon | 0.2592 | 0.2499 | - | - | 1.21 |
| bytes | by hand on slots sve | 0.2559 | 0.2484 | - | - | 1.20 |
| bytes | by hand on slots native | 0.2575 | 0.2483 | - | - | 1.21 |
| bytes | C on own width neon | 0.0696 | 0.0689 | - | - | 0.33 |
| bytes | C on own width sve | 0.0912 | 0.0897 | - | - | 0.43 |
| bytes | C on own width native | 0.0698 | 0.0694 | - | - | 0.33 |
| bytes | by hand on own width neon | 0.0282 | 0.0273 | - | - | 0.13 |
| bytes | by hand on own width sve | 0.0280 | 0.0275 | - | - | 0.13 |
| bytes | by hand on own width native | 0.0281 | 0.0273 | - | - | 0.13 |
| squares | plan step 6 | 0.9736 | 0.9724 | - | - | 1.58 |
| squares | plan step 7 | 0.6179 | 0.6048 | - | - | 1.00 |
| squares | C on slots neon | 0.3676 | 0.3668 | - | - | 0.59 |
| squares | C on slots sve | 0.5380 | 0.5368 | - | - | 0.87 |
| squares | C on slots native | 0.3675 | 0.3665 | - | - | 0.59 |
| squares | C on own width neon | 0.1874 | 0.1862 | - | - | 0.30 |
| squares | C on own width sve | 0.5369 | 0.5357 | - | - | 0.87 |
| squares | C on own width native | 0.1876 | 0.1868 | - | - | 0.30 |
| tenths | plan step 6 | 1.1073 | 1.1060 | - | - | 1.82 |
| tenths | plan step 7 | 0.6098 | 0.5964 | - | - | 1.00 |
| tenths | C on slots neon | 0.5473 | 0.5329 | - | - | 0.90 |
| tenths | C on slots sve | 0.3711 | 0.3700 | - | - | 0.61 |
| tenths | C on slots native | 0.5456 | 0.5418 | - | - | 0.89 |
| tenths | C on own width neon | 0.2744 | 0.2737 | - | - | 0.45 |
| tenths | C on own width sve | 0.3590 | 0.3576 | - | - | 0.59 |
| tenths | C on own width native | 0.2807 | 0.2749 | - | - | 0.46 |
| thirds | plan step 6 | 1.7148 | 1.6306 | - | - | 2.08 |
| thirds | plan step 7 | 0.8262 | 0.8015 | - | - | 1.00 |
| thirds | C on slots neon | 0.7258 | 0.7187 | - | - | 0.88 |
| thirds | C on slots sve | 0.6151 | 0.6081 | - | - | 0.74 |
| thirds | C on slots native | 0.7312 | 0.7284 | - | - | 0.89 |
| thirds | C on own width neon | 0.2318 | 0.2295 | - | - | 0.28 |
| thirds | C on own width sve | 0.5218 | 0.5159 | - | - | 0.63 |
| thirds | C on own width native | 0.2324 | 0.2298 | - | - | 0.28 |
| odd | plan step 6 | 1.4310 | 1.4276 | - | - | 1.51 |
| odd | plan step 7 | 0.9489 | 0.9464 | - | - | 1.00 |
| odd | plan step 7 without SVE | 0.7224 | 0.7203 | - | - | 0.76 |
| odd | C on slots neon | 3.2466 | 3.2414 | - | - | 3.42 |
| odd | C on slots sve | 3.2498 | 3.2437 | - | - | 3.42 |
| odd | C on slots native | 3.2319 | 3.2242 | - | - | 3.41 |
| odd | C on own width neon | 3.2422 | 3.2384 | - | - | 3.42 |
| odd | C on own width sve | 3.2381 | 3.2328 | - | - | 3.41 |
| odd | C on own width native | 3.2252 | 3.2183 | - | - | 3.40 |
