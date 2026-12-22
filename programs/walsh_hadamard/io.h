#include "../../common/common.h"
static u64 N; static u32 *IN, *OUT;
static void setup(u64 n, u64 k) {
    N = n; IN = (u32 *)xmalloc(n * 4); OUT = 0;
    for (u64 i = 0; i < n; i++) IN[i] = (u32)rnd(k, i);
}
static u64 digest(void) { u64 h = DIG0; for (u64 i = 0; i < N; i++) h = dig(h, OUT[i]); return h; }
static void teardown(void) { if (OUT != IN) free(OUT); free(IN); }
