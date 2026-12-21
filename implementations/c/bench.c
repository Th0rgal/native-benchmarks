#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

static uint64_t splitmix64(uint64_t x) {
    uint64_t z = x + 0x9e3779b97f4a7c15ULL;
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}

static uint64_t bench_sum_squares(uint64_t n) {
    uint64_t acc = 0;
    for (uint64_t i = 0; i < n; i++) {
        acc += i * i;
    }
    return acc;
}

static uint64_t bench_mixsum(uint64_t n) {
    uint64_t acc = 0;
    for (uint64_t i = 0; i < n; i++) {
        acc += splitmix64(i);
    }
    return acc;
}

static uint64_t bench_adler32(uint64_t n) {
    uint32_t s1 = 1;
    uint32_t s2 = 0;
    const uint32_t MOD_ADLER = 65521;
    uint64_t i = 0;
    while (i < n) {
        uint64_t chunk = n - i;
        if (chunk > 5552) chunk = 5552;
        for (uint64_t j = 0; j < chunk; j++) {
            uint32_t b = (uint32_t)(((i + j) * 131 + 17) & 0xFF);
            s1 += b;
            s2 += s1;
        }
        s1 %= MOD_ADLER;
        s2 %= MOD_ADLER;
        i += chunk;
    }
    return ((uint64_t)s2 << 16) | (uint64_t)s1;
}

int main(int argc, char **argv) {
    if (argc < 3) return 1;
    int mode = atoi(argv[1]);
    uint64_t n = strtoull(argv[2], NULL, 10);
    uint64_t digest = 0;
    if (mode == 1) digest = bench_sum_squares(n);
    else if (mode == 2) digest = bench_mixsum(n);
    else if (mode == 3) digest = bench_adler32(n);
    else return 2;
    printf("%llu 0 %llu\n", (unsigned long long)n, (unsigned long long)digest);
    return 0;
}
