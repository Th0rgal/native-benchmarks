#include "io.h"
// map, filter, map, fold: one array per stage
static void run(void) {
    u32 *a = (u32 *)xmalloc(N * 4);
    for (u64 i = 0; i < N; i++) a[i] = IN[i] * 3 + 1;
    u32 *b = (u32 *)xmalloc(N * 4); u64 m = 0;
    for (u64 i = 0; i < N; i++) if ((a[i] & 5) != 0) b[m++] = a[i];
    u32 *c = (u32 *)xmalloc(m * 4);
    for (u64 i = 0; i < m; i++) c[i] = b[i] ^ (b[i] >> 7);
    u64 acc = 0;
    for (u64 i = 0; i < m; i++) acc += c[i];
    free(a); free(b); free(c);
    OUT = acc;
}
