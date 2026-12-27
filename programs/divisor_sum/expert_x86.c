#include "io.h"
#include <immintrin.h>
#include <math.h>
// The divisor sum is multiplicative: factor n, then multiply 1 + p + ... + p^e over its prime powers (mod 2^64).
// Odd primes below 1024 are tested without division: p divides m exactly when m * p^-1 mod 2^64 <= (2^64-1) / p,
// eight at once and all of them, as one branch per prime mispredicts at the divisors.
// What is left is split by Pollard's rho (Brent) in Montgomery form; Miller-Rabin with these bases is exact for 64 bits.
typedef unsigned __int128 u128;
#define I0(p) ((3 * (u64)(p)) ^ 2)
#define I1(p) (I0(p) * (2 - (u64)(p) * I0(p)))
#define I2(p) (I1(p) * (2 - (u64)(p) * I1(p)))
#define I3(p) (I2(p) * (2 - (u64)(p) * I2(p)))
#define I4(p) (I3(p) * (2 - (u64)(p) * I3(p)))
#define PRIMES \
    X(3) X(5) X(7) X(11) X(13) X(17) X(19) X(23) X(29) X(31) X(37) X(41) X(43) X(47) X(53) X(59) X(61) X(67) X(71) X(73) X(79) X(83) X(89) X(97) \
    X(101) X(103) X(107) X(109) X(113) X(127) X(131) X(137) X(139) X(149) X(151) X(157) X(163) X(167) X(173) X(179) X(181) X(191) X(193) X(197) \
    X(199) X(211) X(223) X(227) X(229) X(233) X(239) X(241) X(251) X(257) X(263) X(269) X(271) X(277) X(281) X(283) X(293) X(307) X(311) X(313) \
    X(317) X(331) X(337) X(347) X(349) X(353) X(359) X(367) X(373) X(379) X(383) X(389) X(397) X(401) X(409) X(419) X(421) X(431) X(433) X(439) \
    X(443) X(449) X(457) X(461) X(463) X(467) X(479) X(487) X(491) X(499) X(503) X(509) X(521) X(523) X(541) X(547) X(557) X(563) X(569) X(571) \
    X(577) X(587) X(593) X(599) X(601) X(607) X(613) X(617) X(619) X(631) X(641) X(643) X(647) X(653) X(659) X(661) X(673) X(677) X(683) X(691) \
    X(701) X(709) X(719) X(727) X(733) X(739) X(743) X(751) X(757) X(761) X(769) X(773) X(787) X(797) X(809) X(811) X(821) X(823) X(827) X(829) \
    X(839) X(853) X(857) X(859) X(863) X(877) X(881) X(883) X(887) X(907) X(911) X(919) X(929) X(937) X(941) X(947) X(953) X(967) X(971) X(977) \
    X(983) X(991) X(997) X(1009) X(1013) X(1019) X(1021)
#define X(p) p,
static const u64 PR[] __attribute__((aligned(64))) = {PRIMES};
#undef X
#define X(p) I4(p),
static const u64 INV[] __attribute__((aligned(64))) = {PRIMES 1, 1, 1, 1, 1}; // padded to whole vectors with entries that
#undef X                                                                     // divide nothing: m * 1 <= 0 only for m = 0
#define X(p) ~(u64)0 / (p),
static const u64 LIM[] __attribute__((aligned(64))) = {PRIMES 0, 0, 0, 0, 0};
#undef X
#define NP (sizeof LIM / sizeof *LIM)
_Static_assert(NP % 8 == 0, "whole vectors");
#define TRIED (1031 * 1031) // smallest number with no prime factor below 1024 that is not prime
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
    const __m512i vm = _mm512_set1_epi64((long long)m);
    for (u64 i = 0; i < NP; i += 8)
        for (__mmask8 k = _mm512_cmple_epu64_mask(_mm512_mullo_epi64(vm, _mm512_load_si512(INV + i)), _mm512_load_si512(LIM + i)); k; k &= k - 1) {
            u64 j = i + __builtin_ctz(k), f = 1, q = m * INV[j];
            do { m = q; f = f * PR[j] + 1; q = m * INV[j]; } while (q <= LIM[j]);
            s *= f;
        }
    while (m > 1) {
        u64 p = m, f = 1;
        if (m >= TRIED) for (;;) { u64 ni = inverse(p); if (p < TRIED || prime(p, ni)) break; p = split(p, ni); }
        do { m /= p; f = f * p + 1; } while (m % p == 0);
        s *= f;
    }
    OUT = s;
}
