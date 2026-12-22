const h = @import("harness");
const P = struct {
    var a: []i32 = undefined;
    var out: i64 = 0;
    pub fn setup(n: u64, k: u64) void { a = h.new(i32, n); for (a, 0..) |*x, i| x.* = @as(i32, @intCast(h.rnd(k, i) % 2001)) - 1000; }
    pub fn digest() u64 { return @bitCast(out); }
    pub fn teardown() void { h.alloc.free(a); }
    pub fn run() void {
        var best: i64 = 0;
        for (0..a.len) |i| {
            var s: i64 = 0;
            for (a[i..]) |x| { s += x; if (s > best) best = s; }
        }
        out = best;
    }
};
pub export fn main(argc: c_int, argv: [*][*:0]u8) c_int { return h.harness(P, argc, argv); }
