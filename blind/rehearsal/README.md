# Rehearsal, 27 and 28 December 2026

**These are not results of the blind suite.** The runner and the scores of [PROTOCOL.md](../PROTOCOL.md) were tried on the thirteen known programs, for which lean-native has been developed. They say nothing about new programs.

- `x86-64.json`: a lean.ci virtual machine, AMD Ryzen 9 9950X3D, runner at 5414d6d
- `arm64.json`: DGX Spark, runner at aebccbc
- [SCORES.md](SCORES.md): made by `python3 blind/score.py blind/rehearsal/x86-64.json blind/rehearsal/arm64.json`

"Frozen commit" is lean-native e40691f here, not the commit of the evaluation. Naive C with Lean's allocator was added to the runner afterwards, so these files do not have it. `allocator-arm64.json` has it for two of the programs, small input, on the DGX Spark, with the runner at 0b44d3f: against naive C with glibc's allocator it is 1.52x as fast on `expr_trees`, which makes many small objects, and 1.00x on `pipeline`.

All 13 programs were measured at both sizes on both machines, without a wrong answer, crash or timeout. On ARM64 the hybrid does not compile `expr_trees`.

lean-native at the frozen commit, all 13 programs, geometric mean with 95% interval; above 1, lean-native is faster:

| machine, input | stock Lean | naive C | expert C | against the baseline commit |
|:--|--:|--:|--:|--:|
| x86-64, small | 1.71 (1.1 to 2.65) | 0.502 (0.267 to 0.942) | 0.00254 (0.000506 to 0.0128) | 0.992 (0.974 to 1.01) |
| x86-64, large | 1.65 (1.1 to 2.47) | 0.499 (0.268 to 0.929) | 0.00116 (0.000101 to 0.0132) | 0.985 (0.961 to 1.01) |
| ARM64, small | 1.64 (1.04 to 2.57) | 0.549 (0.304 to 0.991) | 0.00362 (0.000724 to 0.0181) | 0.993 (0.976 to 1.01) |
| ARM64, large | 1.62 (1.04 to 2.55) | 0.588 (0.34 to 1.01) | 0.00172 (0.000159 to 0.0187) | 0.995 (0.981 to 1.01) |
