#!/bin/bash
# Compares every built version with naive C on edge-case sizes, and expert C and lean-native also on several threads.
# Run runner/build.py first, then this from the repo root, with the same ONLY if any. Works on any machine; missing versions are reported.
IFS=, read -ra only <<< "${ONLY:-}"; for i in "${only[@]}"; do case $i in ""|c_naive|c_expert|rust|zig|lean_stock|lean_native|rattle|cuda|python) ;; lean_native_*) ;; *) echo "ONLY: no such version: '$i'" >&2; exit 1;; esac; done
[ -z "${ONLY:-}" ] || [[ ",$ONLY," = *,c_naive,* ]] || { echo "ONLY needs c_naive: the answers are compared with it" >&2; exit 1; }
# With PUBLISH=1 also the other configurations of lean-native, on one and on several threads.
LANES=$(python3 -c 'import sys; sys.path.insert(0, "runner"); import suite; print(*[i for i in suite.lanes()[1:] if suite.PUBLISH and suite.wanted(i)])') || exit 1
THREADS_MANY=${THREADS_MANY:-$(python3 -c 'import sys; sys.path.insert(0, "runner"); import suite; print(len(suite.FAST))')} || exit 1
export LANES THREADS_MANY BIN=${BUILD:-build}
# Prototypes that build.py could not compile: published as such, so not an error here.
export UNCOMPILED=" $(python3 -c 'import json, sys; print(*[k for k in json.load(open(sys.argv[1]))["failed"] if k.split("/")[1].startswith("lean_native_")])' $BIN/build.json 2>/dev/null) "
one(){ p=$1 n=$2; a=($($BIN/$p.c_naive $n 3)); bad="" note="" L=
  for i in $LANES; do if [[ "$UNCOMPILED" = *" $p/$i "* ]]; then note="$note ($i did not compile)"; else L="$L $i"; fi; done
  [ ${#a[@]} = 4 ] || bad=" c_naive:no-answer"
  [ "${NO_RATTLE:-0}" = 0 ] && [ $(uname -m) = x86_64 ] && r=rattle || r=
  only(){ [ -z "${ONLY:-}" ] || [[ ",$ONLY," = *",$1,"* ]]; }
  # run <expected> <label> <command...>: tells a wrong answer from a crash or a timeout
  run(){ want=$1 label=$2; shift 2; r=($(timeout 120 "$@" 2>/dev/null; echo "exit=$?")); s=${r[-1]#exit=}
    if [ "$s" != 0 ]; then bad="$bad $label:$([ $s = 124 ] && echo TIMEOUT || echo "CRASH($s)")"; elif [ "$want" != "${r[*]:0:3}" ]; then bad="$bad $label:MISMATCH"; fi; }
  for i in c_expert rust zig lean_stock lean_native $L $r; do
    only $i || continue
    [ -x $BIN/$p.$i ] || { bad="$bad $i:not-built"; continue; }
    LEAN_NATIVE_GPU=off LEAN_NUM_THREADS=1 run "${a[*]:0:3}" $i $BIN/$p.$i $n 3
  done
  if only c_expert && [ -x $BIN/$p.c_expert ]; then THREADS=$THREADS_MANY run "${a[*]:0:3}" c_expert-threads $BIN/$p.c_expert $n 3; fi
  for i in lean_native $L; do only $i && [ -x $BIN/$p.$i ] || continue; LEAN_NATIVE_GPU=off LEAN_NUM_THREADS=$THREADS_MANY run "${a[*]:0:3}" $i-threads $BIN/$p.$i $n 3; done
  echo "$p n=$n ${bad:-ok}$note"; [ -z "$bad" ]; }
export -f one
sizes(){ p=$1; shift; for n in "$@"; do echo "$p $n"; done; }
{ sizes divisor_sum 1 36 1000000 123457; sizes walsh_hadamard 1 2 4 8 512 2048; sizes max_subarray 1 100 127 128 5000 32769 40000; sizes pipeline 1 1000 1000003
  sizes chacha20 64 1088 16448 65536; sizes matmul 1 7 31 33 97 257 300; sizes life 64 128; sizes histogram 1 1003 65536; sizes compaction 1 15 16 17 1003 1000003
  sizes lower_bound 4 1000 10000; sizes crc32c 1 255 511 512 513 1003 65537 1000003; sizes nqueens 1 2 5 9; sizes expr_trees 0 1 5 14; } |
  xargs -P 2 -L 1 bash -c 'one "$@"' _
[ "${PIPESTATUS[1]}" = 0 ] && echo "ALL OK" || { echo "FAILED"; exit 1; }
