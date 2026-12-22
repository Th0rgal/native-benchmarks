#include "../../common/common.h"
static u64 N; static u8 *IN; static u32 *OUT;
static void setup(u64 n, u64 k) {
    N = n; IN = (u8 *)xmalloc(n); OUT = 0;
    // product of two bytes: skewed, so some bins are hot
    for (u64 i = 0; i < n; i++) { u64 r = rnd(k, i); IN[i] = (u8)(((r & 255) * ((r >> 8) & 255)) >> 8); }
}
static u64 digest(void) { u64 h = DIG0; for (int i = 0; i < 256; i++) h = dig(h, OUT[i]); return h; }
static void teardown(void) { free(OUT); free(IN); }
