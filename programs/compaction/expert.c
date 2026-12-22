#include "../../common/par.h"
#include "io.h"
#include <arm_neon.h>
// count, prefix-sum the counts, then write each part at its offset; table-driven lane packing
static u8 LUT[16][16]; static u64 TASKS, at[MAXT * 4 + 1];
#define KEEP(v) vcleq_u32(vmulq_u32(v, vdupq_n_u32(0xaaaaaaabu)), vdupq_n_u32(0x55555555u))  // v % 3 == 0
static inline int keep(u32 x) { return x * 0xaaaaaaabu <= 0x55555555u; }
static void lut(void) { for (int m = 0; m < 16; m++) { int k = 0; memset(LUT[m], 255, 16); for (int l = 0; l < 4; l++) if (m >> l & 1) { for (int b = 0; b < 4; b++) LUT[m][4 * k + b] = (u8)(4 * l + b); k++; } } }
static u64 lo(u64 t) { return (N * t / TASKS) & ~3ULL; }
static u64 hi(u64 t) { return t + 1 == TASKS ? N : lo(t + 1); }
static void count(u64 t) { u64 c = 0; for (u64 i = lo(t), e = hi(t); i < e; i++) c += keep(IN[i]); at[t + 1] = c; }
static void write(u64 t) {
    static const u32 bits[4] = {1, 2, 4, 8}; const uint32x4_t bv = vld1q_u32(bits);
    u64 i = lo(t), e = hi(t); u32 *o = OUT + at[t], *end = OUT + at[t + 1];
    for (; i + 4 <= e && end - o >= 4; i += 4) {
        uint32x4_t v = vld1q_u32(IN + i); u32 m = vaddvq_u32(vandq_u32(KEEP(v), bv));
        vst1q_u8((u8 *)o, vqtbl1q_u8(vreinterpretq_u8_u32(v), vld1q_u8(LUT[m]))); o += __builtin_popcount(m);
    }
    for (; i < e; i++) if (keep(IN[i])) *o++ = IN[i];
}
static void run(void) {
    if (!LUT[1][1]) lut();
    TASKS = NT == 1 ? 1 : 4 * (u64)NT; at[0] = 0; par_for(TASKS, count);
    for (u64 t = 0; t < TASKS; t++) at[t + 1] += at[t];
    M = at[TASKS]; OUT = (u32 *)xmalloc(M * 4); par_for(TASKS, write);
}
