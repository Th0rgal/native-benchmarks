const h = @import("harness");
const P = struct {
    var keys: []u32 = undefined;
    var qs: []u32 = undefined;
    var out: []u32 = undefined;
    pub fn setup(n: u64, k: u64) void {
        keys = h.new(u32, n); qs = h.new(u32, n / 4);
        const gap = 4000000000 / n; var acc: u32 = 0;
        for (keys, 0..) |*x, i| { acc += @intCast(h.rnd(k, i) % gap); x.* = acc; }
        for (qs, 0..) |*x, i| x.* = @intCast(h.rnd(k + 1000, i) % (@as(u64, acc) + 2));
    }
    pub fn digest() u64 { return h.digAll(u32, out, h.DIG0); }
    pub fn teardown() void { h.alloc.free(keys); h.alloc.free(qs); h.alloc.free(out); }
    fn lowerBound(q: u32) u32 {
        for (keys, 0..) |x, i| if (x >= q) return @intCast(i);
        return @intCast(keys.len);
    }
    pub fn run() void { out = h.new(u32, qs.len); for (out, qs) |*o, q| o.* = lowerBound(q); }
};
pub export fn main(argc: c_int, argv: [*][*:0]u8) c_int { return h.harness(P, argc, argv); }
