#include "io.h"
// one pass: mirror the tree and rewrite every literal, building new nodes
static T *pass(const T *t) {
    return t->tag == 0 ? mk(0, t->val * 3 + 1, 0, 0) : mk(t->tag, 0, pass(t->r), pass(t->l));
}
static void run(void) {
    T *t = IN;
    for (int i = 0; i < PASSES; i++) { T *u = pass(t); drop(t); t = u; }
    OUT = t;
}
