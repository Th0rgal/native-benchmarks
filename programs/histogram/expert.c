#include "../../common/par.h"
#include "io.h"
// One table per task: this core forwards a store to the next load of the same bin quickly, so more tables only cost
// cache and the final sum. Runs of one byte would still wait for the bin at every step; words of eight equal bytes skip that.
static u32 part[MAXT * 4][256]; static u64 TASKS;
static void task(u64 t) {
    u64 i = N * t / TASKS, hi = N * (t + 1) / TASKS; u32 h[256] = {0};
    for (; i + 8 <= hi; i += 8) { u64 v; memcpy(&v, IN + i, 8);
        if (__builtin_expect(v == (v >> 8 | v << 56), 0)) { h[v & 255] += 8; continue; }
        h[v & 255]++; h[(v >> 8) & 255]++; h[(v >> 16) & 255]++; h[(v >> 24) & 255]++;
        h[(v >> 32) & 255]++; h[(v >> 40) & 255]++; h[(v >> 48) & 255]++; h[v >> 56]++; }
    for (; i < hi; i++) h[IN[i]]++;
    memcpy(part[t], h, sizeof h);
}
static void run(void) {
    TASKS = NT == 1 ? 1 : 4 * (u64)NT; par_for(TASKS, task);
    OUT = (u32 *)calloc(256, 4); if (!OUT) exit(3);
    for (u64 t = 0; t < TASKS; t++) for (int b = 0; b < 256; b++) OUT[b] += part[t][b];
}
