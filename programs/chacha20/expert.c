#include "../../common/par.h"
#include "io.h"
#include <arm_neon.h>
// Cortex-X925: 8 blocks (512 B) in all 32 vector registers, 0 spills, 0 movs
typedef uint32x4_t V;
#define ADD(a, b)      __asm__("add %0.4s, %0.4s, %1.4s" : "+w"(a) : "w"(b))
#define XR16(d, a)     __asm__("eor %0.16b, %0.16b, %1.16b\n\trev32 %0.8h, %0.8h" : "+w"(d) : "w"(a))
#define XAR(d, a, imm) __asm__("xar %z0.s, %z0.s, %z1.s, #" #imm : "+w"(d) : "w"(a))
#define QR2(v, u, a, b, c, d) \
    ADD(v[a], v[b]); ADD(u[a], u[b]); XR16(v[d], v[a]); XR16(u[d], u[a]); \
    ADD(v[c], v[d]); ADD(u[c], u[d]); XAR(v[b], v[c], 20); XAR(u[b], u[c], 20); \
    ADD(v[a], v[b]); ADD(u[a], u[b]); XAR(v[d], v[a], 24); XAR(u[d], u[a], 24); \
    ADD(v[c], v[d]); ADD(u[c], u[d]); XAR(v[b], v[c], 25); XAR(u[b], u[c], 25);

__attribute__((noinline)) static void blocks8(u32 ctr, const u8 *in, u8 *out) {
    const u32 s[16] = {0x61707865, 0x3320646e, 0x79622d32, 0x6b206574, KEY[0], KEY[1], KEY[2], KEY[3],
                       KEY[4], KEY[5], KEY[6], KEY[7], ctr, NONCE[0], NONCE[1], NONCE[2]};
    static const u32 inc0[4] = {0, 1, 2, 3}, inc1[4] = {4, 5, 6, 7};
    V v[16], u[16];
    for (int i = 0; i < 16; i++) v[i] = u[i] = vdupq_n_u32(s[i]);
    v[12] = vaddq_u32(v[12], vld1q_u32(inc0)); u[12] = vaddq_u32(u[12], vld1q_u32(inc1));
    for (int r = 0; r < 10; r++) {
        QR2(v, u, 0, 4, 8, 12) QR2(v, u, 1, 5, 9, 13) QR2(v, u, 2, 6, 10, 14) QR2(v, u, 3, 7, 11, 15)
        QR2(v, u, 0, 5, 10, 15) QR2(v, u, 1, 6, 11, 12) QR2(v, u, 2, 7, 8, 13) QR2(v, u, 3, 4, 9, 14)
    }
    __asm__ volatile("" ::: "memory"); // keep s[] reload after the 32-reg loop
    for (int i = 0; i < 16; i++) {
        V base = vdupq_n_u32(s[i]);
        v[i] = vaddq_u32(v[i], i == 12 ? vaddq_u32(base, vld1q_u32(inc0)) : base);
        u[i] = vaddq_u32(u[i], i == 12 ? vaddq_u32(base, vld1q_u32(inc1)) : base);
    }
    V *grp[2] = {v, u};
    for (int g = 0; g < 2; g++) for (int i = 0; i < 16; i += 4) {
        V *w = grp[g];
        uint64x2_t a = vreinterpretq_u64_u32(vtrn1q_u32(w[i], w[i + 1])), b = vreinterpretq_u64_u32(vtrn2q_u32(w[i], w[i + 1]));
        uint64x2_t c = vreinterpretq_u64_u32(vtrn1q_u32(w[i + 2], w[i + 3])), d = vreinterpretq_u64_u32(vtrn2q_u32(w[i + 2], w[i + 3]));
        uint64x2_t k[4] = {vtrn1q_u64(a, c), vtrn1q_u64(b, d), vtrn2q_u64(a, c), vtrn2q_u64(b, d)};
        for (int l = 0; l < 4; l++) { u64 o = 64 * (4 * g + l) + 4 * i; vst1q_u8(out + o, veorq_u8(vld1q_u8(in + o), vreinterpretq_u8_u64(k[l]))); }
    }
}
#define TB 256  // blocks per task
static void task(u64 t) {
    u64 end = umin((t + 1) * TB, N / 64);
    for (u64 b = t * TB; b < end; b += 8) {
        if (end - b >= 8) blocks8((u32)b + 1, IN + 64 * b, OUT + 64 * b);
        else { u8 x[512] = {0}, y[512]; memcpy(x, IN + 64 * b, 64 * (end - b)); blocks8((u32)b + 1, x, y); memcpy(OUT + 64 * b, y, 64 * (end - b)); }
    }
}
static void run(void) { OUT = IN; par_for((N / 64 + TB - 1) / TB, task); }
