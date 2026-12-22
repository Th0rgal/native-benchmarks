#[path = "../../common/harness.rs"] mod harness;
use harness::*;
fn qr(s: &mut [u32; 16], a: usize, b: usize, c: usize, d: usize) {
    s[a] = s[a].wrapping_add(s[b]); s[d] = (s[d] ^ s[a]).rotate_left(16);
    s[c] = s[c].wrapping_add(s[d]); s[b] = (s[b] ^ s[c]).rotate_left(12);
    s[a] = s[a].wrapping_add(s[b]); s[d] = (s[d] ^ s[a]).rotate_left(8);
    s[c] = s[c].wrapping_add(s[d]); s[b] = (s[b] ^ s[c]).rotate_left(7);
}
fn block(k: &[u32], n: &[u32], ctr: u32) -> [u32; 16] {
    let s = [0x61707865, 0x3320646e, 0x79622d32, 0x6b206574, k[0], k[1], k[2], k[3],
             k[4], k[5], k[6], k[7], ctr, n[0], n[1], n[2]];
    let mut o = s;
    for _ in 0..10 {
        qr(&mut o, 0, 4, 8, 12); qr(&mut o, 1, 5, 9, 13); qr(&mut o, 2, 6, 10, 14); qr(&mut o, 3, 7, 11, 15);
        qr(&mut o, 0, 5, 10, 15); qr(&mut o, 1, 6, 11, 12); qr(&mut o, 2, 7, 8, 13); qr(&mut o, 3, 4, 9, 14);
    }
    for i in 0..16 { o[i] = o[i].wrapping_add(s[i]); }
    o
}
fn run((key, nonce, msg): (Vec<u32>, Vec<u32>, Vec<u8>)) -> Vec<u8> {
    let mut out = Vec::with_capacity(msg.len());
    for b in 0..msg.len() / 64 {
        let ks = block(&key, &nonce, b as u32 + 1);
        for i in 0..64 { out.push(msg[b * 64 + i] ^ (ks[i / 4] >> (8 * (i % 4))) as u8); }
    }
    out
}
fn main() { harness(|n, k| (words(8, |i| rnd(k + 1000, i)), words(3, |i| rnd(k + 2000, i)), bytes(n, |i| rnd(k, i))), run, dig_bytes) }
