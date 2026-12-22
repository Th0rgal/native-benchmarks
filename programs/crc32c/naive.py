import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../common"))
from harness import *
def run(a):
    c = M32
    for b in a:
        c ^= b
        for _ in range(8): c = (c >> 1) ^ 0x82f63b78 if c & 1 else c >> 1
    return c ^ M32
main(lambda n, k: bytes(rnd(k, i) & 255 for i in range(n)), run, lambda r: r)
