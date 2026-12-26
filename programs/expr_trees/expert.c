#include "../../common/par.h"
#include "io.h"
// The passes compose: mirroring an even number of times cancels and the literal updates form one affine map, so a
// single in-place walk does all of them. One core walks eight subtrees at once, so that their load latencies overlap;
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
static void walk8(T *root, u32 ca, u32 cb) {
    T *q[8]; int n = 1; q[0] = root;
    while (n < 8) {
        int m = 0; T *nq[8];
        for (int i = 0; i < n; i++) {
            if (q[i]->tag && m + (n - i) * 2 <= 8) { nq[m++] = q[i]->l; nq[m++] = q[i]->r; }
            else nq[m++] = q[i];
        }
        if (m == n) break;
        for (int i = 0; i < m; i++) q[i] = nq[i];
        n = m;
    }
    if (n < 8) { for (int i = 0; i < n; i++) walk1(q[i], ca, cb); return; }
    T *st[8][64]; int sp[8] = {0}; int live = 8;
    while (live) {
        for (int k = 0; k < 8; k++) {
            T *t = q[k]; if (!t) continue;
            if (t->tag) { __builtin_prefetch(t->l); __builtin_prefetch(t->r); st[k][sp[k]++] = t->r; q[k] = t->l; }
            else { t->val = t->val * ca + cb; if (sp[k]) q[k] = st[k][--sp[k]]; else { q[k] = 0; live--; } }
        }
    }
}
static void walk(T *t) { while (t->tag) { walk(t->l); t = t->r; } t->val = t->val * CA + CB; }
static void split(T *t, int d) { if (d == 0 || !t->tag) { sub[nsub++] = t; return; } split(t->l, d - 1); split(t->r, d - 1); }
static void task(u64 i) { walk(sub[i]); }
static void run(void) {
    CA = 1; CB = 0; for (int i = 0; i < PASSES; i++) { CA *= 3; CB = CB * 3 + 1; }
    if (NT == 1) walk8(IN, CA, CB); else { nsub = 0; split(IN, 7); par_for(nsub, task); }
    OUT = IN;
}
