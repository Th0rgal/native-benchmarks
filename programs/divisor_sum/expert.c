#include "io.h"
#include <math.h>
// The divisor sum is multiplicative: factor n, then multiply 1 + p + ... + p^e over its prime powers (mod 2^64).
// Primes below 256 are tested without division: for odd p, p divides m exactly when m * p^-1 mod 2^64 <= (2^64-1) / p.
// What is left is split by Pollard's rho (Brent) in Montgomery form; Miller-Rabin with these bases is exact for 64 bits.
typedef unsigned __int128 u128;
#define I0(p) ((3 * (u64)(p)) ^ 2)
#define I1(p) (I0(p) * (2 - (u64)(p) * I0(p)))
#define I2(p) (I1(p) * (2 - (u64)(p) * I1(p)))
#define I3(p) (I2(p) * (2 - (u64)(p) * I2(p)))
#define I4(p) (I3(p) * (2 - (u64)(p) * I3(p)))
#define P(p) {p, I4(p), ~(u64)0 / (p)}
static const struct { u64 p, inv, lim; } T[] = {
    P(3), P(5), P(7), P(11), P(13), P(17), P(19), P(23), P(29), P(31), P(37), P(41), P(43), P(47), P(53), P(59), P(61), P(67),
    P(71), P(73), P(79), P(83), P(89), P(97), P(101), P(103), P(107), P(109), P(113), P(127), P(131), P(137), P(139), P(149),
    P(151), P(157), P(163), P(167), P(173), P(179), P(181), P(191), P(193), P(197), P(199), P(211), P(223), P(227), P(229),
    P(233), P(239), P(241), P(251)};
static inline u64 mul(u64 a, u64 b, u64 n, u64 ni) { // a * b / 2^64 mod n, for a, b < n and ni = n^-1
    u128 t = (u128)a * b; u64 h = (u64)(t >> 64), q = (u64)(((u128)((u64)t * ni) * n) >> 64);
    return h - q + (h < q ? n : 0);
}
static inline u64 next(u64 y, u64 c, u64 n, u64 ni) { y = mul(y, y, n, ni); return y >= n - c ? y - (n - c) : y + c; } // y^2 + c mod n
static inline u64 inverse(u64 n) { return I4(n); }
static u64 gcd(u64 a, u64 b) { // b odd
    if (!a) return b;
    a >>= __builtin_ctzll(a);
    while (a != b) { u64 d = a > b ? a - b : b - a; b = a < b ? a : b; a = d >> __builtin_ctzll(d); }
    return a;
}
static int prime(u64 n, u64 ni) { // n odd, > 255
    static const u8 B[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
    int k = n < 1373653 ? 2 : n < 3215031751 ? 4 : n < 3474749660383 ? 6 : 12, s = __builtin_ctzll(n - 1);
    u64 one = -n % n, d = (n - 1) >> s, r2 = (u64)(((u128)one * one) % n);
    for (int i = 0; i < k; i++) {
        u64 b = mul(B[i], r2, n, ni), x = b; int j = 0;
        for (int t = 62 - __builtin_clzll(d); t >= 0; t--) { x = mul(x, x, n, ni); if (d >> t & 1) x = mul(x, b, n, ni); }
        if (x == one || x == n - one) continue;
        for (j = 1; j < s; j++) { x = mul(x, x, n, ni); if (x == n - one) break; }
        if (j >= s) return 0;
    }
    return 1;
}
static u64 split(u64 n, u64 ni) { // a proper factor of a composite odd n
    u64 r = (u64)sqrt((double)n); while ((u128)r * r > n) r--; while ((u128)(r + 1) * (r + 1) <= n) r++;
    if (r * r == n) return r;
    for (u64 c = 1;; c++) {
        u64 y = 2, x = y, z = y, q = -n % n, g = 1;
        for (u64 len = 1; g == 1; len *= 2) {
            x = y; for (u64 i = 0; i < len; i++) { y = next(y, c, n, ni); }
            for (u64 k = 0; k < len && g == 1; k += 64) {
                z = y;
                for (u64 i = 0; i < 64 && i < len - k; i++) { y = next(y, c, n, ni); q = mul(q, x > y ? x - y : y - x, n, ni); }
                g = gcd(q, n);
            }
        }
        if (g == n) do { z = next(z, c, n, ni); g = gcd(x > z ? x - z : z - x, n); } while (g == 1);
        if (g != n) return g;
    }
}
static void run(void) {
    u64 m = N;
    if (!m) { OUT = 0; return; }
    int e = __builtin_ctzll(m); m >>= e; u64 s = ((u64)2 << e) - 1;
    for (size_t i = 0; i < sizeof T / sizeof *T && T[i].p * T[i].p <= m; i++) {
        u64 q = m * T[i].inv, f = 1;
        if (q <= T[i].lim) { do { m = q; f = f * T[i].p + 1; q = m * T[i].inv; } while (q <= T[i].lim); s *= f; }
    }
    while (m > 1) {
        u64 p = m, f = 1;
        if (m >= 257 * 257) for (;;) { u64 ni = inverse(p); if (p < 257 * 257 || prime(p, ni)) break; p = split(p, ni); }
        do { m /= p; f = f * p + 1; } while (m % p == 0);
        s *= f;
    }
    OUT = s;
}
