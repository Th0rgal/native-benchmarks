#include "../../common/par.h"
#include "io.h"
#include <immintrin.h>
// Goto-style blocking as in expert.c: packed panels, 12x32 AVX-512 micro-kernel
#define MR 12
#define NR 32
#define KC 256
#define MC 96
static u32 *PB; static u64 K0, KN;
static void kern(u64 kc, const u32 *a, const u32 *b, u32 *c, u64 ldc, u64 mr, u64 nr) {
    __m512i r[MR][2];
#pragma clang loop unroll(full)
    for (int i = 0; i < MR; i++) r[i][0] = r[i][1] = _mm512_setzero_si512();
    for (u64 k = 0; k < kc; k++, a += MR, b += NR) {
        __m512i b0 = _mm512_loadu_si512(b), b1 = _mm512_loadu_si512(b + 16);
#pragma clang loop unroll(full)
        for (int i = 0; i < MR; i++) {
            __m512i x = _mm512_set1_epi32((int)a[i]);
            r[i][0] = _mm512_add_epi32(r[i][0], _mm512_mullo_epi32(b0, x)); r[i][1] = _mm512_add_epi32(r[i][1], _mm512_mullo_epi32(b1, x));
        }
    }
    if (mr == MR && nr == NR) { for (int i = 0; i < MR; i++) for (int j = 0; j < 2; j++) _mm512_storeu_si512(c + i * ldc + 16 * j, _mm512_add_epi32(_mm512_loadu_si512(c + i * ldc + 16 * j), r[i][j])); return; }
    u32 t[MR][NR];
    for (int i = 0; i < MR; i++) for (int j = 0; j < 2; j++) _mm512_storeu_si512(t[i] + 16 * j, r[i][j]);
    for (u64 i = 0; i < mr; i++) for (u64 j = 0; j < nr; j++) c[i * ldc + j] += t[i][j];
}
static void packb(u64 p) {
    u64 j = p * NR, w = umin(NR, N - j); u32 *d = PB + p * NR * KC;
    for (u64 k = 0; k < KN; k++, d += NR) { const u32 *s = B + (K0 + k) * N + j; for (u64 x = 0; x < NR; x++) d[x] = x < w ? s[x] : 0; }
}
static void rows(u64 t) {
    u32 pa[MC * KC]; u64 i0 = t * MC, m = umin(MC, N - i0);
    for (u64 i = 0; i < m; i += MR) { u32 *d = pa + i * KN; for (u64 k = 0; k < KN; k++) for (u64 x = 0; x < MR; x++) *d++ = i + x < m ? A[(i0 + i + x) * N + K0 + k] : 0; }
    for (u64 j = 0; j < N; j += NR) for (u64 i = 0; i < m; i += MR)
        kern(KN, pa + i * KN, PB + j * KC, OUT + (i0 + i) * N + j, N, umin(MR, m - i), umin(NR, N - j));
}
static void run(void) {
    OUT = (u32 *)calloc(N * N, 4); PB = (u32 *)xmalloc((N + NR) * KC * 4); if (!OUT) exit(3);
    for (K0 = 0; K0 < N; K0 += KC) { KN = umin(KC, N - K0); par_for((N + NR - 1) / NR, packb); par_for((N + MC - 1) / MC, rows); }
    free(PB);
}
