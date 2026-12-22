const h = @import("harness");
const P = struct {
    var n: usize = 0;
    var a: []u32 = undefined;
    var b: []u32 = undefined;
    var out: []u32 = undefined;
    pub fn setup(m: u64, k: u64) void {
        n = m; a = h.new(u32, n * n); b = h.new(u32, n * n);
        for (a, 0..) |*x, i| x.* = @truncate(h.rnd(2 * k, i));
        for (b, 0..) |*x, i| x.* = @truncate(h.rnd(2 * k + 1, i));
    }
    pub fn digest() u64 { return h.digAll(u32, out, h.DIG0); }
    pub fn teardown() void { h.alloc.free(a); h.alloc.free(b); h.alloc.free(out); }
    pub fn run() void {
        out = h.new(u32, n * n);
        for (0..n) |i| for (0..n) |j| {
            var acc: u32 = 0;
            for (0..n) |k| acc +%= a[i * n + k] *% b[k * n + j];
            out[i * n + j] = acc;
        };
    }
};
pub export fn main(argc: c_int, argv: [*][*:0]u8) c_int { return h.harness(P, argc, argv); }
