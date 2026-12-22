import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../common"))
from harness import *
# (0, value) | (1, l, r) add | (2, l, r) mul
def build(seed, d, id):
    x = rnd(seed, id)
    return (0, x & M32) if d == 0 else (1 + (x & 1), build(seed, d - 1, 2 * id), build(seed, d - 1, 2 * id + 1))
def rewrite(t): return (0, (t[1] * 3 + 1) & M32) if t[0] == 0 else (t[0], rewrite(t[2]), rewrite(t[1]))
def run(t):
    for _ in range(8): t = rewrite(t)
    return t
def go(h, t): return dig(h, t[1]) if t[0] == 0 else go(go(dig(h, t[0]), t[1]), t[2])
main(lambda n, k: build(k, n, 1), run, lambda r: go(DIG0, r))
