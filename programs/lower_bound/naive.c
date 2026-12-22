#include "io.h"
static u32 lower_bound(u32 q) {
    for (u64 i = 0; i < N; i++) if (KEYS[i] >= q) return (u32)i;
    return (u32)N;
}
static void run(void) {
    OUT = (u32 *)xmalloc(Q * 4);
    for (u64 i = 0; i < Q; i++) OUT[i] = lower_bound(QS[i]);
}
