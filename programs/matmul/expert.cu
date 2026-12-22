#include "../../common/gpu.h"
#include "io.h"
// Each group computes a 64x64 output tile. Slices of A and B are staged in shared memory;
// each of its 256 threads keeps a 4x4 patch of the result in registers.
#define T 64
#define KS 32
__global__ void mul(const u32 *__restrict__ a, const u32 *__restrict__ b, u32 *__restrict__ c, int n) {
    __shared__ u32 sa[KS][T], sb[KS][T];
    const int t = threadIdx.x, r0 = blockIdx.y * T, c0 = blockIdx.x * T, pr = (t / 16) * 4, pc = (t % 16) * 4;
    u32 acc[4][4] = {};
    for (int k0 = 0; k0 < n; k0 += KS) {
        for (int e = t; e < KS * T; e += 256) {
            int k = k0 + e / T, x = e % T;
            sa[e / T][x] = (k < n && r0 + x < n) ? a[(size_t)(r0 + x) * n + k] : 0;
            sb[e / T][x] = (k < n && c0 + x < n) ? b[(size_t)k * n + c0 + x] : 0;
        }
        __syncthreads();
        for (int k = 0; k < KS; k++) {
            uint4 u = *(const uint4 *)&sa[k][pr], v = *(const uint4 *)&sb[k][pc];
            const u32 x[4] = {u.x, u.y, u.z, u.w}, y[4] = {v.x, v.y, v.z, v.w};
            for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) acc[i][j] += x[i] * y[j];
        }
        __syncthreads();
    }
    for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++)
        if (r0 + pr + i < n && c0 + pc + j < n) c[(size_t)(r0 + pr + i) * n + c0 + pc + j] = acc[i][j];
}
static u32 *DA, *DB, *DC;
static void init_once(u64 n) { DA = dev<u32>(n * n); DB = dev<u32>(n * n); DC = dev<u32>(n * n); }
static void run(void) {
    OUT = (u32 *)xmalloc(N * N * 4);
    to_dev(DA, A, N * N * 4); to_dev(DB, B, N * N * 4);
    u32 g = (u32)((N + T - 1) / T);
    kernels([&] { mul<<<dim3(g, g), 256>>>(DA, DB, DC, (int)N); });
    to_host(OUT, DC, N * N * 4);
}
