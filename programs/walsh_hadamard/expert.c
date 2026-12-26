#include "../../common/par.h"
#include "io.h"
#include <arm_neon.h>
// Radix-16 butterflies in registers. Above 4096 points: first the high index bits, on 16 columns at a time
// copied to a buffer that fits in L1, then the low bits, row by row. The levels commute, so the order is free.
#define ROW 4096
#define COLS 16
typedef uint32x4_t V;
#define BF(a, b) do { V t_ = a; a = vaddq_u32(t_, b); b = vsubq_u32(t_, b); } while (0)
static inline void r16(u32 *a, u64 q) { // one vector of 16-point transforms, stride q >= 4
    V v[16];
#pragma clang loop unroll(full)
    for (int i = 0; i < 16; i++) v[i] = vld1q_u32(a + (u64)i * q);
#pragma clang loop unroll(full)
    for (int s = 8; s; s /= 2)
#pragma clang loop unroll(full)
        for (int i = 0; i < 16; i++) if (!(i & s)) BF(v[i], v[i + s]);
#pragma clang loop unroll(full)
    for (int i = 0; i < 16; i++) vst1q_u32(a + (u64)i * q, v[i]);
}
static inline void r4(u32 *a, u64 q) {
    V x = vld1q_u32(a), y = vld1q_u32(a + q), z = vld1q_u32(a + 2 * q), w = vld1q_u32(a + 3 * q);
    BF(x, y); BF(z, w); BF(x, z); BF(y, w);
    vst1q_u32(a, x); vst1q_u32(a + q, y); vst1q_u32(a + 2 * q, z); vst1q_u32(a + 3 * q, w);
}
static inline void r2(u32 *a, u64 q) { V x = vld1q_u32(a), y = vld1q_u32(a + q); BF(x, y); vst1q_u32(a, x); vst1q_u32(a + q, y); }
static void high(u32 *a, u64 n, u64 low) { // all levels of stride >= low (low >= 4) of n points
    u64 m = n;
    while (m >= 16 * low) { u64 q = m / 16; for (u64 b = 0; b < n; b += m) for (u64 i = 0; i < q; i += 4) r16(a + b + i, q); m = q; }
    if (m >= 4 * low) { u64 q = m / 4; for (u64 b = 0; b < n; b += m) for (u64 i = 0; i < q; i += 4) r4(a + b + i, q); m = q; }
    if (m >= 2 * low) { u64 q = m / 2; for (u64 b = 0; b < n; b += m) for (u64 i = 0; i < q; i += 4) r2(a + b + i, q); }
}
static inline void pair(V *a, V *b) { // 4-point transform inside each of two vectors
    V p = vtrn1q_u32(*a, *b), q = vtrn2q_u32(*a, *b), s = vaddq_u32(p, q), d = vsubq_u32(p, q);
    V u = vreinterpretq_u32_u64(vtrn1q_u64(vreinterpretq_u64_u32(s), vreinterpretq_u64_u32(d)));
    V v = vreinterpretq_u32_u64(vtrn2q_u64(vreinterpretq_u64_u32(s), vreinterpretq_u64_u32(d)));
    p = vaddq_u32(u, v); q = vsubq_u32(u, v); *a = vuzp1q_u32(p, q); *b = vuzp2q_u32(p, q);
}
static void small(u32 *a, u64 n) {
    if (n < 16) {
        for (u64 h = 1; h < n; h *= 2) for (u64 b = 0; b < n; b += 2 * h) for (u64 i = b; i < b + h; i++) { u32 x = a[i], y = a[i + h]; a[i] = x + y; a[i + h] = x - y; }
        return;
    }
    high(a, n, 16);
    for (u64 b = 0; b < n; b += 16) {
        V x = vld1q_u32(a + b), y = vld1q_u32(a + b + 4), z = vld1q_u32(a + b + 8), w = vld1q_u32(a + b + 12);
        BF(x, y); BF(z, w); BF(x, z); BF(y, w); pair(&x, &y); pair(&z, &w);
        vst1q_u32(a + b, x); vst1q_u32(a + b + 4, y); vst1q_u32(a + b + 8, z); vst1q_u32(a + b + 12, w);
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
#define CT 64
static void top(u64 t) { u64 r = rows_of(N), w = N / r; columns(IN, r, w, w / CT * t, w / CT * (t + 1)); }
static void leaf(u64 t) { u64 r = rows_of(N), w = N / r, k = r / umin(r, 64); for (u64 i = t * k; i < (t + 1) * k; i++) wht(IN + i * w, w); }
static void run(void) {
    if (NT > 1 && N >= 65536) { par_for(CT, top); par_for(umin(rows_of(N), 64), leaf); }
    else wht(IN, N);
    OUT = IN;
}
