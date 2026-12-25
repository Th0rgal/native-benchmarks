// Times a fixed loop on each given CPU at the same moment. usage: probe <cpu>...   prints: <ns of the slowest>
// The loop keeps the integer units of a core busy, so another thread on the same core slows it.
#define _GNU_SOURCE
#include <pthread.h>
#include <sched.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
static pthread_barrier_t start;
static uint64_t now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1000000000ull + t.tv_nsec; }
static uint64_t loop(void) {
    uint64_t a = 1, b = 2, c = 3, d = 4, e = 5, f = 6, t0 = now();
    for (int i = 0; i < 400000; i++) {
        a += b ^ i; b += c ^ i; c += d ^ i; d += e ^ i; e += f ^ i; f += a ^ i;
        __asm__ volatile("" : "+r"(a), "+r"(b), "+r"(c), "+r"(d), "+r"(e), "+r"(f));
    }
    return now() - t0;
}
static void *run(void *cpu) {
    cpu_set_t s; CPU_ZERO(&s); CPU_SET((int)(intptr_t)cpu, &s);
    if (sched_setaffinity(0, sizeof s, &s)) { perror("probe: affinity"); exit(1); }
    pthread_barrier_wait(&start);
    loop();  // warm-up
    uint64_t best = UINT64_MAX;
    for (int k = 0; k < 3; k++) { uint64_t t = loop(); if (t < best) best = t; }
    return (void *)(uintptr_t)best;
}
int main(int argc, char **argv) {
    if (argc < 2) return 2;
    int n = argc - 1; pthread_t th[n]; uint64_t worst = 0;
    pthread_barrier_init(&start, 0, n);
    for (int i = 0; i < n; i++) if (pthread_create(&th[i], 0, run, (void *)(intptr_t)atoi(argv[i + 1]))) return 1;
    for (int i = 0; i < n; i++) { void *t; pthread_join(th[i], &t); if ((uint64_t)(uintptr_t)t > worst) worst = (uint64_t)(uintptr_t)t; }
    printf("%llu\n", (unsigned long long)worst);
}
