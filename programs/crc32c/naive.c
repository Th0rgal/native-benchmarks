#include "io.h"
static void run(void) {
    u32 c = 0xffffffff;
    for (u64 i = 0; i < N; i++) {
        c ^= IN[i];
        for (int b = 0; b < 8; b++) c = (c & 1) ? (c >> 1) ^ 0x82f63b78 : c >> 1;
    }
    OUT = ~c;
}
