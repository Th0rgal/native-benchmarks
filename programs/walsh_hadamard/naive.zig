const h = @import("harness");
const P = struct {
    var a: []u32 = undefined;
    var out: []u32 = undefined;
    pub fn setup(n: u64, k: u64) void { a = h.new(u32, n); for (a, 0..) |*x, i| x.* = @truncate(h.rnd(k, i)); }
    pub fn digest() u64 { return h.digAll(u32, out, h.DIG0); }
    pub fn teardown() void { h.alloc.free(a); h.alloc.free(out); }
    pub fn run() void {
        out = h.new(u32, a.len);
        for (out, 0..) |*o, i| {
            var acc: u32 = 0;
            for (a, 0..) |x, j| acc = if (@popCount(i & j) & 1 == 1) acc -% x else acc +% x;
            o.* = acc;
        }
    }
};
pub export fn main(argc: c_int, argv: [*][*:0]u8) c_int { return h.harness(P, argc, argv); }
