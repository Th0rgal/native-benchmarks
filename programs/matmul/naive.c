#include "io.h"
static void run(void) {
    OUT = (u32 *)xmalloc(N * N * 4);
    for (u64 i = 0; i < N; i++)
        for (u64 j = 0; j < N; j++) {
            u32 acc = 0;
            for (u64 k = 0; k < N; k++) acc += A[i * N + k] * B[k * N + j];
            OUT[i * N + j] = acc;
        }
}
