#include "io.h"
static void run(void) {
    OUT = (u32 *)xmalloc(256 * 4);
    for (u32 b = 0; b < 256; b++) {
        u32 c = 0;
        for (u64 i = 0; i < N; i++) if (IN[i] == b) c++;
        OUT[b] = c;
    }
}
