#include "../../common/par.h"
#include "io.h"
#include <arm_neon.h>
// Segment summaries (sum, best prefix, best suffix, best) form a monoid.
// 16 contiguous segments advance together, one per SIMD lane. Uses |x| <= 1000.
typedef struct { i64 sum, pre, suf, best; } S;
// On one core the 16 streams are kept off 4 KiB strides, where they compete for the same cache sets.
#define SEG (NT == 1 ? 1008 : 1024)
#define CH (16 * (u64)SEG)
static inline i64 mx(i64 a, i64 b) { return a > b ? a : b; }
static inline S join(S a, S b) { return (S){a.sum + b.sum, mx(a.pre, a.sum + b.pre), mx(b.suf, b.sum + a.suf), mx(mx(a.best, b.best), a.suf + b.pre)}; }
static S scalar(const i32 *p, u64 n) {
    S s = {0, 0, 0, 0};
    for (u64 i = 0; i < n; i++) { s.sum += p[i]; s.pre = mx(s.pre, s.sum); s.suf = mx(0, s.suf + p[i]); s.best = mx(s.best, s.suf); }
    return s;
}
static S chunk(const i32 *p, u64 seg) {  // 16 * seg elements, seg a multiple of 4
    int32x4_t z = vdupq_n_s32(0), su[4] = {z, z, z, z}, pr[4] = {z, z, z, z}, sf[4] = {z, z, z, z}, be[4] = {z, z, z, z};
    for (u64 i = 0; i < seg; i += 4)
        for (int g = 0; g < 4; g++) {
            const i32 *q = p + g * 4 * seg + i;
            int32x4_t a = vld1q_s32(q), b = vld1q_s32(q + seg), c = vld1q_s32(q + 2 * seg), d = vld1q_s32(q + 3 * seg);
            int64x2_t ab0 = vreinterpretq_s64_s32(vtrn1q_s32(a, b)), ab1 = vreinterpretq_s64_s32(vtrn2q_s32(a, b));
            int64x2_t cd0 = vreinterpretq_s64_s32(vtrn1q_s32(c, d)), cd1 = vreinterpretq_s64_s32(vtrn2q_s32(c, d));
            int32x4_t v[4] = {vreinterpretq_s32_s64(vtrn1q_s64(ab0, cd0)), vreinterpretq_s32_s64(vtrn1q_s64(ab1, cd1)),
                              vreinterpretq_s32_s64(vtrn2q_s64(ab0, cd0)), vreinterpretq_s32_s64(vtrn2q_s64(ab1, cd1))};
            for (int t = 0; t < 4; t++) {
                su[g] = vaddq_s32(su[g], v[t]); pr[g] = vmaxq_s32(pr[g], su[g]);
                sf[g] = vmaxq_s32(z, vaddq_s32(sf[g], v[t])); be[g] = vmaxq_s32(be[g], sf[g]);
            }
        }
    i32 u[4][16];
    for (int g = 0; g < 4; g++) { vst1q_s32(u[0] + 4 * g, su[g]); vst1q_s32(u[1] + 4 * g, pr[g]); vst1q_s32(u[2] + 4 * g, sf[g]); vst1q_s32(u[3] + 4 * g, be[g]); }
    S s = {0, 0, 0, 0};
    for (int l = 0; l < 16; l++) s = join(s, (S){u[0][l], u[1][l], u[2][l], u[3][l]});
    return s;
}
static S part[256]; static u64 TASKS;
static void task(u64 t) {
    u64 c = N / CH, lo = c * t / TASKS, hi = c * (t + 1) / TASKS; S s = {0, 0, 0, 0};
    for (u64 i = lo; i < hi; i++) s = join(s, chunk(IN + i * CH, SEG));
    part[t] = s;
}
static void run(void) {
    TASKS = NT == 1 ? 1 : 8 * (u64)NT; if (TASKS > 256) TASKS = 256;
    par_for(TASKS, task);
    S s = {0, 0, 0, 0};
    for (u64 t = 0; t < TASKS; t++) s = join(s, part[t]);
    const i32 *p = IN + N / CH * CH; u64 r = N % CH, seg = r / 64 * 4;
    if (seg) { s = join(s, chunk(p, seg)); p += 16 * seg; r -= 16 * seg; }
    OUT = join(s, scalar(p, r)).best;
}
