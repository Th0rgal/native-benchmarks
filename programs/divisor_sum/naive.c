#include "io.h"
static u64 divisor_sum(u64 n) {
    u64 acc = 0;
    for (u64 i = 0; i < n; i++) {
        u64 d = i + 1;
        if (n % d == 0) acc += d;
    }
    return acc;
}
static void run(void) { OUT = divisor_sum(N); }
