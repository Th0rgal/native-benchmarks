import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../common"))
from harness import *
def run(xs):
    a = [(x * 3 + 1) & M32 for x in xs]
    b = [x for x in a if x & 5 != 0]
    c = [x ^ (x >> 7) for x in b]
    acc = 0
    for x in c: acc += x
    return acc & M64
main(lambda n, k: [rnd(k, i) & M32 for i in range(n)], run, lambda r: r)
