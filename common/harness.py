# Harness for the Python programs: same contract as common.h.
import sys, time
M32, M64 = 0xffffffff, 0xffffffffffffffff
def mix(x):
    z = (x + 0x9e3779b97f4a7c15) & M64
    z = ((z ^ (z >> 30)) * 0xbf58476d1ce4e5b9) & M64
    z = ((z ^ (z >> 27)) * 0x94d049bb133111eb) & M64
    return z ^ (z >> 31)
def rnd(seed, i): return mix(((seed << 40) + i) & M64)
def dig(h, v): return ((h ^ v) * 0x100000001b3) & M64
DIG0 = 0xcbf29ce484222325
def dig_all(xs, h=DIG0):
    for x in xs: h = dig(h, x)
    return h
def main(setup, run, digest):
    n, iters = int(sys.argv[1]), int(sys.argv[2])
    h, ns = DIG0, 0
    for k in range(iters):
        x = setup(n, k)
        t0 = time.monotonic_ns(); r = run(x); ns += time.monotonic_ns() - t0
        h = dig(h, digest(r))
        if k == 0 and iters > 1: ns = 0  # warm-up
    print(n * iters, 0, h, ns)
