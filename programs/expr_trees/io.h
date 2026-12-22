#include "../../common/common.h"
// Perfect binary tree of depth N; leaves are literals, inner nodes add or multiply.
typedef struct T { u32 tag, val; struct T *l, *r; } T;  // tag 0 lit, 1 add, 2 mul
#define PASSES 8
static u64 N; static T *IN, *OUT;
static T *mk(u32 tag, u32 val, T *l, T *r) { T *t = (T *)xmalloc(sizeof(T)); t->tag = tag; t->val = val; t->l = l; t->r = r; return t; }
static T *build(u64 seed, u64 d, u64 id) {
    u64 x = rnd(seed, id);
    return d == 0 ? mk(0, (u32)x, 0, 0) : mk(1 + (u32)(x & 1), 0, build(seed, d - 1, 2 * id), build(seed, d - 1, 2 * id + 1));
}
static void drop(T *t) { if (t->tag) { drop(t->l); drop(t->r); } free(t); }
static u64 digt(u64 h, const T *t) { return t->tag == 0 ? dig(h, t->val) : digt(digt(dig(h, t->tag), t->l), t->r); }
static void setup(u64 n, u64 k) { N = n; IN = build(k, n, 1); OUT = 0; }
static u64 digest(void) { return digt(DIG0, OUT); }
static void teardown(void) { drop(OUT); }  // run() consumes IN
