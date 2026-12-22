#include "../../common/common.h"
static u64 N; static i32 *IN; static i64 OUT;
static void setup(u64 n, u64 k) {
    N = n; IN = (i32 *)xmalloc(n * 4);
    for (u64 i = 0; i < n; i++) IN[i] = (i32)(rnd(k, i) % 2001) - 1000;
}
static u64 digest(void) { return (u64)OUT; }
static void teardown(void) { free(IN); }
