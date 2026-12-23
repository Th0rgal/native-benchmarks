// Harness for the Rust programs: same contract as common.h.
#![allow(dead_code)]
use std::hint::black_box;
use std::time::Instant;
pub fn mix(x: u64) -> u64 {
    let mut z = x.wrapping_add(0x9e3779b97f4a7c15);
    z = (z ^ (z >> 30)).wrapping_mul(0xbf58476d1ce4e5b9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94d049bb133111eb);
    z ^ (z >> 31)
}
pub fn rnd(seed: u64, i: u64) -> u64 { mix((seed << 40).wrapping_add(i)) }
pub fn dig(h: u64, v: u64) -> u64 { (h ^ v).wrapping_mul(0x100000001b3) }
pub const DIG0: u64 = 0xcbf29ce484222325;
pub fn words(n: u64, f: impl Fn(u64) -> u64) -> Vec<u32> { (0..n).map(|i| f(i) as u32).collect() }
pub fn bytes(n: u64, f: impl Fn(u64) -> u64) -> Vec<u8> { (0..n).map(|i| f(i) as u8).collect() }
pub fn dig_words(v: &Vec<u32>) -> u64 { v.iter().fold(DIG0, |h, &x| dig(h, x as u64)) }
pub fn dig_bytes(v: &Vec<u8>) -> u64 { v.iter().fold(DIG0, |h, &x| dig(h, x as u64)) }
pub fn harness<I, O>(setup: impl Fn(u64, u64) -> I, run: fn(I) -> O, digest: impl Fn(&O) -> u64) {
    let a: Vec<u64> = std::env::args().skip(1).map(|s| s.parse().unwrap()).collect();
    let (n, iters, mut h, mut ns) = (a[0], a[1], DIG0, 0u64);
    for k in 0..iters {
        let x = black_box(setup(n, k));
        let t0 = Instant::now();
        let r = black_box(black_box(run)(x));
        let t = t0.elapsed(); ns += t.as_secs() * 1_000_000_000 + t.subsec_nanos() as u64;
        h = dig(h, digest(&r));
        if k == 0 && iters > 1 { ns = 0; }  // warm-up
    }
    println!("{} 0 {} {}", n * iters, h, ns);
}
