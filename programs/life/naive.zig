const h = @import("harness");
const P = struct {
    var n: usize = 0;
    var g: []u8 = undefined;
    pub fn setup(m: u64, k: u64) void { n = m; g = h.new(u8, n * n); for (g, 0..) |*x, i| x.* = @truncate(h.rnd(k, i) & 1); }
    pub fn digest() u64 { return h.digAll(u8, g, h.DIG0); }
    pub fn teardown() void { h.alloc.free(g); }
    fn step(s: []const u8) []u8 {
        const o = h.new(u8, n * n);
        for (0..n) |y| for (0..n) |x| {
            var c: u8 = 0;
            for (0..3) |dy| for (0..3) |dx| {
                if (dy != 1 or dx != 1) c += s[(y + n + dy - 1) % n * n + (x + n + dx - 1) % n];
            };
            o[y * n + x] = @intFromBool(c == 3 or (c == 2 and s[y * n + x] == 1));
        };
        return o;
    }
    pub fn run() void { for (0..8) |_| { const o = step(g); h.alloc.free(g); g = o; } }
};
pub export fn main(argc: c_int, argv: [*][*:0]u8) c_int { return h.harness(P, argc, argv); }
