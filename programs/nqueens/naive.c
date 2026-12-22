#include "io.h"
// linked list of placed columns, most recent first
typedef struct Q { u32 col; const struct Q *next; } Q;
static int safe(u32 c, const Q *q) {
    for (u32 d = 1; q; q = q->next, d++)
        if (q->col == c || q->col + d == c || q->col == c + d) return 0;
    return 1;
}
static u64 place(u32 rows, const Q *q) {
    if (rows == 0) return 1;
    u64 acc = 0;
    for (u32 c = 0; c < N; c++)
        if (safe(c, q)) { Q nq = {c, q}; acc += place(rows - 1, &nq); }
    return acc;
}
static void run(void) { OUT = place((u32)N, 0); }
