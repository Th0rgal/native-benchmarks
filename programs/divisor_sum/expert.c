#include "io.h"
// divisors come in pairs (d, n/d) with d <= sqrt n
static void run(void) {
    u64 n = N, acc = 0, d = 1;
    for (; d * d < n; d++) if (n % d == 0) acc += d + n / d;
    if (d * d == n) acc += d;
    OUT = acc;
}
