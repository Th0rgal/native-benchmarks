import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../common"))
from harness import *
def safe(c, qs):
    d = 1
    while qs is not None:
        q, qs = qs
        if q == c or q + d == c or q == c + d: return False
        d += 1
    return True
def place(n, rows, qs):
    if rows == 0: return 1
    acc = 0
    for c in range(n):
        if safe(c, qs): acc += place(n, rows - 1, (c, qs))
    return acc
main(lambda n, k: n, lambda n: place(n, n, None), lambda r: r)
