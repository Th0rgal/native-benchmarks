#!/bin/bash
# Builds the pinned Rattle compiler and the libraries that the suite links, or checks a finished build.
# Usage: setup_rattle.sh <work folder>     then use RATTLE_DIR=<work folder>/src/rattle
# Needs x86-64 Linux with AVX2, gcc, git and curl. The first build takes 1 h 40 min on 16 cores with 48 GiB
# (JOBS=11, each up to 4 GiB in stage 1). A finished stage is kept, so running this again continues at the next one.
set -euo pipefail
W=$(realpath -m "$1"); COMMIT=3237c1496bb7566637d2bacf51c67d8c984d4e56
# The compiler that the published results used. Stages 4 and 5 of the bootstrap have to be equal, so a build is
# expected to give the same bytes; whether it does on another machine or in another folder has not been tested.
PUBLISHED=f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0
RUSTUP=dda7234360b7f578ca8b0ddcb80145646fa61a67c1720a5abc7051b35c9fcb71      # rustup-init 1.29.1
BAZELISK=37c6c243a5a0d2cb6a16a74012c108c47ae9eb5c0455251881e66e7f393a4ce1    # 1.31.0; it reads .bazelversion (9.3.1)
export RUSTUP_HOME=$W/rustup CARGO_HOME=$W/cargo BAZELISK_HOME=$W/bazelisk PATH=$W/cargo/bin:$W/bin:$PATH
mkdir -p "$W"/{dl,bin}
get() { [ -f "$W/dl/$2" ] || curl -sSfL -o "$W/dl/$2" "$1"; echo "$3  $W/dl/$2" | sha256sum -c --quiet -; }
if [ ! -d "$W/src/.git" ]; then
  git init -q "$W/src"; git -C "$W/src" remote add origin https://github.com/anthropics/rattle
  git -C "$W/src" fetch -q --depth 1 origin $COMMIT; git -C "$W/src" checkout -q FETCH_HEAD
fi
[ "$(git -C "$W/src" describe --always --dirty --abbrev=40)" = $COMMIT ] || { echo "$W/src is not a clean checkout of $COMMIT" >&2; exit 1; }
cd "$W/src/rattle"
if [ ! -x build/rattle ]; then
  get https://static.rust-lang.org/rustup/archive/1.29.1/x86_64-unknown-linux-gnu/rustup-init rustup-init $RUSTUP
  chmod +x "$W/dl/rustup-init"; "$W/dl/rustup-init" -y -q --no-modify-path --default-toolchain none --profile minimal
  (cd ../antt && rustup toolchain install --no-self-update && rustup target add x86_64-unknown-linux-musl)   # antt/rust-toolchain.toml chooses the version
  # The steps of rattle/bootstrap.sh, except that a finished stage is not thrown away.
  source bootstrap/steps.sh
  export ANTT_CACHE_DIR=$PWD/build/stage1/antt-cache; mkdir -p build/done
  stage() { [ ! -e "build/done/$1" ] || return 1; echo "stage $1 begins $(date -u +%FT%TZ)"; [ "$1" -lt 2 ] || rm -rf "build/stage$1"; mkdir -p build/stage1 "build/stage$1"; }
  finished() { sync; date -u +%FT%TZ > "build/done/$1"; sync; }
  if stage 0; then build_antt; generate_sources; bootstrap/mounts/generate.sh; finished 0; fi
  if stage 1; then compile_with_antt build/stage1/bootstrap; finished 1; fi   # continues from antt's cache
  if stage 2; then compile_with_prover build/stage1/bootstrap build/stage2; build_image; link build/stage1/bootstrap build/stage2 rattle --image $image; finished 2; fi
  if stage 3; then optimize build/stage2/rattle build/stage3; link build/stage2/rattle build/stage3 rattle --image $image; finished 3; fi
  for n in 4 5; do if stage $n; then
    optimize build/stage$((n - 1))/rattle build/stage$n -O3 --profile compiler/cli/rattle/profile.txt
    link build/stage$((n - 1))/rattle build/stage$n rattle --image $image; finished $n; fi; done
  diff --recursive --brief build/stage4 build/stage5; install build/stage5/rattle build/rattle
fi
libs=(core os access heap global alloc std); missing=0
for l in "${libs[@]}"; do [ -f "bazel-bin/library/$l/$l.rti" ] || missing=1; done
if [ $missing = 1 ]; then
  get https://github.com/bazelbuild/bazelisk/releases/download/v1.31.0/bazelisk-linux-amd64 bazelisk $BAZELISK
  install "$W/dl/bazelisk" "$W/bin/bazel"
  bazel --output_user_root="$W/bazel-root" build --output_groups=code "${libs[@]/#///library/}"
fi
sha256sum build/rattle $(for l in "${libs[@]}"; do echo "bazel-bin/library/$l/$l.rti"; done) | tee "$W/rattle.sha256"
[ "$(sha256sum < build/rattle | cut -d' ' -f1)" = $PUBLISHED ] && echo "same compiler as the published results" || echo "NOTE: not byte for byte the compiler of the published results ($PUBLISHED)"
