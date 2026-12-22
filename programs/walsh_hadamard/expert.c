#include "../../common/par.h"
#include "io.h"
// in-place radix-4 butterflies, recursing until a block fits in L1
static void r4(u32 *a, u64 q, u64 lo, u64 hi) {
    u32 *restrict p0 = a, *restrict p1 = a + q, *restrict p2 = a + 2 * q, *restrict p3 = a + 3 * q;
    for (u64 i = lo; i < hi; i++) {
        u32 x = p0[i] + p1[i], y = p0[i] - p1[i], z = p2[i] + p3[i], w = p2[i] - p3[i];
        p0[i] = x + z; p1[i] = y + w; p2[i] = x - z; p3[i] = y - w;
    }
}
static void wht(u32 *a, u64 n) {
    if (n > 8192) { r4(a, n / 4, 0, n / 4); for (int i = 0; i < 4; i++) wht(a + i * (n / 4), n / 4); return; }
    u64 m = n;
    for (; m > 4; m /= 4) {
        if (m == 8) { for (u64 b = 0; b < n; b += 8) for (int i = 0; i < 4; i++) { u32 x = a[b + i], y = a[b + 4 + i]; a[b + i] = x + y; a[b + 4 + i] = x - y; } m = 16; continue; }
        for (u64 b = 0; b < n; b += m) r4(a + b, m / 4, 0, m / 4);
    }
    if (m == 4) for (u64 b = 0; b < n; b += 4) r4(a + b, 1, 0, 1);
    else if (m == 2) for (u64 b = 0; b < n; b += 2) { u32 x = a[b], y = a[b + 1]; a[b] = x + y; a[b + 1] = x - y; }
}
static void top(u64 t) { u64 q = N / 4; r4(IN, q, q * t / 64, q * (t + 1) / 64); }
static void mid(u64 t) { u64 s = N / 4, q = s / 4; r4(IN + (t / 16) * s, q, q * (t % 16) / 16, q * (t % 16 + 1) / 16); }
static void leaf(u64 t) { u64 s = N / 16; wht(IN + t * s, s); }
static void run(void) {
    if (NT > 1 && N >= 65536) { par_for(64, top); par_for(64, mid); par_for(16, leaf); }
    else wht(IN, N);
    OUT = IN;
}
