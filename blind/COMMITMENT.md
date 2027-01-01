# Blind benchmark: commitments

What is fixed, in the order of [PROTOCOL.md](PROTOCOL.md). Each entry was merged before the evaluation began. The freeze (3) comes before the suite (2), other than PROTOCOL.md planned; its last section says why, and what that means.

## 1. The draw of the variants, 27 December 2026

- SHA-256 of the custodian's 32 secret bytes: `96c2870b7d1a0c78d4f7ba82d5db7467b153c53de9af0a6f1adf710a21c090bb`
- drand `quicknet` round: 35233714, at 00:35:06 UTC on 29 December 2026

Both are in [`draw.txt`](draw.txt), and `draw.txt.ots` is its OpenTimestamps proof, from about 18:38 UTC on 27 December, 30 hours before the round. It is complete: the first of its Bitcoin blocks, 981876, is from 18:51 UTC that day. Check it with `ots verify blind/draw.txt.ots`. The secret bytes are published with the suite.

## 2. The suite, 1 January 2027

- SHA-256 of `blind-suite.tar`: `6e47d6b8d9e63843d3d5ba6da1d3a42b02653afc07c2674e3a9ae93ab2489bdb`
- Size: 29,992,960 bytes
- 24 new programs and 8 variants passed review. The minimum numbers are met: at least 20 new programs, two of each family, and 6 variants.

The rules, instructions, runner, score script and configurations in it are those of commit `e882105531b353421e8911e89e801312ff14c048`. It also has all messages to the agents up to 11:02 UTC on 1 January. Later ones are published with the results.

[`suite.txt`](suite.txt) has the SHA-256, the size and the commit, and `suite.txt.ots` is its OpenTimestamps proof, made on 1 January. Its Bitcoin block is not known yet; the complete proof replaces this one later.

## 3. The frozen commits, 28 December 2026

- lean-native, frozen commit: `f520f45f2e54ab73084a2691c4bb7b09ae448d85`
- The other configurations, and the build targets, options and switches of all of them: [`configs.json`](configs.json)

[`freeze.txt`](freeze.txt) has the commit and the SHA-256 of `configs.json`, and `freeze.txt.ots` is its OpenTimestamps proof. It is complete: the first of its Bitcoin blocks, 982006, is from 13:35 UTC that day.
