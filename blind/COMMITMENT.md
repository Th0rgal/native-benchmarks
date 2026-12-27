# Blind benchmark: commitments

What is fixed, in the order of [PROTOCOL.md](PROTOCOL.md). Each entry was merged before the next step began.

## 1. The draw of the variants, 27 December 2026

- SHA-256 of the custodian's 32 secret bytes: `96c2870b7d1a0c78d4f7ba82d5db7467b153c53de9af0a6f1adf710a21c090bb`
- drand `quicknet` round: 35233714, at 00:35:06 UTC on 29 December 2026

Both are in [`draw.txt`](draw.txt), and `draw.txt.ots` is its OpenTimestamps proof, from about 18:38 UTC on 27 December, 30 hours before the round. Check it with `ots verify blind/draw.txt.ots`. A proof is complete some hours after it was made, when Bitcoin has it; `ots upgrade` then adds that part. The secret bytes are published with the suite.

## 2. The suite

Not yet.

## 3. The frozen commits

Not yet.
