#[path = "../../common/harness.rs"] mod harness;
use harness::*;
fn run(a: Vec<i32>) -> i64 {
    let mut best = 0i64;
    for i in 0..a.len() {
        let mut s = 0i64;
        for j in i..a.len() {
            s += a[j] as i64;
            if s > best { best = s; }
        }
    }
    best
}
fn main() { harness(|n, k| (0..n).map(|i| (rnd(k, i) % 2001) as i32 - 1000).collect::<Vec<i32>>(), run, |r| *r as u64) }
