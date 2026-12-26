#include "../../common/par.h"
#include "io.h"
static u64 part[MAXT * 4], TASKS;
static u64 fused(const u32 *p, u64 n) {
    u64 acc = 0;
    for (u64 i = 0; i < n; i++) { u32 a = p[i] * 3 + 1, c = a ^ (a >> 7); acc += (a & 5) ? c : 0; }
    return acc;
}
static void task(u64 t) { u64 lo = N * t / TASKS, hi = N * (t + 1) / TASKS; part[t] = fused(IN + lo, hi - lo); }
static void run(void) {
    TASKS = NT == 1 ? 1 : 4 * (u64)NT; par_for(TASKS, task);
    u64 acc = 0; for (u64 t = 0; t < TASKS; t++) acc += part[t];
    OUT = acc;
}
