# Blind benchmark: rules

**Question:** does lean-native make ordinary Lean programs fast that its developers have never seen?

The thirteen programs of this repository cannot answer that. The developers of lean-native know them, and some prototypes were made for them. The blind suite is a second, separate set of programs. This file fixes the rules before the programs are chosen. They are fixed when the authors start (step 3). After that nothing here is changed; a problem that comes up later is added at the end, with its date, and both ways of dealing with it are reported.

## Who does what

| Role | Does | Must not |
|:--|:--|:--|
| Authors | choose and write the Lean programs, generators and naive C | have worked on lean-native, or read its source, its issues, this repository or the web page |
| C experts | write the expert C | see a lean-native time |
| Reviewers | check the programs and the expert C | have written the part they review, or know lean-native, as for the authors |
| Custodian | draws the variants, keeps the suite, computes the commitment, runs the evaluation, decides what is an infrastructure failure | change a program after the commitment |
| Coordinator | writes these rules, [the instructions](INSTRUCTIONS.md) and the runner | choose programs, or read them before the evaluation |
| Compiler team | names the commit to evaluate | get any part of the suite, or hints about it, before the evaluation is over |

The authors, experts, reviewers and the custodian are AI agents. The authors use at least two models from different vendors. The model and the full instructions of each agent are published, and results are also given per author. Authors, experts and reviewers get a copy of `common/`, of `blind/`, and of the `naive.lean`, `naive.c` and `io.h` files of the thirteen programs, in order to avoid them or to write the variants, and nothing else of this repository.

**What we cannot promise.** All these agents, and the compiler team's, work for the same person, and several use the same GitHub account. The coordinator, who wrote these rules and the families below, has worked on lean-native prototypes. The rules have to name the seven algorithms that lean-native makes faster, so the authors know these names. The machines of the authors contain lean-native, which they are told not to run or read; that is checked afterwards and not prevented. The transcripts of the agents contain the programs and are stored by the system that runs all agents of this person, where the compiler team's agents could find them; they are told not to look. We cannot prove that nobody looked. We do three things about it:

