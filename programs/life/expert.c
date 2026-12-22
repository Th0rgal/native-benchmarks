#include "../../common/par.h"
#include "io.h"
// 64 cells per word, neighbours counted with bit-sliced adders. N is a multiple of 64.
static u64 *G, *H, W; static u64 NTASK;
#define SPAN u64 lo = N * t / NTASK, hi = N * (t + 1) / NTASK
static void pack(u64 t) { SPAN; for (u64 y = lo; y < hi; y++) for (u64 w = 0; w < W; w++) {
    u64 v = 0; for (int k = 0; k < 8; k++) { u64 b; memcpy(&b, IN + y * N + w * 64 + 8 * k, 8); v |= ((b * 0x0102040810204080ULL) >> 56) << (8 * k); } G[y * W + w] = v; } }
static void unpack(u64 t) { SPAN; for (u64 y = lo; y < hi; y++) for (u64 w = 0; w < W; w++) for (int k = 0; k < 64; k++) IN[y * N + w * 64 + k] = (G[y * W + w] >> k) & 1; }
static inline void cell(const u64 *a, const u64 *b, const u64 *c, u64 *restrict o, u64 l, u64 x, u64 r) {
#define L(p) ((p[x] << 1) | (p[l] >> 63))
#define R(p) ((p[x] >> 1) | (p[r] << 63))
    u64 al = L(a), ar = R(a), bl = L(b), br = R(b), cl = L(c), cr = R(c), am = a[x], cm = c[x];
    u64 t0 = al ^ am, s0 = t0 ^ ar, c0 = (al & am) | (t0 & ar), t1 = cl ^ cm, s1 = t1 ^ cr, c1 = (cl & cm) | (t1 & cr);
    u64 s2 = bl ^ br, c2 = bl & br, t3 = s0 ^ s1, ones = t3 ^ s2, c3 = (s0 & s1) | (t3 & s2);
    u64 p = c0 ^ c1, q = c2 ^ c3, twos = p ^ q, fours = (c0 & c1) | (c2 & c3) | (p & q);
    o[x] = twos & ~fours & (ones | b[x]);
}
static void step(u64 t) { SPAN; for (u64 y = lo; y < hi; y++) {
    const u64 *a = G + (y ? y - 1 : N - 1) * W, *b = G + y * W, *c = G + (y + 1 < N ? y + 1 : 0) * W; u64 *o = H + y * W;
    if (W == 1) { cell(a, b, c, o, 0, 0, 0); continue; }
    cell(a, b, c, o, W - 1, 0, 1);
    for (u64 x = 1; x + 1 < W; x++) cell(a, b, c, o, x - 1, x, x + 1);
    cell(a, b, c, o, W - 2, W - 1, 0); } }
static void run(void) {
    W = N / 64; NTASK = NT == 1 ? 1 : umin(N, 4 * (u64)NT); G = (u64 *)xmalloc(N * W * 8); H = (u64 *)xmalloc(N * W * 8);
    par_for(NTASK, pack);
    for (int i = 0; i < GENS; i++) { par_for(NTASK, step); u64 *x = G; G = H; H = x; }
    par_for(NTASK, unpack); free(G); free(H); OUT = IN;
}
