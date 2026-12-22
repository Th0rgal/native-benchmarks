#[path = "../../common/harness.rs"] mod harness;
use harness::*;
fn run(a: Vec<u32>) -> Vec<u32> {
    let mut out = Vec::new();
    for x in a { if x % 3 == 0 { out.push(x); } }
    out
}
fn main() { harness(|n, k| words(n, |i| rnd(k, i)), run, |r| r.iter().fold(dig(DIG0, r.len() as u64), |h, &x| dig(h, x as u64))) }
