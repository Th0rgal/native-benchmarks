# Prototypes

Measurements of lean-native commits that are **not** on its `main`. They never count as accepted; production results are in the folder above.

## `spark-e2-r3-dcd49f2.json`

Branch `exp/e2-r3`, commit `dcd49f2`, on the DGX Spark, 11 rounds. Only the five programs that the branch is meant to rewrite were measured.

- **Switches, not recorded in the file:** built with `LEAN_NATIVE_E2=1`, which turns the rewrites on and also adds `-march=native`, and with `LEAN_NATIVE_CACHE_DISABLE=1`. `main` builds for a generic CPU, so part of the difference from production may come from that.
- **Answers:** 46 of 46 comparisons with naive C agree, at sizes around the guards and vector tails.
- **`expr_trees` was not rewritten:** `rewrite` in `LeanNative/Driver/Algorithm.lean` skips rules without a generated kernel, and the tree rule has none. Its times are those of ordinary lean-native code.
- **`life` on the GPU** fails because the program ran on the CPU.
- **Not ready to merge:** `lean-native lint` fails with 3 findings (`Algorithm.lean` contains `partial` but is not listed in `TRUSTED.md`; `Main.lean` and `BuildExe.lean` are larger than stated there), and the translation from the rules to LLVM is not proved.

Judge it again with `LEAN_NATIVE_DIR=<checkout that has the commit> python3 runner/accept.py judge results/acceptance/prototypes/spark-e2-r3-dcd49f2.json`.
