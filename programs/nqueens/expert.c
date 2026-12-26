#include "../../common/par.h"
#include "io.h"
// Bitmask search over the free columns; the last row is counted without a call. Only one half of the mirror images is searched.
static u64 go(u32 rem, u32 l, u32 r) {
    if (!(rem & (rem - 1))) return (rem & ~(l | r)) != 0;
    u64 acc = 0;
    for (u32 f = rem & ~(l | r); f; f &= f - 1) {
        u32 b = f & -f, nr = rem ^ b, nl = (l | b) << 1, rr = (r | b) >> 1;
        acc += !(nr & (nr - 1)) ? ((nr & ~(nl | rr)) != 0) : go(nr, nl, rr);
    }
    return acc;
}
typedef struct { u32 rem, l, r; } Job;
static Job jobs[16384]; static u64 part[16384], njobs; // enough for three rows at N = 32
static void task(u64 t) { Job x = jobs[t]; part[t] = 2 * (x.rem ? go(x.rem, x.l, x.r) : 1); }
static void run(void) {
    if (N > 32) { fprintf(stderr, "n-queens: N must be at most 32\n"); exit(2); } // columns are bits of a u32
    if (N < 2) { OUT = 1; return; } // naive.c returns 1 for N=0 and N=1
    u32 n = (u32)N, all = ~0u >> (32 - n), mid = n >> 1; njobs = 0;
    for (u32 i = 0; i < (n + 1) / 2; i++) {
        u32 jlim = (n & 1) && i == mid ? mid : n, a = 1u << i;
        for (u32 j = 0; j < jlim; j++) {
            u32 b = 1u << j; if ((a | a << 1 | a >> 1) & b) continue;
            u32 rem = all ^ (a | b), l = (a << 1 | b) << 1, r = (a >> 1 | b) >> 1;
            if (NT > 1 && n >= 12) {
                for (u32 f = rem & ~(l | r); f; f &= f - 1) {
                    u32 c = f & -f; jobs[njobs++] = (Job){rem ^ c, (l | c) << 1, (r | c) >> 1};
                }
            } else jobs[njobs++] = (Job){rem, l, r};
        }
    }
    par_for(njobs, task);
    u64 acc = 0; for (u64 t = 0; t < njobs; t++) acc += part[t];
    OUT = acc;
}
