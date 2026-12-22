#include "../../common/common.h"
static u64 N; static u8 *IN, *OUT; static u32 KEY[8], NONCE[3];
static void setup(u64 n, u64 k) {
    N = n; IN = (u8 *)xmalloc(n); OUT = 0;
    for (u64 i = 0; i < n; i++) IN[i] = (u8)rnd(k, i);
    for (int i = 0; i < 8; i++) KEY[i] = (u32)rnd(k + 1000, i);
    for (int i = 0; i < 3; i++) NONCE[i] = (u32)rnd(k + 2000, i);
}
static u64 digest(void) { u64 h = DIG0; for (u64 i = 0; i < N; i++) h = dig(h, OUT[i]); return h; }
static void teardown(void) { if (OUT != IN) free(OUT); free(IN); }
