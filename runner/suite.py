"""What is measured. Sizes: small runs in every version, large only where it is practical."""
import json, os, platform, time
from pathlib import Path
X86 = platform.machine() == "x86_64"
def one_per_core(limit):
    """The first hardware thread of each core, leaving core 0 to the system."""
    seen, out = set(), []
    for c in sorted(os.sched_getaffinity(0)):
        t = Path(f"/sys/devices/system/cpu/cpu{c}/topology/thread_siblings_list").read_text().strip()
        if t not in seen: seen.add(t); out.append(c)
    return out[1:][:limit]
# DGX Spark: its ten Cortex-X925 cores. lean.ci: up to eight cores of the virtual machine.
FAST = one_per_core(8) if X86 else [c for c in (5, 6, 7, 8, 9, 15, 16, 17, 18, 19) if c in os.sched_getaffinity(0)]
ONE = FAST[:1]
MANY = f"large-{len(FAST)}core"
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
CUDA = ["chacha20", "matmul", "life", "histogram", "compaction"]
GPU = [] if X86 else CUDA
# The configurations of lean-native that are published side by side. The first is the production compiler; build.py takes
# it from LEAN_NATIVE_DIR and the others from LANES_DIR/<id>, and refuses any other commit or settings than these.
# An entry can hold fields that differ per architecture, such as the commit.
def lanes_on(arch, text=None): return [{**{k: v for k, v in l.items() if k not in ("x86_64", "aarch64")}, **l.get(arch, {})} for l in json.loads(text or (Path(__file__).parent / "lanes.json").read_text())]
LANES = lanes_on(platform.machine())
# PUBLISH=1 builds and times all of them, in every cell, for a run that can be published (runner/publish.py).
PUBLISH = os.environ.get("PUBLISH", "") not in ("", "0")
def lanes(arch=platform.machine()): return [l["id"] for l in lanes_on(arch) if arch in l["arch"]]
# Rattle only makes x86-64 Linux programs. NO_RATTLE=1 skips it, for machines without a Rattle build.
NO_RATTLE = os.environ.get("NO_RATTLE", "") not in ("", "0")
# ONLY=c_naive,rust,rattle builds, checks and times just these versions, for example on a CPU without AVX-512.
ONLY = set(filter(None, os.environ.get("ONLY", "").split(",")))
VERSIONS = {"c_naive", "c_naive_lean_alloc", "c_expert", "rust", "zig", "lean_stock", "rattle", "cuda", "python", *(l["id"] for l in LANES)}
if unknown := ONLY - VERSIONS: raise SystemExit(f"ONLY: no such version: {', '.join(sorted(unknown))}")
if (x := ONLY & {l["id"] for l in LANES[1:]}) and not PUBLISH: raise SystemExit(f"ONLY: {', '.join(sorted(x))} needs PUBLISH=1")
if ONLY and "c_naive" not in ONLY: raise SystemExit("ONLY needs c_naive: the answers are compared with it")
def wanted(impl): return not ONLY or impl.removesuffix("_gpu") in ONLY
# Naive C with the allocator of Lean's own objects. It is only made when ONLY names it, and is no part of a whole run:
# ONLY=c_naive,c_naive_lean_alloc runner/build.py, then the same with runner/bench.py --out results/checks/<machine>-lean-allocator.json
EXTRA = "c_naive_lean_alloc" in ONLY
RATTLE_COMMIT = "3237c1496bb7566637d2bacf51c67d8c984d4e56"

RESULTS = f"results/{'runs' if PUBLISH else 'local'}/{time.strftime('%Y-%m-%d', time.gmtime())}-{'lean-ci' if X86 else 'spark'}.json"  # runs/ is only for what can be published

def cells():
    """(program, cell, n, cpus, [(implementation, iterations)])"""
    if ACCEPT: yield from accept_cells(); return  # ONLY chooses what to build; the gate always needs both versions
    for p, cell, n, cpus, impls in all_cells():
        impls = [y for i, k in impls for y in [(i, k)] + ([("c_naive_lean_alloc", k)] if EXTRA and i == "c_naive" else []) if wanted(i)]
        # Where the naive algorithm is too slow, expert C gives the reference answer.
        if impls and (cell.startswith("small") or PROGRAMS[p][2] or wanted("c_expert")): yield p, cell, n, cpus, impls
# ACCEPT=1 times lean-native against the expert in every cell, for runner/accept.py.
ACCEPT = os.environ.get("ACCEPT", "") not in ("", "0")
def applicable(many=MANY, gpu=GPU):
    """Every case in which lean-native has to match the expert: (program, cell, expert, lean-native)."""
    for p in PROGRAMS:
        for cell in ("small-1core", "large-1core", many): yield p, cell, "c_expert", "lean_native"
        if p in gpu: yield p, "large-gpu", "cuda", "lean_native_gpu"
def accept_cells():
    for p, cell, expert, native in applicable():
        small, one = cell.startswith("small"), cell.endswith("-1core")
        yield p, cell, PROGRAMS[p][0 if small else 1], ONE if one else FAST, [(i, 8 if small else 3 if one else 6) for i in (expert, native)]
def contents(x86, native, rattle=True, every=False):
    """(program, cell, versions) of a whole run. Without `every`, lean-native only runs where the naive algorithm is practical."""
    many = f"large-{8 if x86 else 10}core"
    for p, (_, _, naive) in PROGRAMS.items():
        simple = ["c_naive", "rust", "zig", "lean_stock"]; r = ["rattle"] if x86 and rattle else []
        yield p, "small-1core", simple + native + ["c_expert"] + r + ["python"]
        yield p, "large-1core", (simple + r if naive else []) + (native if naive or every else []) + ["c_expert"]
        yield p, many, ["c_expert"] + (native if every else [])
        if not x86 and p in CUDA: yield p, "large-gpu", ["cuda"] + ([f"{i}_gpu" for i in native] if every else [])
def all_cells():
    for p, cell, impls in contents(X86, lanes() if PUBLISH else ["lean_native"], not NO_RATTLE, PUBLISH):
        small, one = cell.startswith("small"), cell.endswith("-1core")
        yield p, cell if one or cell.endswith("gpu") else MANY, PROGRAMS[p][0 if small else 1], ONE if one else FAST, [(i, 2 if i == "python" else 8 if small else 3 if one else 6) for i in impls]
