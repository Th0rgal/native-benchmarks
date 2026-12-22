import sys

MASK64 = 0xFFFFFFFFFFFFFFFF

def splitmix64(x: int) -> int:
    z = (x + 0x9e3779b97f4a7c15) & MASK64
    z = ((z ^ (z >> 30)) * 0xbf58476d1ce4e5b9) & MASK64
    z = ((z ^ (z >> 27)) * 0x94d049bb133111eb) & MASK64
    return z ^ (z >> 31)

def bench_sum_squares(n: int) -> int:
    acc = 0
    for i in range(n):
        acc = (acc + (i * i)) & MASK64
    return acc

def bench_mixsum(n: int) -> int:
    acc = 0
    for i in range(n):
        acc = (acc + splitmix64(i)) & MASK64
    return acc

def bench_adler32(n: int) -> int:
    s1 = 1
    s2 = 0
    mod_adler = 65521
    i = 0
    while i < n:
        chunk = min(5552, n - i)
        for j in range(chunk):
            b = ((i + j) * 131 + 17) & 0xFF
            s1 += b
            s2 += s1
        s1 %= mod_adler
        s2 %= mod_adler
        i += chunk
    return ((s2 & 0xFFFF) << 16) | (s1 & 0xFFFF)

def main():
    mode = int(sys.argv[1])
    n = int(sys.argv[2])
    if mode == 1:
        digest = bench_sum_squares(n)
    elif mode == 2:
        digest = bench_mixsum(n)
    elif mode == 3:
        digest = bench_adler32(n)
    else:
        sys.exit(2)
    print(f"{n} 0 {digest}")

if __name__ == "__main__":
    main()
