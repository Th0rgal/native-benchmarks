#include "../../common/par.h"
#include "io.h"
// The passes compose: mirroring an even number of times cancels and the literal updates form one affine map, so a
// single in-place walk does all of them. One core walks four subtrees at once, so that their load latencies overlap,
// each from leaf to leaf. Leaves are met in allocation order, which malloc gives rising or falling addresses
// depending on how the last tree was freed, so each walk asks for the lines AHEAD bytes on in the direction
// its last two leaves went: about three lines per leaf keep up with how far apart they are.
// With more threads memory is the limit, and plain walks in allocation order stream it best.
_Static_assert(PASSES % 2 == 0, "mirroring must cancel");
static u32 CA, CB; static T *sub[256]; static u64 nsub;
#define K 4
#define AHEAD 8192 // bytes; depends on memory latency (second best: 4096). Only a hint, so any distance is right for any layout
#define DEEP 14    // below this depth the tree stays in L2 (2^14 nodes are 512 KiB), where the hints only cost (second best: 12)
static void walk1(T *t, u32 ca, u32 cb) {
    T *st[64]; int sp = 0;
    for (;;) {
        while (t->tag) { __builtin_prefetch(t->r); st[sp++] = t->r; t = t->l; }
        t->val = t->val * ca + cb;
        if (!sp) return;
        t = st[--sp];
    }
}
static inline __attribute__((always_inline)) void walk4(T **q, u32 ca, u32 cb, int hint) {
    T *st[K][64]; int sp[K] = {0}, live = K; uintptr_t last[K] = {0};
    while (live) {
        for (int k = 0; k < K; k++) {
            T *t = q[k]; if (!t) continue;
            while (t->tag) { st[k][sp[k]++] = t->r; t = t->l; }
            t->val = t->val * ca + cb;
            if (hint) {
                uintptr_t a = (uintptr_t)t, p = a > last[k] ? a + AHEAD : a - AHEAD - 128; last[k] = a;
                __builtin_prefetch((void *)p, 1); __builtin_prefetch((void *)(p + 64), 1); __builtin_prefetch((void *)(p + 128), 1);
            }
            if (sp[k]) { q[k] = st[k][--sp[k]]; __builtin_prefetch(q[k]); } else { q[k] = 0; live--; }
        }
    }
}
static void walkk(T *root, u32 ca, u32 cb) {
    T *q[K]; int n = 1, d = 0; q[0] = root;
    for (T *t = root; t->tag; t = t->l) d++;
    while (n < K) {
        int m = 0; T *nq[K];
        for (int i = 0; i < n; i++) {
            if (q[i]->tag && m + (n - i) * 2 <= K) { nq[m++] = q[i]->l; nq[m++] = q[i]->r; }
            else nq[m++] = q[i];
        }
        if (m == n) break;
        for (int i = 0; i < m; i++) q[i] = nq[i];
        n = m;
    }
    if (n < K) { for (int i = 0; i < n; i++) walk1(q[i], ca, cb); return; }
    if (d >= DEEP) walk4(q, ca, cb, 1); else walk4(q, ca, cb, 0);
}
static void walk(T *t) { while (t->tag) { walk(t->l); t = t->r; } t->val = t->val * CA + CB; }
static void split(T *t, int d) { if (d == 0 || !t->tag) { sub[nsub++] = t; return; } split(t->l, d - 1); split(t->r, d - 1); }
static void task(u64 i) { walk(sub[i]); }
static void run(void) {
    CA = 1; CB = 0; for (int i = 0; i < PASSES; i++) { CA *= 3; CB = CB * 3 + 1; }
    if (NT == 1) walkk(IN, CA, CB); else { nsub = 0; split(IN, 7); par_for(nsub, task); }
    OUT = IN;
}
