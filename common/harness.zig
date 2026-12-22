// Harness for the Zig programs: same contract as common.h.
const std = @import("std");
pub const alloc = std.heap.c_allocator;
const Timespec = extern struct { sec: i64, nsec: i64 };
extern "c" fn clock_gettime(id: c_int, t: *Timespec) c_int;
extern "c" fn printf(fmt: [*:0]const u8, ...) c_int;
pub fn mix(x: u64) u64 {
    var z = x +% 0x9e3779b97f4a7c15;
    z = (z ^ (z >> 30)) *% 0xbf58476d1ce4e5b9;
    z = (z ^ (z >> 27)) *% 0x94d049bb133111eb;
    return z ^ (z >> 31);
}
pub fn rnd(seed: u64, i: u64) u64 { return mix((seed << 40) +% i); }
pub fn dig(h: u64, v: u64) u64 { return (h ^ v) *% 0x100000001b3; }
pub const DIG0: u64 = 0xcbf29ce484222325;
pub fn new(comptime T: type, n: usize) []T { return alloc.alloc(T, n) catch @panic("out of memory"); }
pub fn digAll(comptime T: type, xs: []const T, h0: u64) u64 { var h = h0; for (xs) |x| h = dig(h, x); return h; }
fn now() u64 { var t: Timespec = undefined; _ = clock_gettime(1, &t); return @as(u64, @intCast(t.sec)) * 1000000000 + @as(u64, @intCast(t.nsec)); }
// P provides setup(n, k), run(), digest(), teardown(), like the C programs.
pub fn harness(comptime P: type, argc: c_int, argv: [*][*:0]u8) c_int {
    if (argc != 3) return 2;
    const n = std.fmt.parseInt(u64, std.mem.span(argv[1]), 10) catch return 2;
    const iters = std.fmt.parseInt(u64, std.mem.span(argv[2]), 10) catch return 2;
    var h = DIG0;
    var ns: u64 = 0;
    var kernel: *const fn () void = P.run;
    std.mem.doNotOptimizeAway(&kernel);
    var k: u64 = 0;
    while (k < iters) : (k += 1) {
        P.setup(n, k);
        const f = @as(*volatile *const fn () void, &kernel).*;
        const t0 = now();
        f();
        ns += now() - t0;
        h = dig(h, P.digest());
        P.teardown();
        if (k == 0 and iters > 1) ns = 0; // warm-up
    }
    _ = printf("%llu 0 %llu %llu\n", n * iters, h, ns);
    return 0;
}