- The suite is not put on GitHub before the evaluation, not even in a private repository, nor in shared agent memory, boards or messages to other agents. It is kept encrypted, away from the machines on which lean-native is developed. We publish who had access.
- The main result has a second value that needs no secrecy: it is also measured with **the baseline commit**, lean-native `67f451f00090f8325760a9990e465e38249b7897`, which was on `main` at 16:33 UTC on 27 December 2026, before these rules were public and before any program existed. The difference between the two shows what was gained since, by general progress or by tuning for these rules.
- The hashes of the draw, the commitment and the freeze get an [OpenTimestamps](https://opentimestamps.org) proof, because the owner of a repository can rewrite it.

## The programs

24 new programs and 8 variants. There is an evaluation only if at least 20 new programs, two of each family, and 6 variants pass review.

**New programs:** three in each of these eight families.

1. Integer and bit arithmetic, number theory, big naturals
2. Arrays, sorting and searching
3. Strings, parsing and formatting
4. Lists, folds and other functional pipelines, with closures and type classes
5. Trees and other inductive types, persistent structures
6. Hash maps, sets and graphs
7. Dynamic programming, simulation and state machines, with `do` blocks and monads
8. Floating point and matrices

At least 8 of the 24, in at least four families, use what is particular to Lean: values that carry proofs or depend on values, such as `Fin n`, subtypes, array access with a proof, or decidable propositions.

**Variants:** two each of four algorithms, drawn from the seven that lean-native `e40691f` made at least 1.10 times as fast as stock Lean on x86-64 (small input): `walsh_hadamard`, `max_subarray`, `chacha20`, `matmul`, `life`, `histogram` and `lower_bound`. The other six had no gain that could survive. A variant computes the same function on the same input, but its source has another structure or representation. The authors decide which.

*The draw* is secret now and can be checked later. The custodian makes 32 random bytes and publishes their SHA-256 in `blind/COMMITMENT.md`, with the number of a round of the [drand](https://drand.love) beacon (chain `quicknet`, `52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971`) that is at least 24 hours in the future, so that the OpenTimestamps proof of the hash is older than the round. For each of the seven names, take SHA-256 of these bytes in a row: the 32 secret ones, the 32 of the round's `randomness`, and the name in ASCII. The four lowest hashes win.

**Source rules**

- The program is what a competent Lean programmer would write who wants clear code and does not think about speed.
- It builds with stock Lean 4.37.1 and imports nothing but modules of `Std` and `Init`. The frozen commit must use the same Lean version.
- Nothing in it is there to direct the code generator. That excludes for example `@[inline]` and its relatives (`always_inline`, `macro_inline`, `noinline`, `inline_if_reduce`, the `inline` call), `@[specialize]`, `@[nospecialize]`, `@[csimp]`, `@[extern]`, `@[export]`, `@[implemented_by]`, `@[unbox]`, `@[never_extract]`, `unsafe`, `abbrev` on a function, and options such as `compiler.*`. So the result is about code without such hints; stock Lean, too, can be faster with them.
- Normal Lean is allowed: `partial`, `termination_by`, proofs, `deriving`, instances, `@[simp]`, `@[reducible]`, `abbrev` for types, notation, macros, `set_option maxRecDepth` and `maxHeartbeats`.
- No tasks or threads, no input or output while it is timed, no comment about speed.
- It is not one of the thirteen programs or a simple change of one, except for the variants.
- Floating point: the answer must be the same in every bit on every machine. So only `+ - * /`, `sqrt`, comparisons and conversions; no `sin`, `exp` and so on. No NaN in an answer, no conversion of a number that is out of range, and no printing of floating-point numbers. All C, also the C that stock Lean makes, is built with `-ffp-contract=off`, and expert C has to give the same bits too. This rules out some fast methods, such as summing in another order, but a compiler may not use them either.

**Form.** Every program has the form of `programs/<name>/naive.lean` with `common/harness.lean.*`: `setup` makes the input from a size and a seed, `run` computes, `digest` hashes the answer. Only `run` is timed; the first iteration is a warm-up. All three are compiled by the compiler under test, so a failure in any of them counts as a failure of the program. Expected answers are those on which naive C and stock Lean agree.

**Sizes.** With stock Lean on the lean.ci machine, one `run` takes 1 ms to 200 ms for the small input, and 0.2 s to 3 s for the large one, which takes at least 10 times as long as the small one. The custodian checks this on a lean.ci machine of the same CPU model, and does not run lean-native there.

The main suite's large inputs are too large for some of the thirteen programs in stock Lean. So `blind/SIZES.json` gives a small and a large size for each of them within these limits. It is merged before the authors start. An original and its two variants use the same sizes and seeds.

**C.** Naive C uses the same algorithm as the Lean program, with one `malloc` per node where Lean has one object per node. Expert C is the fastest that its author can write for one core of each machine, with any algorithm that gives the same answer. It fails the review if a clearly faster one-core method is known, if it is slower than naive C, or if it does not run on both machines. The expert C for ARM64 is written and tested on a rented ARM64 machine and not on the DGX Spark. If that machine has no SVE2, the ARM64 code uses NEON only. So it may be less well tuned to the DGX Spark.

**Rejected programs.** Each author delivers exactly the programs asked for. One that a reviewer rejects is repaired or replaced by its author before the commitment. Every version that was given to a reviewer is in the archive and is published, with the reason for its rejection, so nobody can write many programs and keep the convenient ones. No program is removed because of a lean-native result. Nobody runs lean-native on any of the programs before the evaluation, not even to see whether they compile.

## Order of events

1. This file and the instructions are reviewed and merged.
2. **Rehearsal:** the runner and the script that computes the scores are merged here, with tests, and the whole evaluation runs on the thirteen known programs in the same form. This may overlap with step 3, but has to be finished before step 4.
3. The authors, experts and reviewers do their work, on fresh rented machines. Their standard image contains lean-native (the programs `lean-native` and `lean-native-core`), and it cannot be removed without root, which the agents do not have there. So nobody may run it. After the evaluation the custodian searches every command and its output in the transcripts of all agents of the suite, and every file they wrote, for its name. The search command, its result and the hashes of the two programs are published; a program whose author, expert or reviewer ran it has a defect. The custodian then builds naive C, expert C and stock Lean on an x86-64 and an ARM64 machine, runs the C sanitizers, and compares all answers and the times with the limits.
4. **Commitment.** The custodian packs one `tar` file with the programs (Lean, naive C, expert C, generators), sizes, seeds, expected answers, compiler flags, the harness, the reviews, all rejected versions, the runner, the script for the scores, the instructions, this file, and a file with 32 random bytes, so that nobody can guess the content. The SHA-256 of that file is merged into `blind/COMMITMENT.md`, with the statement that the minimum numbers are met and nothing more about the content.
5. **Freeze.** The compiler team names a commit on `main` of lean-native. It is recorded in `blind/COMMITMENT.md` before anything runs, with the commits of the other configurations and, for each one, the build targets, command line and switches, as in `runner/lanes.json`. The production compiler has no switches and gets `--no-kernel`.
6. **Evaluation.** Only now does the suite reach the machines on which lean-native is developed and measured. It runs once per machine. All x86-64 results come from the same CPU model.
7. **Publication.** The archive, all random bytes, all raw results and the scores are published together, whatever they show. The results on the web page are separate from those of the thirteen programs.

*Repeats.* A cell is measured again only if the runner reports other work on the machine, or after an infrastructure failure: the machine went away, the disk was full, or the runner itself has a bug that also shows with stock Lean or C. The custodian decides, without looking at times, and records it. A fix of the runner is a public commit, and the results before and after it are both kept. A crash, error or timeout of lean-native or its program is a result, not an infrastructure failure.

*Defects.* A program has a defect if stock Lean and naive C disagree, if its answer changes from run to run, if it breaks a source rule, if somebody who worked on it ran lean-native before the evaluation, or if expert C crashes or gives a wrong answer on one of the machines. Two reviewers decide that, without the times. Its results are published with the defect, and the scores are given with and without it.

*Afterwards* the suite is no longer blind. A new claim about unseen programs needs a new suite, and the results of all blind suites are then reported together.

## Measurement

- lean.ci (x86-64) and DGX Spark (ARM64), small and large input. Every process is pinned to one core and told to use one thread. Several cores and the GPU are not part of this suite. x86-64 gives the main result, as in the main suite.
- Each version is linked in the normal order and in 8 random function orders (seeds 1 to 8 of lld's `--shuffle-sections`). Within a round, all orders of all versions of a program run in random order. There are 7 rounds for the small input and 3 for the large one. The time of an order is the median over the rounds. **The time of a version is the median over the 8 random orders**, which is the mean of the fourth and the fifth. The normal order is given too, but not used in a score.
- Each version has its own number of iterations, the same for all its orders: at least 3 timed ones, and more if they take less than 25 ms together, so that fast programs can be timed at all. There are only more than 3 while a process takes less than 5 s with its inputs, and naive C needs less than one minute to check the answer. Its time is the time per timed iteration. Every iteration has another seed, so versions with different numbers of iterations average over somewhat different inputs of the same size.
- Every answer is compared with that of naive C for the same iterations.
- Limits: 10 minutes and 16 GB of memory to compile; to run, 16 GB and **10 times stock Lean's time** for one `run`, except for naive C, which checks the answers. Stock Lean is timed first, to know the limit. A version whose time is above that counts as a timeout, and one that needs more memory as a crash. A process with *k* iterations is stopped 10 s after the moment at which *k* runs of 10 times stock Lean's time would be over; that is a timeout too, and the version is not run again on that input. These 10 s leave room for making the input and are never used in a score.

**Target CPU.** C and stock Lean are built for the exact CPU, as in the main suite. lean-native's default is a generic CPU of the architecture. That is its production setting, so it is kept, and it counts against lean-native. To separate the two effects, stock Lean is also built for the same target as each configuration of lean-native, and the speed against that build is given next to the main one.

**Configurations of lean-native are never mixed.** Each has its own table: the production compiler (LLVM only) at the frozen commit, the same at the baseline commit, the hybrid with proved machine code, and the prototype with specialised kernels. If a receipt shows that a prepared kernel replaced a loop, or if there is no receipt, the program counts as one that does not compile in the tables of the production compiler. Telemetry and the build cache of lean-native are off.

## Scores

Per machine, input size and configuration. New programs and variants are scored separately. A script computes the scores; it is merged before the commitment and is part of the archive.

1. **Coverage:** how many programs compile, give the right answer and stay within the limits. The others are listed by name and kind: does not compile, wrong answer, crash, timeout. Wrong answers are reported before any time.
2. **Speed** against stock Lean, naive C and expert C: the geometric mean of (time of the other) / (time of lean-native).
   - *Over all programs:* a program that does not compile takes stock Lean's time, because that is what a user falls back to. A timeout takes 10 times stock Lean's time. So do a crash and a wrong answer, because the user has a program that does not work and may not know it.
   - *Over the programs that finished*, next to the coverage.
   - Machines and configurations are compared only over the programs that finished in all of those compared.
3. **Confidence interval (95%):** the t-interval of the mean of the logarithms, with n − 1 degrees of freedom.
4. **Close to the expert:** the share of all programs within 2 times the time of expert C, and at 99% of its speed or more, each with its Wilson interval. A failure is a miss. How many of them are unclear is given too.
5. **Slower than stock Lean:** all finished programs with (time of lean-native) / (time of stock Lean) above 1.05, by name, with their number and their share of the finished programs. Each is marked "clear" or "unclear" by the rule below; the unclear ones are counted too, because a program whose time varies more with the code layout must not hide a loss.
6. **Fallbacks:** from the receipts, how many of the program's own functions lean-native left to stock Lean's C. Functions of the precompiled Lean library and of the shared harness are not counted.

**The main result** is the geometric mean over all new programs that passed review, production compiler at the frozen commit, x86-64, small input: against stock Lean and against naive C, with the same two numbers for the baseline commit next to it, and the ratio of these two means over the same programs, with failures treated as above and with its own t-interval over the programs. All other tables are published in the same place. The mean against expert C is given too, but it mostly shows how often a better algorithm exists.

**Clear or unclear.** The ratio of the median times decides whether a program counts as within 2 times, at 99%, more than 5% slower, or surviving. An interval then says whether that is clear. The samples are the natural logarithms of the times of the 8 random orders of each version; orders of different versions are not paired. For the versions *i* in a comparison, with weights *wᵢ*, mean *mᵢ* and sample variance *sᵢ²*:

- estimate *L* = Σ *wᵢ mᵢ*, with variance *V* = Σ *wᵢ² sᵢ²* / 8;
- degrees of freedom (Welch–Satterthwaite) *V²* / Σ ((*wᵢ² sᵢ²* / 8)² / 7);
- the 95% t-interval of *L*. The statement is clear if the whole interval is on the same side of the limit as the ratio of the medians, otherwise unclear. If all variances are 0, the interval is a point.

For two versions the weights are 1 and −1, and the limit is the logarithm of 2, 1/0.99 or 1.05. For "survives" *L* = log(stock on the variant) − log(lean-native on the variant) − 0.8 log(stock on the original) + 0.8 log(lean-native on the original), and the limit is 0.

**What the numbers can show.** With the spread of the thirteen known programs, 24 programs give an interval of about the mean ×/÷ 1.4 against stock Lean, 1.6 against naive C and 2.7 against expert C. That can show that there is a gain; it cannot tell 1.5x from 2x. A share of 12 in 24 has an interval of 31% to 69%. Three programs per family are examples, not a measurement of the family. The interval covers programs that these authors would write in these families, not all Lean programs, and programs by one author resemble each other, so the true uncertainty is larger.

## Do optimizations generalise?

The original and its two variants are measured in the same evaluation, by the same method, on the same input. For each variant we give:

- the gain over stock Lean, next to the gain of the original;
- lean-native's time on the variant divided by its time on the original, and the same for stock Lean. Without this, a variant that only made stock Lean slower would look like a success.

An optimization *survives* if the variant keeps at least 80% of the original's gain, on a logarithmic scale: log(gain of the variant) ≥ 0.8 × log(gain of the original). The gain is (time of stock Lean) / (time of lean-native). It is judged only if the original's gain, as the ratio of the median times, is at least 1.10 in this evaluation, and is marked clear or unclear as above. Eight variants of four algorithms are examples; we do not turn them into a rate.

Two reviewers who are not in the compiler team then put each gain of 1.10 or more, in all programs, new ones and variants, into a class, from the receipt, the generated code and the compiler's source. The evidence is published.

- **general:** a transformation that does not look for a particular algorithm or loop;
- **pattern:** a rewrite that recognises a certain form of source or loop, and generates code for it;
- **kernel:** a loop replaced by prepared code;
- **not determined:** the evidence does not decide, or the two disagree.

## Additions after the start of the work

**28 December 2026, before the commitment and the evaluation; the coordinator knows none of the programs.**

- *Allocator settings, not said above.* The runner starts every program, C and Lean alike, with `GLIBC_TUNABLES=glibc.malloc.mmap_threshold=1073741824:glibc.malloc.trim_threshold=2147483647:glibc.malloc.hugetlb=1`, as in the main suite. C then keeps freed memory and asks for huge pages, as Lean's allocator does. Lean's own objects do not come from glibc's allocator, so this helps mainly C. The authors, C experts and reviewers had not been told, so their own times may be from other settings. No run without the settings is planned.
- *One more reference.* The runner also measures naive C with the allocator that Lean uses for its objects (mimalloc, from stock Lean's `libleanrt.a`). It is the same compiled program, linked with `malloc`, `free` and the related functions of that allocator, which the C library then uses too. A program that makes many small objects can gain from the allocator alone; `expr_trees`, one of the known programs, does ([rehearsal](rehearsal/README.md)). The scores give the speed of lean-native against both kinds of naive C. If a program does not build or run this way, or exceeds the time limit, it has no such ratio, and the report names it. The main result stays the one against naive C with glibc.
- *Expert C, made exact during its reviews.* The coordinator decided four points without seeing any program; they hold for all of them.
  1. The timed part starts from the same input, in the same form, as that of naive C, and ends with the same answer. Every conversion, copy, table or preparation that depends on the input is timed.
  2. Expert C may set general options of the C library's allocator once per process, before the timed part. They may not depend on the input, and no memory may be allocated or touched in advance. They replace the settings of the runner for this program. Every expert C does this where it makes the timed part at least 3% faster at one of the two sizes, and `EXPERT.md` gives the times with and without it.
  3. Cleanup follows naive C: what naive C releases in the timed part, expert C releases there too, if it has it. Memory that expert C allocates in the timed part is released there, unless naive C keeps its counterpart until later.
  4. A "clearly faster" method is at least 1.10 times as fast at one of the two sizes, less than 1.10 times slower at the other, and outside the noise of two builds of the same code. So expert C can be up to about 10% slower than the best known method, and the share "at 99% of the speed of expert C" is measured against such an expert.

  The custodian then timed naive and expert C of all new programs on x86-64 with the runner's settings named above. Expert C was faster than naive C in all of them, at both sizes. The expert C for ARM64 and the variants are not written yet; the four points hold for them too.

**28 December 2026, 13:25 UTC, before the commitment and the evaluation.**

- *The frozen commit is named early.* At 12:46 UTC the compiler team named lean-native `f520f45f2e54ab73084a2691c4bb7b09ae448d85` ([comment](https://github.com/Th0rgal/native-benchmarks/pull/7#issuecomment-8150679508)), which was then the newest commit on `main`. The order above puts this after the commitment; it is earlier, so no later work on the compiler can count, whatever becomes known about the suite. The commit is in `blind/configs.json` from now on and will not be exchanged for a later one. `blind/COMMITMENT.md` will record it as step 5 says.
- *What the early freeze costs (added at 13:27 UTC).* The commitment should have shown that the suite was fixed before the compiler. Now the compiler is known while parts of the suite are still open: the expert C for ARM64, and the variants, whose algorithms the draw decides at 00:35 UTC on 29 December. Against programs made to suit this compiler there is the rule that nobody who works on the suite runs lean-native or looks for information about it ([instructions](INSTRUCTIONS.md)), and the search of all transcripts for its name, but not the order of the hashes.

**29 December 2026, 09:29 UTC, before the commitment and the evaluation; the coordinator knows neither the programs nor the four algorithms of the variants.**

- *Expert C of the thirteen known programs, for the variants only.* The rules above say that authors, experts and reviewers get nothing of this repository but three files of each known program. A variant computes the same function on the same input as its original, whose expert C has been public and reviewed for some time. If the experts did not see it, a variant could get a weaker expert C than its original. So the custodian, the C experts and the reviewers of the expert C now also get `expert.c` and `expert_x86.c` of all thirteen, as they are in commit `15d28a79`. They get all thirteen because the coordinator does not know which four are needed. The authors and the reviewers of the programs do not get them. The Lean programs and naive C of the variants are written without them.
- *How it is used.* The four points above hold for the variants too. The timed part of the expert C starts from the same form of the input as the variant's own naive C, so the expert C of the original can be used unchanged only where this form is the same. Otherwise it is adapted, with every conversion timed, or written anew.
- *Variants that resemble each other.* Two authors write a variant of the same original without seeing the other's. If a pair has both the same structure and the same representation of the data, the custodian says so, and the author who finished later writes theirs again. The author is told which form is taken, and nothing else about it.
- *Forms that an author drops before any review*, for example because stock Lean is outside the time limits with them, are kept with the reason and published with the rejected versions.

**31 December 2026, before the commitment and the evaluation.** All 32 programs have an accepted expert C for both architectures now. This is what went differently from the rules above on the way, and what they left open.

*What the coordinator has seen.* The coordinator also writes rewrites for lean-native, so the rule that the compiler team gets no hints about the suite holds for the coordinator too. It was broken. The coordinator has read no program, but some final messages of the agents contained more than they should:

| Time (UTC) | What the message contained | The freeze |
|:--|:--|:--|
| 27 December, 19:32 | general features of the six programs of one author, such as the kind of numbers and data in them, without names or algorithms | 17 hours later |
| 29 December, 13:19 | the input sizes of four programs, two of them variants | before |
| 29 December, 19:24 | the names of three folders of new programs | before |
| 29 December, 19:41 | techniques of the expert C, without the program | before |

- The first message came before the compiler was frozen at 12:46 UTC on 28 December. In these 17 hours the coordinator's own work was on the measurements and this suite. The coordinator's messages to the compiler team from that time are public, in pull request [#7](https://github.com/Th0rgal/native-benchmarks/pull/7). None of this was passed on. Nobody can prove that, so strictly only the baseline commit is free of any influence of this message.
- The other three came after the freeze and cannot have changed the frozen compiler. With `SIZES.json` the sizes could tell which originals the two variants have; the coordinator has not looked.
- During the reviews the coordinator also read counts, speed ratios between versions of the C code, and reasons for rejections such as "a faster method is known".
- The final messages of all sessions are published with the suite, so that everybody can judge what they contained.
- The report names the message of 27 December next to the main result.
- For later commits nobody can rule out an influence, so a result of the suite with a later commit is not a blind one.

*Versions that are lost.* On 29 December four rented machines ended before their results had been copied. The expert C for ARM64 of the 24 new programs, and the last repairs of the variants' expert C, were lost, and were written and reviewed again. No Lean program, generator or naive C was written on these machines, so none was lost. But the archive does not have every version of the expert C that a reviewer saw. The custodian lists what is known to be lost. The report names this as a limitation.

*The search for lean-native in the transcripts.* The custodian cannot read the stored records of the other sessions. So the coordinator does this search after the evaluation, when the suite is no secret any more, with a command that the custodian fixes in the archive. The coordinator has an interest in the result. So the searched records are published with it, without credentials, and everybody can repeat the search. Sessions whose records cannot be published are named, and count as sessions whose records are gone.

*Marks.* For a program on which a session without a record worked, nobody can show that lean-native was not started. It gets a mark. The custodian decides which programs these are: all that the session was asked to work on, by its message and the log of the suite.

*Sizes and times.*
- Two new programs were too fast for the limits of the large input, or only just inside. The custodian made their large size 10 and 5 times larger. The answers were compared again. Their expert C for ARM64 was written and reviewed after this change. The one for x86-64 was reviewed at the old size, so a reviewer checks it once more at the new one, on lean.ci, before the commitment. The sizes of the variants are those of `SIZES.json`.
- On 29 December the shared x86-64 machine had come back with a Zen 4 CPU, so the speeds of the variants' expert C were first taken on the wrong CPU. They were measured, repaired where needed, and reviewed again on Zen 5 machines of lean.ci. The new programs had been done before.
- lean.ci has the Ryzen 9950X and the 9950X3D, both Zen 5. The evaluation uses only one of them, and the results name it. The time limits of the two programs with changed sizes are checked once more on lean.ci, with the final files, before the commitment. A program that is outside the limits only on the evaluation machine stays, and the report says so.

*Expert C.*
- Where a folder has an `expert_x86.c`, x86-64 uses that file, and the evaluation builds `expert.c` for ARM64 only. Where it has none, `expert.c` is for both.
- None of the rented ARM64 machines had the CPU of the DGX Spark, so the build for that CPU runs for the first time in the evaluation. If an expert C crashes or is wrong there, that is a defect as above.
- The suite was built with clang 23.1.5 from LLVM's own release. The evaluation uses clang 23.1.5 from nixpkgs, as the main suite does.
- The expert C of the known programs came from commit `42347418`. Its folder `programs/` is the same as in `15d28a79`, which is named above.

*Rejected forms of variants.* If a variant is written again because it resembles the other one, its first form is kept with the rejected versions, and the custodian writes down why the two were too similar.

*Keys.* The second copies of the custodian's key and of the secret of the draw are not encrypted with a passphrase, as the instructions say, but time-locked to a round of drand on 6 January 2027. If the evaluation is not over on 5 January, the coordinator deletes these copies and all archives made for the key, and the custodian makes new ones. From 6 January on, whoever still has a copy and an archive can read the suite, the coordinator included, and nobody can show that everything was deleted. If it comes to that, the report says so next to the results.

*How the evaluation runs.*
1. The commitment is published. Then the custodian encrypts the committed archive for each of the two evaluation machines.
2. On lean.ci the custodian runs it.
3. On the DGX Spark no session of the custodian can run. So the coordinator decrypts the archive there and starts the committed `blind/run.py` with a command that the custodian gives. The runner prints no speeds, but the coordinator could open the programs and the result file. That neither happens before both machines are done is a promise, not something this method shows. All commands of that session are published, and every start of the runner is listed with its time and reason: the first, one after each interruption, and the repeats.
4. After each run, whoever ran it makes the list of cells with a failure or a dropped run with `python3 blind/cells.py RESULT.json`. It has no times. Error messages in it can quote names from a program, and the coordinator reads them there. The coordinator sends the complete list for the DGX Spark to the custodian.
5. The custodian decides about repeats from this list alone. On the DGX Spark the coordinator then starts `blind/run.py --again CELL --reason TEXT` with the custodian's text, word for word. The result file keeps the reason, the time and the old result.

*Who judges afterwards.* Two new sessions, of models from two vendors, that have worked neither on the suite nor on lean-native, decide about defects without the times. If they disagree, the program counts as one with a defect, and both reasons are published. Two more put the gains into classes.

*How defects and marks enter the scores.* The custodian writes them into one file, `{"defect": {program: reason}, "mark": {program: reason}}`, and gives its SHA-256 in the final message, before the scores are computed. `blind/score.py --judged FILE` then gives each table up to three times: over all programs, without those with a defect, and without those with a defect or a mark. The main result is the one over all programs; the other two stand next to it. A defect on one machine counts for both, so that the tables of the two machines cover the same programs.

**1 January 2027, before the commitment and the evaluation.** No version of lean-native has run on any program of the suite, as far as the custodian and the coordinator know. The custodian wrote the first two parts, and the coordinator published them with small changes that do not touch what they say.

*What is made exact.*
- *What speed of expert C is judged on.* Speed is judged on the input exactly as the published harness makes it and hands it to the timed part. Measurements on inputs made in another way are information only.
- *Times with and without the allocator setting.* The second of the four points for expert C asks `EXPERT.md` for the times with and without the setting. This concerns expert C that makes such a setting. Expert C that makes none follows the rule if no permitted setting would make it at least 3% faster at one of the two sizes; a reviewer may test that. Where nobody tested it, nobody knows whether the rule is kept, and the report names those programs.
- *The two changed sizes.* One of the two programs took less than 0.2 s in stock Lean on a lean.ci machine with its first large input, which is below the limit, and the other was so close to it that it could have fallen out during the evaluation. The time of stock Lean was the only reason for the change. The Lean program, naive C and the small input stayed the same.
- *Lost versions, in numbers.* The four rented machines ended on 29 and 30 December; the text of 31 December names only the first day. Lost were the repaired x86-64 expert C of the 8 variants and the first ARM64 expert C of the 24 new programs, in part with repairs and reviews. Eleven sessions had worked on them, three of them as reviewers.
- *The time lock* is round 35463413 of drand `quicknet`, on 6 January 2027 at 00:00 UTC.

*How gaps in the record are treated.*
1. Lost versions are a limitation, not a defect of a program. Every final file has been reviewed by somebody other than its author. Nobody can check any more what the lost versions looked like or why they were rejected, and the report says that too.
2. Sessions with an unknown role are listed as unknown, with their number, and searched for lean-native like all others. If such a session ran lean-native, every program that it worked on has a defect. If its record does not show which programs these were, this is a limitation of the whole suite, and the report says so next to the main result.
3. Records that cannot be searched, or not completely, are listed with the role of the session and the number of programs concerned. A missing record does not show that lean-native was run, so it is no defect by itself. It does not show the opposite either: the report does not count these sessions as searched. Programs on which such a session worked have the mark that the rules of 31 December describe, whatever its role was, so the third of the three tables leaves them out. There is no further table.
4. An outdated comment in the source of one program stays as it is. It does not change the compiled program or the answers, and all reviews refer to exactly this file. A note published with the program corrects it. This comment alone is no defect; the judges are told.

*Expert C of the two programs with changed sizes.*
- On x86-64 four reviews in a row rejected it, each time only because a faster method was found. The fifth, by a session that had written and reviewed none of the versions, accepted both files. For this review and the ARM64 one below, "clearly faster" also meant that all repeats show at least 1.05. That is a reading used only in these two reviews, and it makes acceptance easier. No verdict on x86-64 depended on it: the reviewer found no faster method there. On ARM64 it mattered in one case at the small size, where a variant was 1.11 times as fast in one speed state of the rented machine and 0.87 times in the other.
- After that, a new session wrote the ARM64 files again with what the x86-64 reviews had found. They are 1.3 to 2.0 times as fast as the accepted ones before them, and another session accepted them. So an accepted expert C is not always near the best one: two accepted files could be improved that much when somebody looked longer. The other 30 programs did not get a second look like this. The report says so next to the two shares "close to the expert" and the mean against expert C.
- The time limits of both were checked with the final files on a Ryzen 9950X and a 9950X3D of lean.ci.

*Which CPU lean.ci gives.* The evaluation on x86-64 uses the CPU model of the first lean.ci machine on which the runner starts, 9950X or 9950X3D. If that machine goes away, the run goes on only on a machine of the same model. The runner refuses to continue a result file on another CPU.

*The runner was tried on the suite without lean-native*, by the custodian on the shared x86-64 machine, with the runner of commit `dfed4434` and an empty list of configurations. For that the custodian changed one line in a copy, because `blind/run.py` cannot start without a configuration; the evaluation uses the unchanged file.
- Naive C, naive C with Lean's allocator, expert C and both builds of stock Lean build and run for all 32 programs and the 4 originals, in all nine link orders, at both sizes, and all answers are accepted. A wrong answer and a crash, planted in copies of two files, were reported.
- Not tried on the suite, because nobody may run lean-native on it: everything that the runner does with lean-native, which is its build under `strace`, its link in nine orders and the receipts. That part has only run on the thirteen known programs, in the rehearsal. The ARM64 side of the runner has not run on the suite either.

*What the coordinator has read since 31 December:* counts, speed ratios, hashes, and final messages of sessions, some of which hinted at techniques of the expert C, without the program. The compiler had been frozen for days then.

**1 January 2027, with the commitment and before the evaluation.** These additions are not in the packed file.

*Compiler for C.* The text of 31 December says that the evaluation uses clang 23.1.5 from nixpkgs, as the main suite does. That is true only for the DGX Spark. On x86-64 the evaluation uses clang 23.1.5 from LLVM's own release, as `runner/setup_lean_ci.sh` and the rehearsal do.

*The script for both machines* is [`eval.sh`](eval.sh). It installs the tools, builds the configurations, unpacks the suite, starts `blind/run.py` of the commit named in COMMITMENT.md, and saves encrypted copies of the results. It prints only counts and exit codes. Names and sources of the programs are in its folders `private` and `nb/build`, and the coordinator opens or lists neither before both machines are done. The custodian wrote the script after packing (SHA-256 `3116f43ee82526a62ac74f99f61af3490bc305012fa352ddb14fdc5c39fcd595`; that version is published with the results). Afterwards the coordinator made three changes, two of them proposed by the review: the runner keeps the lock if the script dies, the first start is refused on another CPU or kernel than that of the known program below, and there is one option, `small`, which measures all small inputs first: with the large input, the runner on the DGX Spark waits until the GPU is idle, and other work keeps it busy at the moment. The option changes the order of the measurements and nothing else.

*One known program first.* Before the suite reaches a machine, the script builds and measures `divisor_sum` of the thirteen known programs there, to find faults of the machine. This is the first start of the runner, so on lean.ci it also fixes the CPU model. It is listed with the other starts, and its times are not used.
