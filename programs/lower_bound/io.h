#include "../../common/common.h"
// N sorted keys, N/4 queries; answer = first index with key >= query
static u64 N, Q; static u32 *KEYS, *QS, *OUT;
static void setup(u64 n, u64 k) {
    N = n; Q = n / 4; KEYS = (u32 *)xmalloc(n * 4); QS = (u32 *)xmalloc(Q * 4); OUT = 0;
    u32 gap = (u32)(4000000000ULL / n), acc = 0;
    for (u64 i = 0; i < n; i++) { acc += (u32)(rnd(k, i) % gap); KEYS[i] = acc; }
    for (u64 i = 0; i < Q; i++) QS[i] = (u32)(rnd(k + 1000, i) % ((u64)acc + 2));
}
static u64 digest(void) { u64 h = DIG0; for (u64 i = 0; i < Q; i++) h = dig(h, OUT[i]); return h; }
static void teardown(void) { free(OUT); free(KEYS); free(QS); }
