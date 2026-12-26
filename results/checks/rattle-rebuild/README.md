# Rattle rebuilt from scratch, and two measured runs

Made on a fresh lean.ci virtual machine on 2026-12-23 and 24, with the scripts of commit `d456634`, unchanged. The CPU is an AMD Ryzen 9 **9950X3D**, not the 9950X of the results of 23 December. So these times do not replace the published ones and should not be compared with them. The published results have no recorded binary hashes; nothing here changes that.

## Compiler
- `runner/setup_rattle.sh` built the pinned commit `3237c14` without a snapshot in 1 h 40 min 49 s, with a peak of 25.9 GB of memory (page cache included).
- The compiler has the same sha256 as the published one, `f33002fb…47e0`. Its last two stages are identical.
- `rattle.sha256` also has the hashes of its seven libraries. They had not been recorded before, so there is nothing to compare them with.

## Binaries and answers
- All 91 binaries were built, and a second build gave 105 of 105 identical files (`hash-comparison.txt`).
- The answer checks pass at all 61 sizes (`check.log`).
- Apart from folder names, all 91 compile commands equal those of the published results. The answers equal the published ones in all 39 cases.

## Times: the two runs do not agree
`python3 runner/compare.py run1.json run2.json` fails. Of 166 medians, 164 moved by less than 5% (typically 0.4%), and two moved more, both of the expert C:

| Case | First run | Second run |
|:--|--:|--:|
| `walsh_hadamard`, large, 8 cores | 185.2 µs | 267.3 µs |
| `expr_trees`, small, 1 core | 2.36 µs | 2.08 µs |

Both cases switch between a fast and a slow state within one run. They were not measured again to get agreement.

Since 2026-12-25 `compare.py` also checks the probe of each cell against the quieter of the two runs. It names two cells of the second run, `crc32c` and `expr_trees` on 8 cores: their probe was 10.1% and 10.0% slower, just above the 10% that is allowed.

The first run needed two `--resume` passes, because the check for other load on the machine rejected some 8-core cases: it was 10 to 11% above its best value, and the limit is 10%. The limit was not changed. `run1-first-pass.json` is the incomplete first pass. The second run was complete in one pass.

The 91 binaries (34 MB) are not in this repository. Their hashes are in `build.json` and in both runs.
