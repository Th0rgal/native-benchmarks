#[path = "../../common/harness.rs"] mod harness;
use harness::*;
fn run(xs: Vec<u32>) -> u64 {
    let a: Vec<u32> = xs.iter().map(|x| x.wrapping_mul(3).wrapping_add(1)).collect();
    let b: Vec<u32> = a.iter().copied().filter(|x| x & 5 != 0).collect();
    let c: Vec<u32> = b.iter().map(|x| x ^ (x >> 7)).collect();
    c.iter().fold(0u64, |acc, &x| acc.wrapping_add(x as u64))
}
fn main() { harness(|n, k| words(n, |i| rnd(k, i)), run, |r| *r) }
