#include "../../common/par.h"
#include "io.h"
#include <immintrin.h>
// map, filter, map and fold in one pass, 32 elements per step in AVX-512
static u64 part[MAXT * 4], TASKS;
static u64 fused(const u32 *p, u64 n) {
    u64 i = 0, acc;
    const __m512i one = _mm512_set1_epi32(1), five = _mm512_set1_epi32(5), low = _mm512_set1_epi64(0xffffffffLL);
    __m512i s[2] = {_mm512_setzero_si512(), _mm512_setzero_si512()};
    for (; i + 32 <= n; i += 32)
        for (int k = 0; k < 2; k++) {
            __m512i x = _mm512_loadu_si512(p + i + 16 * k), a = _mm512_add_epi32(_mm512_add_epi32(_mm512_slli_epi32(x, 1), x), one);
            __m512i c = _mm512_maskz_xor_epi32(_mm512_test_epi32_mask(a, five), a, _mm512_srli_epi32(a, 7));
            s[k] = _mm512_add_epi64(s[k], _mm512_add_epi64(_mm512_and_si512(c, low), _mm512_srli_epi64(c, 32)));
        }
    acc = (u64)_mm512_reduce_add_epi64(_mm512_add_epi64(s[0], s[1]));
    for (; i < n; i++) { u32 a = p[i] * 3 + 1; if (a & 5) acc += a ^ (a >> 7); }
    return acc;
}
static void task(u64 t) { u64 lo = N * t / TASKS, hi = N * (t + 1) / TASKS; part[t] = fused(IN + lo, hi - lo); }
static void run(void) {
    TASKS = NT == 1 ? 1 : 4 * (u64)NT; par_for(TASKS, task);
    u64 acc = 0; for (u64 t = 0; t < TASKS; t++) acc += part[t];
    OUT = acc;
}
