import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../common"))
from harness import *
def setup(n, k):
    rs = (rnd(k, i) for i in range(n))
    return bytes(((r & 255) * ((r >> 8) & 255)) >> 8 for r in rs)
def run(a):
    out = []
    for b in range(256):
        c = 0
        for x in a:
            if x == b: c += 1
        out.append(c)
    return out
main(setup, run, dig_all)
