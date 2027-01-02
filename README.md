# native-benchmarks

How close does a naive program get to expert machine code? Thirteen small programs, each written the same naive way in **C, Rust, Zig, Rattle, Lean 4 and Python**, against an **expert version in C** (SIMD and threads) and, for five of them, **CUDA C**. The Lean source is compiled twice: by the stock Lean compiler and by [lean-native](https://github.com/lfglabs-dev/lean-native), which is meant to find the expert version by itself. The Rust source is compiled twice too: by `rustc` and by [Rattle](https://github.com/anthropics/rattle).

| Program | What an expert does |
|:--|:--|
| `divisor_sum` | factor n (Pollard's rho), multiply over the prime powers |
| `walsh_hadamard` | n log n butterflies, radix 16, in cache-sized passes |
| `max_subarray` | one linear pass over segment summaries |
| `pipeline` | fuse map, filter, map and fold |
| `chacha20` | many blocks at once, one per lane |
| `matmul` | Strassen on top, then a packed, tiled micro-kernel |
| `life` | 64 cells per word, bit-sliced adders, all generations in one sweep |
| `histogram` | one pass with private tables |
| `compaction` | count, prefix sum, packed writes; on one ARM core one pass with SVE `COMPACT` |
| `lower_bound` | interleaved branch-free binary search |
| `crc32c` | carry-less-multiply folding |
| `nqueens` | bitmasks and symmetry |
| `expr_trees` | compose the passes, reuse nodes in place |

The latest validated results are in [`results/dataset.json`](results/dataset.json), the only source of the [web page](https://veritylabs.dev/lean-native-benchmark), and as tables in [`RESULTS.md`](RESULTS.md). lean-native is measured in three configurations, which [`runner/lanes.json`](runner/lanes.json) fixes: the production compiler (LLVM only), a hybrid with proved machine code, and a prototype with specialised kernels. The last two are not on its main branch.

The suite runs on two machines: a [lean.ci](https://lean.ci) virtual machine (AMD Ryzen 9 9950X or 9950X3D, x86-64), which gives the main results, and a DGX Spark (ARM), which also has the CUDA versions. The expert C is written for each machine's vector instructions, in `expert_x86.c` where the two differ.

[`PROGRESS.md`](PROGRESS.md) follows lean-native and expert C over all runs, each on its own against naive C, which stays the same. The dataset has the same numbers under `progress`, the medians over random code layouts under `layouts`, and how much faster naive C is with the allocator that Lean programs use under `allocator`.

What lean-native is missing: [`GAPS.md`](GAPS.md).

## Rules

- The naive versions use the same algorithm in every language. The Lean code has no `@[csimp]`, no hints and no fast version. Only C and CUDA have expert versions.
- Every program prints a digest of its answer. Every run, timed or not, is compared with naive C on the same input, or with expert C where naive C would take too long.
- Only the computation is timed. Building the input and hashing the answer are not. CUDA times are host memory to host memory; kernel-only times are in the raw results.
- The *small* size runs in every version. The *large* size runs where the version is fast enough.
- Three programs are only meant for some sizes, and the two sizes of the suite are such sizes: `walsh_hadamard` for powers of two, `chacha20` and `life` for multiples of 64. At other sizes the expert C gives another answer than stock Lean or crashes, and for `chacha20` naive C gives another answer too. The programs do not check the size. The other ten agree with stock Lean at all small sizes that we tried (1 to 257; `nqueens` and `expr_trees` 1 to 9).
- Rattle builds the Rust source at `-O3` with `--unproved`, so nothing is proved about these programs. In this mode Rattle checks every integer operation for overflow at run time; the Rust build checks array bounds but not overflow. With overflow checks on, `rustc` is 22 times slower on `histogram` and 1.9 times on `matmul`, and within 12% elsewhere ([data](results/checks/lean-ci-rust-overflow-checks.json)).
- Stock Lean is built with `-O3 -DNDEBUG`, the flags of Lake's release build. Runs with a suite before `2a258f3` (26 December 2026) lacked `-DNDEBUG`, which made stock Lean slower than it had to be; do not compare their stock Lean times with later ones.
- C, Rust, Zig, stock Lean and the lean-native prototypes with switches in `runner/lanes.json` are built for the exact CPU. lean-native's default settings, used for the production configuration and the x86-64 hybrid one, build for a generic CPU of the architecture, and Rattle's ordinary code uses AVX2 at most. Rattle only runs on x86-64 Linux, so it has no DGX Spark times.
- Each of the 11 rounds runs every version once, in rotating order, on pinned cores (the Cortex-X925 ones on the DGX Spark). One version runs twice per round to show the noise. All versions get huge pages. C, Rust and Zig use the allocator of the C library, and Lean programs bring their own (mimalloc); `ONLY=c_naive,c_naive_lean_alloc` builds and times naive C with that one, and `RESULTS.md` says where it matters.
- A run disturbed by other work on the machine is discarded and repeated. On one core, other work only counts if the kernel had to take the program off its core for it. On several cores a run is discarded if tasks waited more than 2% of it on one core while other work ran that long on the pinned cores, because one late thread delays the others. For a GPU run, other work may take 2% of the pinned cores on average, because the driver's own threads run there too. On the DGX Spark that includes GPU work above 10% during large CPU cells, because the GPU shares its memory with the CPU. On the virtual machine it includes time taken by the host, and runs next to a neighbour that slows the pinned cores: a lean.ci VM has no cores of its own, so a small probe is timed before and after each run. It is compared with the fastest single CPU of the VM at any time of the run, so a neighbour that is there from the start is found too, unless it slows every CPU for the whole run; `compare.py` finds that if the repeat was quieter. The results of 2026-12-23 were measured before that probe existed. `MAX_OTHER_CORES`, `GPU_SHARE` and `RETRIES` change the limits; discarded runs are in the result files.
- Where the linker puts a function in memory changes the time of short loops. Each published time is from one build, so it includes that luck. `runner/layouts.py` links every C and Lean program in 8 random function orders and times them with the small input on one core ([lean.ci](results/checks/lean-ci-code-layouts.json), [DGX Spark](results/checks/spark-code-layouts.json), lean-native `323bf2d` on lean.ci and `9e0154f` on the DGX Spark; files with a commit in their name in the same folder are from earlier versions). The table below has the medians over the random orders. Of lean-native's programs, the slowest order took up to 1.48 times as long as the fastest on lean.ci (`matmul`) and 1.53 times on the DGX Spark (`histogram`). On lean.ci stock Lean's `crc32c` varies by 1.32: the published build of lean-native is 2.59 times as fast as that of stock Lean, but 1.99 times over the random orders. So do not read a difference between two compiler commits, or a small one between two versions, as a better or worse compiler without a test of other orders.
- Times on the two machines are not comparable with each other.

### Speed against stock Lean over random code layouts

Stock Lean's time / lean-native's time (production, `323bf2d` on lean.ci and `9e0154f` on the DGX Spark), each the median of 8 random function orders; above 1, lean-native is faster. "Spread" is lean-native's slowest order / its fastest.

| Program | lean.ci | Spread | DGX Spark | Spread |
|:--|--:|--:|--:|--:|
| `divisor_sum` | 1120.34 | 1.01 | 1056.99 | 1.00 |
| `walsh_hadamard` | 1.68 | 1.00 | 84.00 | 1.14 |
| `max_subarray` | 213.87 | 1.06 | 160.72 | 1.01 |
| `pipeline` | 8.87 | 1.02 | 9.96 | 1.01 |
| `chacha20` | 1.90 | 1.03 | 2.79 | 1.02 |
| `matmul` | 4.56 | 1.48 | 11.93 | 1.08 |
| `life` | 2.45 | 1.02 | 2.27 | 1.01 |
| `histogram` | 138.44 | 1.18 | 110.50 | 1.53 |
| `compaction` | 0.99 | 1.04 | 0.96 | 1.06 |
| `lower_bound` | 3.71 | 1.01 | 19.78 | 1.02 |
| `crc32c` | 1.99 | 1.01 | 14.75 | 1.00 |
| `nqueens` | 1.02 | 1.11 | 0.91 | 1.20 |
| `expr_trees` | 5.19 | 1.06 | 5.34 | 1.03 |
| Geometric mean | 7.82 | | 14.79 | |

The DGX Spark is at a newer commit than lean.ci, so the two columns are not from the same compiler: lean.ci does not have [#598](https://github.com/lfglabs-dev/lean-native/pull/598) yet.

**Most of the lead comes from rules that recognise a pattern.** lean-native looks for some known shapes of naive code and puts in a better, prepared algorithm. It does not look at names, the Lean sources are unchanged, and Lean's kernel checks a proof that each new function gives the same results. But this is no general loop optimisation: most rules recognise one algorithm each. They were written when this suite was known, and a program without such a pattern gains nothing. On the DGX Spark the rules now change 10 of the 13 programs. The geometric mean over stock Lean is 14.79 there, but 1.26 over the 3 programs that no rule changes (`compaction`, `life`, `nqueens`). On lean.ci, where the rules change 5 programs, it is 7.82, and 2.01 over the other 8. How often such patterns occur in other programs is not known from this suite.

On the DGX Spark, against the round before (`323bf2d`), over the random orders:

- **Faster, all from #598:** `walsh_hadamard` takes 0.03 of the time (an n log n butterfly); `crc32c` takes 0.14 of the time (table look-ups for eight bytes at once); `lower_bound` takes 0.16 of the time (a binary search, as the program carries a proof that the array is sorted); `matmul` takes 0.18 of the time (one matrix is transposed first); `chacha20` takes 0.55 of the time (the small vectors stay in registers).
- **Unchanged:** the other eight programs, within 3%.
- **Still slower than stock Lean:** `nqueens` and `compaction`.
- **Now with an answer:** the large inputs of `walsh_hadamard`, `matmul` and `lower_bound`, which took more than 20 s before. lean-native now answers every large input there.

The CUDA times of `life` are noisy in this round: two equal runs differ by 21%.

On lean.ci, against the round before (`9ac8e71`), over the random orders:

- **Faster:** `divisor_sum` and `max_subarray` take 0.001 and 0.008 of the time, since [#560](https://github.com/lfglabs-dev/lean-native/pull/560). Their large inputs have an answer now.
- **Not comparable in time:** the others. This round ran on a Ryzen 9 9950X3D, the one before on a 9950X, and stock Lean takes 4 to 9% longer here too. Against stock Lean they moved by at most 4%.
- **No gain over stock Lean:** `compaction` (0.99) and `nqueens` (1.02).
- **Missing:** 11 of the 13 cells with eight cores, because other work on the host disturbed too many tries. They are marked as missing and not filled from older rounds. `walsh_hadamard`, `matmul` and `lower_bound` have no answer within 20 s for the large input.

With the source rewrites switched off (`--no-rewrites`), the same compiler builds the same file for 8 of the thirteen programs on lean.ci and for 3 on the DGX Spark. For the others, [`runner/ablation.py`](runner/ablation.py) measures how many times as fast the rewrites make the published build, on one core ([lean.ci](results/checks/lean-ci-rewrites-on-off.json), [DGX Spark](results/checks/spark-rewrites-on-off.json)). "No answer without" means that the build without rewrites takes more than 20 s:

| Program | lean.ci, small | lean.ci, large | DGX Spark, small | DGX Spark, large |
|:--|--:|--:|--:|--:|
| `divisor_sum` | 1,115 | no answer without | 1,018 | no answer without |
| `max_subarray` | 140 | no answer without | 91.8 | no answer without |
| `walsh_hadamard` | same file | same file | 37.9 | no answer without |
| `histogram` | 11.5 | 12.8 | 10.0 | 11.7 |
| `pipeline` | 8.1 | 8.3 | 8.5 | 8.3 |
| `crc32c` | same file | same file | 6.7 | 6.6 |
| `lower_bound` | same file | same file | 6.2 | no answer without |
| `matmul` | same file | same file | 5.8 | no answer without |
| `expr_trees` | 5.4 | 6.7 | 5.4 | 7.6 |
| `chacha20` | same file | same file | 1.8 | 1.8 |

These are single builds without other code layouts, and disturbed runs were not repeated. On the DGX Spark two equal runs of `histogram` differ by up to 9%.

## Run it

On a lean.ci VM with 16 cores (or another x86-64 Linux machine with AVX-512). The script downloads the compilers, builds everything and checks every version against naive C:

```bash
JOBS=11 runner/setup_rattle.sh <rattle folder>                               # once; skip it with NO_RATTLE=1 below
RATTLE_DIR=<rattle folder>/src/rattle runner/setup_lean_ci.sh <work folder>
. <work folder>/env.sh
python3 runner/bench.py                                                      # results/local/<date>-lean-ci.json
python3 runner/bench.py --out results/checks/lean-ci-repeat.json
python3 runner/compare.py results/local/<date>-lean-ci.json results/checks/lean-ci-repeat.json
python3 runner/pack.py <folder to keep> results/local/<date>-lean-ci.json results/checks/lean-ci-repeat.json <work folder>/logs/check.log
```

- `setup_rattle.sh` builds the pinned commit `3237c14` from source, because Rattle has no binary release. It took 1 h 40 min and 24 GB of memory on that VM. A finished stage is kept. A second build from scratch on another lean.ci VM gave the same compiler; [its record](results/checks/rattle-rebuild/README.md) also has two measured runs, which do not fully agree.
- `build.py` deletes the binaries of earlier builds. If a version does not compile it builds the others, lists the failure in `build.json` and fails. With `PUBLISH=1` a prototype may fail on some programs, but not on all.
- `bench.py` measures nothing if a version is missing or changed since `build.py` recorded its hash. It fails if an answer is wrong or a planned cell stays incomplete. Without `--out` it writes to `results/local/`, which git ignores, or with `PUBLISH=1` a whole run to `results/runs/`, and it does so only on a lean.ci VM or a DGX Spark; anywhere else, give `--out`.
- `layouts.py --out <file>` compiles the C and Lean versions itself, with the lean-native in `LEAN_NATIVE_DIR`, and times their function orders. It takes about 6 minutes on the DGX Spark.
- `compare.py` fails if either run is incomplete, or if the repeat gives another answer or a median that moved by more than 5%, or if a cell ran next to a neighbour judged by the quieter of the two runs. Files from before 2026-12-24 need `--legacy`.
- `pack.py` keeps the measured binaries, their hashes and the logs, in parts small enough to copy off a VM. Do this before the VM goes away.

lean.ci VMs do not all have the same CPU: the results of 26 December and the last ones of 27 December (`2026-12-27-3`) come from a Ryzen 9 9950X3D, those of 23 December and the earlier ones of 27 December from a 9950X. Each run file names its CPU. Compare times only between runs on the same CPU; `compare.py` refuses the others.

On an x86-64 CPU other than Zen 5, set `TARGET_CPU=native` for both setup and runs. That tests the suite; its times do not belong next to the published ones.
Without AVX-512 the expert C does not compile: also set `ONLY=c_naive,rust,rattle` (any list with `c_naive`) for setup, checks and runs.

On a DGX Spark (or an aarch64 Linux machine with an NVIDIA GPU), with Nix, `rustc`, `zig`, `nvcc`, a lean-native checkout next to this one or at `LEAN_NATIVE_DIR`, and the Lean version named in its `lean-toolchain` (from elan, or at `LEAN_TOOLCHAIN`):

```bash
(cd ../lean-native && lake build lean-native)   # with the lake of that Lean
python3 runner/build.py
python3 runner/bench.py          # results/local/<date>-spark.json
tests/check_all.sh; tests/check_cuda.sh
```

### Publish a run

A published run times every version and all lean-native configurations in the same rounds. Put the commits that `runner/lanes.json` names in `LEAN_NATIVE_DIR` (the first) and `LANES_DIR/<id>` (the others), build them as below (`build.py` refuses one that is not complete), commit everything, and on each of the two machines:

```bash
# with the Lean that their lean-toolchain names, also in LEAN_TOOLCHAIN if that is set (env.sh of the lean.ci setup sets an older one);
# in each configuration's folder, what `build` lists for it in runner/lanes.json; the prototypes read some of these modules when they run
targets(){ python3 -c 'import platform, sys; sys.path.insert(0, "runner"); import suite; print(*next(l["build"] for l in suite.lanes_on(platform.machine()) if l["id"] == sys.argv[1]))' $1; }
t=$(targets lean_native); (cd <production checkout> && lake build $t)
for i in lean_native_hybrid lean_native_kernels; do t=$(targets $i); (cd <lanes>/$i && lake build $t); done
# the hybrid configuration also needs its helper; the first line is for x86-64, the second for ARM64
(cd <lanes>/lean_native_hybrid/verification/machine-code/x86-64 && bash fetch.sh && cd entry && lake build x86-entry)
(cd <lanes>/lean_native_hybrid/verification/machine-code/arm64/entry && lake build arm64-entry)
export PUBLISH=1 LEAN_NATIVE_DIR=<production checkout> LANES_DIR=<folder with the others>
python3 runner/build.py && tests/check_all.sh
RETRIES=60 python3 runner/bench.py            # results/runs/<date>-lean-ci.json or results/runs/<date>-spark.json
python3 runner/publish.py write               # results/dataset.json, results/sources.json, RESULTS.md and PROGRESS.md
```

- One file per machine is published, the newest in `results/runs/`. Times from two files are never combined. The small cases of `2026-12-27-3-spark.json` were timed twice, because another job of ours ran beside the first timing; this was decided before the second one, which is published. The first one is [kept](results/checks/spark-2026-12-27-3-first-small-timing.json).
- The eight-core cases of `2026-12-27-3-lean-ci.json` were tried several times over eight hours, because neighbours on the host disturbed them; the cases on one core stay those of the first pass. The published state is the last one in which all 26 cases on one core are complete; the rule was set before the retries were read. It has 2 of 13 cases on eight cores. Its date is that of this state; the cases on one core were measured until 21:54 UTC. The [last retry](results/checks/lean-ci-2026-12-27-3-last-retry.json) has 4, but it saw a probe 0.3% faster, which put 8 cases on one core just over the limit (1.100 to 1.103 instead of at most 1.10; in the published state the same cases are at 1.097 to 1.0999), so it is not published. A retry replaces the list of discarded runs of a case.
- The same round ran on a second x86-64 machine, a virtual one with an AMD EPYC (Zen 5) at another provider, as a check: [times](results/checks/other-x86-2026-12-27-3.json), [function orders](results/checks/other-x86-code-layouts.json). Its programs from stock Lean and lean-native are the same files, byte for byte. With the small input on one core, lean-native is 1.80 times as fast as stock Lean on both machines (geometric mean of 13), and 1.78 times over the random function orders on both. Against naive C the machines differ more: `expr_trees` is 6.3 times as fast as naive C on lean.ci and 3.4 times there. 9 of its 13 cases on eight cores have no times.
- `publish.py` refuses a run that lacks a planned case or has an incomplete one on one core, was made with a changed suite, has fewer than 11 rounds, does not have the configurations, commits and switches that `lanes.json` named in its suite commit, or calls a commit production that is not on lean-native's main. It also refuses missing hashes, times that do not fit their medians, answers that differ between machines or core counts, and cases that are there twice or not planned.
- A lean-native configuration without a time in a cell has the reason instead: no answer within `RUN_LIMIT` seconds (20), a crash with its message, it ran on the CPU when asked for the GPU, or, for the two prototypes, the program did not compile.
- A case on several cores or on the GPU that other work disturbed too often, or for more than `CELL_LIMIT` seconds (2400), stays without any time, with that reason. `publish.py skip FILE REASON` does the same for the cases on several cores or on the GPU that a run never came to, for example because the VM was taken away. A case on one core has to be complete.
- If a program changes after it was measured, the dataset lists it under `outdated` and gives no ratio to an expert version that no longer exists. CI on main then fails until it is measured again, or when a run is older than 30 days. It does not notice a change of the build flags in `runner/build.py`: measure again after one.
- Older runs stay in `results/history/`, `results/acceptance/` and `results/runs/`, and in the `history` of the dataset.
- The website copies the dataset with an hourly job in its own repository, which opens a pull request when it has changed.

`--no-gpu` skips the GPU cells and `--resume` keeps finished ones, for machines that are shared. Compiler versions, exact commands, threads, machine load, discarded rounds and every sample are in the result files.

## Acceptance

lean-native is accepted when a commit on its `main` reaches 99% of the expert's throughput in every applicable case: expert C on one core at both sizes and on all pinned cores, and CUDA C on the GPU. That is 44 cases on the DGX Spark and 39 on lean.ci.

```bash
ONLY=c_naive,c_expert,lean_native,cuda python3 runner/build.py     # LEAN_NATIVE_DIR=<checkout with a built lean-native>
python3 runner/accept.py run --out results/acceptance/<name>.json  # [--rounds 31] [--all] [program ...]
python3 runner/accept.py judge results/acceptance/<name>.json      # judge again without measuring
python3 tests/test_accept.py; python3 tests/test_publish.py; python3 tests/test_blind.py
```

A case passes only if the whole confidence interval is at 99% or above. Commits that are not on `main` are reported as prototypes and are never accepted. A GPU version that runs on the CPU fails, and a file that lacks evidence (hashes, input size, threads, use of the GPU, a quiet probe) counts as not measured. `build.py` refuses a lean-native that is not built from the files checked out, and records its hash and any `LEAN_NATIVE_*` switches; a build with switches is a prototype. Looser limits for noise are not accepted. The benchmark programs stay naive, and speed says nothing about proofs: lean-native's own lint and trust checks have to pass as well.

Each program lives in `programs/<name>/`: `io.h` builds the input and hashes the answer for C, `naive.*` and `expert.*` are the versions. `legacy/` holds the earlier races and their site assets.
