#include "../../common/gpu.h"
#include "io.h"
// 64 cells per word, neighbours counted with bit-sliced adders; N is a multiple of 64
__global__ void pack(const u64 *in, u64 *g, u32 words) {
    u32 i = blockIdx.x * blockDim.x + threadIdx.x; if (i >= words) return;
    u64 v = 0; for (int k = 0; k < 8; k++) v |= ((in[8 * (size_t)i + k] * 0x0102040810204080ULL) >> 56) << (8 * k);
    g[i] = v;
}
__global__ void unpack(const u64 *g, u64 *out, u32 words) {
    u32 i = blockIdx.x * blockDim.x + threadIdx.x; if (i >= words) return;
    for (int k = 0; k < 8; k++) { u64 b = (g[i] >> (8 * k)) & 255, lo = ((b & 127) * 0x0002040810204081ULL) & 0x0101010101010101ULL; out[8 * (size_t)i + k] = lo | ((b >> 7) << 56); }
}
__global__ void step(const u64 *__restrict__ g, u64 *__restrict__ o, u32 n, u32 w) {
    u32 i = blockIdx.x * blockDim.x + threadIdx.x; if (i >= n * w) return;
    u32 y = i / w, x = i % w, l = x ? x - 1 : w - 1, r = x + 1 < w ? x + 1 : 0;
    const u64 *a = g + (size_t)(y ? y - 1 : n - 1) * w, *b = g + (size_t)y * w, *c = g + (size_t)(y + 1 < n ? y + 1 : 0) * w;
#define L(p) ((p[x] << 1) | (p[l] >> 63))
#define R(p) ((p[x] >> 1) | (p[r] << 63))
    u64 al = L(a), ar = R(a), bl = L(b), br = R(b), cl = L(c), cr = R(c), am = a[x], cm = c[x];
    u64 t0 = al ^ am, s0 = t0 ^ ar, c0 = (al & am) | (t0 & ar), t1 = cl ^ cm, s1 = t1 ^ cr, c1 = (cl & cm) | (t1 & cr);
    u64 s2 = bl ^ br, c2 = bl & br, t3 = s0 ^ s1, ones = t3 ^ s2, c3 = (s0 & s1) | (t3 & s2);
    u64 p = c0 ^ c1, q = c2 ^ c3, twos = p ^ q, fours = (c0 & c1) | (c2 & c3) | (p & q);
    o[i] = twos & ~fours & (ones | b[x]);
}
static u64 *DI, *G, *H;
static void init_once(u64 n) { DI = dev<u64>(n * n / 8); G = dev<u64>(n * n / 64); H = dev<u64>(n * n / 64); }
static void run(void) {
    u32 words = (u32)(N * N / 64), grid = (words + 255) / 256;
    to_dev(DI, IN, N * N);
    kernels([&] {
        pack<<<grid, 256>>>(DI, G, words);
        for (int i = 0; i < GENS; i++) { step<<<grid, 256>>>(G, H, (u32)N, (u32)(N / 64)); u64 *t = G; G = H; H = t; }
        unpack<<<grid, 256>>>(G, DI, words);
    });
    to_host(IN, DI, N * N); OUT = IN;
}
