#include "../../common/par.h"
#include "io.h"
#include <immintrin.h>
// Same method as expert.c: carry-less-multiply folding of 256 bytes per step (VPCLMULQDQ), CRC instructions for the rest
#define P 0x82f63b78u
static u32 mulx(u32 a) { return (a >> 1) ^ (a & 1 ? P : 0); }                 // a * x mod P (reflected)
static u32 mulm(u32 a, u32 b) { u32 r = 0; for (int i = 31; i >= 0; i--, a = mulx(a)) if (b >> i & 1) r ^= a; return r; }
static u32 xpow(u64 e) { u32 r = 0x80000000u, b = 0x40000000u; for (; e; e >>= 1, b = mulm(b, b)) if (e & 1) r = mulm(r, b); return r; }
static u64 K256[2], K64[2], K16[2];
// Fold constants for a distance of d bits: x^(d+63) for the leading lane and x^(d-1) for the trailing one (see expert.c).
static void fold_consts(u64 bytes, u64 *k) { u64 d = 8 * bytes; k[0] = (u64)xpow(d + 63) << 32; k[1] = (u64)xpow(d - 1) << 32; }
static u32 plain(u32 c, const u8 *p, u64 n) { u64 r = c; for (; n >= 8; n -= 8, p += 8) { u64 v; memcpy(&v, p, 8); r = _mm_crc32_u64(r, v); } c = (u32)r; for (; n; n--) c = _mm_crc32_u8(c, *p++); return c; }
static inline __m512i fold(__m512i a, __m512i k, __m512i d) { return _mm512_ternarylogic_epi64(_mm512_clmulepi64_epi128(a, k, 0x00), _mm512_clmulepi64_epi128(a, k, 0x11), d, 0x96); }
static u32 crc(u32 c, const u8 *p, u64 n) {
    if (n < 512) return plain(c, p, n);
    const __m512i k256 = _mm512_broadcast_i32x4(_mm_loadu_si128((const __m128i *)K256)), k64 = _mm512_broadcast_i32x4(_mm_loadu_si128((const __m128i *)K64));
    const __m128i k16 = _mm_loadu_si128((const __m128i *)K16);
    __m512i v[4];
    for (int i = 0; i < 4; i++) v[i] = _mm512_loadu_si512(p + 64 * i);
    v[0] = _mm512_xor_si512(v[0], _mm512_zextsi128_si512(_mm_cvtsi32_si128((int)c)));
    for (p += 256, n -= 256; n >= 256; p += 256, n -= 256)
        for (int i = 0; i < 4; i++) v[i] = fold(v[i], k256, _mm512_loadu_si512(p + 64 * i));
    for (int i = 1; i < 4; i++) v[i] = fold(v[i - 1], k64, v[i]);
    __m128i q[4]; _mm512_storeu_si512(q, v[3]);
    for (int i = 1; i < 4; i++) q[i] = _mm_ternarylogic_epi64(_mm_clmulepi64_si128(q[i - 1], k16, 0x00), _mm_clmulepi64_si128(q[i - 1], k16, 0x11), q[i], 0x96);
    return plain((u32)_mm_crc32_u64(_mm_crc32_u64(0, (u64)_mm_extract_epi64(q[3], 0)), (u64)_mm_extract_epi64(q[3], 1)), p, n);
}
static u32 part[MAXT]; static u64 TASKS;
static void task(u64 t) { u64 lo = N * t / TASKS, hi = N * (t + 1) / TASKS; part[t] = crc(t ? 0 : 0xffffffffu, IN + lo, hi - lo); }
static void run(void) {
    if (!K16[0]) { fold_consts(256, K256); fold_consts(64, K64); fold_consts(16, K16); }
    TASKS = (u64)NT; par_for(TASKS, task);
    u32 c = part[0];
    for (u64 t = 1; t < TASKS; t++) c = mulm(c, xpow(8 * (N * (t + 1) / TASKS - N * t / TASKS))) ^ part[t];
    OUT = ~c;
}
