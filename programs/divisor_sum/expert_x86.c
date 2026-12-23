#include "../../common/par.h"
#include "io.h"
#include <math.h>
#include <immintrin.h>
// Same method as expert.c, 32 candidates per step in AVX-512.
#define BLOCK 16384
static u64 R; static _Atomic u64 SUM;
static void task(u64 t) {
    u64 n = N, d = t * BLOCK + 1, end = umin(d + BLOCK, R + 1), s = 0;
    if (n >> 53) { for (; d < end; d++) if (n % d == 0) s += d == n / d ? d : d + n / d; }
    else {
        const __m512d x = _mm512_set1_pd((double)n), eight = _mm512_set1_pd(8), inc = _mm512_setr_pd(0, 1, 2, 3, 4, 5, 6, 7);
        while (d < end) {
            __m512d e = _mm512_add_pd(_mm512_set1_pd((double)d), inc); unsigned hit = 0;
            for (int i = 0; i < 4; i++) {
                __m512d q = _mm512_div_pd(x, e);
                hit |= (unsigned)_mm512_cmp_pd_mask(_mm512_roundscale_pd(q, _MM_FROUND_TO_ZERO | _MM_FROUND_NO_EXC), q, _CMP_EQ_OQ) << (8 * i);
                e = _mm512_add_pd(e, eight);
            }
            for (; hit; hit &= hit - 1) { u64 k = d + (u64)__builtin_ctz(hit); if (k < end) s += k == n / k ? k : k + n / k; }
            d += 32;
        }
    }
    atomic_fetch_add(&SUM, s);
}
static void run(void) {
    R = (u64)sqrt((double)N); while (R && R > N / R) R--; while (R + 1 <= N / (R + 1)) R++;
    SUM = 0; par_for((R + BLOCK - 1) / BLOCK, task); OUT = SUM;
}
