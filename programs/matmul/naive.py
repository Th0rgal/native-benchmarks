import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../common"))
from harness import *
def setup(n, k): return n, [rnd(2 * k, i) & M32 for i in range(n * n)], [rnd(2 * k + 1, i) & M32 for i in range(n * n)]
def run(x):
    n, a, b = x
    out = []
    for i in range(n):
        for j in range(n):
            acc = 0
            for k in range(n): acc += a[i * n + k] * b[k * n + j]
            out.append(acc & M32)
    return out
main(setup, run, dig_all)
