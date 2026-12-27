#include "../../common/par.h"
#include "io.h"
// The passes compose: mirroring an even number of times cancels and the literal updates form one affine map, so a
// single in-place walk does all of them. One core walks four subtrees at once, so that their load latencies overlap,
// each from leaf to leaf, and asks for the nodes that were allocated next to the leaf, which the walk needs next. malloc gives
// a tree rising or falling addresses, depending on how the last one was freed: for deep trees each walk follows its leaves;
// with more threads memory is the limit, and plain walks in allocation order stream it best.
_Static_assert(PASSES % 2 == 0, "mirroring must cancel");
static u32 CA, CB; static T *sub[256]; static u64 nsub;
static void walk1(T *t, u32 ca, u32 cb) {
    T *st[64]; int sp = 0;
    for (;;) {
        while (t->tag) { __builtin_prefetch(t->r); st[sp++] = t->r; t = t->l; }
        t->val = t->val * ca + cb;
        if (!sp) return;
        t = st[--sp];
    }
}
#define K 4
#define DEEP 16 // from this depth on the tree is larger than the L2 cache, and more hints pay off
#define AHEAD 1024 // bytes; only a hint, so any distance is right for any layout
static inline __attribute__((always_inline)) void walkk(T **q, u32 ca, u32 cb, int far) {
    T *st[K][64]; int sp[K] = {0}, live = K; uintptr_t last[K] = {0};
    while (live) {
        for (int k = 0; k < K; k++) {
            T *t = q[k]; if (!t) continue;
            while (t->tag) { st[k][sp[k]++] = t->r; t = t->l; }
            t->val = t->val * ca + cb;
            if (far) {
                uintptr_t a = (uintptr_t)t, p = a > last[k] ? a + AHEAD : a - AHEAD - 128; last[k] = a;
                __builtin_prefetch((void *)p, 1); __builtin_prefetch((void *)(p + 64), 1); __builtin_prefetch((void *)(p + 128), 1);
            } else __builtin_prefetch((void *)((uintptr_t)t + AHEAD), 1);
            if (sp[k]) { q[k] = st[k][--sp[k]]; __builtin_prefetch(q[k]); } else { q[k] = 0; live--; }
        }
    }
}
static void walk4(T *root, u32 ca, u32 cb) {
    T *q[K]; int n = 1; q[0] = root;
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
    int d = 0; for (T *t = root; t->tag; t = t->l) d++;
    if (d >= DEEP) walkk(q, ca, cb, 1); else walkk(q, ca, cb, 0);
}
static void walk(T *t) { while (t->tag) { walk(t->l); t = t->r; } t->val = t->val * CA + CB; }
static void split(T *t, int d) { if (d == 0 || !t->tag) { sub[nsub++] = t; return; } split(t->l, d - 1); split(t->r, d - 1); }
static void task(u64 i) { walk(sub[i]); }
static void run(void) {
    CA = 1; CB = 0; for (int i = 0; i < PASSES; i++) { CA *= 3; CB = CB * 3 + 1; }
    if (NT == 1) walk4(IN, CA, CB); else { nsub = 0; split(IN, 7); par_for(nsub, task); }
    OUT = IN;
}
