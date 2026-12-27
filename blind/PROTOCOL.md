# Blind benchmark: rules

**Question:** does lean-native make ordinary Lean programs fast that its developers have never seen?

The thirteen programs of this repository cannot answer that. The developers of lean-native know them, and some prototypes were made for them. The blind suite is a second, separate set of programs. This file fixes the rules before the programs are chosen. Changes to it are allowed until the commitment (step 3) and stay visible in git; after that, only additions that are marked as such.

## Who does what

| Role | Does | Must not |
|:--|:--|:--|
| Authors | choose and write the Lean programs, generators and naive C | have worked on lean-native, read its source, or look at the existing prototypes |
| C experts | write the expert C | see a lean-native time |
| Reviewers | check that the programs are ordinary and correct, and that the expert C is right and strong | have written the part they review |
| Custodian | keeps the suite, computes the commitment, runs the evaluation | change a program after the commitment |
| Coordinator | writes these rules and the runner, checks the counts | choose programs, or read them before the evaluation |
| Compiler team | names the commit to evaluate | get any part of the suite, or hints about it, before the evaluation is over |

The authors, experts and reviewers are AI agents. Each one's model, instructions and answer are published with the suite. The coordinator has worked on lean-native prototypes, and is therefore kept away from the choice of programs.

**Limit of the blindness:** all these agents, and the compiler team's, work for the same person, and several use the same GitHub account. So the suite is not put on GitHub before the evaluation, not even in a private repository. It is kept encrypted, outside the machines on which lean-native is developed. We cannot prove that nobody looked. We publish who had access.

## The programs

24 new programs and 8 variants, 32 in total. If fewer than 20 new programs pass review, there is no evaluation.

**New programs:** three in each of these eight families. The authors choose the programs.

1. Integer and bit arithmetic, number theory, big naturals
2. Arrays, sorting and searching
3. Strings, parsing and formatting
4. Lists, folds and other functional pipelines, with closures and type classes
5. Trees and other inductive types, persistent structures
6. Hash maps, sets and graphs
7. Dynamic programming, simulation and state machines, with `do` blocks and monads
8. Floating point and matrices

**Variants:** two of each of four algorithms from the existing suite, drawn at random after the authors are appointed. A variant computes the same function with another structure of the source, for example recursion in place of a loop, `Nat` in place of `UInt64`, a structure in place of an array, or another order of the loops.

**Every Lean program**

- is what a competent Lean programmer would write who wants clear code, not fast code;
- uses only the library that comes with Lean, and builds with stock Lean at the version that lean-native uses;
- has no `@[csimp]`, `@[extern]`, `@[implemented_by]`, `@[inline]`, `@[specialize]` or `@[export]` of its own, no `unsafe`, no compiler options, and no comment about performance;
- is not one of the thirteen programs or a simple change of one, except for the variants;
- has a generator with a seed, a small and a large input, and prints a digest of its answer. Stock Lean takes 1 ms to 1 s on the small input, and at most 60 s on the large one.

For each program there is naive C with the same algorithm, and expert C: the fastest that its author can write for each of the two machines, with any algorithm that gives the same answer. Another agent reviews it. For each one the reviewer states whether a clearly faster version is known.

Programs are never removed because of a lean-native result. Nobody runs lean-native on them before the evaluation, not even to see whether they compile.

## Order of events

1. This file is reviewed and merged.
2. Authors, experts and reviewers do their work.
3. **Commitment.** The custodian packs the programs, generators, inputs' seeds, expected answers, expert C, reviews, runner and this file, together with 32 random bytes, so that nobody can guess the content. The SHA-256 of the archive is merged into `blind/COMMITMENT.md` here, with the number of programs of each family that passed.
4. **Freeze.** The compiler team names a commit that is on the `main` branch of lean-native. It is recorded here before anything runs. The commits of the other configurations are recorded at the same time.
5. **Evaluation.** One run per machine, with the settings that are recorded here. A cell that other work on the machine disturbed is repeated, as in the main suite. Nothing is repeated because of its result.
6. **Publication.** The archive, the random bytes, all raw results and the scores are published together, whatever they show.

After that the suite is no longer blind. It stays as a second set of known programs, and a new claim about unseen programs needs a new suite.

If a program turns out to be wrong after the commitment, its results are published with the defect, and the scores are given with and without it.

## Measurement

- lean.ci (x86-64) and DGX Spark (ARM64); small and large input; one core. lean-native's own use of several cores is a separate table, if it uses them.
- Naive C, expert C, stock Lean and lean-native are each linked in 8 random function orders. The time of a version is the median over the orders of the median of 7 interleaved runs. The time in the normal order is given too, but it is not used for a score.
- Every answer is compared with the expected one.
- Limits: 10 minutes and 16 GB to compile, 10 times the time of stock Lean to run, and at least 10 s.

**Configurations of lean-native are never mixed.** Each has its own table: the production compiler (LLVM only), the hybrid with proved machine code, and the prototype with specialised kernels. A result in which a prepared kernel replaced a loop is never reported as a result of the production compiler, whichever configuration made it.

## Scores

For each machine, input size and configuration of lean-native:

1. **Coverage:** how many of the programs compile, run, give the right answer and stay within the limits. Failures are listed by kind: does not compile, wrong answer, crash, timeout. A wrong answer is reported first, before any time.
2. **Speed against stock Lean, naive C and expert C:** geometric mean of the ratios of the times, over the programs that finished, always next to the coverage. The 95% confidence interval comes from drawing the programs again 10,000 times, with a fixed seed.
3. **Close to the expert:** the share of *all* programs within 2 times the time of expert C, and the share at 99% of its speed or more. A failure counts as a miss.
4. **Regressions:** the programs where lean-native is slower than stock Lean by more than 5% in the median over the orders, each by name.
5. **Fallbacks:** how many functions lean-native left to stock Lean's C, from its receipts.

New programs and variants are scored separately. The main result is the geometric mean against stock Lean and against expert C over the new programs, production compiler, small input.

**Do optimizations generalise?** For each variant, the gain over stock Lean is compared with the gain on the original program. An optimization *survives* if the variant keeps at least 80% of the original's gain, measured on a logarithmic scale; it is only judged if the original gains 10% or more. With the receipts, the generated code and the compiler's source, each gain is then put into one of three classes:

- **general:** a transformation that does not look for a particular algorithm or loop;
- **pattern:** a rewrite that recognises a certain form of source or loop, and generates code for it;
- **kernel:** a loop replaced by prepared code.

If the evidence does not decide, the class is "not determined".
