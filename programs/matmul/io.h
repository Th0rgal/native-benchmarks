#include "../../common/common.h"
static u64 N; static u32 *A, *B, *OUT;
static void setup(u64 n, u64 k) {
    N = n; A = (u32 *)xmalloc(n * n * 4); B = (u32 *)xmalloc(n * n * 4); OUT = 0;
    for (u64 i = 0; i < n * n; i++) { A[i] = (u32)rnd(2 * k, i); B[i] = (u32)rnd(2 * k + 1, i); }
}
static u64 digest(void) { u64 h = DIG0; for (u64 i = 0; i < N * N; i++) h = dig(h, OUT[i]); return h; }
static void teardown(void) { free(OUT); free(A); free(B); }
