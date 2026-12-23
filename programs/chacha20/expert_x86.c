#include "../../common/par.h"
#include "io.h"
#include <immintrin.h>
// 16 blocks at once: each state word is one 16-lane AVX-512 vector
#define QR(a, b, c, d) \
    v[a] = _mm512_add_epi32(v[a], v[b]); v[d] = _mm512_rol_epi32(_mm512_xor_si512(v[d], v[a]), 16); \
    v[c] = _mm512_add_epi32(v[c], v[d]); v[b] = _mm512_rol_epi32(_mm512_xor_si512(v[b], v[c]), 12); \
    v[a] = _mm512_add_epi32(v[a], v[b]); v[d] = _mm512_rol_epi32(_mm512_xor_si512(v[d], v[a]), 8); \
    v[c] = _mm512_add_epi32(v[c], v[d]); v[b] = _mm512_rol_epi32(_mm512_xor_si512(v[b], v[c]), 7);
static inline void put(u8 *out, const u8 *in, __m512i k) { _mm512_storeu_si512(out, _mm512_xor_si512(_mm512_loadu_si512(in), k)); }
static void blocks16(u32 ctr, const u8 *in, u8 *out) {
    const u32 s[16] = {0x61707865, 0x3320646e, 0x79622d32, 0x6b206574, KEY[0], KEY[1], KEY[2], KEY[3],
                       KEY[4], KEY[5], KEY[6], KEY[7], ctr, NONCE[0], NONCE[1], NONCE[2]};
    __m512i v[16], w[16], k[4][4];
    for (int i = 0; i < 16; i++) w[i] = _mm512_set1_epi32((int)s[i]);
    w[12] = _mm512_add_epi32(w[12], _mm512_setr_epi32(0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15));
    for (int i = 0; i < 16; i++) v[i] = w[i];
    for (int r = 0; r < 10; r++) {
        QR(0, 4, 8, 12) QR(1, 5, 9, 13) QR(2, 6, 10, 14) QR(3, 7, 11, 15)
        QR(0, 5, 10, 15) QR(1, 6, 11, 12) QR(2, 7, 8, 13) QR(3, 4, 9, 14)
    }
    for (int i = 0; i < 16; i++) v[i] = _mm512_add_epi32(v[i], w[i]);
    for (int q = 0; q < 4; q++) {  // 128-bit lane g of k[q][l] = words 4q..4q+3 of block 4g+l
        __m512i a = _mm512_unpacklo_epi32(v[4 * q], v[4 * q + 1]), b = _mm512_unpackhi_epi32(v[4 * q], v[4 * q + 1]);
        __m512i c = _mm512_unpacklo_epi32(v[4 * q + 2], v[4 * q + 3]), d = _mm512_unpackhi_epi32(v[4 * q + 2], v[4 * q + 3]);
        k[q][0] = _mm512_unpacklo_epi64(a, c); k[q][1] = _mm512_unpackhi_epi64(a, c);
        k[q][2] = _mm512_unpacklo_epi64(b, d); k[q][3] = _mm512_unpackhi_epi64(b, d);
    }
    for (int l = 0; l < 4; l++) {
        __m512i a = _mm512_shuffle_i32x4(k[0][l], k[1][l], 0x88), b = _mm512_shuffle_i32x4(k[2][l], k[3][l], 0x88);
        __m512i c = _mm512_shuffle_i32x4(k[0][l], k[1][l], 0xdd), d = _mm512_shuffle_i32x4(k[2][l], k[3][l], 0xdd);
        put(out + 64 * l, in + 64 * l, _mm512_shuffle_i32x4(a, b, 0x88)); put(out + 64 * (4 + l), in + 64 * (4 + l), _mm512_shuffle_i32x4(c, d, 0x88));
        put(out + 64 * (8 + l), in + 64 * (8 + l), _mm512_shuffle_i32x4(a, b, 0xdd)); put(out + 64 * (12 + l), in + 64 * (12 + l), _mm512_shuffle_i32x4(c, d, 0xdd));
    }
}
#define TB 256  // blocks per task
static void task(u64 t) {
    u64 end = umin((t + 1) * TB, N / 64);
    for (u64 b = t * TB; b < end; b += 16) {
        if (end - b >= 16) blocks16((u32)b + 1, IN + 64 * b, OUT + 64 * b);
        else { u8 x[1024] = {0}, y[1024]; memcpy(x, IN + 64 * b, 64 * (end - b)); blocks16((u32)b + 1, x, y); memcpy(OUT + 64 * b, y, 64 * (end - b)); }
    }
}
static void run(void) { OUT = IN; par_for((N / 64 + TB - 1) / TB, task); }
