#include "../../common/par.h"
#include "io.h"
#include <arm_sve.h>
// one thread: one pass, SVE COMPACT into a buffer with room for every element
// more threads: count, prefix-sum the counts, then write each part at its offset
static u64 TASKS, at[MAXT * 4 + 1];
static inline int keep(u32 x) { return x * 0xaaaaaaabu <= 0x55555555u; }
static inline svbool_t keepv(svbool_t p, svuint32_t v) { return svcmple_n_u32(p, svmul_n_u32_x(p, v, 0xaaaaaaabu), 0x55555555u); }  // v % 3 == 0
static u64 lo(u64 t) { return N * t / TASKS; }
static u64 hi(u64 t) { return lo(t + 1); }
static void count(u64 t) { u64 c = 0; for (u64 i = lo(t), e = hi(t); i < e; i++) c += keep(IN[i]); at[t + 1] = c; }
// writes whole vectors, so `o` needs one vector of room behind the kept elements, up to `end`
static u32 *pack(const u32 *in, u64 n, u32 *o, u32 *end) {
    const u64 w = svcntw(); const svbool_t p = svptrue_b32(); u64 i = 0;
#define STEP(k) { svuint32_t v = svld1_u32(p, in + i + (k) * w); svbool_t m = keepv(p, v); svst1_u32(p, o, svcompact_u32(m, v)); o += svcntp_b32(p, m); }
    for (; i + 4 * w <= n && (u64)(end - o) >= 4 * w; i += 4 * w) { STEP(0) STEP(1) STEP(2) STEP(3) }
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
