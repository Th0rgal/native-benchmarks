#include "io.h"
static u8 *step(const u8 *g) {
    u8 *out = (u8 *)xmalloc(N * N);
    for (u64 y = 0; y < N; y++)
        for (u64 x = 0; x < N; x++) {
            u8 c = 0;
            for (u64 dy = 0; dy < 3; dy++)
                for (u64 dx = 0; dx < 3; dx++)
                    if (dy != 1 || dx != 1) c += g[((y + N + dy - 1) % N) * N + (x + N + dx - 1) % N];
            out[y * N + x] = c == 3 || (c == 2 && g[y * N + x] == 1);
        }
    return out;
}
static void run(void) {
    u8 *g = IN;
    for (int t = 0; t < GENS; t++) {
        u8 *h = step(g);
        if (g != IN) free(g);
        g = h;
    }
    OUT = g;
}
