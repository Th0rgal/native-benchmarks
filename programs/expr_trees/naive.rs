#[path = "../../common/harness.rs"] mod harness;
use harness::*;
enum T { Lit(u32), Add(Box<T>, Box<T>), Mul(Box<T>, Box<T>) }
fn build(seed: u64, d: u64, id: u64) -> T {
    let x = rnd(seed, id);
    if d == 0 { return T::Lit(x as u32); }
    let (l, r) = (Box::new(build(seed, d - 1, 2 * id)), Box::new(build(seed, d - 1, 2 * id + 1)));
    if x & 1 == 0 { T::Add(l, r) } else { T::Mul(l, r) }
}
fn pass(t: &T) -> T {
    match t {
        T::Lit(v) => T::Lit(v.wrapping_mul(3).wrapping_add(1)),
        T::Add(l, r) => T::Add(Box::new(pass(r)), Box::new(pass(l))),
        T::Mul(l, r) => T::Mul(Box::new(pass(r)), Box::new(pass(l))),
    }
}
fn run(mut t: T) -> T { for _ in 0..8 { t = pass(&t); } t }
fn go(h: u64, t: &T) -> u64 {
    match t {
        T::Lit(v) => dig(h, *v as u64),
        T::Add(l, r) => go(go(dig(h, 1), l), r),
        T::Mul(l, r) => go(go(dig(h, 2), l), r),
    }
}
fn main() { harness(|n, k| build(k, n, 1), run, |t| go(DIG0, t)) }
