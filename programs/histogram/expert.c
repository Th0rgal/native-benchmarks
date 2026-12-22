#include "../../common/par.h"
#include "io.h"
// private tables per task, four per task to avoid store-to-load stalls on hot bins
static u32 part[MAXT * 4][256]; static u64 TASKS;
static void task(u64 t) {
    u64 i = N * t / TASKS, hi = N * (t + 1) / TASKS; u32 h[4][256] = {{0}};
    for (; i + 8 <= hi; i += 8) { u64 v; memcpy(&v, IN + i, 8);
        h[0][v & 255]++; h[1][(v >> 8) & 255]++; h[2][(v >> 16) & 255]++; h[3][(v >> 24) & 255]++;
        h[0][(v >> 32) & 255]++; h[1][(v >> 40) & 255]++; h[2][(v >> 48) & 255]++; h[3][v >> 56]++; }
    for (; i < hi; i++) h[0][IN[i]]++;
    for (int b = 0; b < 256; b++) part[t][b] = h[0][b] + h[1][b] + h[2][b] + h[3][b];
}
static void run(void) {
    TASKS = NT == 1 ? 1 : 4 * (u64)NT; par_for(TASKS, task);
    OUT = (u32 *)calloc(256, 4); if (!OUT) exit(3);
    for (u64 t = 0; t < TASKS; t++) for (int b = 0; b < 256; b++) OUT[b] += part[t][b];
}
