#[path = "../../common/harness.rs"] mod harness;
use harness::*;
fn run(n: u64) -> u64 {
    let mut acc = 0u64;
    for i in 0..n {
        let d = i + 1;
        if n % d == 0 { acc = acc.wrapping_add(d); }
    }
    acc
}
fn main() { harness(|n, k| n + k, run, |r| *r) }
