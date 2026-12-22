#[path = "../../common/harness.rs"] mod harness;
use harness::*;
fn run(a: Vec<u8>) -> u32 {
    let mut c = 0xffffffffu32;
    for b in a {
        c ^= b as u32;
        for _ in 0..8 { c = if c & 1 == 1 { (c >> 1) ^ 0x82f63b78 } else { c >> 1 }; }
    }
    !c
}
fn main() { harness(|n, k| bytes(n, |i| rnd(k, i)), run, |r| *r as u64) }
