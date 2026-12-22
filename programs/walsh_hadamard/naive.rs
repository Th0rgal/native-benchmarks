#[path = "../../common/harness.rs"] mod harness;
use harness::*;
fn run(a: Vec<u32>) -> Vec<u32> {
    let n = a.len();
    let mut out = Vec::with_capacity(n);
    for i in 0..n {
        let mut acc = 0u32;
        for j in 0..n {
            acc = if (i & j).count_ones() & 1 == 1 { acc.wrapping_sub(a[j]) } else { acc.wrapping_add(a[j]) };
        }
        out.push(acc);
    }
    out
}
fn main() { harness(|n, k| words(n, |i| rnd(k, i)), run, dig_words) }
