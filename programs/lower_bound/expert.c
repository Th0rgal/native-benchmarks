#include "../../common/par.h"
#include "io.h"
// branch-free binary search, 16 queries interleaved so cache misses overlap
#define G 16
#define TQ 1024
static void task(u64 t) {
    u64 q = t * TQ, e = umin(q + TQ, Q);
    for (; q < e; q += G) {
        u64 g = umin(G, e - q); u32 b[G] = {0}, x[G] = {0}; memcpy(x, QS + q, g * 4);
        for (u64 n = N; n > 1;) { u64 half = n / 2; n -= half;
            for (int i = 0; i < G; i++) { b[i] += KEYS[b[i] + half - 1] < x[i] ? (u32)half : 0; __builtin_prefetch(KEYS + b[i] + n / 2 - (n > 1)); } }
        for (u64 i = 0; i < g; i++) OUT[q + i] = b[i] + (KEYS[b[i]] < x[i]);
    }
}
static void run(void) { OUT = (u32 *)xmalloc(Q * 4); par_for((Q + TQ - 1) / TQ, task); }
