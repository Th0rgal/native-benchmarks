const h = @import("harness");
const P = struct {
    var key: [8]u32 = undefined;
    var nonce: [3]u32 = undefined;
    var msg: []u8 = undefined;
    var out: []u8 = undefined;
    pub fn setup(n: u64, k: u64) void {
        msg = h.new(u8, n);
        for (msg, 0..) |*x, i| x.* = @truncate(h.rnd(k, i));
        for (&key, 0..) |*x, i| x.* = @truncate(h.rnd(k + 1000, i));
        for (&nonce, 0..) |*x, i| x.* = @truncate(h.rnd(k + 2000, i));
    }
    pub fn digest() u64 { return h.digAll(u8, out, h.DIG0); }
    pub fn teardown() void { h.alloc.free(msg); h.alloc.free(out); }
    fn rotl(x: u32, comptime r: u5) u32 { return (x << r) | (x >> (32 - @as(u6, r))); }
    fn qr(s: *[16]u32, a: usize, b: usize, c: usize, d: usize) void {
        s[a] +%= s[b]; s[d] = rotl(s[d] ^ s[a], 16);
        s[c] +%= s[d]; s[b] = rotl(s[b] ^ s[c], 12);
        s[a] +%= s[b]; s[d] = rotl(s[d] ^ s[a], 8);
        s[c] +%= s[d]; s[b] = rotl(s[b] ^ s[c], 7);
    }
    fn block(ctr: u32) [16]u32 {
        const s = [16]u32{ 0x61707865, 0x3320646e, 0x79622d32, 0x6b206574, key[0], key[1], key[2], key[3],
            key[4], key[5], key[6], key[7], ctr, nonce[0], nonce[1], nonce[2] };
        var o = s;
        for (0..10) |_| {
            qr(&o, 0, 4, 8, 12); qr(&o, 1, 5, 9, 13); qr(&o, 2, 6, 10, 14); qr(&o, 3, 7, 11, 15);
            qr(&o, 0, 5, 10, 15); qr(&o, 1, 6, 11, 12); qr(&o, 2, 7, 8, 13); qr(&o, 3, 4, 9, 14);
        }
        for (&o, s) |*x, y| x.* +%= y;
        return o;
    }
    pub fn run() void {
        out = h.new(u8, msg.len);
        for (0..msg.len / 64) |b| {
            const ks = block(@as(u32, @truncate(b)) +% 1);
            for (0..64) |i| out[b * 64 + i] = msg[b * 64 + i] ^ @as(u8, @truncate(ks[i / 4] >> @intCast(8 * (i % 4))));
        }
    }
};
pub export fn main(argc: c_int, argv: [*][*:0]u8) c_int { return h.harness(P, argc, argv); }
