import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../common"))
from harness import *
def setup(n, k):
    gap, acc, keys = 4000000000 // n, 0, []
    for i in range(n):
        acc += rnd(k, i) % gap
        keys.append(acc)
    return keys, [rnd(k + 1000, i) % (acc + 2) for i in range(n // 4)]
def lower_bound(keys, q):
    for i in range(len(keys)):
        if keys[i] >= q: return i
    return len(keys)
def run(x): return [lower_bound(x[0], q) for q in x[1]]
main(setup, run, dig_all)
