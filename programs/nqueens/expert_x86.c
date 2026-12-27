#include "../../common/par.h"
#include "io.h"
// Bitmask search over the free columns. Only one half of the mirror images is searched.
// Near the end which columns work is hard to predict: from N = 11 on the last three rows try every order without branches.
// two rows, rem = {x, y}: each order works if the first is free and does not attack the second
static inline u64 two(u32 rem, u32 l, u32 r) {
    u32 x = rem & -rem, y = rem ^ x, a = rem & ~(l | r);
    return (u64)(((a & x) != 0) & ((y & ((l | x) << 1 | (r | x) >> 1)) == 0)) + (u64)(((a & y) != 0) & ((x & ((l | y) << 1 | (r | y) >> 1)) == 0));
}
static inline u64 three(u32 rem, u32 l, u32 r) {
    u32 a = rem & ~(l | r), x = rem; u64 acc = 0;
    for (int i = 0; i < 3; i++) { u32 b = x & -x; x ^= b; u64 t = two(rem ^ b, (l | b) << 1, (r | b) >> 1); acc += (a & b) ? t : 0; }
    return acc;
}
static u64 go(u32 rem, u32 l, u32 r) {
    int k = __builtin_popcount(rem);
    if (k <= 3) return k == 3 ? three(rem, l, r) : k == 2 ? two(rem, l, r) : (rem & ~(l | r)) != 0;
    u64 acc = 0;
    for (u32 f = rem & ~(l | r); f; f &= f - 1) {
        u32 b = f & -f, nr = rem ^ b, nl = (l | b) << 1, rr = (r | b) >> 1;
        acc += k == 4 ? three(nr, nl, rr) : go(nr, nl, rr);
    }
    return acc;
}
// One row at a time: faster for small boards, whose few branches the CPU learns.
static u64 plain(u32 rem, u32 l, u32 r) {
    if (!(rem & (rem - 1))) return (rem & ~(l | r)) != 0;
    u64 acc = 0;
    for (u32 f = rem & ~(l | r); f; f &= f - 1) {
        u32 b = f & -f, nr = rem ^ b, nl = (l | b) << 1, rr = (r | b) >> 1;
        acc += !(nr & (nr - 1)) ? ((nr & ~(nl | rr)) != 0) : plain(nr, nl, rr);
    }
    return acc;
}
typedef struct { u32 rem, l, r; } Job;
static Job jobs[16384]; static u64 part[16384], njobs; // enough for three rows at N = 32
static void task(u64 t) { Job x = jobs[t]; part[t] = 2 * (!x.rem ? 1 : N < 11 ? plain(x.rem, x.l, x.r) : go(x.rem, x.l, x.r)); }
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
