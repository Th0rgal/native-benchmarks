#[path = "../../common/harness.rs"] mod harness;
use harness::*;
fn step(n: usize, g: &[u8]) -> Vec<u8> {
    let mut out = Vec::with_capacity(n * n);
    for y in 0..n {
        for x in 0..n {
            let mut c = 0u8;
            for dy in 0..3 {
                for dx in 0..3 {
                    if dy != 1 || dx != 1 { c += g[(y + n + dy - 1) % n * n + (x + n + dx - 1) % n]; }
                }
            }
            out.push((c == 3 || (c == 2 && g[y * n + x] == 1)) as u8);
        }
    }
    out
}
fn run((n, mut g): (usize, Vec<u8>)) -> Vec<u8> {
    for _ in 0..8 { g = step(n, &g); }
    g
}
fn main() { harness(|n, k| (n as usize, bytes(n * n, |i| rnd(k, i) & 1)), run, dig_bytes) }
