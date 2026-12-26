#include "../../common/par.h"
#include "io.h"
// branch-free binary search, queries interleaved: 32 so that cache misses overlap, 12 when the keys are in L1/L2; the select is forced to a conditional move
#define TQ 1024
static inline u32 bstep(const u32 *keys, u32 b, u32 half, u32 x) {
    u32 nb = b + half, c = keys[nb - 1];
#ifdef __x86_64__
    __asm__("cmpl %2, %1\n\tcmovael %3, %0" : "+r"(nb) : "r"(c), "r"(x), "r"(b) : "cc");
#elif defined(__aarch64__)
    __asm__("cmp %w1, %w2\n\tcsel %w0, %w0, %w3, lo" : "+r"(nb) : "r"(c), "r"(x), "r"(b) : "cc");
#else
    nb = c < x ? nb : b;
#endif
    return nb;
}
static inline __attribute__((always_inline)) u64 groups(u64 q, u64 e, int G, int far) {
    const u32 *restrict keys = KEYS, *restrict qs = QS; u32 *restrict out = OUT;
    for (; q + (u64)G <= e; q += (u64)G) {
        u32 b[32] = {0}, x[32];
        for (int i = 0; i < G; i++) x[i] = qs[q + (u64)i];
        for (u64 n = N; n > 1;) {
            u64 half = n / 2; n -= half;
            for (int i = 0; i < G; i++) { b[i] = bstep(keys, b[i], (u32)half, x[i]); if (far) __builtin_prefetch(keys + b[i] + n / 2 - (n > 1)); }
        }
        for (int i = 0; i < G; i++) out[q + (u64)i] = bstep(keys, b[i], 1, x[i]);
    }
    return q;
}
static void task(u64 t) {
    u64 q = t * TQ, e = umin(q + TQ, Q);
    if (!N) return;
    if (N > 65536) q = groups(q, e, 32, 1);
    q = groups(q, e, 12, 0); groups(q, e, 1, 0);
}
static void run(void) { OUT = (u32 *)xmalloc(Q * 4); par_for((Q + TQ - 1) / TQ, task); }
