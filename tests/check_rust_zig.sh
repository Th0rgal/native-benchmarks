#!/bin/bash
# Rust and Zig naive programs, compared with naive C (run tests/check_c.sh first).
mkdir -p build; bad=0
R="-C opt-level=3 -C target-cpu=cortex-x925 -C overflow-checks=off"
export ZIG_LOCAL_CACHE_DIR=$PWD/build/zig-cache ZIG_GLOBAL_CACHE_DIR=$PWD/build/zig-cache
one(){ b=$1; rustc $R programs/$b/naive.rs -o build/$b.rust 2> build/$b.rust.log || { echo "BUILD FAILED rust $b"; head -30 build/$b.rust.log; }
  zig build-exe -O ReleaseFast -mcpu=cortex_x925 -lc --dep harness -Mroot=programs/$b/naive.zig -Mharness=common/harness.zig -femit-bin=build/$b.zig 2> build/$b.zig.log || { echo "BUILD FAILED zig $b"; head -20 build/$b.zig.log; }; }
export -f one; export R; ls programs | xargs -P 4 -I{} bash -c 'one {}'
chk(){ p=$1; shift; for n in "$@"; do a=($(taskset -c 5 build/$p.c_naive $n 3)); r=($(taskset -c 5 build/$p.rust $n 3)); z=($(taskset -c 5 build/$p.zig $n 3)); s=ok
  [ -n "${a[2]}" ] && [ "${a[*]:0:3}" = "${r[*]:0:3}" ] && [ "${a[*]:0:3}" = "${z[*]:0:3}" ] || { s=MISMATCH; bad=1; }; echo "$p n=$n $s c=${a[3]} rust=${r[3]} zig=${z[3]}"; done; }
chk divisor_sum 1 36 1000000; chk walsh_hadamard 1 2 512 2048; chk max_subarray 1 100 5000; chk pipeline 1 1000 1000003
chk chacha20 64 1088 65536; chk matmul 1 7 97; chk life 64 128; chk histogram 1 1003 65536; chk compaction 1 1003 1000003
chk lower_bound 4 1000 10000; chk crc32c 1 255 1000003; chk nqueens 1 2 5 9; chk expr_trees 0 1 5 14
exit $bad
