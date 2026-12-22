#include "../../common/common.h"
static u64 N, OUT;
static void setup(u64 n, u64 k) { N = n + k; }
static u64 digest(void) { return OUT; }
static void teardown(void) {}
