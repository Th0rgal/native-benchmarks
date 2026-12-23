# native-benchmarks

How close does a naive program get to expert machine code? Thirteen small programs, each written the same naive way in **C, Rust, Zig, Rattle, Lean 4 and Python**, against an **expert version in C** (SIMD and threads) and, for five of them, **CUDA C**. The Lean source is compiled twice: by the stock Lean compiler and by [lean-native](https://github.com/lfglabs-dev/lean-native), which is meant to find the expert version by itself. The Rust source is compiled twice too: by `rustc` and by [Rattle](https://github.com/anthropics/rattle).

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

The suite runs on two machines: a [lean.ci](https://lean.ci) virtual machine (AMD Ryzen 9 9950X, x86-64), which gives the main results, and a DGX Spark (ARM), which also has the CUDA versions. The expert C is written for each machine's vector instructions, in `expert_x86.c` where the two differ.

Results: [`RESULTS.md`](RESULTS.md). What lean-native is missing: [`GAPS.md`](GAPS.md).

## Rules

- The naive versions use the same algorithm in every language. The Lean code has no `@[csimp]`, no hints and no fast version. Only C and CUDA have expert versions.
- Every program prints a digest of its answer. Every run, timed or not, is compared with naive C on the same input, or with expert C where naive C would take too long.
- Only the computation is timed. Building the input and hashing the answer are not. CUDA times are host memory to host memory; kernel-only times are in the raw results.
- The *small* size runs in every version. The *large* size runs where the version is fast enough.
- Rattle builds the Rust source at `-O3` with `--unproved`, so nothing is proved about these programs. In this mode Rattle checks every integer operation for overflow at run time; the Rust build checks array bounds but not overflow. With overflow checks on, `rustc` is 22 times slower on `histogram` and 1.9 times on `matmul`, and within 12% elsewhere ([data](results/checks/lean-ci-rust-overflow-checks.json)).
- C, Rust, Zig and stock Lean are built for the exact CPU. lean-native and Rattle have no option for that: lean-native builds for a generic CPU of the architecture, and Rattle's ordinary code uses AVX2 at most. Rattle only runs on x86-64 Linux, so it has no DGX Spark times.
- Each of the 11 rounds runs every version once, in rotating order, on pinned cores (the Cortex-X925 ones on the DGX Spark). One version runs twice per round to show the noise. All versions get huge pages.
- A run disturbed by other work on the machine is discarded and repeated. On the DGX Spark that includes GPU work above 10% during large CPU cells, because the GPU shares its memory with the CPU. On the virtual machine it includes time taken by the host. `MAX_OTHER_CORES`, `GPU_SHARE` and `RETRIES` change the limits; discarded runs are in the result files.
- Times on the two machines are not comparable with each other.

## Run it

On a lean.ci VM with 16 cores (or another x86-64 Linux machine with AVX-512). The script downloads the compilers, builds everything and checks every version against naive C:

```bash
RATTLE_DIR=<rattle checkout>/rattle runner/setup_lean_ci.sh <work folder>   # or NO_RATTLE=1
. <work folder>/env.sh
python3 runner/bench.py --out results/results.json
```

Rattle has no binary release. Building commit `3237c14` took 1 h 40 min and 24 GB of memory on that VM.

On a DGX Spark (or an aarch64 Linux machine with an NVIDIA GPU), with Nix, `rustc`, `zig`, `nvcc`, Lean 4.36 and a lean-native checkout next to this one, or at `LEAN_NATIVE_DIR`:

```bash
(cd ../lean-native && lake build lean-native)
python3 runner/build.py
python3 runner/bench.py --out results/spark.json
tests/check_all.sh; tests/check_cuda.sh
```

Then write the tables and the website data:

```bash
python3 runner/report.py results/results.json results/spark.json > RESULTS.md
python3 runner/export_site.py <site data directory>
```

`--no-gpu` skips the GPU cells and `--resume` keeps finished ones, for machines that are shared. Compiler versions, exact commands, threads, machine load, discarded rounds and every sample are in the result files.

Each program lives in `programs/<name>/`: `io.h` builds the input and hashes the answer for C, `naive.*` and `expert.*` are the versions. `legacy/` holds the earlier races and their site assets.
