#!/bin/bash
# Compare expert C (1 and 10 threads) with naive C on edge-case sizes. Run from the repo root.
F="-O3 -mcpu=cortex-x4+crypto+sha3 -pthread -Wall -Wextra"; mkdir -p build; bad=0
for p in programs/*/; do b=$(basename $p); (clang $F $p/naive.c -o build/$b.c_naive && clang $F $p/expert.c -o build/$b.c_expert || echo "BUILD FAILED $b") & done; wait
chk(){ p=$1; shift; for n in "$@"; do
  a=($(taskset -c 5 build/$p.c_naive $n 3)); e=($(taskset -c 5 build/$p.c_expert $n 3)); m=($(THREADS=10 taskset -c 5-9,15-19 build/$p.c_expert $n 3))
  s=ok; [ -n "${a[2]}" ] && [ "${a[*]:0:3}" = "${e[*]:0:3}" ] && [ "${a[*]:0:3}" = "${m[*]:0:3}" ] || { s=MISMATCH; bad=1; }
  echo "$p n=$n $s naive=${a[3]} x1=${e[3]} x10=${m[3]}"; done; }
chk divisor_sum 1 36 1000000; chk walsh_hadamard 1 2 4 8 512 8192 16384 65536; chk max_subarray 1 100 20000 50000; chk pipeline 1 1000 1000003
chk chacha20 64 1088 1048576; chk matmul 1 7 97 300; chk life 64 128 512; chk histogram 1 1003 262144; chk compaction 1 1003 1000003
chk lower_bound 4 1000 40000; chk crc32c 1 255 256 1003 1000003; chk nqueens 1 2 5 6 9; chk expr_trees 0 1 5 14
exit $bad
