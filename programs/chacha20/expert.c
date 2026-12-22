#include "../../common/par.h"
#include "io.h"
#include <arm_neon.h>
// 16 blocks at once: each state word is four 4-lane vectors
typedef uint32x4_t V;
static const u8 R8[16] = {3, 0, 1, 2, 7, 4, 5, 6, 11, 8, 9, 10, 15, 12, 13, 14};
#define EACH for (int g = 0; g < 4; g++)
#define ROT16(x) vreinterpretq_u32_u16(vrev32q_u16(vreinterpretq_u16_u32(x)))
#define ROT8(x) vreinterpretq_u32_u8(vqtbl1q_u8(vreinterpretq_u8_u32(x), r8))
#define ROT(x, r) vsriq_n_u32(vshlq_n_u32(x, r), x, 32 - (r))
#define QR(a, b, c, d) \
    EACH v[a][g] = vaddq_u32(v[a][g], v[b][g]); EACH v[d][g] = ROT16(veorq_u32(v[d][g], v[a][g])); \
    EACH v[c][g] = vaddq_u32(v[c][g], v[d][g]); EACH { V x = veorq_u32(v[b][g], v[c][g]); v[b][g] = ROT(x, 12); } \
    EACH v[a][g] = vaddq_u32(v[a][g], v[b][g]); EACH v[d][g] = ROT8(veorq_u32(v[d][g], v[a][g])); \
    EACH v[c][g] = vaddq_u32(v[c][g], v[d][g]); EACH { V x = veorq_u32(v[b][g], v[c][g]); v[b][g] = ROT(x, 7); }
static void blocks16(u32 ctr, const u8 *in, u8 *out) {
    const uint8x16_t r8 = vld1q_u8(R8);
    const u32 s[16] = {0x61707865, 0x3320646e, 0x79622d32, 0x6b206574, KEY[0], KEY[1], KEY[2], KEY[3],
                       KEY[4], KEY[5], KEY[6], KEY[7], ctr, NONCE[0], NONCE[1], NONCE[2]};
    static const u32 inc[16] = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15};
    V v[16][4], c0[4];
    for (int i = 0; i < 16; i++) EACH v[i][g] = vdupq_n_u32(s[i]);
    EACH c0[g] = v[12][g] = vaddq_u32(v[12][g], vld1q_u32(inc + 4 * g));
    for (int r = 0; r < 10; r++) {
        QR(0, 4, 8, 12) QR(1, 5, 9, 13) QR(2, 6, 10, 14) QR(3, 7, 11, 15)
        QR(0, 5, 10, 15) QR(1, 6, 11, 12) QR(2, 7, 8, 13) QR(3, 4, 9, 14)
    }
    for (int i = 0; i < 16; i++) EACH v[i][g] = vaddq_u32(v[i][g], i == 12 ? c0[g] : vdupq_n_u32(s[i]));
    EACH for (int i = 0; i < 16; i += 4) {
        uint64x2_t a = vreinterpretq_u64_u32(vtrn1q_u32(v[i][g], v[i + 1][g])), b = vreinterpretq_u64_u32(vtrn2q_u32(v[i][g], v[i + 1][g]));
        uint64x2_t c = vreinterpretq_u64_u32(vtrn1q_u32(v[i + 2][g], v[i + 3][g])), d = vreinterpretq_u64_u32(vtrn2q_u32(v[i + 2][g], v[i + 3][g]));
        uint64x2_t k[4] = {vtrn1q_u64(a, c), vtrn1q_u64(b, d), vtrn2q_u64(a, c), vtrn2q_u64(b, d)};
        for (int l = 0; l < 4; l++) { u64 o = 64 * (4 * g + l) + 4 * i; vst1q_u8(out + o, veorq_u8(vld1q_u8(in + o), vreinterpretq_u8_u64(k[l]))); }
    }
}
#define TB 256  // blocks per task
static void task(u64 t) {
    u64 end = umin((t + 1) * TB, N / 64);
    for (u64 b = t * TB; b < end; b += 16) {
        if (end - b >= 16) blocks16((u32)b + 1, IN + 64 * b, OUT + 64 * b);
        else { u8 x[1024] = {0}, y[1024]; memcpy(x, IN + 64 * b, 64 * (end - b)); blocks16((u32)b + 1, x, y); memcpy(OUT + 64 * b, y, 64 * (end - b)); }
    }
}
static void run(void) { OUT = IN; par_for((N / 64 + TB - 1) / TB, task); }
