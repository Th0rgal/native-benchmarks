#!/bin/bash
# Prepares a fresh lean.ci x86-64 VM: toolchains, sources, builds and checks. Everything is public, no secrets.
# Usage: setup_lean_ci.sh <work folder>   (this checkout is used as is; build Rattle first with setup_rattle.sh and pass its RATTLE_DIR, or set NO_RATTLE=1)
# Writes <work folder>/env.sh, to be sourced before runner/bench.py.
set -euo pipefail
W=$(realpath -m "$1"); REPO=$(cd "$(dirname "$0")/.." && pwd); T=$W/tools; mkdir -p "$W"/{dl,tools,logs}
LEAN_NATIVE_COMMIT=2c3b3bdf2f7729bfc5c8c09501b14d6055a30fd3
[ -d "$W/lean-native" ] || git clone -q https://github.com/lfglabs-dev/lean-native "$W/lean-native"
git -C "$W/lean-native" checkout -q $LEAN_NATIVE_COMMIT
cd "$W/dl"
get() { [ -f "$(basename "$1")" ] || curl -sSfLO "$1"; }
get https://github.com/llvm/llvm-project/releases/download/llvmorg-23.1.5/LLVM-23.1.5-Linux-X64.tar.xz & a=$!
get https://static.rust-lang.org/dist/rust-1.100.1-x86_64-unknown-linux-gnu.tar.xz & b=$!
get https://ziglang.org/download/0.17.1/zig-x86_64-linux-0.17.1.tar.xz & c=$!
wait $a; wait $b; wait $c
sha256sum -c - <<'EOF'
f72edb0b36580ece7f52e23858f00c18fad4e87395ea7ad05d7e55c39f8fc78a  LLVM-23.1.5-Linux-X64.tar.xz
cf0d1dc00dbccc0bc63ec0bdb3da8bafe3e969cb3fbfa36dc5e6205467a50fea  rust-1.100.1-x86_64-unknown-linux-gnu.tar.xz
3581863e3cbcfd0fce0efc682ce7e9e93da96668a977791d356a26d2a7e9b17a  zig-x86_64-linux-0.17.1.tar.xz
EOF
[ -x "$T/LLVM-23.1.5-Linux-X64/bin/clang" ] || tar -xJf LLVM-23.1.5-Linux-X64.tar.xz -C "$T" & a=$!
[ -x "$T/zig-x86_64-linux-0.17.1/zig" ] || tar -xJf zig-x86_64-linux-0.17.1.tar.xz -C "$T" & b=$!
if [ ! -x "$T/rust/bin/rustc" ]; then
  tar -xJf rust-1.100.1-x86_64-unknown-linux-gnu.tar.xz -C "$T"
  "$T/rust-1.100.1-x86_64-unknown-linux-gnu/install.sh" --prefix="$T/rust" --components=rustc,rust-std-x86_64-unknown-linux-gnu --disable-ldconfig > "$W/logs/rust-install.log"
fi
wait $a; wait $b
LEAN_TOOLCHAIN=/opt/elan/toolchains/leanprover--lean4---v4.36.0   # preinstalled on lean.ci images
if [ ! -x $LEAN_TOOLCHAIN/bin/lean ]; then
  get https://github.com/leanprover/lean4/releases/download/v4.36.0/lean-4.36.0-linux.tar.zst
  echo "2b7ab1ed8b92d2e6abfaf41344823b510064dbc9c0260cac73eb496ab2dea6eb  lean-4.36.0-linux.tar.zst" | sha256sum -c -
  tar --zstd -xf lean-4.36.0-linux.tar.zst -C "$T"; LEAN_TOOLCHAIN=$T/lean-4.36.0-linux
fi
cat > "$W/env.sh" <<EOF
export LEAN_TOOLCHAIN=$LEAN_TOOLCHAIN CLANG=$T/LLVM-23.1.5-Linux-X64/bin/clang RUSTC=$T/rust/bin/rustc ZIG=$T/zig-x86_64-linux-0.17.1/zig LEAN_NATIVE_DIR=$W/lean-native
export RATTLE_DIR=${RATTLE_DIR:-} NO_RATTLE=${NO_RATTLE:-0} TARGET_CPU=${TARGET_CPU:-} ONLY=${ONLY:-}
EOF
. "$W/env.sh"
(cd "$W/lean-native" && PATH=$LEAN_TOOLCHAIN/bin:$PATH SANDBOXED_ALLOW_RAW_LAKE=1 LEAN_NUM_THREADS=2 lake build lean-native) > "$W/logs/lake.log" 2>&1
cd "$REPO"; built=0; python3 runner/build.py || built=$?   # check what was built, but do not call an incomplete build a success
tests/check_all.sh | tee "$W/logs/check.log"
exit $built
