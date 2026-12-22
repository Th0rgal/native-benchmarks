const h = @import("harness");
const P = struct {
    const T = union(enum) { lit: u32, add: [2]*T, mul: [2]*T };
    var t: *T = undefined;
    fn mk(v: T) *T { const p = h.alloc.create(T) catch @panic("out of memory"); p.* = v; return p; }
    fn build(seed: u64, d: u64, id: u64) *T {
        const x = h.rnd(seed, id);
        if (d == 0) return mk(.{ .lit = @truncate(x) });
        const kids = [2]*T{ build(seed, d - 1, 2 * id), build(seed, d - 1, 2 * id + 1) };
        return if (x & 1 == 0) mk(.{ .add = kids }) else mk(.{ .mul = kids });
    }
    fn drop(p: *T) void { switch (p.*) { .lit => {}, .add, .mul => |c| { drop(c[0]); drop(c[1]); } } h.alloc.destroy(p); }
    fn go(d: u64, p: *const T) u64 {
        return switch (p.*) { .lit => |v| h.dig(d, v), .add => |c| go(go(h.dig(d, 1), c[0]), c[1]), .mul => |c| go(go(h.dig(d, 2), c[0]), c[1]) };
    }
    pub fn setup(n: u64, k: u64) void { t = build(k, n, 1); }
    pub fn digest() u64 { return go(h.DIG0, t); }
    pub fn teardown() void { drop(t); }
    fn pass(p: *const T) *T {
        return switch (p.*) { .lit => |v| mk(.{ .lit = v *% 3 +% 1 }), .add => |c| mk(.{ .add = .{ pass(c[1]), pass(c[0]) } }), .mul => |c| mk(.{ .mul = .{ pass(c[1]), pass(c[0]) } }) };
    }
    pub fn run() void { for (0..8) |_| { const u = pass(t); drop(t); t = u; } }
};
pub export fn main(argc: c_int, argv: [*][*:0]u8) c_int { return h.harness(P, argc, argv); }
