const h = @import("harness");
const P = struct {
    var n: u64 = 0;
    var out: u64 = 0;
    pub fn setup(m: u64, k: u64) void { n = m + k; }
    pub fn digest() u64 { return out; }
    pub fn teardown() void {}
    fn divisorSum(x: u64) u64 {
        var acc: u64 = 0;
        for (0..x) |i| { const d = i + 1; if (x % d == 0) acc +%= d; }
        return acc;
    }
    pub fn run() void { out = divisorSum(n); }
};
pub export fn main(argc: c_int, argv: [*][*:0]u8) c_int { return h.harness(P, argc, argv); }
