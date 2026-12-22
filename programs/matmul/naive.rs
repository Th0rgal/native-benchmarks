#[path = "../../common/harness.rs"] mod harness;
use harness::*;
fn run((n, a, b): (usize, Vec<u32>, Vec<u32>)) -> Vec<u32> {
    let mut out = Vec::with_capacity(n * n);
    for i in 0..n {
        for j in 0..n {
            let mut acc = 0u32;
            for k in 0..n { acc = acc.wrapping_add(a[i * n + k].wrapping_mul(b[k * n + j])); }
            out.push(acc);
        }
    }
    out
}
fn main() { harness(|n, k| (n as usize, words(n * n, |i| rnd(2 * k, i)), words(n * n, |i| rnd(2 * k + 1, i))), run, dig_words) }
