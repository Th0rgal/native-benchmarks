#[path = "../../common/harness.rs"] mod harness;
use harness::*;
struct Q<'a> { col: u32, next: Option<&'a Q<'a>> }
fn safe(c: u32, mut q: Option<&Q>) -> bool {
    let mut d = 1;
    while let Some(p) = q {
        if p.col == c || p.col + d == c || p.col == c + d { return false; }
        q = p.next;
        d += 1;
    }
    true
}
fn place(n: u32, rows: u32, q: Option<&Q>) -> u64 {
    if rows == 0 { return 1; }
    let mut acc = 0;
    for c in 0..n { if safe(c, q) { acc += place(n, rows - 1, Some(&Q { col: c, next: q })); } }
    acc
}
fn main() { harness(|n, _| n as u32, |n| place(n, n, None), |r| *r) }
