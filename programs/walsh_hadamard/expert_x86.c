#include "../../common/par.h"
#include "io.h"
#include <immintrin.h>
// Radix-16 butterflies in registers, radix 8 where the stride is a multiple of 4 KiB: the L1 has 12 ways, and 16 such
// rows would evict each other. The levels commute, so the order is free. On one core: the levels above BLK points in
// one pass over memory, then each block of BLK points, which stays in L2. On several: first the high index bits,
// on 16 columns at a time copied to a buffer that fits in L1, then the low bits, row by row.
#define ROW 4096
#define BLK (1u << 17) // 512 KiB: half of L2 (second best: 1 << 16)
#define FAR 1024       // stride from which radix 16 conflicts in L1 (second best: 256)
#define COLS 16
typedef __m512i V;
#define LD(p) _mm512_loadu_si512(p)
#define ST(p, v) _mm512_storeu_si512(p, v)
#define BF(a, b) do { V t_ = a; a = _mm512_add_epi32(t_, b); b = _mm512_sub_epi32(t_, b); } while (0)
static inline __attribute__((always_inline)) void rad(u32 *a, u64 q, int R) { // one vector of R-point transforms, stride q >= 16
    V v[16];
#pragma clang loop unroll(full)
    for (int i = 0; i < R; i++) v[i] = LD(a + (u64)i * q);
#pragma clang loop unroll(full)
    for (int s = R / 2; s; s /= 2)
#pragma clang loop unroll(full)
        for (int i = 0; i < R; i++) if (!(i & s)) BF(v[i], v[i + s]);
#pragma clang loop unroll(full)
    for (int i = 0; i < R; i++) ST(a + (u64)i * q, v[i]);
}
static void high(u32 *a, u64 n, u64 low) { // all levels of stride >= low (low >= 16) of n points
    for (u64 m = n; m >= 2 * low;) {
        u64 k = m / low, R = k >= 16 && m / 16 < FAR ? 16 : k >= 8 ? 8 : k >= 4 ? 4 : 2, q = m / R;
        for (u64 b = 0; b < n; b += m) for (u64 i = 0; i < q; i += 16)
            switch (R) { case 16: rad(a + b + i, q, 16); break; case 8: rad(a + b + i, q, 8); break; case 4: rad(a + b + i, q, 4); break; default: rad(a + b + i, q, 2); }
        m = q;
    }
}
// one level inside a vector: x has the two halves of every pair swapped, M marks the second halves
#define IN1(v, x, M) do { V x_ = x; v = _mm512_mask_sub_epi32(_mm512_add_epi32(v, x_), M, x_, v); } while (0)
static void small(u32 *a, u64 n) {
    if (n < 16) {
        for (u64 h = 1; h < n; h *= 2) for (u64 b = 0; b < n; b += 2 * h) for (u64 i = b; i < b + h; i++) { u32 x = a[i], y = a[i + h]; a[i] = x + y; a[i + h] = x - y; }
        return;
    }
    high(a, n, 16);
    for (u64 b = 0; b < n; b += 16) {
        V v = LD(a + b);
        IN1(v, _mm512_shuffle_epi32(v, 0xb1), 0xaaaa); IN1(v, _mm512_shuffle_epi32(v, 0x4e), 0xcccc);
        IN1(v, _mm512_shuffle_i64x2(v, v, 0xb1), 0xf0f0); IN1(v, _mm512_shuffle_i64x2(v, v, 0x4e), 0xff00);
        ST(a + b, v);
    }
}
static void columns(u32 *a, u64 rows, u64 w, u64 lo, u64 hi) {
    u32 t[256 * COLS] __attribute__((aligned(64)));
    for (u64 c = lo; c < hi; c += COLS) {
        for (u64 r = 0; r < rows; r++) { if (r + 8 < rows) __builtin_prefetch(a + (r + 8) * w + c, 1); memcpy(t + r * COLS, a + r * w + c, COLS * 4); }
        high(t, rows * COLS, COLS);
        for (u64 r = 0; r < rows; r++) memcpy(a + r * w + c, t + r * COLS, COLS * 4);
    }
}
static u64 rows_of(u64 n) { return umin(256, n / ROW); }
static void wht(u32 *a, u64 n) {
    if (n <= ROW) { small(a, n); return; }
    u64 r = rows_of(n), w = n / r; columns(a, r, w, 0, w);
    for (u64 i = 0; i < r; i++) wht(a + i * w, w);
}
static void wht1(u32 *a, u64 n) { // one core
    if (n <= BLK) { small(a, n); return; }
    high(a, n, BLK);
    for (u64 b = 0; b < n; b += BLK) small(a + b, BLK);
}
#define CT 64
static void top(u64 t) { u64 r = rows_of(N), w = N / r; columns(IN, r, w, w / CT * t, w / CT * (t + 1)); }
static void leaf(u64 t) { u64 r = rows_of(N), w = N / r, k = r / umin(r, 64); for (u64 i = t * k; i < (t + 1) * k; i++) wht(IN + i * w, w); }
static void run(void) {
    if (NT > 1 && N >= 65536) { par_for(CT, top); par_for(umin(rows_of(N), 64), leaf); }
    else wht1(IN, N);
    OUT = IN;
}
