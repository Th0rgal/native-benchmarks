#include "../../common/par.h"
#include "io.h"
#include <arm_neon.h>
// Goto-style blocking: packed panels, 6x16 micro-kernel
#define MR 6
#define NR 16
#define KC 256
#define MC 48
static u32 *PB; static u64 K0, KN;
static void kern(u64 kc, const u32 *a, const u32 *b, u32 *c, u64 ldc, u64 mr, u64 nr) {
    uint32x4_t r[MR][4];
#pragma clang loop unroll(full)
    for (int i = 0; i < MR; i++) for (int j = 0; j < 4; j++) r[i][j] = vdupq_n_u32(0);
    for (u64 k = 0; k < kc; k++, a += MR, b += NR) {
        uint32x4_t b0 = vld1q_u32(b), b1 = vld1q_u32(b + 4), b2 = vld1q_u32(b + 8), b3 = vld1q_u32(b + 12);
        uint32x4_t a0 = vld1q_u32(a); uint32x2_t a1 = vld1_u32(a + 4);
#define ROW(i, F, x, l) r[i][0] = F(r[i][0], b0, x, l); r[i][1] = F(r[i][1], b1, x, l); r[i][2] = F(r[i][2], b2, x, l); r[i][3] = F(r[i][3], b3, x, l);
        ROW(0, vmlaq_laneq_u32, a0, 0) ROW(1, vmlaq_laneq_u32, a0, 1) ROW(2, vmlaq_laneq_u32, a0, 2) ROW(3, vmlaq_laneq_u32, a0, 3)
        ROW(4, vmlaq_lane_u32, a1, 0) ROW(5, vmlaq_lane_u32, a1, 1)
    }
    if (mr == MR && nr == NR) { for (int i = 0; i < MR; i++) for (int j = 0; j < 4; j++) vst1q_u32(c + i * ldc + 4 * j, vaddq_u32(vld1q_u32(c + i * ldc + 4 * j), r[i][j])); return; }
    u32 t[MR][NR];
    for (int i = 0; i < MR; i++) for (int j = 0; j < 4; j++) vst1q_u32(t[i] + 4 * j, r[i][j]);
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
