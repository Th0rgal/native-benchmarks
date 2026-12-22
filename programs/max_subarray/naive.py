import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../common"))
from harness import *
def run(a):
    best = 0
    for i in range(len(a)):
        s = 0
        for j in range(i, len(a)):
            s += a[j]
            if s > best: best = s
    return best
main(lambda n, k: [rnd(k, i) % 2001 - 1000 for i in range(n)], run, lambda r: r)
