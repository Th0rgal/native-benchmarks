#include "../../common/common.h"
static u64 N; static u8 *IN; static u32 OUT;
static void setup(u64 n, u64 k) { N = n; IN = (u8 *)xmalloc(n); for (u64 i = 0; i < n; i++) IN[i] = (u8)rnd(k, i); }
static u64 digest(void) { return OUT; }
static void teardown(void) { free(IN); }
