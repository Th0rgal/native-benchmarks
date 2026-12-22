#[path = "../../common/harness.rs"] mod harness;
use harness::*;
fn run(a: Vec<u8>) -> Vec<u32> {
    let mut out = Vec::with_capacity(256);
    for b in 0..=255u8 {
        let mut c = 0u32;
        for &x in &a { if x == b { c += 1; } }
        out.push(c);
    }
    out
}
fn main() { harness(|n, k| bytes(n, |i| { let r = rnd(k, i); ((r & 255) * ((r >> 8) & 255)) >> 8 }), run, dig_words) }
