#include "../../common/common.h"
// N x N torus, one byte per cell, GENS generations
#define GENS 8
static u64 N; static u8 *IN, *OUT;
static void setup(u64 n, u64 k) {
    N = n; IN = (u8 *)xmalloc(n * n); OUT = 0;
    for (u64 i = 0; i < n * n; i++) IN[i] = (u8)(rnd(k, i) & 1);
}
static u64 digest(void) { u64 h = DIG0; for (u64 i = 0; i < N * N; i++) h = dig(h, OUT[i]); return h; }
static void teardown(void) { if (OUT != IN) free(OUT); free(IN); }
