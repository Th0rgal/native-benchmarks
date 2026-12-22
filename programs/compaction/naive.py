import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../common"))
from harness import *
def run(a):
    out = []
    for x in a:
        if x % 3 == 0: out.append(x)
    return out
main(lambda n, k: [rnd(k, i) & M32 for i in range(n)], run, lambda r: dig_all(r, dig(DIG0, len(r))))
