#include "../../common/par.h"
#include "io.h"
#include <immintrin.h>
// Same method as expert.c; AVX-512 has the lane packing as an instruction.
static u64 TASKS, at[MAXT * 4 + 1];
static inline __mmask16 keepv(__m512i v) { return _mm512_cmple_epu32_mask(_mm512_mullo_epi32(v, _mm512_set1_epi32((int)0xaaaaaaabu)), _mm512_set1_epi32(0x55555555)); }  // v % 3 == 0
static inline int keep(u32 x) { return x * 0xaaaaaaabu <= 0x55555555u; }
static u64 lo(u64 t) { return (N * t / TASKS) & ~15ULL; }
static u64 hi(u64 t) { return t + 1 == TASKS ? N : lo(t + 1); }
static void count(u64 t) { u64 c = 0; for (u64 i = lo(t), e = hi(t); i < e; i++) c += keep(IN[i]); at[t + 1] = c; }
static void write(u64 t) {
    u64 i = lo(t), e = hi(t); u32 *o = OUT + at[t], *end = OUT + at[t + 1];
    for (; i + 16 <= e && end - o >= 16; i += 16) {
        __m512i v = _mm512_loadu_si512(IN + i); __mmask16 m = keepv(v);
        _mm512_storeu_si512(o, _mm512_maskz_compress_epi32(m, v)); o += __builtin_popcount(m);  // compressing to memory is slow on Zen
    }
    for (; i < e; i++) if (keep(IN[i])) *o++ = IN[i];
}
static void run(void) {
    TASKS = NT == 1 ? 1 : 4 * (u64)NT; at[0] = 0; par_for(TASKS, count);
    for (u64 t = 0; t < TASKS; t++) at[t + 1] += at[t];
    M = at[TASKS]; OUT = (u32 *)xmalloc(M * 4); par_for(TASKS, write);
}
