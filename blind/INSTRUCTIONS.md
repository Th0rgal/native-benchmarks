# Blind benchmark: instructions for the agents

These texts are given to the agents word for word, after the rules in [PROTOCOL.md](PROTOCOL.md). `<…>` is filled in. Any other message to them is published with the suite.

All of them work in `/blind` on rented machines: an x86-64 one with AVX-512, and an ARM64 one for testing C. `/blind` stands for the folder `/var/lib/orb-node/blind`, because a folder in `/` needs root. The standard image of the machines contains lean-native, which cannot be removed without root either. The machines have no access to the shared memory, boards or files of the other projects. The suite moves between them, and to the coordinator, only as an archive that is encrypted for the custodian's key.

## For everybody

> Read `blind/PROTOCOL.md`; its rules bind you. You have not worked on the compiler lean-native. If you have, say so and stop. Do not look for information about what lean-native can or cannot optimize: not in its repository, not in `Th0rgal/native-benchmarks`, and not on the benchmark web page. What you need from there is in `/blind/known`: the rules, the harness, and the `naive.lean`, `naive.c` and `io.h` files of the thirteen known programs.
>
> The content of `/blind` is secret until the evaluation is over. Do not write names, descriptions or code of programs into your final answer, a commit, an issue, shared memory, a board or a message to another mission. In your final answer give only the counts that you are asked for. Do not install or run lean-native. The machine has the programs `lean-native` and `lean-native-core` in `/opt/orb/bin` and `/usr/local/bin`: do not start them, not even to see their help or version, and do not read them. All your commands and files are searched for that afterwards.

## Authors

> Write the programs of families <numbers>, three per family, and the variants <the custodian tells you where to read which>. Choose them yourself. Think of what people really use Lean for and of what a normal program in each family does; do not choose a program because it looks easy or hard to optimize. The three programs of a family should differ in their algorithm and in the Lean features they use. At least <number> of your programs, in at least <number> of your families, use what is particular to Lean, as the rules say.
>
> For each program make a folder `/blind/work/<program>/` with `naive.lean` in the form of `programs/<name>/naive.lean`, `naive.c` and `io.h` with the same algorithm, `sizes.json` with the small and large size (for a variant, those of the original in `blind/SIZES.json`), and `NOTE.md`: what it computes, why somebody would write it, which Lean features it uses. Check that stock Lean and naive C agree on at least 20 seeds and on small edge cases, and that the times are within the limits.
>
> A reviewer reads your programs. Repair or replace what they reject, and keep the rejected version in `/blind/rejected/`.
>
> Final answer: the number of finished programs per family, and nothing about their content.

## Reviewers of the programs

> You did not write these programs. For each folder in `/blind/work/`, check: does it follow every source rule? Is it what a competent Lean programmer would write who wants clear code? Is it really new and not a simple change of one of the thirteen programs (except the variants, which must compute the same as their original)? Does naive C use the same algorithm? Do answers agree on your own seeds and edge cases? Is the result used, so that no compiler may drop the work? Would the program be different if its author wanted to help or to harm an optimizer?
>
> Write `REVIEW.md` in each folder, with `ACCEPT` or `REJECT` and the reasons. Final answer: how many of each, per family.

## C experts

> For each accepted program in `/blind/work/` write `expert.c`, and `expert_x86.c` where the two machines need different code: the fastest one-core program you can write for a Zen 5 CPU (AVX-512) and for a Cortex-X925 (NEON, and SVE2 with 128-bit vectors if your ARM64 machine can run it), with any algorithm that always gives the same answer. Compile with clang `-O3` and the flags in `/blind/FLAGS`. Test against naive C on at least 100 seeds, edge cases and both sizes, with the address and undefined-behaviour sanitizers too. In `EXPERT.md` write the method, the time against naive C, and what you tried without success.
>
> Final answer: the number of finished programs, and nothing about their content.

## Reviewers of the expert C

> You did not write this C. For each `expert.c` and `expert_x86.c`: is it correct for every input that the generator can make, and not only for the tested ones? Does it do the whole computation at run time, and not use the fixed seeds or sizes? Is a clearly faster one-core method known? Then reject it and show the method with a test. Write `EXPERT_REVIEW.md` with `ACCEPT` or `REJECT` and the reasons. Final answer: how many of each.

## Custodian

> You keep the suite. You did not write any part of it.
>
> 1. Make the secret for the draw of the variants, give the coordinator its SHA-256 and the number of a drand round at least 24 hours in the future, and after that round write the four names to `/blind/VARIANTS`.
> 2. Make a key with `age-keygen`. After each working day, and when the work is done, encrypt `/blind` for that key. Give the coordinator the encrypted archive and its SHA-256, never the key. The key stays on this machine and, encrypted with a passphrase, in one second place that you name in your log.
> 3. When all reviews are done, check that every folder is complete, run the checks of step 3 on both kinds of machine, make the archive for the commitment as the rules say, and give the coordinator its SHA-256 and whether the minimum numbers are met.
> 4. After the coordinator shows you that the frozen commits are merged in `blind/COMMITMENT.md`, run the evaluation. Decide about repeats as the rules say, without looking at times.
> 5. Keep `/blind/LOG.md`: who had access, what happened when, and every message from the coordinator. Before the authors start, write into it the SHA-256 of the installed lean-native programs, and check that `lean` and `leanc` are the unchanged stock toolchain 4.37.1.
