#include "../../common/par.h"
#include "io.h"
#include <arm_neon.h>
// One bit per cell, bit-sliced adders. All 8 generations roll down the board together: generation g+1 of row y needs
// generation g of rows y-1, y, y+1, so only three row sums per generation are live and they stay in L1.
typedef uint64x2_t V;
#define MAJ(x, a, b, c) vbslq_u64(x, c, a) /* majority of a, b, c, where x = a ^ b */
static u64 W, NTASK;
static u64 pack8(const u8 *p) {
    const uint8x16_t m = vreinterpretq_u8_u64(vdupq_n_u64(0x8040201008040201ULL));
    uint8x16_t a = vmulq_u8(vld1q_u8(p), m), b = vmulq_u8(vld1q_u8(p + 16), m), c = vmulq_u8(vld1q_u8(p + 32), m), d = vmulq_u8(vld1q_u8(p + 48), m);
    a = vpaddq_u8(vpaddq_u8(a, b), vpaddq_u8(c, d)); return vgetq_lane_u64(vreinterpretq_u64_u8(vpaddq_u8(a, a)), 0);
}
static void unpack8(u8 *p, u64 v) {
    const uint8x16_t m = vreinterpretq_u8_u64(vdupq_n_u64(0x8040201008040201ULL)), one = vdupq_n_u8(1);
    uint8x16_t x = vreinterpretq_u8_u64(vdupq_n_u64(v)); x = vzip1q_u8(x, x);
    uint16x8_t h = vreinterpretq_u16_u8(x); uint32x4_t l = vreinterpretq_u32_u16(vzip1q_u16(h, h)), g = vreinterpretq_u32_u16(vzip2q_u16(h, h));
    uint8x16_t q[4] = {vreinterpretq_u8_u32(vzip1q_u32(l, l)), vreinterpretq_u8_u32(vzip2q_u32(l, l)), vreinterpretq_u8_u32(vzip1q_u32(g, g)), vreinterpretq_u8_u32(vzip2q_u32(g, g))};
    for (int i = 0; i < 4; i++) vst1q_u8(p + 16 * i, vandq_u8(vtstq_u8(q[i], m), one));
}
// rows have one spare word in front and at least two behind, for the wrap-around
static void wrap(u64 *r) { r[0] = r[W]; r[W + 1] = r[1]; }
static void packrow(u64 y, u64 *r) { for (u64 w = 0; w < W; w++) r[w + 1] = pack8(IN + y * N + 64 * w); wrap(r); }
static inline V next(V s0, V c0, V s1, V c1, V s2, V c2, V mid) { // 9-cell sum is 3, or 4 with a live centre
    V x = veorq_u64(s0, s1), ones = veorq_u64(x, s2), k = MAJ(x, s0, s1, s2);
    V y = veorq_u64(c0, c1), t = veorq_u64(y, c2), m = MAJ(y, c0, c1, c2), d = veorq_u64(t, k); // twos: t + k + 2m
    return vbslq_u64(ones, vbicq_u64(d, m), vbicq_u64(vandq_u64(mid, veorq_u64(m, vandq_u64(t, k))), d));
}
// feed row `in` (sums go to s2, c2) and compute the next generation of the previous row `mid`
static void roll(const u64 *restrict in, const u64 *restrict s0, const u64 *restrict s1, u64 *restrict s2, const u64 *restrict mid, u64 *restrict out) {
    for (u64 x = 0; x < W; x += 2) {
        V m = vld1q_u64(in + x + 1), l = vsliq_n_u64(vshrq_n_u64(vld1q_u64(in + x), 63), m, 1), r = vsriq_n_u64(vshlq_n_u64(vld1q_u64(in + x + 2), 63), m, 1);
        V t = veorq_u64(l, m), s = veorq_u64(t, r), c = MAJ(t, l, m, r);
        vst1q_u64(s2 + 2 * x, s); vst1q_u64(s2 + 2 * x + 2, c);
        vst1q_u64(out + x + 1, next(vld1q_u64(s0 + 2 * x), vld1q_u64(s0 + 2 * x + 2), vld1q_u64(s1 + 2 * x), vld1q_u64(s1 + 2 * x + 2), s, c, vld1q_u64(mid + x + 1)));
    }
}
static u64 *EDGE; // packed rows lo-8 .. lo+7 of every strip, saved before the strips are overwritten
static u64 lo_of(u64 t) { return N * t / NTASK; }
static void edges(u64 t) { for (u64 i = 0; i < 2 * GENS; i++) packrow((lo_of(t) + N - GENS + i) % N, EDGE + (t * 2 * GENS + i) * (W + 4)); }
static void strip(u64 t) {
    u64 lo = lo_of(t), h = lo_of(t + 1) - lo, L = W + 4, U = (t + 1) % NTASK;
    u64 *mem = (u64 *)xmalloc((GENS * 2 * L + GENS * 3 * 2 * L) * 8), *rows = mem, *sums = mem + GENS * 2 * L;
#define RW(g, y) (rows + ((g) * 2 + ((y) & 1)) * L)
#define SM(g, y) (sums + ((g) * 3 + (y) % 3) * 2 * L)
    memset(mem, 0, (GENS * 2 * L + GENS * 3 * 2 * L) * 8);
    for (u64 y = 0; y < h + 2 * GENS; y++) { // y counts from row lo - 8
        u64 *r = RW(0, y);
        if (y < 2 * GENS) memcpy(r, EDGE + (t * 2 * GENS + y) * L, L * 8);
        else if (y >= h) memcpy(r, EDGE + (U * 2 * GENS + y - h) * L, L * 8);
        else packrow(lo + y - GENS, r);
        u64 last[L];
        for (u64 g = 0; g < GENS && y >= 2 * g; g++) { // generation g of row y - g comes in, g + 1 of row y - g - 1 goes out
            u64 k = y - g; u64 *o = g + 1 < GENS ? RW(g + 1, k - 1) : last;
            roll(RW(g, k), SM(g, k + 1), SM(g, k + 2), SM(g, k), RW(g, k + 1), o); wrap(o);
        }
        if (y >= 2 * GENS) { u8 *p = IN + (lo + y - 2 * GENS) * N; for (u64 w = 0; w < W; w++) unpack8(p + 64 * w, last[w + 1]); }
    }
    free(mem);
}
static void tiny(void) { // 64 x 64: one word per row, two rows per vector
    V g[32], s[34], c[34]; u64 r[64];
    for (int y = 0; y < 64; y++) r[y] = pack8(IN + 64 * y);
    for (int y = 0; y < 32; y++) g[y] = vld1q_u64(r + 2 * y);
    for (int i = 0; i < GENS; i++) {
        for (int y = 0; y < 32; y++) {
            V m = g[y], l = vsliq_n_u64(vshrq_n_u64(m, 63), m, 1), h = vsriq_n_u64(vshlq_n_u64(m, 63), m, 1), t = veorq_u64(l, m);
            s[y + 1] = veorq_u64(t, h); c[y + 1] = MAJ(t, l, m, h);
        }
        s[0] = s[32]; s[33] = s[1]; c[0] = c[32]; c[33] = c[1];
        for (int y = 0; y < 32; y++)
            g[y] = next(vextq_u64(s[y], s[y + 1], 1), vextq_u64(c[y], c[y + 1], 1), s[y + 1], c[y + 1], vextq_u64(s[y + 1], s[y + 2], 1), vextq_u64(c[y + 1], c[y + 2], 1), g[y]);
    }
    for (int y = 0; y < 32; y++) vst1q_u64(r + 2 * y, g[y]);
    for (int y = 0; y < 64; y++) unpack8(IN + 64 * y, r[y]);
}
static void run(void) {
    OUT = IN; if (N == 64) { tiny(); return; }
    W = N / 64; if (!W) return;
    NTASK = NT == 1 ? 1 : umin(N / 64, 2 * (u64)NT);
    EDGE = (u64 *)xmalloc(NTASK * 2 * GENS * (W + 4) * 8);
    memset(EDGE, 0, NTASK * 2 * GENS * (W + 4) * 8); // whole vectors also read the spare words
    par_for(NTASK, edges); par_for(NTASK, strip); free(EDGE);
}
