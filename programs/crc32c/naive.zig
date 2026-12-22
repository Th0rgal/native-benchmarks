const h = @import("harness");
const P = struct {
    var a: []u8 = undefined;
    var out: u32 = 0;
    pub fn setup(n: u64, k: u64) void { a = h.new(u8, n); for (a, 0..) |*x, i| x.* = @truncate(h.rnd(k, i)); }
    pub fn digest() u64 { return out; }
    pub fn teardown() void { h.alloc.free(a); }
    pub fn run() void {
        var c: u32 = 0xffffffff;
        for (a) |b| { c ^= b; for (0..8) |_| c = if (c & 1 == 1) (c >> 1) ^ 0x82f63b78 else c >> 1; }
        out = ~c;
    }
};
pub export fn main(argc: c_int, argv: [*][*:0]u8) c_int { return h.harness(P, argc, argv); }
