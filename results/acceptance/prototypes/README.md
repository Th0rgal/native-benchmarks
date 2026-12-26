# Prototypes

Measurements of lean-native commits that are **not** on its `main`. They never count as accepted; production results are in the folder above.

**The passes in all files but the two `*-new-experts.json` are against weaker expert C.** On 26 December 2026 (#17) most expert versions became faster, and the one of `divisor_sum` got a better algorithm. A pass measured before that says nothing about the current expert versions.

Except for the `main-d918b01`, `int-15`, `int-16`, `mc-arm-1` and `mc-arm-2` files, all files here and above were measured with an older `accept.py` (before `c37da12` on 2026-12-25). They do not record the lean-native binary or its switches, so the judge now also calls them not usable; the verdicts of the cases are unchanged. Cells that were tried but never finished, mostly on 8 cores of a lean.ci VM, are missing from many of the `x86-*` files, together with their discarded runs: a later step of the same run dropped them. They count as not measured, as before.

## `spark-e2-r3-dcd49f2.json`

Branch `exp/e2-r3`, commit `dcd49f2`, on the DGX Spark, 11 rounds. Only the five programs that the branch is meant to rewrite were measured.

- **Switches, not recorded in the file:** built with `LEAN_NATIVE_E2=1`, which turns the rewrites on and also adds `-march=native`, and with `LEAN_NATIVE_CACHE_DISABLE=1`. `main` builds for a generic CPU, so part of the difference from production may come from that.
- **Answers:** 46 of 46 comparisons with naive C agree, at sizes around the guards and vector tails.
- **`expr_trees` was not rewritten:** `rewrite` in `LeanNative/Driver/Algorithm.lean` skips rules without a generated kernel, and the tree rule has none. Its times are those of ordinary lean-native code.
- **`life` on the GPU** fails because the program ran on the CPU.
- **Not ready to merge:** `lean-native lint` fails with 3 findings (`Algorithm.lean` contains `partial` but is not listed in `TRUSTED.md`; `Main.lean` and `BuildExe.lean` are larger than stated there), and the translation from the rules to LLVM is not proved.
- **Fault found later by the lean-native developers:** rewriting `maxSubarray` can change an unrelated constant in the same file (a macro with side effects is run twice). I have not reproduced it; the 46 comparisons here do not cover it.

## `spark-e2-r4-6533481.json`

Branch `exp/e2-r4`, commit `6533481`, all 13 programs, 11 rounds. Without `--all`, so a program's larger cases are skipped after its first failure.

- **Switches, not recorded in the file:** `LEAN_NATIVE_E2=1` (also adds `-march=native`), `LEAN_NATIVE_CACHE_DISABLE=1`.
- **Result:** 3 of 44 pass (the small inputs of `walsh_hadamard`, `life` and `nqueens`), 13 fail, 28 not measured. All answer checks agree with naive C.
- **Rewritten, judging by the times:** `walsh_hadamard`, `life`, `nqueens`, `max_subarray`. The other nine run at the speed of `main`.
- **Not ready to merge:** `lean-native lint` fails with 5 findings.

## `spark-e7-r1-60a8816.json`

Branch `exp/e7-r1`, commit `60a8816`, all 13 programs, 11 rounds, without `--all`.

- **Do not count its passes.** With the rules on, `BuildExe.lean` force-includes a handwritten C header (`own.h`) in every program, which this project does not allow. The lean-native developers have also confirmed two wrong answers in its rules. It has to be measured again without the header and with those faults fixed.
- **Switches, not recorded in the file:** `LEAN_NATIVE_RULES=1`, `LEAN_NATIVE_MARCH=native`, `LEAN_NATIVE_CACHE_DISABLE=1`. The rules also add `-DNDEBUG`.
- **Result:** 2 of 44 pass (`divisor_sum`, one core), 13 fail, 2 undecided, 27 not measured.
- **`chacha20` does not build:** the header's macro `lean_array_fset` rewrites the declaration of the same name in the generated C, and clang stops with "conflicting types for 'ln_array_uset'". The other 12 programs agree with naive C.
- **Not ready to merge:** `lean-native lint` fails.

## `spark-e4-r1-02312d2.json`

Branch `exp/e4-r1`, commit `02312d2`, all 13 programs, 11 rounds, without `--all`.

- **Switches, not recorded in the file:** `LEAN_NATIVE_DATAFLOW_WORKERS=10`, `LEAN_NATIVE_CACHE_DISABLE=1`.
- **Result:** 0 of 44 pass, 13 fail, 31 not measured. All answer checks agree with naive C.
- **No program was made parallel.** The build receipts say why: `threadsOk` refused six (`divisor_sum`, `walsh_hadamard`, `pipeline`, `matmul`, `histogram`, `lower_bound`), and the other seven were not recognised. These are therefore the times of ordinary sequential code, and say nothing about the speed of its threads.
- **Not ready to merge:** `lean-native lint` fails.

## `spark-e4-r2-eddcfb4.json`

Branch `exp/e4-r2`, commit `eddcfb4`, all 13 programs, 11 rounds, without `--all`.

- **Switches, not recorded in the file:** `LEAN_NATIVE_DATAFLOW_WORKERS=10`, `LEAN_NATIVE_CACHE_DISABLE=1`.
- **Result:** 0 of 44 pass, 13 fail, 31 not measured. All answer checks agree with naive C.
- **No program was made parallel:** the build receipts give `recognition` as the reason for all 13. These are the times of ordinary sequential code.
- **Not ready to merge:** `lean-native lint` fails with 3 findings.

## `spark-e2-r6-504f8fa.json`

Branch `exp/e2-r6`, commit `504f8fa`, all 13 programs, 11 rounds, without `--all`. It contains `exp/e2-r5`, which was not measured separately.

- **Switches, not recorded in the file:** `LEAN_NATIVE_E2=1` (also adds `-march=native`), `LEAN_NATIVE_CACHE_DISABLE=1`.
- **Result:** 4 of 44 pass (`walsh_hadamard` small and large on one core, `chacha20` small, `life` small), 13 fail, 2 undecided, 25 not measured. All answer checks agree with naive C.
- **Rewritten, judging by the times:** `walsh_hadamard`, `chacha20`, `life`, `nqueens`, `max_subarray`. The other eight run at the speed of `main`.
- **`chacha20` large on one core is undecided** because its interval is wide (55 to 102%).
- **Not proved:** its authors say that the `life` and `max_subarray` loops are only tested.
- **Not ready to merge:** `lean-native lint` fails with 5 findings.

## `spark-e7-r2-64ceb10.json`

Branch `exp/e7-r2`, commit `64ceb10`, all 13 programs, 11 rounds, without `--all`.

- **The handwritten C header of `e7-r1` is gone**, and all 13 programs build. I read the changes to the compiler driver and found no other added C.
- **Switches, not recorded in the file:** `LEAN_NATIVE_RULES=1`, `LEAN_NATIVE_MARCH=native`, `LEAN_NATIVE_CACHE_DISABLE=1`. The rules still add `-DNDEBUG` and two clang options that affect branches.
- **Result:** 2 of 44 pass (`divisor_sum` small and large on one core), 13 fail, 29 not measured. All answer checks agree with naive C. The lean-native developers report that the two wrong answers they found in `e7-r1` are fixed, and that two others remain, in programs that rely on a false fact "proved" with `sorry`. I have reproduced neither.
- **Not ready to merge:** `lean-native lint` fails.

## `spark-e4-r3-004bdee.json`

Branch `exp/e4-r3`, commit `004bdee`, all 13 programs, 11 rounds, without `--all`.

- **Switches, not recorded in the file:** `LEAN_NATIVE_DATAFLOW_WORKERS=10`, `LEAN_NATIVE_CACHE_DISABLE=1`.
- **Result:** 0 of 44 pass, 13 fail, 31 not measured. All answer checks agree with naive C.
- **No program was made parallel:** the build receipts give `recognition` as the reason for all 13.
- **Not ready to merge:** `lean-native lint` fails with 1 finding (the stated size of `Main.lean`).

## `spark-int-1-35bb596.json`

Branch `exp/int-1`, commit `35bb596`, all 13 programs, 11 rounds, without `--all`. It contains `exp/e2-r7` and `exp/k1-r5`, which were not measured separately.

- **Build one more module:** `lake build lean-native +LeanNative.Roadmap.Loop.WrapUser`. `lakefile.lean` lists that module in `needs`, but `lake build lean-native` does not build it (Lake 5.0.0, Lean 4.36.0). Without it, `walsh_hadamard` and `nqueens` keep their original code, and only a message on stderr says so. A first run had this fault and is not published.
- **Switches, not recorded in the file:** `LEAN_NATIVE_E2=1` (also adds `-march=native`), `LEAN_NATIVE_CACHE_DISABLE=1`.
- **Result:** 5 of 44 pass (`walsh_hadamard`, `life` and `nqueens` small, `chacha20` small and large on one core), 13 fail, 1 undecided, 25 not measured. All answer checks agree with naive C.
- **Rewritten, from the compiler's messages:** `walsh_hadamard`, `chacha20`, `life`, `nqueens`, `max_subarray`.
- **Theorems about the user's own function:** for `walsh_hadamard` and `nqueens` the compiler reports, in the build, that Lean's kernel accepted one, with only the three standard axioms. The LLVM printer, clang and the Lean runtime are not covered. The other three rewrites have no such check.
- **Not ready to merge:** `lean-native lint` fails.

## `spark-int-2-357dec5.json`

Branch `exp/int-2`, commit `357dec5`, all 13 programs, 11 rounds, without `--all`. It contains `exp/int-1`, `exp/e2-r8` and `exp/e3-r4`.

- **Build and switches:** as for `int-1`, including the extra module.
- **Result:** 4 of 44 pass (`walsh_hadamard` small and large on one core, `life` small, `nqueens` small), 13 fail, 2 undecided, 25 not measured. All answer checks agree with naive C.
- **`chacha20` is slower than in `int-1`:** 99.3% instead of 102.9% (small) and 100.3% instead of 104.6% (large, one core). Both cases passed there and are undecided here. The branch adds code for message tails; I have not confirmed that this is the cause.
- **Theorems about the user's own function:** accepted by the kernel for `walsh_hadamard` and `nqueens`, as in `int-1`. The new proofs for `matmul`, `life`, `chacha20` and `histogram` are not in the table of `Driver/Wrapped.lean`, so the compiler does not use them yet.
- **Not ready to merge:** `lean-native lint` fails.

## `spark-e7-r2b-c5945a0.json`

Branch `exp/e7-r2b`, commit `c5945a0`, all 13 programs, 11 rounds, without `--all`. It continues `e7-r2` and adds no C.

- **Switches:** as for `e7-r2`.
- **Result:** 2 of 44 pass (`divisor_sum` small and large on one core), 13 fail, 4 undecided (`pipeline` and `lower_bound`, small and large on one core), 25 not measured. All answer checks agree with naive C.
- **Rewritten, from the compiler's messages:** `divisor_sum`, `pipeline`, `histogram`, `lower_bound`, `max_subarray`.
- **`pipeline` went from 47% to 99%** because its input array now takes 4 bytes per element instead of 8, like the input of expert C. The program builds it in that form, so there is no conversion. In the whole process with `16777216 6`, the part outside the timed calls takes 0.86 s packed and 0.90 s with the original program (expert C: 0.13 s), so the change does not move work out of the timed part.
- **Not ready to merge:** `lean-native lint` fails.

## `spark-e3-r5-ca6f590.json`

Branch `exp/e3-r5`, commit `ca6f590`, all 13 programs, 11 rounds, without `--all`.

- **Build two more modules:** `lake build lean-native +LeanNative.Roadmap.Loop.WrapUser +LeanNative.Roadmap.Loop.WrapUserMatmul`, for the reason given under `int-1`.
- **Switches, not recorded in the file:** `LEAN_NATIVE_E2=1` (also adds `-march=native`), `LEAN_NATIVE_CACHE_DISABLE=1`.
- **Result:** 6 of 44 pass (`walsh_hadamard` and `chacha20` small and large on one core, `life` and `nqueens` small), 13 fail, 25 not measured. All answer checks agree with naive C.
- **Rewritten, from the compiler's messages:** `walsh_hadamard`, `chacha20`, `matmul`, `life`, `nqueens`, `max_subarray`.
- **Theorems about the user's own function:** accepted by the kernel for `walsh_hadamard`, `matmul` and `nqueens`, with only the three standard axioms. The limits given under `int-1` apply.
- **The `matmul` rule** recognises one way of writing the product. This result says nothing about other ways.
- **Not ready to merge:** `lean-native lint` fails.

## `spark-int-3-a8a4033.json`

Branch `exp/int-3`, commit `a8a4033`, all 13 programs, 11 rounds, without `--all`. It continues `e3-r5` and adds the `crc32c` rewrite of `e2-r9`.

- **Build and switches:** as for `e3-r5`.
- **Result:** 5 of 44 pass (`walsh_hadamard`, `life` and `nqueens` small, `chacha20` small and large on one core), 13 fail, 1 undecided (`walsh_hadamard` large on one core, 98.2 to 112.3%; it passed in `e3-r5` with 100.1 to 111.2%), 25 not measured. All answer checks agree with naive C.
- **`crc32c` is not faster here (0.21%), although the compiler prints `[E2] carryless-fold crc32c`.** `BuildExe.lean` drops the rewrite unless the CPU is x86-64 with `avx512f` and `vpclmulqdq`, so on this ARM machine the message is wrong.
- **Theorems about the user's own function:** as in `e3-r5`. There is none for `crc32c`.
- **Not ready to merge:** `lean-native lint` fails.

## `x86-*.json`: five branches on lean.ci

One lean.ci virtual machine (Ryzen 9 9950X3D, 16 virtual CPUs) on 24 December 2026, suite `c2ebcef`, 13 programs, 11 rounds, without `--all`, one branch after the other. lean.ci has 39 cases: no GPU, and 8 cores instead of 10.

| File | Pass | Fail | Not measured | Passing cases |
|:--|--:|--:|--:|:--|
| `x86-e2-r9-42d5183.json` | 5 | 11 | 23 | `walsh_hadamard` and `nqueens` small and large on one core, `life` small |
| `x86-e3-r5-ca6f590.json` | 5 | 12 | 22 | the same five |
| `x86-int-1-35bb596.json` | 5 | 12 | 22 | the same five |
| `x86-int-3-a8a4033.json` | 5 | 11 | 23 | the same five |
| `x86-e7-r2b-c5945a0.json` | 2 | 12 | 25 | `lower_bound` small and large on one core |

- **Answers:** all 61 checks agree with naive C for every branch.
- **Modules and switches:** as on the Spark. `e2-r9` needs only `lake build lean-native` and `LEAN_NATIVE_E2=1`.
- **Seven 8-core cases have no complete measurement,** because the check for load on the neighbouring cores rejected too many rounds. They are not in the files and count as not measured: `walsh_hadamard` (`e2-r9`, `int-1`, `int-3`), `nqueens` (`e2-r9`, `e3-r5`, `int-3`) and `lower_bound` (`e7-r2b`).
- **`crc32c`** is rewritten in `e2-r9` and `int-3` (the CPU has both instructions). The build has no theorem for it.
- **Kernel-checked theorems about the user's own function:** `walsh_hadamard` and `nqueens` in `int-1`, also `matmul` in `e3-r5` and `int-3`, none in `e2-r9`. In `e7-r2b` the kernel checks that each replaced function equals the original.
- **Check of the files:** the verdicts were computed a second time from the raw samples with a separate script, with the same result. The expert C binaries are identical in all five files.

## `spark-e8-ca876ec.json`, `x86-e8-ca876ec.json`

Branch `exp/e8`, commit `ca876ec`, all 13 programs, 11 rounds, without `--all`. It continues `e7-r2b` with a rule for trees and adds no C.

- **Build and switches:** `lake build lean-native +LeanNative.Rewrite.Rules`; `LEAN_NATIVE_RULES=1`, `LEAN_NATIVE_MARCH=native`, `LEAN_NATIVE_CACHE_DISABLE=1`.
- **Result on the DGX Spark:** 2 of 44 pass (`divisor_sum` small and large on one core), 13 fail, 3 undecided (`pipeline` small and large on one core, `lower_bound` small), 26 not measured.
- **Result on lean.ci:** 4 of 39 pass (`lower_bound` and `expr_trees` small and large on one core), 11 fail, 24 not measured. `lower_bound` and `expr_trees` on 8 cores have no complete measurement and are among those.
- **`expr_trees` is new.** The compiler merges the eight passes and changes trees with a single owner in place, which is also what expert C does. 176% (small) and 200% (large) of expert C on lean.ci, 79% (small) on the Spark. I have not looked into why it is faster than expert C on x86.
- **Answers:** all agree with naive C on both machines. In the build, the kernel checks that each replaced function equals the original. The in-place change happens after that and is not part of the check.
- **Not ready to merge:** `lean-native lint` fails.

## `spark-e7-r3-cf95811.json`, `x86-e7-r3-cf95811.json`

Branch `exp/e7-r3`, commit `cf95811`, all 13 programs, 11 rounds, without `--all`. It continues `e7-r2b` with rules for `matmul` and `crc32c` and adds no C.

- **Build and switches:** as for `e8`.
- **Result on the DGX Spark:** 2 of 44 pass (`divisor_sum` small and large on one core), 13 fail, 3 undecided (as for `e8`), 26 not measured.
- **Result on lean.ci:** 2 of 39 pass (`lower_bound` small and large on one core), 10 fail, 2 undecided (`pipeline` small and large on one core), 25 not measured. `max_subarray` small is among those: it was 82%, but the benchmark rejected the measurement because the machine was up to 10% slower at that time. `pipeline` and `lower_bound` on 8 cores have no complete measurement.
- **`matmul` and `crc32c`, small:** 58% and 24% of expert C on lean.ci, 13% and 12% on the Spark. The kernels of `int-3` are faster, except `crc32c` on the Spark (0.2%), where that kernel does not run.
- **Answers:** all agree with naive C on both machines. In the build, the kernel checks that each replaced function equals the original.
- **Not ready to merge:** `lean-native lint` fails.

## `spark-k1-r7-5aa6d29.json`, `x86-k1-r7-5aa6d29.json`

Branch `exp/k1-r7`, commit `5aa6d29`, all 13 programs, 11 rounds, without `--all`. It continues `int-3` and adds no C.

- **Build and switches:** as for `e3-r5`.
- **Result on the DGX Spark:** 10 of 44 pass (`walsh_hadamard`, `chacha20`, `histogram` and `lower_bound` small and large on one core, `life` and `nqueens` small), 13 fail, 1 undecided (`life` large on one core), 20 not measured.
- **Result on lean.ci:** 11 of 39 pass (`divisor_sum`, `walsh_hadamard`, `histogram`, `lower_bound` and `nqueens` small and large on one core, `life` small), 10 fail, 1 undecided (`max_subarray` small), 17 not measured. `divisor_sum`, `histogram` and `lower_bound` on 8 cores have no valid measurement and are among those.
- **Theorems about the user's own function,** accepted by the kernel in the build with only the three standard axioms, on both machines: `divisor_sum`, `walsh_hadamard`, `max_subarray`, `chacha20`, `matmul`, `life`, `histogram`, `lower_bound`, `nqueens`. The limits given under `int-1` apply. `crc32c` is rewritten on x86 without a theorem.
- **Answers:** all agree with naive C on both machines.
- **Not ready to merge:** `lean-native lint` fails.

## `x86-int-6-13a12d5.json`

Branch `exp/int-6`, commit `13a12d5`, on lean.ci, all 13 programs, 11 rounds, without `--all`. It contains `k1-r7`, `int-4` with its build repaired, the `crc32c` proof of `c1`, and new code for `life` and `chacha20`. It adds no C.

- **Build and switches:** as for `e3-r5`.
- **Result:** 12 of 39 pass (`divisor_sum`, `walsh_hadamard`, `life`, `histogram`, `lower_bound` and `nqueens` small and large on one core), 7 fail, 1 undecided (`max_subarray` small), 19 not measured. Six 8-core cases are among those: the benchmark rejected `divisor_sum`, `walsh_hadamard` and `life` (the machine was up to 10% slower than later) and did not complete `histogram`, `lower_bound` and `nqueens`.
- **Theorems about the user's own function:** the nine of `k1-r7`, and now also `crc32c`.
- **Answers:** all agree with naive C.
- **Not ready to merge:** `lean-native lint` fails.

## `spark-e8-r2-7f56f0a.json`, `x86-e8-r2-7f56f0a.json`

Branch `exp/e8-r2`, commit `7f56f0a`, all 13 programs, 11 rounds, without `--all`. It joins `e8` and `e7-r3` and adds no C.

- **Build and switches:** as for `e8`.
- **Result on lean.ci:** 4 of 39 pass (`lower_bound` and `expr_trees` small and large on one core), 13 fail, 22 not measured.
- **Result on the DGX Spark:** 2 of 44 pass (`divisor_sum` small and large on one core), 13 fail, 3 undecided (`pipeline` small and large on one core, `lower_bound` small), 26 not measured.
- **Answers:** all agree with naive C on both machines.
- **Not ready to merge:** `lean-native lint` fails.

## `spark-int-7-f2817d0.json`, `x86-int-7-f2817d0.json`

Branch `exp/int-7`, commit `f2817d0`, all 13 programs, 11 rounds, without `--all`. One compiler with the proved kernels of `int-6` and the rules of the `e7` and `e8` line. It adds no C.

- **Build:** `lake build lean-native +LeanNative.Roadmap.Loop.WrapUser +LeanNative.Roadmap.Loop.WrapUserMatmul +LeanNative.Rewrite.Rules`.
- **Switches, not recorded in the file:** `LEAN_NATIVE_E2=1`, `LEAN_NATIVE_RULES=1`, `LEAN_NATIVE_MARCH=native`, `LEAN_NATIVE_CACHE_DISABLE=1`.
- **Result on the DGX Spark:** 9 of 44 pass (`walsh_hadamard`, `chacha20` and `histogram` small and large on one core, `life`, `lower_bound` and `nqueens` small), 13 fail, 3 undecided (`pipeline` small and large, `lower_bound` large, each on one core), 19 not measured.
- **Result on lean.ci:** 14 of 39 pass (`divisor_sum`, `walsh_hadamard`, `life`, `histogram`, `lower_bound`, `nqueens` and `expr_trees` small and large on one core), 9 fail, 1 undecided (`max_subarray` small), 15 not measured. `divisor_sum`, `walsh_hadamard`, `histogram` and `nqueens` on 8 cores have no valid measurement and are among those.
- **The lean.ci file was resumed once,** with `--resume` and the same binaries. The first run had 12 passes, 8 fails and 19 not measured, because the benchmark rejected four measurements and did not complete four others (load on the host). The second added the missing ones where it could. It also measured `divisor_sum` small again, because its check now rejected the first measurement (126.9%, now 129.9%, a pass both times). The other 19 cells of the first run are unchanged.
- **Route of each program, from the compiler's messages:** proved kernels for `divisor_sum`, `walsh_hadamard`, `max_subarray`, `chacha20`, `matmul`, `life`, `histogram`, `lower_bound`, `nqueens`, and `crc32c` on x86; rules for `pipeline`, `expr_trees`, and `crc32c` on ARM; nothing for `compaction`.
- **Answers:** all agree with naive C on both machines.
- **Not ready to merge:** `lean-native lint` fails.

## `spark-int-8-bdf7954.json`, `x86-int-8-bdf7954.json`

Branch `exp/int-8`, commit `bdf7954`, all 13 programs, 11 rounds, without `--all`, each file from one run. `int-7` plus a proved tree walk for `expr_trees` and threads for three kernels. It adds no C.

- **Build:** `lake build lean-native` with `+LeanNative.Roadmap.Loop.WrapUser`, `.WrapUserPar`, `.WrapUserMatmul`, `.TreeUser` and `+LeanNative.Rewrite.Rules`.
- **Switches, not recorded in the file:** `LEAN_NATIVE_E2=1`, `LEAN_NATIVE_RULES=1`, `LEAN_NATIVE_MARCH=native`, `LEAN_NATIVE_CACHE_DISABLE=1`.
- **Result on the DGX Spark:** 8 of 44 pass (`chacha20`, `histogram` and `lower_bound` small and large on one core, `walsh_hadamard` and `life` small), 13 fail, 4 undecided (`pipeline` small and large, `walsh_hadamard` large on one core, `nqueens` small), 19 not measured.
- **Result on lean.ci:** 15 of 39 pass (`divisor_sum`, `walsh_hadamard`, `life`, `histogram`, `lower_bound`, `nqueens` and `expr_trees` small and large on one core, `crc32c` large on one core), 7 fail, 2 undecided (`max_subarray` and `crc32c` small), 15 not measured. Six of those are 8-core cases without a valid measurement, because the check for load on the host rejected too many rounds.
- **Known bug in this commit:** the tree walk writes size 0 into the header of a copied shared tree, and runtime functions that ask for the size can crash. The commit messages of `exp/int-9` say so and fix it. The answers of this suite are not affected.
- **Threads are not used here.** They need `--dataflow-workers` with `--lto=off` on x86-64, and this suite builds with `--lto=thin` and without that flag.
- **Answers:** all agree with naive C on both machines.
- **Not ready to merge:** `lean-native lint` fails.

**Separate test of the threads, not an acceptance result.** On lean.ci, with `--lto=off --dataflow-workers=8` in a changed copy of the suite: `max_subarray` reached 56.5% of expert C on 8 cores (42.5 to 63.8), `histogram` had no valid measurement, and `divisor_sum` had 18% in a measurement that the benchmark later rejected. All answers were correct. The file is not published here, because the acceptance script does not accept a changed suite.

## `spark-int-9-fe043fc.json`, `x86-int-9-fe043fc.json`

Branch `exp/int-9`, commit `fe043fc`, all 13 programs, 11 rounds, without `--all`, each file from one run. `int-8` plus a proved tree walk that checks and rewrites in one pass, a proved `crc32c` kernel for long inputs on x86, and the fix for the header of copied trees. It adds no C.

- **Build:** as for `int-8`, plus `+LeanNative.Roadmap.Loop.TreeOnce`.
- **Switches, not recorded in the file:** `LEAN_NATIVE_E2=1`, `LEAN_NATIVE_RULES=1`, `LEAN_NATIVE_MARCH=native`, `LEAN_NATIVE_CACHE_DISABLE=1`.
- **Result on the DGX Spark:** 11 of 44 pass (`walsh_hadamard`, `chacha20`, `lower_bound` and `expr_trees` small and large on one core, `life`, `histogram` and `nqueens` small), 13 fail, 4 undecided (`pipeline` small and large, `life` and `histogram` large on one core), 16 not measured.
- **Result on lean.ci:** 13 of 39 pass (`divisor_sum`, `walsh_hadamard`, `life`, `lower_bound`, `nqueens` and `expr_trees` small and large on one core, `histogram` large on one core), 6 fail, 4 undecided (`max_subarray` and `histogram` small, `pipeline` small and large), 16 not measured. Seven of those are 8-core cases without a valid measurement, because the check for load on the host rejected too many rounds.
- **`crc32c` for long inputs** is not measured in the lean.ci file: the small case failed (93.2%), so the larger ones were skipped. See `int-10`.
- **Threads are not used here,** for the same reason as in `int-8`.
- **Known gap:** the fix for user-installed compiler passes (`exp/a1-4`) is not in this commit.
- **Answers:** all agree with naive C on both machines.
- **Not ready to merge:** `lean-native lint` fails.

## `spark-int-10-21778ea.json`, `x86-int-10-21778ea.json`

Branch `exp/int-10`, commit `21778ea`, **only `max_subarray` and `crc32c`** on lean.ci with `--all`, **only `max_subarray`** on the DGX Spark without it, 11 rounds. `int-9` plus a change of the `max_subarray` kernel. Build and switches as for `int-9`. The branch has moved to `ee0c7df` since, which changes how the driver asks for the features of the processor.

- **Result on lean.ci:** 2 cases pass (`max_subarray` small with 119.7%, `crc32c` large on one core with 125.2%), 1 fails (`max_subarray` large on one core, 77.1%), 1 is undecided (`crc32c` small, 93.5%). Both 8-core cases have no valid measurement. The script counts the other 33 cases as missing, because the other programs were left out on purpose.
- **Result on the DGX Spark:** `max_subarray` small on one core fails with 48.6% (47.6 to 49.5), after 44.2% with `int-9`. Its larger cases were skipped.
- **`crc32c`:** its binary is identical to the one of `int-9`.
- **Answers:** all 13 programs agree with naive C.

## `spark-int-11-05fcaf8.json`, `spark-int-11-05fcaf8-rest.json`, `x86-int-11-05fcaf8.json`, `x86-int-11-05fcaf8-all.json`

Branch `exp/int-11`, commit `05fcaf8`, all 13 programs, 11 rounds. `int-10` plus a proved kernel for filters (`compaction`), sums over packed words (`pipeline`), and a check that refuses programs which install compiler passes. The compiler uses no added C. Two small C files in `experiments/e9/divisor` belong to a measurement.

- **Wrong answers on the DGX Spark:** `compaction` is wrong for all tested sizes from 16 elements. The cause is a bug in LLVM's translation of `llvm.experimental.vector.compress` for ARM processors with SVE, see the comment "Wrong answers on ARM" on the pull request. All other programs agree with naive C there, and all 13 do on lean.ci.
- **Build:** as for `int-9`, plus `+LeanNative.Roadmap.Loop.WrapCompact`.
- **Switches, not recorded in the files:** `LEAN_NATIVE_E2=1`, `LEAN_NATIVE_RULES=1`, `LEAN_NATIVE_MARCH=native`, `LEAN_NATIVE_CACHE_DISABLE=1`.
- **Result on the DGX Spark, in two files:** the benchmark stops at a wrong answer, so the first run ended at `compaction`. The `-rest` file has the four programs after it, from a second run. Together 12 cases pass: `walsh_hadamard`, `chacha20`, `histogram`, `lower_bound` and `expr_trees` small and large on one core, `life` and `nqueens` small. 11 fail and 21 have no result, among them all of `compaction`.
- **Result on lean.ci:** 18 of 39 pass (`divisor_sum`, `walsh_hadamard`, `pipeline`, `life`, `histogram`, `lower_bound`, `nqueens` and `expr_trees` small and large on one core, `max_subarray` small, `compaction` large on one core), 7 fail, 1 undecided (`compaction` small), 13 not measured. Six of those are 8-core cases without a valid measurement.
- **`x86-int-11-05fcaf8-all.json`** is a separate run of `chacha20`, `matmul` and `crc32c` with `--all`, for the large cases that the normal run skips. On one core `chacha20` (99.9%, 99.6 to 101.3) and `crc32c` (121.4%) pass, `matmul` fails (90.5%). These do not count in the 18.
- **Not ready to merge:** `lean-native lint` fails, and the wrong answers above.

## `spark-int-12-f355dbe.json`, `x86-int-12-f355dbe.json`, `x86-int-12-f355dbe-all.json`

Branch `exp/int-12`, commit `f355dbe`, 11 rounds. `int-11` plus a proved sieve for `divisor_sum`, prefetching for `crc32c` and `max_subarray`, and threaded `matmul` and `walsh_hadamard`. No C, CUDA or LLVM files differ from `int-11`.

- **Wrong answers on the DGX Spark:** `compaction` is still wrong for all tested sizes from 16 elements, because of the same LLVM bug as with `int-11`. It was left out of the Spark timing, so its four cases have no result. The other 12 programs agree with naive C there, and all 13 do on lean.ci.
- **Build:** as for `int-11`, plus `+LeanNative.Roadmap.Loop.WrapUserMatmulPar` and `+LeanNative.Roadmap.Loop.WrapUserWalshPar`.
- **Switches, not recorded in the files:** `LEAN_NATIVE_E2=1`, `LEAN_NATIVE_RULES=1`, `LEAN_NATIVE_MARCH=native`, `LEAN_NATIVE_CACHE_DISABLE=1`.
- **Result on the DGX Spark:** 12 of 44 pass (`divisor_sum`, `chacha20`, `histogram`, `lower_bound` and `expr_trees` small and large on one core, `walsh_hadamard` and `life` small), 12 fail, 2 undecided (`walsh_hadamard` large on one core, `nqueens` small), 18 not measured.
- **Result on lean.ci:** 18 of 39 pass (`divisor_sum`, `walsh_hadamard`, `pipeline`, `life`, `lower_bound`, `nqueens` and `expr_trees` small and large on one core, `max_subarray` small, `histogram`, `compaction` and `crc32c` large on one core), 5 fail, 3 undecided (`histogram`, `compaction` and `crc32c` small), 13 not measured. Eight of those are 8-core cases without a valid measurement.
- **`x86-int-12-f355dbe-all.json`** is a separate run of `chacha20` and `matmul` with `--all`. Large on one core, `chacha20` passes (99.7%, 99.4 to 100.1) and `matmul` fails (91.0%). These do not count in the 18.
- **Threads:** the suite builds with `--lto=thin` and without `--dataflow-workers`, so these files are all from one-core builds of lean-native.
- **Not ready to merge:** `lean-native lint` fails, and the wrong answers above.

## `spark-int-14-76f272b.json`, `spark-int-14-76f272b-all.json`, `x86-int-14-76f272b.json`, `x86-int-14-76f272b-all.json`

Branch `exp/int-14`, commit `76f272b`, 11 rounds, **`divisor_sum` and `matmul` only**. `int-13` (`int-12` plus the checks of lean-native #365) with a new `matmul` kernel for up to 1024 rows and the sieve in the threaded `divisor_sum`. No C, CUDA or LLVM files differ from `int-13`.

- **Why two programs:** on both machines the other 11 lean-native binaries have the same hashes as with `int-12`, so its results apply to them. That includes the wrong answers of `compaction` on the DGX Spark. The two measured programs give right answers on both machines.
- **Build and switches:** as for `int-12`.
- **Result on the DGX Spark:** `divisor_sum` passes small and large on one core and fails on 10 cores. `matmul` fails small.
- **Result on lean.ci:** `divisor_sum` passes small and fails on 8 cores. Its large one-core case has no valid result, because the probe showed load on the host. `matmul` fails small.
- **The `-all` files** are separate runs of `matmul` with `--all`. Large on one core fails on both machines (38.1% and 93.0%). On many cores neither has a valid result, because of other load. The GPU case on the Spark fails: the program ran on the CPU.
- **Not ready to merge:** `lean-native lint` fails, and the wrong answers above.

## `spark-int-15-dee6e96.json`, `spark-int-15-dee6e96-31.json`, `x86-int-15-dee6e96.json`

Branch `exp/int-15`, commit `dee6e96`, 11 rounds, **`walsh_hadamard` and `compaction` only**, with `--all`. `int-14` with a proved two-pass Walsh kernel, and with the filter kernel of `compaction` limited to x86-64 with AVX-512. No C, CUDA or LLVM files differ from `int-14`.

- **Answers:** all 13 programs agree with naive C on both machines. On the DGX Spark that was not so with `int-11`, `int-12` and `int-14`. `compaction` no longer uses the kernel that the LLVM bug broke there.
- **Why two programs:** on both machines the other 11 lean-native binaries have the same hashes as with `int-14`, so its results and those of `int-12` apply to them. On lean.ci `compaction` is unchanged as well, and was measured again.
- **Build and switches:** as for `int-12`. The switches are recorded in the files.
- **`walsh_hadamard` on the DGX Spark:** small passes (133.9%). Large on one core is undecided with 11 rounds (100.7%, 82.9 to 103.9). `-31.json` repeats it with 31 rounds, and there it passes (103.1%, 101.8 to 103.5). Large on 10 cores fails in both (39.8% and 46.7%).
- **`compaction` on the DGX Spark:** fails in all four cases: small 11.2%, large 13.1% on one core and 2.5% on 10 cores, and on the GPU the program ran on the CPU.
- **Result on lean.ci:** `walsh_hadamard` passes small (189%, 160.2 to 191) and large on one core (211.1%, 203.4 to 230.1; `int-12` had 145.8%). `compaction` passes large on one core (113.8%) and is undecided small (95.3%, 91.5 to 114.6). Neither has a valid result on 8 cores, because of other load.
- **Together with the unchanged binaries:** 13 of 44 pass on the DGX Spark, counting the 31-round run. On lean.ci it is 17 of 39, not counting `chacha20` large on one core, which passed only in the separate `-all` run of `int-12`; the large one-core case of `divisor_sum` passed with `int-12`, but has no valid result for the present binary.
- **Not ready to merge:** `lean-native lint` fails.

## `spark-int-16-6c4d90d.json`, `spark-int-16-6c4d90d-31.json`, `x86-int-16-6c4d90d.json`

Branch `exp/int-16`, commit `6c4d90d`, 11 rounds, all 13 programs with `--all`. `int-15` moved to Lean 4.37.1, with lean-native `main` `01275b0` and a Life kernel for 1, 4 and 8 threads. No CUDA or LLVM files differ from `int-15`; the only new C file is a test from `main`.

- **Answers:** all 13 programs agree with naive C on both machines.
- **Build:** as for `int-12`, plus `+LeanNative.Roadmap.Loop.WrapUserLifePar`, with Lean 4.37.1. The suite was at `9744702` (#10), which takes the Lean version from the lean-native checkout.
- **Switches:** as for `int-12`, recorded in the files.
- **Result on the DGX Spark:** 13 of 44 pass, 30 fail, 1 undecided. This is the first file with a result for every case. The undecided one is `walsh_hadamard` large on one core (100.9%, 84.6 to 105.4). `-31.json` repeats that program with 31 rounds, and there it passes (103.2%, 100.5 to 104.5), which makes 14.
- **Result on lean.ci:** 20 of 39 pass, 7 fail, 3 undecided (`matmul`, `compaction` and `crc32c` small). Nine 8-core cases have no valid result, because of other load.
- **`life` small on lean.ci** passes, but lean-native takes 34% longer than with `int-12` (expert C: 9%, with the same source).
- **Threads:** no 10-core or 8-core case passes. The suite builds with `--lto=thin` and without `--dataflow-workers`, so the kernels for threads are not used.
- **GPU:** all five cases ran on the CPU.
- **Not ready to merge:** `lean-native lint` fails.

## `spark-mc-arm-1-c8f75ec.json`, `spark-mc-arm-1-c8f75ec-31.json`, `spark-mc-arm-1-c8f75ec-pipeline.json`

Branch `exp/mc-arm-1`, commit `c8f75ec` (lean-native#386), on the DGX Spark. It is `int-16` with one main addition: for some single filters over `Array UInt32`, such as `x % 3 == 0` in `compaction`, `build-exe` links ARM64 bytes made by lean-native's proved ARM64 compiler. With `int-16` such a filter kept the user's own code on ARM64, because clang translates the LLVM version wrongly for SVE. The wrapper and the function that picks one of two versions still go through clang.

- **What was timed:** of the 13 lean-native binaries only `compaction` and `pipeline` differ from `int-16`, so only these two were timed, with `--all`: `compaction` with 11 rounds and again with 31 (`-31.json`), `pipeline` with 11. The C binaries are the same; the five CUDA binaries have other hashes. Why the `pipeline` binary changed was not examined.
- **Answers:** all 13 programs agree with naive C.
- **Before the timing:** all 188 instruction forms agree with the hardware on a Cortex-X925 and a Cortex-A725 (126471 cases on each). The build reported the proved bytes in the finished `compaction`, and refused a program with one changed bit.
- **Where these checks are:** the answers, the hardware test and the two build checks are not in the result files. They are reported in [a comment on #7](https://github.com/Th0rgal/native-benchmarks/pull/7#issuecomment-8079412624).
- **Build:** the modules named in lean-native#386, with Lean 4.37.1. The suite was at `9744702`.
- **Switches:** as for `int-16`, recorded in the files.
- **Result for `compaction`:** no case passes. On one core it reaches 74.2% (small) and 69.1% (large) of expert C with 31 rounds (74.7% and 68.6% with 11); `int-16` reached 11.4% and 13.0%. The program is 6.5 and 5.3 times faster than with `int-16`. The case with 10 cores reaches 13.4%, because these bytes use one thread. The GPU case ran on the CPU.
- **Result for `pipeline`:** as slow as with `int-16`. Two cases fail and the large one on one core is undecided (85.4%, 83.9 to 112): two slow runs of expert C make the range wide, lean-native was not faster.
- **Not fully proved:** no single theorem covers the wrapper, the choice between the two versions and the bytes. The pull request lists this and other missing steps.
- **Not ready to merge:** `lean-native lint` fails.

## `spark-mc-arm-2-2d59336.json`, `spark-mc-arm-2-2d59336-old-expert.json`

Branch `exp/mc-arm-2`, commit `2d59336` (lean-native#393), on the DGX Spark, `compaction` only, 31 rounds, `--all`. It is `mc-arm-1` with a shorter loop: 16 instructions for 4 numbers instead of 32.

- **The expert C changed because of this prototype.** Against the expert C of all earlier files the prototype reached 151% (small) and 111.8% (large) on one core. That expert C read the input twice and did not use the SVE instruction `COMPACT`. The new one reads it once and uses `COMPACT`; on one core it is 2.6 and 2.2 times faster. Both files time the same lean-native binary.
- **Result with the new expert C:** no case passes. One core reaches 58.2% (small, 11.3 µs against 19.4 µs) and 50.2% (large, 2.68 ms against 5.32 ms). 10 cores reach 22.1%, because these bytes use one thread. The GPU case ran on the CPU.
- **Result with the old expert C** (`-old-expert.json`): the two one-core cases pass, the other two fail. Do not count these passes.
- **Older files:** their `compaction` percentages on ARM are against the old expert C, so they are too high for one core. With 10 cores the two versions take the same time.
- **A difference that remains:** the result here is an ordinary `Array UInt32`, with 8 bytes per number; the expert C writes 4.
- **Checks outside the files:** all 13 programs agree with naive C; all 218 instruction forms agree with the hardware on a Cortex-X925 and a Cortex-A725; the build reported the proved bytes and refused a program with one changed bit. They are reported in [a comment on #7](https://github.com/Th0rgal/native-benchmarks/pull/7#issuecomment-8084826951).
- **Switches:** as for `int-16`, recorded in the files.
- **Not ready to merge:** `lean-native lint` fails, and the missing proof steps of `mc-arm-1` are still missing.

## `spark-int-16-6c4d90d-new-experts.json`, `x86-int-16-6c4d90d-new-experts.json`

The same `int-16` (commit `6c4d90d`, "LLVM + specialised kernels") against the expert C of #17, 11 rounds, all cases with `--all`. The answers agree with naive C on both machines.

- **DGX Spark:** 3 of 44 pass: `histogram` on one core (small 111.9%, large 107.8%) and large `expr_trees` on one core (112.3%). The other 41 fail. The five GPU cases ran on the CPU. `divisor_sum` reaches 51.7% on the small input and 0.6% on the large one, because expert C now factors the number.
- **lean.ci (9950X3D):** 12 of 39 pass, 15 fail, 3 are undecided and 9 have no complete measurement, all on 8 cores: other work on the host disturbed too many rounds. Passes: small `divisor_sum`, `max_subarray`, `histogram`, `nqueens` and `expr_trees`; large `walsh_hadamard`, `chacha20`, `histogram`, `compaction`, `crc32c`, `nqueens` and `expr_trees`; all on one core.
- **Several cores:** no case passes. The build command of the suite does not make lean-native use several threads.
- **Switches:** as for `int-16`, recorded in the files.

## Not measured

- `exp/e1` (`d9a1896`) and `exp/e3-final` (`916a179`): they rely on handwritten C, which this project does not allow (C templates, and `runtime/lean_native_e3_rt.c`).
- `exp/e2-r5`, `exp/e2-r7`, `exp/e2-r8`, `exp/e3-r4`, `exp/k1-r4` and `exp/k1-r5`: their compiler changes are part of a branch measured above.
- `exp/e4-r4` (`47831dc`): its recogniser, `parTerm?` in `Driver/ParRecognise.lean`, accepts only a sum of squares over a range that starts at 0. None of the 13 programs is one. The same function explains the result of `e4-r2` and `e4-r3`. This version also needs an x86-64 host.
- `exp/e4-r5` (`8af563d`): built on x86-64, not measured. With this suite's `--lto=thin` it refuses all 13 programs (`--dataflow-workers requires --lto=off`). With `--lto=off` all 13 build, but each one sequentially, with the reason `recognition`.
- `exp/int-6` on the DGX Spark: the run stopped after 9 cases, because this checkout got a new commit while it ran. The part is not published; `int-7` contains the branch.
- `exp/e9-1` (`958feb8`): part of `int-7`. `exp/a1-2` (`5bdf110`): threads, no change for these programs expected.
- `exp/int-5` (`c580a7f`): part of `int-6`. `exp/a1-1` (`112d4cb`): audit cleanups.
- `exp/int-4` (`db7ac82`): does not build. `LeanNative/Proofs/Par/LL/Calc.lean:98:46` has an unsolved goal, so `WrapUser` is missing.
- `exp/c1` (`4194cca`), `exp/u1-3` (`d97d96e`): proof work. `exp/e4-r6` (`d1c486e`): its recogniser still accepts only a sum of squares.
- `exp/e2-r9` on the DGX Spark: its rewrites are part of `int-3`.

## Judging a file again

`LEAN_NATIVE_DIR=<checkout that has the commit> python3 runner/accept.py judge results/acceptance/prototypes/<file>.json`

Any machine can judge any file: the cases are those of the machine that the file names.
