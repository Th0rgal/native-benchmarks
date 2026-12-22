#include "../../common/gpu.h"
#include "io.h"
#include <cub/device/device_select.cuh>
struct Keep { __device__ __forceinline__ bool operator()(u32 x) const { return x * 0xaaaaaaabu <= 0x55555555u; } };  // x % 3 == 0
static u32 *D, *DO; static u64 *DM; static void *TMP; static size_t TB;
static void init_once(u64 n) {
    D = dev<u32>(n); DO = dev<u32>(n); DM = dev<u64>(1);
    CK(cub::DeviceSelect::If(nullptr, TB, D, DO, DM, (i64)n, Keep{})); TMP = dev<u8>(TB);
}
static void run(void) {
    to_dev(D, IN, N * 4);
    kernels([&] { CK(cub::DeviceSelect::If(TMP, TB, D, DO, DM, (i64)N, Keep{})); });
    to_host(&M, DM, 8); OUT = (u32 *)xmalloc(M * 4); to_host(OUT, DO, M * 4);
}
