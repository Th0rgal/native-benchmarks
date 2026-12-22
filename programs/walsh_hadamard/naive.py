import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../common"))
from harness import *
def run(a):
    out = []
    for i in range(len(a)):
        acc = 0
        for j in range(len(a)):
            acc = acc - a[j] if (i & j).bit_count() & 1 else acc + a[j]
        out.append(acc & M32)
    return out
main(lambda n, k: [rnd(k, i) & M32 for i in range(n)], run, dig_all)
