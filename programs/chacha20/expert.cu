#include "../../common/gpu.h"
#include "io.h"
// one block per thread
struct Key { u32 k[8], n[3]; };
#define ROTL(x, r) (((x) << (r)) | ((x) >> (32 - (r))))
#define QR(a, b, c, d) a += b; d = ROTL(d ^ a, 16); c += d; b = ROTL(b ^ c, 12); a += b; d = ROTL(d ^ a, 8); c += d; b = ROTL(b ^ c, 7);
__global__ void blocks(uint4 *m, u32 n, Key key) {
    u32 id = blockIdx.x * blockDim.x + threadIdx.x;
    if (id >= n) return;
    const u32 s[16] = {0x61707865, 0x3320646e, 0x79622d32, 0x6b206574, key.k[0], key.k[1], key.k[2], key.k[3],
                       key.k[4], key.k[5], key.k[6], key.k[7], id + 1, key.n[0], key.n[1], key.n[2]};
    u32 x[16];
    for (int i = 0; i < 16; i++) x[i] = s[i];
    for (int r = 0; r < 10; r++) {
        QR(x[0], x[4], x[8], x[12]) QR(x[1], x[5], x[9], x[13]) QR(x[2], x[6], x[10], x[14]) QR(x[3], x[7], x[11], x[15])
        QR(x[0], x[5], x[10], x[15]) QR(x[1], x[6], x[11], x[12]) QR(x[2], x[7], x[8], x[13]) QR(x[3], x[4], x[9], x[14])
    }
    for (int i = 0; i < 4; i++) {
        uint4 v = m[4 * id + i];
        v.x ^= x[4 * i] + s[4 * i]; v.y ^= x[4 * i + 1] + s[4 * i + 1]; v.z ^= x[4 * i + 2] + s[4 * i + 2]; v.w ^= x[4 * i + 3] + s[4 * i + 3];
        m[4 * id + i] = v;
    }
}
static uint4 *D;
static void init_once(u64 n) { D = dev<uint4>(n / 16); }
static void run(void) {
    Key key; memcpy(key.k, KEY, 32); memcpy(key.n, NONCE, 12);
    to_dev(D, IN, N);
    kernels([&] { blocks<<<(u32)((N / 64 + 255) / 256), 256>>>(D, (u32)(N / 64), key); });
    to_host(IN, D, N); OUT = IN;
}
