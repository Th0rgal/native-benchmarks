const h = @import("harness");
const P = struct {
    var n: u32 = 0;
    var out: u64 = 0;
    const Q = struct { col: u32, next: ?*const Q };
    pub fn setup(m: u64, _: u64) void { n = @intCast(m); }
    pub fn digest() u64 { return out; }
    pub fn teardown() void {}
    fn safe(c: u32, q0: ?*const Q) bool {
        var q = q0; var d: u32 = 1;
        while (q) |p| : (d += 1) { if (p.col == c or p.col + d == c or p.col == c + d) return false; q = p.next; }
        return true;
    }
    fn place(rows: u32, q: ?*const Q) u64 {
        if (rows == 0) return 1;
        var acc: u64 = 0;
        for (0..n) |i| { const c: u32 = @intCast(i); if (safe(c, q)) { const nq = Q{ .col = c, .next = q }; acc += place(rows - 1, &nq); } }
        return acc;
    }
    pub fn run() void { out = place(n, null); }
};
pub export fn main(argc: c_int, argv: [*][*:0]u8) c_int { return h.harness(P, argc, argv); }
