// Persistent thread pool, one thread per allowed CPU. THREADS env var (default 1). Include before io.h.
#pragma once
#define _GNU_SOURCE
#define HAVE_INIT
#include <pthread.h>
#include <sched.h>
#include <stdatomic.h>
#include "common.h"
#define MAXT 64
#ifdef __x86_64__
#define RELAX() __builtin_ia32_pause()
#else
#define RELAX() __asm__ volatile("isb")
#endif
static int NT = 1;
static void (*par_fn)(u64);
static u64 par_tasks;
static _Atomic u64 par_next, par_gen;
static _Atomic int par_left;
static void par_drain(void) { u64 i; while ((i = atomic_fetch_add(&par_next, 1)) < par_tasks) par_fn(i); }
static cpu_set_t par_cpus;
static void par_pin(int k) {  // k-th CPU of the process affinity mask
    for (int c = 0; c < CPU_SETSIZE; c++)
        if (CPU_ISSET(c, &par_cpus) && k-- == 0) { cpu_set_t s; CPU_ZERO(&s); CPU_SET(c, &s); pthread_setaffinity_np(pthread_self(), sizeof s, &s); return; }
}
static void *par_worker(void *arg) {
    u64 seen = 0; par_pin((int)(intptr_t)arg); atomic_fetch_sub(&par_left, 1);
    for (;;) {
        for (int s = 0; atomic_load_explicit(&par_gen, memory_order_acquire) == seen; s++)
            if (s > 4000) sched_yield(); else RELAX();
        seen++;
        par_drain();
        atomic_fetch_sub(&par_left, 1);
    }
    return 0;
}
// run fn(0..tasks-1), dynamically scheduled, returns when all are done
static void par_for(u64 tasks, void (*fn)(u64)) {
    if (NT == 1 || tasks <= 1) { for (u64 i = 0; i < tasks; i++) fn(i); return; }
    par_fn = fn; par_tasks = tasks; atomic_store(&par_next, 0); atomic_store(&par_left, NT - 1);
    atomic_fetch_add_explicit(&par_gen, 1, memory_order_release);
    par_drain();
    while (atomic_load(&par_left)) RELAX();
}
static void init_once(u64 n) {
    (void)n;
    const char *s = getenv("THREADS"); NT = s ? atoi(s) : 1;
    if (NT < 1 || NT > MAXT) { fprintf(stderr, "bad THREADS\n"); exit(2); }
    sched_getaffinity(0, sizeof par_cpus, &par_cpus);
    if (CPU_COUNT(&par_cpus) < NT) { fprintf(stderr, "fewer CPUs than THREADS\n"); exit(2); }
    atomic_store(&par_left, NT - 1);
    if (NT > 1) par_pin(0);
    for (int i = 1; i < NT; i++) { pthread_t t; if (pthread_create(&t, 0, par_worker, (void *)(intptr_t)i)) exit(3); }
    while (atomic_load(&par_left)) sched_yield();
}
static inline u64 umin(u64 a, u64 b) { return a < b ? a : b; }
