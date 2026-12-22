// Harness shared by every C and CUDA program.
// usage: bin <n> <iterations>   prints: <work> <errors> <digest> <kernel_ns>
// Inputs and digests are untimed. run() is the only timed call: it receives the
// input and must leave a freshly produced result, exactly like a pure function.
// The first of several iterations is a warm-up: checked, not timed.
#pragma once
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
typedef uint8_t u8; typedef uint32_t u32; typedef uint64_t u64; typedef int32_t i32; typedef int64_t i64;

static inline u64 mix(u64 x) {
    u64 z = x + 0x9e3779b97f4a7c15ULL;
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}
// i-th pseudo-random word of input number `seed`
static inline u64 rnd(u64 seed, u64 i) { return mix((seed << 40) + i); }
static inline u64 dig(u64 h, u64 v) { return (h ^ v) * 0x100000001b3ULL; }
#define DIG0 0xcbf29ce484222325ULL

static inline u64 now_ns(void) {
    struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t);
    return (u64)t.tv_sec * 1000000000ULL + (u64)t.tv_nsec;
}
static inline void *xmalloc(size_t bytes) {
    void *p = malloc(bytes ? bytes : 1);
    if (!p) { fprintf(stderr, "out of memory\n"); exit(3); }
    return p;
}

static void setup(u64 n, u64 seed);  // build input
static void run(void);               // timed
static u64 digest(void);             // hash the result
static void teardown(void);          // release input and result
static void init_once(u64 n);        // once per process
#ifndef HAVE_INIT
static void init_once(u64 n) { (void)n; }
#endif
static u64 extra_ns;                 // CUDA only: device-only part of run()

int main(int argc, char **argv) {
    if (argc != 3) return 2;
    u64 n = strtoull(argv[1], 0, 10), iters = strtoull(argv[2], 0, 10), h = DIG0, ns = 0;
    init_once(n);
    void (*volatile kernel)(void) = run;  // opaque call: no hoisting or folding across iterations
    for (u64 k = 0; k < iters; k++) {
        setup(n, k);
        u64 t0 = now_ns();
        kernel();
        ns += now_ns() - t0;
        h = dig(h, digest());
        teardown();
        if (k == 0 && iters > 1) ns = extra_ns = 0;
    }
    printf("%llu 0 %llu %llu", (unsigned long long)(n * iters), (unsigned long long)h, (unsigned long long)ns);
    if (extra_ns) printf(" %llu", (unsigned long long)extra_ns);
    printf("\n");
    return 0;
}
