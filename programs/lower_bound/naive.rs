#[path = "../../common/harness.rs"] mod harness;
use harness::*;
fn lower_bound(keys: &[u32], q: u32) -> u32 {
    for i in 0..keys.len() { if keys[i] >= q { return i as u32; } }
    keys.len() as u32
}
fn run((keys, qs): (Vec<u32>, Vec<u32>)) -> Vec<u32> { qs.iter().map(|&q| lower_bound(&keys, q)).collect() }
fn setup(n: u64, k: u64) -> (Vec<u32>, Vec<u32>) {
    let (gap, mut acc) = (4000000000 / n, 0u32);
    let keys = (0..n).map(|i| { acc += (rnd(k, i) % gap) as u32; acc }).collect();
    (keys, words(n / 4, |i| rnd(k + 1000, i) % (acc as u64 + 2)))
}
fn main() { harness(setup, run, dig_words) }
