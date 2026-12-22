#include "../../common/par.h"
#include "io.h"
#include <math.h>
#include <arm_neon.h>
// Divisors come in pairs (d, n/d) with d <= sqrt n; blocks of d are tested in SIMD on all threads.
// For n < 2^53 the double quotient n/d is an integer exactly when d divides n: a non-integer n/d is at
// least 1/d away from every integer, and rounding moves it by at most n/d * 2^-53 < 1/d.
#define BLOCK 16384
static u64 R; static _Atomic u64 SUM;
static void task(u64 t) {
    u64 n = N, d = t * BLOCK + 1, end = umin(d + BLOCK, R + 1), s = 0;
    if (n >> 53) { for (; d < end; d++) if (n % d == 0) s += d == n / d ? d : d + n / d; }
    else {
        const float64x2_t x = vdupq_n_f64((double)n), two = vdupq_n_f64(2);
        while (d < end) {
            float64x2_t e = {(double)d, (double)(d + 1)}; uint64x2_t hit = vdupq_n_u64(0);
            for (int i = 0; i < 8; i++) { float64x2_t q = vdivq_f64(x, e); hit = vorrq_u64(hit, vceqq_f64(vrndq_f64(q), q)); e = vaddq_f64(e, two); }
            if (vmaxvq_u32(vreinterpretq_u32_u64(hit))) for (u64 k = d; k < umin(d + 16, end); k++) if (n % k == 0) s += k == n / k ? k : k + n / k;
            d += 16;
        }
    }
    atomic_fetch_add(&SUM, s);
}
static void run(void) {
    R = (u64)sqrt((double)N); while (R && R > N / R) R--; while (R + 1 <= N / (R + 1)) R++;
    SUM = 0; par_for((R + BLOCK - 1) / BLOCK, task); OUT = SUM;
}
