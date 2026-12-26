#include "../../common/par.h"
#include "io.h"
#include <arm_neon.h>
// map, filter, map and fold in one pass, 16 elements per step in NEON
static u64 part[MAXT * 4], TASKS;
static u64 fused(const u32 *p, u64 n) {
    u64 i = 0, acc = 0;
    uint32x4_t three = vdupq_n_u32(3), one = vdupq_n_u32(1), five = vdupq_n_u32(5);
    uint64x2_t s0 = vdupq_n_u64(0), s1 = s0, s2 = s0, s3 = s0;
    #define STEP(k, s) { uint32x4_t x = vld1q_u32(p + i + 4*(k)), a = one, m, c; \
        __asm__("mla %0.4s, %1.4s, %2.4s" : "+w"(a) : "w"(x), "w"(three)); \
        __asm__("cmtst %0.4s, %1.4s, %2.4s" : "=w"(m) : "w"(a), "w"(five)); \
        c = vandq_u32(veorq_u32(a, vshrq_n_u32(a, 7)), m); s = vpadalq_u32(s, c); }
    for (; i + 16 <= n; i += 16) { STEP(0, s0) STEP(1, s1) STEP(2, s2) STEP(3, s3) }
    s0 = vaddq_u64(vaddq_u64(s0, s1), vaddq_u64(s2, s3));
    acc = vgetq_lane_u64(s0, 0) + vgetq_lane_u64(s0, 1);
    for (; i < n; i++) { u32 a = p[i] * 3 + 1; if (a & 5) acc += a ^ (a >> 7); }
    return acc;
}
static void task(u64 t) { u64 lo = N * t / TASKS, hi = N * (t + 1) / TASKS; part[t] = fused(IN + lo, hi - lo); }
static void run(void) {
    TASKS = NT == 1 ? 1 : 4 * (u64)NT; par_for(TASKS, task);
    u64 acc = 0; for (u64 t = 0; t < TASKS; t++) acc += part[t];
    OUT = acc;
}
