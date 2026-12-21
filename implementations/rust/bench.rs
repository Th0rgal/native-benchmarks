use std::env;

#[inline(always)]
fn splitmix64(x: u64) -> u64 {
    let mut z = x.wrapping_add(0x9e3779b97f4a7c15);
    z = (z ^ (z >> 30)).wrapping_mul(0xbf58476d1ce4e5b9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94d049bb133111eb);
    z ^ (z >> 31)
}

fn bench_sum_squares(n: u64) -> u64 {
    let mut acc: u64 = 0;
    for i in 0..n {
        acc = acc.wrapping_add(i.wrapping_mul(i));
    }
    acc
}

fn bench_mixsum(n: u64) -> u64 {
    let mut acc: u64 = 0;
    for i in 0..n {
        acc = acc.wrapping_add(splitmix64(i));
    }
    acc
}

fn bench_adler32(n: u64) -> u64 {
    let mut s1: u32 = 1;
    let mut s2: u32 = 0;
    const MOD_ADLER: u32 = 65521;
    let mut i: u64 = 0;
    while i < n {
        let mut chunk = n - i;
        if chunk > 5552 {
            chunk = 5552;
        }
        for j in 0..chunk {
            let b = (((i + j).wrapping_mul(131).wrapping_add(17)) & 0xFF) as u32;
            s1 += b;
            s2 += s1;
        }
        s1 %= MOD_ADLER;
        s2 %= MOD_ADLER;
        i += chunk;
    }
    ((s2 as u64) << 16) | (s1 as u64)
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() < 3 {
        std::process::exit(1);
    }
    let mode: i32 = args[1].parse().unwrap();
    let n: u64 = args[2].parse().unwrap();
    let digest = match mode {
        1 => bench_sum_squares(n),
        2 => bench_mixsum(n),
        3 => bench_adler32(n),
        _ => std::process::exit(2),
    };
    println!("{} 0 {}", n, digest);
}
