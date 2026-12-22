import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../common"))
from harness import *
def step(n, g):
    out = bytearray(n * n)
    for y in range(n):
        for x in range(n):
            c = 0
            for dy in range(3):
                for dx in range(3):
                    if dy != 1 or dx != 1: c += g[(y + n + dy - 1) % n * n + (x + n + dx - 1) % n]
            out[y * n + x] = 1 if c == 3 or (c == 2 and g[y * n + x] == 1) else 0
    return out
def run(x):
    n, g = x
    for _ in range(8): g = step(n, g)
    return g
main(lambda n, k: (n, bytes(rnd(k, i) & 1 for i in range(n * n))), run, dig_all)
