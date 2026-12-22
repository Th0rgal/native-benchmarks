import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../common"))
from harness import *
def run(n):
    acc = 0
    for i in range(n):
        d = i + 1
        if n % d == 0: acc += d
    return acc & M64
main(lambda n, k: n + k, run, lambda r: r)
