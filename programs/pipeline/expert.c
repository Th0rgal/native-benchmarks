#include "../../common/par.h"
#include "io.h"
#include <arm_neon.h>
static u64 part[MAXT * 4], TASKS;
static u64 fused(const u32 *p, u64 n) {
    u64 i = 0, acc = 0;
#ifdef __AVX512F__
    const __m512i one = _mm512_set1_epi32(1), five = _mm512_set1_epi32(5), m32 = _mm512_set1_epi64(0xffffffffULL);
    __m512i s0 = _mm512_setzero_si512(), s1 = _mm512_setzero_si512();
    for (; i + 32 <= n; i += 32) {
        for (int k = 0; k < 2; k++) {
            __m512i x = _mm512_loadu_si512(p + i + 16 * k);
            __m512i a = _mm512_add_epi32(_mm512_add_epi32(_mm512_slli_epi32(x, 1), x), one);
            __mmask16 m = _mm512_test_epi32_mask(a, five);
            __m512i c = _mm512_maskz_xor_epi32(m, a, _mm512_srli_epi32(a, 7));
            if (k == 0) s0 = _mm512_add_epi64(s0, _mm512_add_epi64(_mm512_and_si512(c, m32), _mm512_srli_epi64(c, 32)));
            else        s1 = _mm512_add_epi64(s1, _mm512_add_epi64(_mm512_and_si512(c, m32), _mm512_srli_epi64(c, 32)));
        }
    }
    acc = (u64)_mm512_reduce_add_epi64(_mm512_add_epi64(s0, s1));
#elif defined(__aarch64__)
    uint32x4_t three = vdupq_n_u32(3), one = vdupq_n_u32(1), five = vdupq_n_u32(5);
    uint64x2_t s0 = vdupq_n_u64(0), s1 = s0, s2 = s0, s3 = s0;
    #define STEP(k, s) { uint32x4_t x = vld1q_u32(p + i + 4*(k)), a = one, m, c; \
        __asm__("mla %0.4s, %1.4s, %2.4s" : "+w"(a) : "w"(x), "w"(three)); \
        __asm__("cmtst %0.4s, %1.4s, %2.4s" : "=w"(m) : "w"(a), "w"(five)); \
        c = vandq_u32(veorq_u32(a, vshrq_n_u32(a, 7)), m); s = vpadalq_u32(s, c); }
    for (; i + 16 <= n; i += 16) { STEP(0, s0) STEP(1, s1) STEP(2, s2) STEP(3, s3) }
    s0 = vaddq_u64(vaddq_u64(s0, s1), vaddq_u64(s2, s3));
    acc = vgetq_lane_u64(s0, 0) + vgetq_lane_u64(s0, 1);
#endif
    for (; i < n; i++) { u32 a = p[i] * 3 + 1; if (a & 5) acc += a ^ (a >> 7); }
    return acc;
}
static void task(u64 t) { u64 lo = N * t / TASKS, hi = N * (t + 1) / TASKS; part[t] = fused(IN + lo, hi - lo); }
static void run(void) {
    TASKS = NT == 1 ? 1 : 4 * (u64)NT; par_for(TASKS, task);
    u64 acc = 0; for (u64 t = 0; t < TASKS; t++) acc += part[t];
    OUT = acc;
}
