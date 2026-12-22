#include "../../common/par.h"
#include "io.h"
// the passes compose: mirroring an even number of times cancels and the literal
// updates form one affine map, so a single in-place walk does all of them
_Static_assert(PASSES % 2 == 0, "mirroring must cancel");
static u32 CA, CB; static T *sub[256]; static u64 nsub;
static void walk(T *t) { while (t->tag) { walk(t->l); t = t->r; } t->val = t->val * CA + CB; }
static void split(T *t, int d) { if (d == 0 || !t->tag) { sub[nsub++] = t; return; } split(t->l, d - 1); split(t->r, d - 1); }
static void task(u64 i) { walk(sub[i]); }
static void run(void) {
    CA = 1; CB = 0; for (int i = 0; i < PASSES; i++) { CA *= 3; CB = CB * 3 + 1; }
    if (NT == 1) walk(IN); else { nsub = 0; split(IN, 7); par_for(nsub, task); }
    OUT = IN;
}
