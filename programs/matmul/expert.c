#include "../../common/par.h"
#include "io.h"
#include <arm_neon.h>
// Strassen for the top levels (exact mod 2^32), then Goto-style blocking: packed panels, 6x16 micro-kernel
#define MR 6
#define NR 16
#define KC 256
#define MC 48
#define MAXL 3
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
// classical product, on all threads
static void classic(void) {
    OUT = (u32 *)calloc(N * N, 4); PB = (u32 *)xmalloc((N + NR) * KC * 4); if (!OUT) exit(3);
    for (K0 = 0; K0 < N; K0 += KC) { KN = umin(KC, N - K0); par_for((N + NR - 1) / NR, packb); par_for((N + MC - 1) / MC, rows); }
    free(PB);
}
// Strassen's seven products: signs of the blocks 11, 12, 21, 22 in the A factor, the B factor and the result
static const int8_t SA[7][4] = {{1, 0, 0, 1}, {0, 0, 1, 1}, {1, 0, 0, 0}, {0, 0, 0, 1}, {1, 1, 0, 0}, {-1, 0, 1, 0}, {0, 1, 0, -1}};
static const int8_t SB[7][4] = {{1, 0, 0, 1}, {1, 0, 0, 0}, {0, 1, 0, -1}, {-1, 0, 1, 0}, {0, 0, 0, 1}, {1, 1, 0, 0}, {0, 0, 1, 1}};
static const int8_t SC[7][4] = {{1, 0, 0, 1}, {0, 0, 1, -1}, {0, 1, 0, 1}, {1, 0, 1, 0}, {-1, 1, 0, 0}, {0, 0, 0, 1}, {1, 0, 0, 0}};
typedef struct { int n; u64 off[1 << 2 * MAXL]; u32 sg[1 << 2 * MAXL]; } Terms;
static int LV; static u64 SZ; static _Atomic int LOCK[1 << 2 * MAXL]; static int SEEN[1 << 2 * MAXL];
static Terms terms(const int8_t S[7][4], u64 t) { // over LV levels: offsets into an N x N matrix, signs
    Terms r = {1, {0}, {1}}; u64 h = N;
    for (int l = 0; l < LV; l++, t /= 7) {
        Terms o = {0, {0}, {0}}; h /= 2;
        for (int i = 0; i < r.n; i++) for (u64 q = 0; q < 4; q++) if (S[t % 7][q]) { o.off[o.n] = r.off[i] + (q >> 1) * h * N + (q & 1) * h; o.sg[o.n++] = r.sg[i] * (u32)S[t % 7][q]; }
        r = o;
    }
    return r;
}
static inline void line(u32 *restrict d, const u32 *m, const Terms *t, u64 at, u64 n) { // d = signed sum of the blocks' rows
    const u32 *p = m + t->off[0] + at; u32 s = t->sg[0];
    if (t->n == 1) { for (u64 x = 0; x < n; x++) d[x] = s * p[x]; return; }
    const u32 *q = m + t->off[1] + at; u32 z = t->sg[1]; for (u64 x = 0; x < n; x++) d[x] = s * p[x] + z * q[x];
    for (int i = 2; i < t->n; i += 2) { p = m + t->off[i] + at; s = t->sg[i]; q = m + t->off[i + 1] + at; z = t->sg[i + 1]; for (u64 x = 0; x < n; x++) d[x] += s * p[x] + z * q[x]; }
}
static u32 *WORK[128]; static _Atomic u64 NW; static _Thread_local u32 *mine; static _Thread_local u64 mygen; static u64 GEN;
static void product(u64 t) {
    if (mygen != GEN) { mygen = GEN; mine = WORK[atomic_fetch_add(&NW, 1)] = (u32 *)xmalloc((SZ * SZ + (SZ + NR) * KC + (MC + MR) * KC + SZ + NR) * 4); }
    Terms a = terms(SA, t), b = terms(SB, t), c = terms(SC, t);
    u32 *M = mine, *pb = M + SZ * SZ, *pa = pb + (SZ + NR) * KC, *ln = pa + (MC + MR) * KC;
    memset(M, 0, SZ * SZ * 4); memset(ln, 0, (SZ + NR) * 4);
    for (u64 k0 = 0; k0 < SZ; k0 += KC) {
        u64 kn = umin(KC, SZ - k0);
        for (u64 k = 0; k < kn; k++) { line(ln, B, &b, (k0 + k) * N, SZ); for (u64 j = 0; j < SZ; j += NR) memcpy(pb + j * kn + k * NR, ln + j, NR * 4); }
        for (u64 i0 = 0; i0 < SZ; i0 += MC) {
            u64 m = umin(MC, SZ - i0);
            for (u64 i = 0; i < m; i += MR) for (u64 x = 0; x < MR; x++) {
                u32 *d = pa + i * kn + x;
                if (i + x < m) { line(ln, A, &a, (i0 + i + x) * N + k0, kn); for (u64 k = 0; k < kn; k++) d[k * MR] = ln[k]; } else for (u64 k = 0; k < kn; k++) d[k * MR] = 0;
            }
            for (u64 j = 0; j < SZ; j += NR) for (u64 i = 0; i < m; i += MR)
                kern(kn, pa + i * kn, pb + j * kn, M + (i0 + i) * SZ + j, SZ, umin(MR, m - i), umin(NR, SZ - j));
        }
    }
    u64 left = (1ull << c.n) - 1; // add to the result blocks, whichever is free first
    for (int i = 0; left; i = (i + 1) % c.n) {
        u64 id = (c.off[i] / N / SZ << LV) + c.off[i] % N / SZ;
        if (!(left >> i & 1) || atomic_exchange_explicit(&LOCK[id], 1, memory_order_acquire)) continue;
        u32 *o = OUT + c.off[i], s = c.sg[i];
        if (!SEEN[id]) { SEEN[id] = 1; for (u64 y = 0; y < SZ; y++) for (u64 x = 0; x < SZ; x++) o[y * N + x] = s * M[y * SZ + x]; }
        else for (u64 y = 0; y < SZ; y++) for (u64 x = 0; x < SZ; x++) o[y * N + x] += s * M[y * SZ + x];
        atomic_store_explicit(&LOCK[id], 0, memory_order_release); left &= ~(1ull << i);
    }
}
static void run(void) {
    LV = 0; u64 tasks = 1; SZ = N;
    while (LV < MAXL && SZ % (2 * NR) == 0 && SZ / 2 >= (NT == 1 ? 1024 : 512)) { LV++; SZ /= 2; tasks *= 7; }
    if (!LV || (NT > 1 && tasks < 4 * (u64)NT)) { classic(); return; } // too few products to share out
    OUT = (u32 *)xmalloc(N * N * 4); memset(SEEN, 0, sizeof SEEN); atomic_store(&NW, 0); GEN++;
    par_for(tasks, product);
    for (u64 i = 0; i < NW; i++) free(WORK[i]);
}
