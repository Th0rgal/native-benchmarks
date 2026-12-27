#include "../../common/par.h"
#include "io.h"
#include <immintrin.h>
// Same method as expert.c; AVX-512 has the lane packing as an instruction.
// one thread: one pass into a buffer with room for every element; more: count, prefix-sum, write each part at its offset
static u64 TASKS, at[MAXT * 4 + 1];
static inline __mmask16 keepv(__m512i v) { return _mm512_cmple_epu32_mask(_mm512_mullo_epi32(v, _mm512_set1_epi32((int)0xaaaaaaabu)), _mm512_set1_epi32(0x55555555)); }  // v % 3 == 0
static inline int keep(u32 x) { return x * 0xaaaaaaabu <= 0x55555555u; }
static u64 lo(u64 t) { return (N * t / TASKS) & ~15ULL; }
static u64 hi(u64 t) { return t + 1 == TASKS ? N : lo(t + 1); }
static void count(u64 t) { u64 c = 0; for (u64 i = lo(t), e = hi(t); i < e; i++) c += keep(IN[i]); at[t + 1] = c; }
// writes whole vectors, so `o` needs one vector of room behind the kept elements, up to `end`
static u32 *pack(const u32 *in, u64 n, u32 *o, u32 *end) {
    u64 i = 0;
    for (; i + 16 <= n && end - o >= 16; i += 16) {
        __m512i v = _mm512_loadu_si512(in + i); __mmask16 m = keepv(v);
        _mm512_storeu_si512(o, _mm512_maskz_compress_epi32(m, v)); o += __builtin_popcount(m);  // compressing to memory is slow on Zen
    }
    for (; i < n; i++) if (keep(in[i])) *o++ = in[i];
    return o;
}
static void write(u64 t) { pack(IN + lo(t), hi(t) - lo(t), OUT + at[t], OUT + at[t + 1]); }
static void run(void) {
    if (NT == 1) { OUT = (u32 *)xmalloc(N * 4); M = (u64)(pack(IN, N, OUT, OUT + N) - OUT); return; }
    TASKS = 4 * (u64)NT; at[0] = 0; par_for(TASKS, count);
    for (u64 t = 0; t < TASKS; t++) at[t + 1] += at[t];
    M = at[TASKS]; OUT = (u32 *)xmalloc(M * 4); par_for(TASKS, write);
}
