#!/bin/bash
# Build the CUDA programs and compare with expert C (run tests/check_c.sh first).
mkdir -p build; bad=0
for p in chacha20 matmul life histogram compaction; do nvcc -O3 -std=c++17 --extended-lambda -arch=sm_121 -Xcompiler -Wno-unused-function -o build/$p.cuda programs/$p/expert.cu 2> build/$p.cuda.log || { echo "BUILD FAILED $p"; grep -m5 error build/$p.cuda.log; } & done; wait
chk(){ p=$1; shift; for n in "$@"; do a=($(THREADS=10 taskset -c 5-9,15-19 build/$p.c_expert $n 3)); g=($(build/$p.cuda $n 3)); s=ok
  [ -n "${a[2]}" ] && [ "${a[*]:0:3}" = "${g[*]:0:3}" ] || { s=MISMATCH; bad=1; }; echo "$p n=$n $s cpu10=$((a[3]/3000))us gpu=$((g[3]/3000))us kernels=$((g[4]/3000))us"; done; }
chk chacha20 64 1088 134217728; chk matmul 1 63 97 2048; chk life 64 128 8192; chk histogram 1 1003 268435456; chk compaction 1 1003 100000000
exit $bad
