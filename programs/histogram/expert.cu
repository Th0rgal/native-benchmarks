#include "../../common/gpu.h"
#include "io.h"
// shared-memory tables, replicated so that hot bins do not serialize a whole group
#define REP 8
__global__ void hist(const u32 *in, u64 words, u32 *out) {
    __shared__ u32 h[REP][256];
    for (int i = threadIdx.x; i < REP * 256; i += blockDim.x) h[0][i] = 0;
    __syncthreads();
    u32 *mine = h[threadIdx.x % REP];
    for (u64 i = (u64)blockIdx.x * blockDim.x + threadIdx.x; i < words; i += (u64)gridDim.x * blockDim.x) {
        u32 v = in[i];
        atomicAdd(&mine[v & 255], 1); atomicAdd(&mine[(v >> 8) & 255], 1); atomicAdd(&mine[(v >> 16) & 255], 1); atomicAdd(&mine[v >> 24], 1);
    }
    __syncthreads();
    for (int b = threadIdx.x; b < 256; b += blockDim.x) { u32 s = 0; for (int r = 0; r < REP; r++) s += h[r][b]; if (s) atomicAdd(&out[b], s); }
}
static u32 *D, *DH;
static void init_once(u64 n) { D = dev<u32>(n / 4 + 1); DH = dev<u32>(256); }
static void run(void) {
    OUT = (u32 *)xmalloc(1024);
    to_dev(D, IN, N);
    kernels([&] { CK(cudaMemsetAsync(DH, 0, 1024)); hist<<<384, 256>>>(D, N / 4, DH); });
    to_host(OUT, DH, 1024);
    for (u64 i = N & ~3ULL; i < N; i++) OUT[IN[i]]++;
}
