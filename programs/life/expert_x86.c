#include "../../common/par.h"
#include "io.h"
#include <immintrin.h>
// One bit per cell, bit-sliced adders. All 8 generations roll down the board together: generation g+1 of row y needs
// generation g of rows y-1, y, y+1, so only three row sums per generation are live and they stay in L1.
typedef __m512i V;
#define LOG(a, b, c, f) _mm512_ternarylogic_epi64(a, b, c, f)
#define XOR3(a, b, c) LOG(a, b, c, 0x96)
#define MAJ(a, b, c) LOG(a, b, c, 0xe8)
static u64 W, NTASK;
static u64 pack8(const u8 *p) { return _mm512_test_epi8_mask(_mm512_loadu_si512(p), _mm512_set1_epi8(1)); }
static void unpack8(u8 *p, u64 v) { _mm512_storeu_si512(p, _mm512_maskz_set1_epi8(v, 1)); }
// rows have one spare word in front and spare words behind, for the wrap-around and whole vectors
static void wrap(u64 *r) { r[0] = r[W]; r[W + 1] = r[1]; }
static void packrow(u64 y, u64 *r) { for (u64 w = 0; w < W; w++) r[w + 1] = pack8(IN + y * N + 64 * w); wrap(r); }
static inline V next(V s0, V c0, V s1, V c1, V s2, V c2, V mid) { // 9-cell sum is 3, or 4 with a live centre
    V ones = XOR3(s0, s1, s2), k = MAJ(s0, s1, s2), t = XOR3(c0, c1, c2), m = MAJ(c0, c1, c2); // twos: t + k + 2m
    return LOG(ones, LOG(m, t, k, 0x06), _mm512_and_si512(LOG(m, t, k, 0x18), mid), 0xca);     // one two, or exactly two
}
// feed row `in` (sums go to s2, c2) and compute the next generation of the previous row `mid`
static void roll(const u64 *restrict in, const u64 *restrict s0, const u64 *restrict s1, u64 *restrict s2, const u64 *restrict mid, u64 *restrict out) {
    for (u64 x = 0; x < W; x += 8) {
        V m = _mm512_loadu_si512(in + x + 1), l = _mm512_shldi_epi64(m, _mm512_loadu_si512(in + x), 1), r = _mm512_shrdi_epi64(m, _mm512_loadu_si512(in + x + 2), 1);
        V s = XOR3(l, m, r), c = MAJ(l, m, r);
        _mm512_storeu_si512(s2 + 2 * x, s); _mm512_storeu_si512(s2 + 2 * x + 8, c);
        _mm512_storeu_si512(out + x + 1, next(_mm512_loadu_si512(s0 + 2 * x), _mm512_loadu_si512(s0 + 2 * x + 8), _mm512_loadu_si512(s1 + 2 * x), _mm512_loadu_si512(s1 + 2 * x + 8), s, c, _mm512_loadu_si512(mid + x + 1)));
    }
}
static u64 *EDGE; // packed rows lo-8 .. lo+7 of every strip, saved before the strips are overwritten
static u64 lo_of(u64 t) { return N * t / NTASK; }
static void edges(u64 t) { for (u64 i = 0; i < 2 * GENS; i++) packrow((lo_of(t) + N - GENS + i) % N, EDGE + (t * 2 * GENS + i) * (W + 16)); }
static void strip(u64 t) {
    u64 lo = lo_of(t), h = lo_of(t + 1) - lo, L = W + 16, U = (t + 1) % NTASK;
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
static void tiny(void) { // 64 x 64: one word per row, eight rows per vector
    V g[8], s[10], c[10]; u64 r[64];
    for (int y = 0; y < 64; y++) r[y] = pack8(IN + 64 * y);
    for (int y = 0; y < 8; y++) g[y] = _mm512_loadu_si512(r + 8 * y);
#define UP(v) _mm512_alignr_epi64(v[y + 1], v[y], 7)
#define DN(v) _mm512_alignr_epi64(v[y + 2], v[y + 1], 1)
    for (int i = 0; i < GENS; i++) {
        for (int y = 0; y < 8; y++) { V m = g[y], l = _mm512_rol_epi64(m, 1), h = _mm512_ror_epi64(m, 1); s[y + 1] = XOR3(l, m, h); c[y + 1] = MAJ(l, m, h); }
        s[0] = s[8]; s[9] = s[1]; c[0] = c[8]; c[9] = c[1];
        for (int y = 0; y < 8; y++) g[y] = next(UP(s), UP(c), s[y + 1], c[y + 1], DN(s), DN(c), g[y]);
    }
    for (int y = 0; y < 8; y++) _mm512_storeu_si512(r + 8 * y, g[y]);
    for (int y = 0; y < 64; y++) unpack8(IN + 64 * y, r[y]);
}
static void run(void) {
    OUT = IN; if (N == 64) { tiny(); return; }
    W = N / 64; if (!W) return;
    NTASK = NT == 1 ? 1 : umin(N / 64, 2 * (u64)NT);
    EDGE = (u64 *)xmalloc(NTASK * 2 * GENS * (W + 16) * 8);
    memset(EDGE, 0, NTASK * 2 * GENS * (W + 16) * 8); // whole vectors also read the spare words
    par_for(NTASK, edges); par_for(NTASK, strip); free(EDGE);
}
