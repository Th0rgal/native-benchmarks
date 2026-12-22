#include "../../common/par.h"
#include "io.h"
// bitmasks for attacked columns and diagonals; mirror symmetry halves the first row
static u64 go(u32 all, u32 cols, u32 l, u32 r) {
    if (cols == all) return 1;
    u64 acc = 0;
    for (u32 f = all & ~(cols | l | r); f; f &= f - 1) { u32 b = f & -f; acc += go(all, cols | b, (l | b) << 1, (r | b) >> 1); }
    return acc;
}
static u64 part[1024];
static void task(u64 t) {
    u32 n = (u32)N, all = (1u << n) - 1, i = (u32)(t / n), j = (u32)(t % n), a = 1u << i, b = 1u << j;
    part[t] = 0;
    if ((a | a << 1 | a >> 1) & b) return;
    u64 w = (n & 1) && i == n / 2 ? 1 : 2;
    part[t] = w * go(all, a | b, (a << 1 | b) << 1, (a >> 1 | b) >> 1);
}
static void run(void) {
    if (N < 2) { OUT = 1; return; }
    u64 tasks = (N + 1) / 2 * N, acc = 0; par_for(tasks, task);
    for (u64 t = 0; t < tasks; t++) acc += part[t];
    OUT = acc;
}
