#include "io.h"
// append each kept element, growing the output
static void run(void) {
    u64 cap = 16, m = 0; u32 *out = (u32 *)xmalloc(cap * 4);
    for (u64 i = 0; i < N; i++)
        if (IN[i] % 3 == 0) {
            if (m == cap) { cap *= 2; out = (u32 *)realloc(out, cap * 4); if (!out) exit(3); }
            out[m++] = IN[i];
        }
    OUT = out; M = m;
}
