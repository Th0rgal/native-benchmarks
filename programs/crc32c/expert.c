#include "../../common/par.h"
#include "io.h"
#include <arm_acle.h>
#include <arm_neon.h>
// carry-less-multiply folding of 128 bytes per step, CRC instructions for the rest
#define P 0x82f63b78u
static u32 mulx(u32 a) { return (a >> 1) ^ (a & 1 ? P : 0); }                 // a * x mod P (reflected)
static u32 mulm(u32 a, u32 b) { u32 r = 0; for (int i = 31; i >= 0; i--, a = mulx(a)) if (b >> i & 1) r ^= a; return r; }
static u32 xpow(u64 e) { u32 r = 0x80000000u, b = 0x40000000u; for (; e; e >>= 1, b = mulm(b, b)) if (e & 1) r = mulm(r, b); return r; }
static u64 KF[2], K1[2];
// Fold constants for a distance of d bits. A reflected 64x64 product carries one extra factor x,
// hence x^(d+63) for the leading lane and x^(d-1) for the trailing one.
static void fold_consts(u64 bytes, u64 *k) { u64 d = 8 * bytes; k[0] = (u64)xpow(d + 63) << 32; k[1] = (u64)xpow(d - 1) << 32; }
static u32 plain(u32 c, const u8 *p, u64 n) { for (; n >= 8; n -= 8, p += 8) { u64 v; memcpy(&v, p, 8); c = __crc32cd(c, v); } for (; n; n--) c = __crc32cb(c, *p++); return c; }
static inline uint8x16_t fold(uint64x2_t a, uint64x2_t k, uint8x16_t d) {
    return veor3q_u8(vreinterpretq_u8_p128(vmull_p64((poly64_t)vgetq_lane_u64(a, 0), (poly64_t)vgetq_lane_u64(k, 0))),
                     vreinterpretq_u8_p128(vmull_high_p64(vreinterpretq_p64_u64(a), vreinterpretq_p64_u64(k))), d);
}
static u32 crc(u32 c, const u8 *p, u64 n) {
    if (n < 256) return plain(c, p, n);
    uint64x2_t k = vld1q_u64(KF), k1 = vld1q_u64(K1), v[8];
    for (int i = 0; i < 8; i++) v[i] = vreinterpretq_u64_u8(vld1q_u8(p + 16 * i));
    v[0] = veorq_u64(v[0], vsetq_lane_u64(c, vdupq_n_u64(0), 0));
    for (p += 128, n -= 128; n >= 128; p += 128, n -= 128)
        for (int i = 0; i < 8; i++) v[i] = vreinterpretq_u64_u8(fold(v[i], k, vld1q_u8(p + 16 * i)));
    for (int i = 1; i < 8; i++) v[i] = vreinterpretq_u64_u8(fold(v[i - 1], k1, vreinterpretq_u8_u64(v[i])));
    return plain(__crc32cd(__crc32cd(0, vgetq_lane_u64(v[7], 0)), vgetq_lane_u64(v[7], 1)), p, n);
}
static u32 part[MAXT]; static u64 TASKS;
static void task(u64 t) { u64 lo = N * t / TASKS, hi = N * (t + 1) / TASKS; part[t] = crc(t ? 0 : 0xffffffffu, IN + lo, hi - lo); }
static void run(void) {
    if (!K1[0]) { fold_consts(128, KF); fold_consts(16, K1); }
    TASKS = (u64)NT; par_for(TASKS, task);
    u32 c = part[0];
    for (u64 t = 1; t < TASKS; t++) c = mulm(c, xpow(8 * (N * (t + 1) / TASKS - N * t / TASKS))) ^ part[t];
    OUT = ~c;
}
