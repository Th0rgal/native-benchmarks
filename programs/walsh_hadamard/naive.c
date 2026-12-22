#include "io.h"
static void run(void) {
    OUT = (u32 *)xmalloc(N * 4);
    for (u64 i = 0; i < N; i++) {
        u32 acc = 0;
        for (u64 j = 0; j < N; j++)
            acc = (__builtin_popcountll(i & j) & 1) ? acc - IN[j] : acc + IN[j];
        OUT[i] = acc;
    }
}
