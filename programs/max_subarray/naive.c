#include "io.h"
static void run(void) {
    i64 best = 0;
    for (u64 i = 0; i < N; i++) {
        i64 s = 0;
        for (u64 j = i; j < N; j++) {
            s += IN[j];
            if (s > best) best = s;
        }
    }
    OUT = best;
}
