const h = @import("harness");
const P = struct {
    var a: []u8 = undefined;
    var out: []u32 = undefined;
    pub fn setup(n: u64, k: u64) void { a = h.new(u8, n); for (a, 0..) |*x, i| { const r = h.rnd(k, i); x.* = @truncate(((r & 255) * ((r >> 8) & 255)) >> 8); } }
    pub fn digest() u64 { return h.digAll(u32, out, h.DIG0); }
    pub fn teardown() void { h.alloc.free(a); h.alloc.free(out); }
    pub fn run() void {
        out = h.new(u32, 256);
        for (out, 0..) |*o, b| { var c: u32 = 0; for (a) |x| { if (x == b) c += 1; } o.* = c; }
    }
};
pub export fn main(argc: c_int, argv: [*][*:0]u8) c_int { return h.harness(P, argc, argv); }
