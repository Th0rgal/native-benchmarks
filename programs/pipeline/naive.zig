const h = @import("harness");
const P = struct {
    var xs: []u32 = undefined;
    var out: u64 = 0;
    pub fn setup(n: u64, k: u64) void { xs = h.new(u32, n); for (xs, 0..) |*x, i| x.* = @truncate(h.rnd(k, i)); }
    pub fn digest() u64 { return out; }
    pub fn teardown() void { h.alloc.free(xs); }
    pub fn run() void {
        const a = h.new(u32, xs.len);
        defer h.alloc.free(a);
        for (a, xs) |*o, x| o.* = x *% 3 +% 1;
        const b = h.new(u32, xs.len);
        defer h.alloc.free(b);
        var m: usize = 0;
        for (a) |x| if (x & 5 != 0) { b[m] = x; m += 1; };
        const d = h.new(u32, m);
        defer h.alloc.free(d);
        for (d, b[0..m]) |*o, x| o.* = x ^ (x >> 7);
        var acc: u64 = 0;
        for (d) |x| acc +%= x;
        out = acc;
    }
};
pub export fn main(argc: c_int, argv: [*][*:0]u8) c_int { return h.harness(P, argc, argv); }
