#!/bin/bash
# Stock Lean build of every naive program, compared with naive C (run tests/check_c.sh first).
mkdir -p build; bad=0
one(){ b=$1; cat common/harness.lean.head programs/$b/naive.lean common/harness.lean.tail > build/$b.lean
  lean -c build/$b.lean.c build/$b.lean > build/$b.lean.log 2>&1 && leanc -O3 build/$b.lean.c -o build/$b.lean_stock >> build/$b.lean.log 2>&1 || { echo "BUILD FAILED $b"; head -20 build/$b.lean.log; }; }
for g in "divisor_sum walsh_hadamard max_subarray pipeline chacha20" "matmul life histogram compaction" "lower_bound crc32c nqueens expr_trees"; do (for b in $g; do one $b; done) & done; wait
chk(){ p=$1; shift; for n in "$@"; do a=($(taskset -c 5 build/$p.c_naive $n 3)); e=($(taskset -c 5 build/$p.lean_stock $n 3)); s=ok
  [ -n "${a[2]}" ] && [ "${a[*]:0:3}" = "${e[*]:0:3}" ] || { s=MISMATCH; bad=1; }; echo "$p n=$n $s c=${a[3]} lean=${e[3]}"; done; }
chk divisor_sum 1 36 1000000; chk walsh_hadamard 1 2 512 2048; chk max_subarray 1 100 5000; chk pipeline 1 1000 1000003
chk chacha20 64 1088 65536; chk matmul 1 7 97; chk life 64 128; chk histogram 1 1003 65536; chk compaction 1 1003 1000003
chk lower_bound 4 1000 10000; chk crc32c 1 255 1000003; chk nqueens 1 2 5 9; chk expr_trees 0 1 5 14
exit $bad
