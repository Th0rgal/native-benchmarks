#include "../../common/common.h"
static u64 N, OUT; static u32 *IN;
static void setup(u64 n, u64 k) {
    N = n; IN = (u32 *)xmalloc(n * 4);
    for (u64 i = 0; i < n; i++) IN[i] = (u32)rnd(k, i);
}
static u64 digest(void) { return OUT; }
static void teardown(void) { free(IN); }
