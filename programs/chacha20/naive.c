#include "io.h"
// RFC 8439 block function, counter starts at 1. N is a multiple of 64.
static u32 rotl(u32 x, int r) { return (x << r) | (x >> (32 - r)); }
static void qr(u32 *s, int a, int b, int c, int d) {
    s[a] += s[b]; s[d] = rotl(s[d] ^ s[a], 16);
    s[c] += s[d]; s[b] = rotl(s[b] ^ s[c], 12);
    s[a] += s[b]; s[d] = rotl(s[d] ^ s[a], 8);
    s[c] += s[d]; s[b] = rotl(s[b] ^ s[c], 7);
}
static void block(u32 ctr, u32 *out) {
    u32 s[16] = {0x61707865, 0x3320646e, 0x79622d32, 0x6b206574, KEY[0], KEY[1], KEY[2], KEY[3],
                 KEY[4], KEY[5], KEY[6], KEY[7], ctr, NONCE[0], NONCE[1], NONCE[2]};
    memcpy(out, s, 64);
    for (int r = 0; r < 10; r++) {
        qr(out, 0, 4, 8, 12); qr(out, 1, 5, 9, 13); qr(out, 2, 6, 10, 14); qr(out, 3, 7, 11, 15);
        qr(out, 0, 5, 10, 15); qr(out, 1, 6, 11, 12); qr(out, 2, 7, 8, 13); qr(out, 3, 4, 9, 14);
    }
    for (int i = 0; i < 16; i++) out[i] += s[i];
}
static void run(void) {
    OUT = (u8 *)xmalloc(N);
    for (u64 b = 0; b < N / 64; b++) {
        u32 ks[16]; block((u32)b + 1, ks);
        for (int i = 0; i < 64; i++) OUT[b * 64 + i] = IN[b * 64 + i] ^ (u8)(ks[i / 4] >> (8 * (i % 4)));
    }
}
