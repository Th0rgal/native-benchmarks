import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../common"))
from harness import *
def rotl(x, r): return ((x << r) | (x >> (32 - r))) & M32
def qr(s, a, b, c, d):
    s[a] = (s[a] + s[b]) & M32; s[d] = rotl(s[d] ^ s[a], 16)
    s[c] = (s[c] + s[d]) & M32; s[b] = rotl(s[b] ^ s[c], 12)
    s[a] = (s[a] + s[b]) & M32; s[d] = rotl(s[d] ^ s[a], 8)
    s[c] = (s[c] + s[d]) & M32; s[b] = rotl(s[b] ^ s[c], 7)
def block(key, nonce, ctr):
    s = [0x61707865, 0x3320646e, 0x79622d32, 0x6b206574, *key, ctr & M32, *nonce]
    o = list(s)
    for _ in range(10):
        qr(o, 0, 4, 8, 12); qr(o, 1, 5, 9, 13); qr(o, 2, 6, 10, 14); qr(o, 3, 7, 11, 15)
        qr(o, 0, 5, 10, 15); qr(o, 1, 6, 11, 12); qr(o, 2, 7, 8, 13); qr(o, 3, 4, 9, 14)
    return [(x + y) & M32 for x, y in zip(o, s)]
def setup(n, k):
    return ([rnd(k + 1000, i) & M32 for i in range(8)], [rnd(k + 2000, i) & M32 for i in range(3)], bytes(rnd(k, i) & 255 for i in range(n)))
def run(x):
    key, nonce, msg = x
    out = bytearray(len(msg))
    for b in range(len(msg) // 64):
        ks = block(key, nonce, b + 1)
        for i in range(64):
            out[b * 64 + i] = msg[b * 64 + i] ^ ((ks[i // 4] >> (8 * (i % 4))) & 255)
    return out
main(setup, run, dig_all)
