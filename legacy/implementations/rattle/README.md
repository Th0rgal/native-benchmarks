// Rattle implementation placeholder matching the identical 3-field digest contract.
// Tracked against upstream https://github.com/anthropics/rattle (verified RFC zlib/adler32 & self-hosted -O3 backend).
//
// Build on lean.ci once the Rattle toolchain is provisioned or bootstrapped:
//   rattle build --release implementations/rattle/bench.rtl -o build/bench_rattle
//
// Contract: stdout = "<work_units> 0 <digest_u64>"
// Mode 1: sum_squares(n)   - wrapping u64 sum_{i=0}^{n-1} i*i
// Mode 2: mixsum(n)        - wrapping u64 sum_{i=0}^{n-1} splitmix64(i)
// Mode 3: adler32(n)       - RFC 1950 Adler-32 over byte stream b[k] = (k*131 + 17) & 0xFF
