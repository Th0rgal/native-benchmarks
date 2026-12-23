# Prototype: four automatic rewrites in lean-native

These are measurements of a prototype, not of released lean-native. The prototype is commit [`f73b279`](https://github.com/lfglabs-dev/lean-native/tree/feat/auto-rewrites-naive-bench) on the branch `feat/auto-rewrites-naive-bench` ([closed PR #351](https://github.com/lfglabs-dev/lean-native/pull/351)). It is not meant to be merged: the fast code it calls is handwritten C and CUDA.

The Lean programs are the same naive ones as in the rest of the suite. `build-exe --enable-dataflow` finds the algorithm, proves a faster one equal to it, and uses that.

## Results

lean-native time / expert time on the DGX Spark (GB10), 2026-12-23, medians of 11 rounds. Expert is C on the same cores, or CUDA C on the GPU. The target is at most 2x. All samples are in [`results/prototype.json`](results/prototype.json).

| Program | Small, 1 core | Large, 1 core | Large, 10 cores | Large, GPU |
|:--|--:|--:|--:|--:|
| divisor_sum | 0.62 µs / 0.37 µs = 1.66x | 0.30 ms / 0.29 ms = 1.03x | 36.90 µs / 35.66 µs = 1.03x | – |
| max_subarray | 0.37 µs / 0.24 µs = 1.59x | 4.71 ms / 2.54 ms = 1.85x | 1.06 ms / 0.42 ms = **2.54x, miss** | – |
| chacha20 | 4.72 µs / 5.05 µs = 0.94x | 19.89 ms / 21.02 ms = 0.95x | 2.29 ms / 2.36 ms = 0.97x | – |
| matmul | 23.58 µs / 17.67 µs = 1.33x | 157.21 ms / 149.41 ms = 1.05x | 21.94 ms / 18.01 ms = 1.22x | 7.38 ms / 5.70 ms = 1.29x |

Only `matmul` has a GPU rewrite. `chacha20` is rewritten for the CPU.

**How it was measured:** as in the rest of the suite, with one exception. A run is discarded when other work takes more than 2% of the pinned cores. For `chacha20` on 10 cores the limit was 5% for both versions, because the Lean program needs about 3.8 s to build its input and few runs that long stay undisturbed on this shared machine. The limit is in the result file (`pinned_share`). The two large `chacha20` cells compare only lean-native and expert C.

**The miss:** `max_subarray` on 10 cores. The likely cause is memory: Lean stores each `Int32` of an `Array` in an 8-byte slot, so the program reads 134 MB instead of 67 MB. Only reading the data takes 1.45 ms on 10 cores from 8-byte slots and 0.68 ms from packed words. (That is a plain read; the prototype is faster than it, so the read test is not a strict limit.) Next step: packed arrays, [#356](https://github.com/lfglabs-dev/lean-native/issues/356).

## What is proved

- Each rewritten program gets a theorem `original = optimized`, checked by Lean's kernel. The four main theorems use only the standard axioms (`propext`, `Classical.choice`, `Quot.sound`). There is no `sorry`, no `native_decide` and no `@[csimp]`.
- Rules match the shape of the code, not names. Nine programs outside this suite are rewritten, at least two per rule, and seven unsafe lookalikes are refused.

## What is trusted

- That each handwritten C or CUDA kernel computes its Lean definition. No theorem covers this. It is only tested: optimized and ordinary binaries agree on 23 sizes, on 1 thread, 4 threads and the GPU, and five deliberately broken kernels are caught.
- The C compiler, the thread library, and for the GPU: `nvcc`, the NVIDIA driver, `libcuda` and the hardware.
- Lean's kernel, and the parts of lean-native listed in its `TRUSTED.md`.

## Checks on this commit

- Pass: `lake build LeanNativeTests LeanNativeProofs`, `lean-native lint`, `self-test`, `fast-check`, `scripts/check_rewrites.py --gpu --mutate`, and this suite's `tests/check_all.sh`.
- **Fail:** two CI jobs (Tier-0 gate and Formal Bridge), both in the proof-continuity check. It blocks changes to reviewed compiler files and growth of the trusted code until a person reviews them. The handwritten kernels are such growth.

## Next step

Generate the kernels from Lean with proof, so that nothing handwritten is trusted: SIMD ([#353](https://github.com/lfglabs-dev/lean-native/issues/353)), PTX ([#354](https://github.com/lfglabs-dev/lean-native/issues/354)) and threads ([#355](https://github.com/lfglabs-dev/lean-native/issues/355)). The theorems and the matching code of the prototype can be reused. [`GAPS.md`](GAPS.md) ranks all missing features by the number of programs they help.
