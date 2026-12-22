const h = @import("harness");
const P = struct {
    var a: []u32 = undefined;
    var out: []u32 = undefined;
    var m: usize = 0;
    pub fn setup(n: u64, k: u64) void { a = h.new(u32, n); for (a, 0..) |*x, i| x.* = @truncate(h.rnd(k, i)); }
    pub fn digest() u64 { return h.digAll(u32, out[0..m], h.dig(h.DIG0, m)); }
    pub fn teardown() void { h.alloc.free(a); h.alloc.free(out); }
    pub fn run() void {
        out = h.new(u32, 16); m = 0;
        for (a) |x| if (x % 3 == 0) {
            if (m == out.len) out = h.alloc.realloc(out, 2 * m) catch @panic("out of memory");
            out[m] = x; m += 1;
        };
    }
};
pub export fn main(argc: c_int, argv: [*][*:0]u8) c_int { return h.harness(P, argc, argv); }
