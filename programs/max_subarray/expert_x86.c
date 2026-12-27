#include "../../common/par.h"
#include "io.h"
#include <immintrin.h>
// Same method as expert.c: 32 contiguous segments advance together, one per lane of two AVX-512 vectors. Uses |x| <= 1000.
typedef struct { i64 sum, pre, suf, best; } S;
#define SEG 1008 // keeps the 32 streams off 4 KiB strides, where they compete for the same cache sets
#define W 32
#define CH (W * SEG)
static inline i64 mx(i64 a, i64 b) { return a > b ? a : b; }
static inline S join(S a, S b) { return (S){a.sum + b.sum, mx(a.pre, a.sum + b.pre), mx(b.suf, b.sum + a.suf), mx(mx(a.best, b.best), a.suf + b.pre)}; }
static S scalar(const i32 *p, u64 n) {
    S s = {0, 0, 0, 0};
    for (u64 i = 0; i < n; i++) { s.sum += p[i]; s.pre = mx(s.pre, s.sum); s.suf = mx(0, s.suf + p[i]); s.best = mx(s.best, s.suf); }
    return s;
}
// four elements of segments 0, 4, 8 and 12 after q
static inline __m512i four(const i32 *q, u64 seg) {
    __m512i r = _mm512_castsi128_si512(_mm_loadu_si128((const __m128i *)q));
    r = _mm512_inserti32x4(r, _mm_loadu_si128((const __m128i *)(q + 4 * seg)), 1);
    r = _mm512_inserti32x4(r, _mm_loadu_si128((const __m128i *)(q + 8 * seg)), 2);
    return _mm512_inserti32x4(r, _mm_loadu_si128((const __m128i *)(q + 12 * seg)), 3);
}
static inline __attribute__((always_inline)) S chunkg(const i32 *p, u64 seg, int G) {  // 16 * G * seg elements, seg a multiple of 4
    const __m512i z = _mm512_setzero_si512(); __m512i su[2] = {z, z}, pr[2] = {z, z}, sf[2] = {z, z}, be[2] = {z, z};
    for (u64 i = 0; i < seg; i += 4)
        for (int g = 0; g < G; g++) {
            const i32 *q = p + (u64)g * 16 * seg + i;
            __m512i a = four(q, seg), b = four(q + seg, seg), c = four(q + 2 * seg, seg), d = four(q + 3 * seg, seg);
            __m512i ab0 = _mm512_unpacklo_epi32(a, b), ab1 = _mm512_unpackhi_epi32(a, b), cd0 = _mm512_unpacklo_epi32(c, d), cd1 = _mm512_unpackhi_epi32(c, d);
            __m512i v[4] = {_mm512_unpacklo_epi64(ab0, cd0), _mm512_unpackhi_epi64(ab0, cd0), _mm512_unpacklo_epi64(ab1, cd1), _mm512_unpackhi_epi64(ab1, cd1)};
            for (int t = 0; t < 4; t++) {
                su[g] = _mm512_add_epi32(su[g], v[t]); pr[g] = _mm512_max_epi32(pr[g], su[g]);
                sf[g] = _mm512_max_epi32(z, _mm512_add_epi32(sf[g], v[t])); be[g] = _mm512_max_epi32(be[g], sf[g]);
            }
        }
    i32 u[4][W];
    for (int g = 0; g < G; g++) { _mm512_storeu_si512(u[0] + 16 * g, su[g]); _mm512_storeu_si512(u[1] + 16 * g, pr[g]); _mm512_storeu_si512(u[2] + 16 * g, sf[g]); _mm512_storeu_si512(u[3] + 16 * g, be[g]); }
    S s[W];  // joined as a tree: the joins of one level are independent of each other
    for (int l = 0; l < 16 * G; l++) s[l] = (S){u[0][l], u[1][l], u[2][l], u[3][l]};
    for (int w = 16 * G; w > 1; w /= 2) for (int l = 0; l < w / 2; l++) s[l] = join(s[2 * l], s[2 * l + 1]);
    return s[0];
}
static S chunk(const i32 *p, u64 seg) { return chunkg(p, seg, 2); }
static S part[256]; static u64 TASKS;
static void task(u64 t) {
    u64 c = N / CH, lo = c * t / TASKS, hi = c * (t + 1) / TASKS; S s = {0, 0, 0, 0};
    for (u64 i = lo; i < hi; i++) s = join(s, chunk(IN + i * CH, SEG));
    part[t] = s;
}
static void run(void) {
    TASKS = NT == 1 ? 1 : 8 * (u64)NT; if (TASKS > 256) TASKS = 256;
    par_for(TASKS, task);
    S s = {0, 0, 0, 0};
    for (u64 t = 0; t < TASKS; t++) s = join(s, part[t]);
    const i32 *p = IN + N / CH * CH; u64 r = N % CH, seg = r / (4 * W) * 4;
    if (seg) { s = join(s, chunk(p, seg)); p += W * seg; r -= W * seg; }
    if ((seg = r / 64 * 4)) { s = join(s, chunkg(p, seg, 1)); p += 16 * seg; r -= 16 * seg; }  // most of the last < 4 * W too
    OUT = join(s, scalar(p, r)).best;
}
