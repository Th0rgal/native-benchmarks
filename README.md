# native-benchmarks

How close does a naive program get to expert machine code? Thirteen small programs, each written the same naive way in **C, Rust, Zig, Lean 4 and Python**, against an **expert version in C** (SIMD and threads) and, for five of them, **CUDA C**. The Lean source is compiled twice: by the stock Lean compiler and by [lean-native](https://github.com/lfglabs-dev/lean-native), which is meant to find the expert version by itself.

| Program | What an expert does |
|:--|:--|
| `divisor_sum` | search up to √n, in SIMD, on all threads |
| `walsh_hadamard` | n log n butterflies |
| `max_subarray` | one linear pass over segment summaries |
| `pipeline` | fuse map, filter, map and fold |
| `chacha20` | many blocks at once, one per lane |
| `matmul` | packed, tiled micro-kernel |
| `life` | 64 cells per word, bit-sliced adders |
| `histogram` | one pass with private tables |
| `compaction` | count, prefix sum, packed writes |
| `lower_bound` | interleaved branch-free binary search |
| `crc32c` | carry-less-multiply folding |
| `nqueens` | bitmasks and symmetry |
| `expr_trees` | compose the passes, reuse nodes in place |

Results: [`RESULTS.md`](RESULTS.md). What lean-native is missing: [`GAPS.md`](GAPS.md).

## Rules

- The naive versions use the same algorithm in every language. The Lean code has no `@[csimp]`, no hints and no fast version. Only C and CUDA have expert versions.
- Every program prints a digest of its answer. Every run, timed or not, is compared with naive C on the same input, or with expert C where naive C would take too long.
- Only the computation is timed. Building the input and hashing the answer are not. CUDA times are host memory to host memory; kernel-only times are in the raw results.
- The *small* size runs in every version. The *large* size runs where the version is fast enough.
- Each of the 11 rounds runs every version once, in rotating order, on pinned Cortex-X925 cores. One version runs twice per round to show the noise. A run disturbed by other work on the machine is discarded and repeated; that includes GPU work during large CPU cells, because the GPU shares its memory with the CPU. All versions get huge pages. `MAX_OTHER_CORES` relaxes the limit on other work for inputs that fit in the private cache; the result files record it.

## Run it

Needs a DGX Spark (or an aarch64 Linux machine with an NVIDIA GPU), Nix, `rustc`, `zig`, `nvcc`, Lean 4.36 and a lean-native checkout next to this one, or at `LEAN_NATIVE_DIR`.

```bash
(cd ../lean-native && lake build lean-native)
python3 runner/build.py
python3 runner/bench.py --out results/results.json
python3 runner/report.py results/results.json > RESULTS.md
python3 runner/export_site.py results/results.json <site data directory>
tests/check_c.sh; tests/check_lean.sh; tests/check_rust_zig.sh; tests/check_cuda.sh
```

`--no-gpu` skips the GPU cells and `--resume` keeps finished ones, for machines that are shared. Compiler versions, exact commands, threads, machine load, discarded rounds and every sample are in the result files.

Each program lives in `programs/<name>/`: `io.h` builds the input and hashes the answer for C, `naive.*` and `expert.*` are the versions. `legacy/` holds the earlier races and their site assets.
