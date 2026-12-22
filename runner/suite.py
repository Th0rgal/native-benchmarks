"""What is measured. Sizes: small runs in every version, large only where it is practical."""
import os
FAST = [5, 6, 7, 8, 9, 15, 16, 17, 18, 19]  # Cortex-X925 cores of the DGX Spark
ONE = [5]
# program: (small n, large n, True if the naive algorithm is practical at the large size)
PROGRAMS = {
    "divisor_sum": (1_000_000, 1_000_000_000_000, False),
    "walsh_hadamard": (1024, 1 << 20, False),
    "max_subarray": (2000, 1 << 24, False),
    "pipeline": (100_000, 1 << 24, True),
    "chacha20": (16384, 1 << 26, True),
    "matmul": (96, 2048, False),
    "life": (64, 4096, True),
    "histogram": (16384, 1 << 26, False),
    "compaction": (100_000, 1 << 24, True),
    "lower_bound": (4096, 1 << 22, False),
    "crc32c": (16384, 1 << 26, True),
    "nqueens": (7, 14, False),
    "expr_trees": (10, 20, True),
}
GPU = ["chacha20", "matmul", "life", "histogram", "compaction"]
# naive programs whose lean-native build is fast enough for the large size, extended as the compiler improves
NATIVE_LARGE = [p for p, (_, _, naive) in PROGRAMS.items() if naive] + ["divisor_sum", "max_subarray", "matmul"]
NATIVE_THREADS = ["divisor_sum", "max_subarray", "chacha20", "matmul"]  # lean-native output that uses threads
NATIVE_GPU = ["matmul"]  # lean-native output that uses the GPU

if os.environ.get("BASELINE"):  # lean-native without algorithm rewrites: naive speed, one thread
    NATIVE_LARGE, NATIVE_THREADS, NATIVE_GPU = [p for p, (_, _, naive) in PROGRAMS.items() if naive], [], []

def cells():
    """(program, cell, n, cpus, [(implementation, iterations)])"""
    for p, (small, large, naive) in PROGRAMS.items():
        yield p, "small-1core", small, ONE, [(i, 8) for i in ("c_naive", "rust", "zig", "lean_stock", "lean_native", "c_expert")] + [("python", 2)]
        slow = ["c_naive", "rust", "zig", "lean_stock"] if naive else []
        native = ["lean_native"] if p in NATIVE_LARGE else []
        yield p, "large-1core", large, ONE, [(i, 3) for i in slow + native + ["c_expert"]]
        yield p, "large-10core", large, FAST, [(i, 6) for i in ["c_expert"] + (["lean_native"] if p in NATIVE_THREADS else [])]
        if p in GPU:
            yield p, "large-gpu", large, FAST, [(i, 6) for i in ["cuda"] + (["lean_native_gpu"] if p in NATIVE_GPU else [])]
