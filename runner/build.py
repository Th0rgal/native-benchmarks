"""Build every program and record exactly how. Usage: runner/build.py [program ...]

Starts from nothing: binaries of an earlier build are deleted, and build.json lists only what this run built.
If a version does not compile the others are still built, build.json names it, and the exit code is 1.
Only a prototype in a run to be published may fail on some programs: the results then give the reason."""
import concurrent.futures as cf, hashlib, json, os, subprocess, sys
from pathlib import Path
from suite import EXTRA, PROGRAMS, GPU, X86, NO_RATTLE, RATTLE_COMMIT, LANES, PUBLISH, lanes, wanted
ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "build"
LEAN_NATIVE = Path(os.environ.get("LEAN_NATIVE_DIR") or ROOT.parent / "lean-native").resolve()
LANES_DIR = Path(os.environ.get("LANES_DIR") or ROOT.parent / "lanes").resolve()
MORE = {l["id"]: l for l in LANES[1:] if PUBLISH and l["id"] in lanes() and wanted(l["id"])}  # configurations of lean-native next to the first
def checkout(i): return LANES_DIR / i if i in MORE else LEAN_NATIVE
def compiler(i): return checkout(i) / ".lake/build/bin/lean-native"
NIXPKGS = "a349d4b3ce421fa2a68b233bf13609665ebf0884"  # clang 23.1.5
CPU = os.environ.get("TARGET_CPU") or ("znver5" if X86 else "cortex-x925")
CFLAGS = [f"-march={CPU}"] if X86 else [f"-mcpu={CPU}+crc+aes+sha2+sha3"]
USE_RATTLE = X86 and not NO_RATTLE and wanted("rattle")
RATTLE = Path(os.environ.get("RATTLE_DIR") or ROOT.parent / "rattle/rattle").resolve()
def sh(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    if r.returncode:
        out = r.stdout + r.stderr; first = next((l for l in out.splitlines() if "error:" in l or l.startswith("error")), "")
        raise SystemExit(f"FAILED: {' '.join(map(str, cmd))}\n{first}\n{out[-3000:]}")
    return r.stdout + r.stderr
def sha256(path): return hashlib.file_digest(open(path, "rb"), "sha256").hexdigest()
def check_cpu():
    """Zen 5 code dies with an illegal instruction elsewhere, and only in some programs."""
    if not X86 or os.environ.get("TARGET_CPU"): return
    cpu = dict(l.split(":", 1) for l in open("/proc/cpuinfo").read().split("\n\n")[0].replace("\t", "").splitlines())
    if cpu["vendor_id"].strip() != "AuthenticAMD" or cpu["cpu family"].strip() != "26" or "avx512f" not in cpu["flags"].split():
        raise SystemExit("This is not a Zen 5 CPU, which the published x86 results use. Set TARGET_CPU=native to test the suite here; do not publish those times with the lean.ci ones.")
def nix_clang():
    # Unwrapped: the Nix wrapper adds -march=armv8-a and frame pointers, which would slow C down.
    out = sh(["nix", "build", "--no-link", "--print-out-paths", f"nixpkgs/{NIXPKGS}#llvmPackages_latest.clang-unwrapped"]).split()
    return next(f"{o}/bin/clang" for o in out if os.path.exists(f"{o}/bin/clang"))
def lean_wanted():
    """The Lean that lean-native is built with, for stock Lean too: lean-native links the library of whatever `lean` it finds, and does not check it."""
    f = LEAN_NATIVE / "lean-toolchain"
    if f.exists(): return f.read_text().strip()
    if wanted("lean_native"): raise SystemExit(f"{LEAN_NATIVE} is not a lean-native checkout: set LEAN_NATIVE_DIR")
    return "leanprover/lean4:v4.36.0"
def lean_version(t): return sh([t["lean"], "--version"], cwd=ROOT).strip()  # an elan proxy answers for the current folder; stock Lean runs in this one
def check_lean(t):
    want = lean_wanted().split(":")[-1].removeprefix("v"); have = lean_version(t) if os.path.exists(t["lean"]) else "not there"
    if not have.split(",")[0].endswith((f" {want}", f"-{want}")): raise SystemExit(f"This needs Lean {want}, as {LEAN_NATIVE} does if it is there, and {t['lean']} is {have}. Install it, or set LEAN_TOOLCHAIN.")
def tools():
    clang = os.environ.get("CLANG") or nix_clang()
    lean = Path(os.environ.get("LEAN_TOOLCHAIN") or Path(os.environ.get("ELAN_HOME") or Path.home() / ".elan") / "toolchains" / lean_wanted().replace("/", "--").replace(":", "---")).absolute() / "bin"
    return {"clang": clang, "rustc": os.environ.get("RUSTC", "rustc"), "zig": os.environ.get("ZIG", "zig"), "nvcc": "nvcc",
            "lean": str(lean / "lean"), "leanc": str(lean / "leanc"), "lean_native": str(LEAN_NATIVE / ".lake/build/bin/lean-native")}
def lean_source(p):
    f = B / f"{p}.lean"
    f.write_text("".join((ROOT / q).read_text() for q in ("common/harness.lean.head", f"programs/{p}/naive.lean", "common/harness.lean.tail")))
    return f
def rattle_source(p):
    """Rattle compiles the Rust program unchanged, except that it wants the harness inside the crate's folder."""
    d = B / f"{p}.rattle.src"; d.mkdir(exist_ok=True)
    (d / "harness.rs").write_text((ROOT / "common/harness.rs").read_text())
    s = (ROOT / "programs" / p / "naive.rs").read_text(); head = '#[path = "../../common/harness.rs"] mod harness;'
    assert head in s
    (d / "main.rs").write_text(s.replace(head, "mod harness;")); return d / "main.rs"
ALLOCATOR = """#include <errno.h>
#include <stddef.h>
#include <stdlib.h>
#include "%s/include/lean/mimalloc.h"
void lean_internal_panic_out_of_memory(void) { abort(); }
void *malloc(size_t n) { return mi_malloc(n); }
void free(void *p) { mi_free(p); }
void *calloc(size_t n, size_t s) { return mi_calloc(n, s); }
void *realloc(void *p, size_t n) { return mi_realloc(p, n); }
void *reallocarray(void *p, size_t n, size_t s) { return mi_reallocarray(p, n, s); }
void *aligned_alloc(size_t a, size_t n) { return mi_aligned_alloc(a, n); }
void *memalign(size_t a, size_t n) { return mi_memalign(a, n); }
int posix_memalign(void **p, size_t a, size_t n) { return mi_posix_memalign(p, a, n); }
void *valloc(size_t n) { return mi_valloc(n); }
void *pvalloc(size_t n) { return mi_pvalloc(n); }
size_t malloc_usable_size(void *p) { return mi_usable_size(p); }
"""
def lean_allocator(t, out):
    """What to link so that a C program and the C library use the allocator of Lean's own objects (mimalloc, from stock Lean's libleanrt.a). The program is compiled as without it."""
    top = Path(sh([t["lean"], "--print-prefix"]).strip()); o = out / "alloc.o"; (out / "alloc.c").write_text(ALLOCATOR % top)
    sh([t["clang"], "-O3", "-fno-builtin", "-c", out / "alloc.c", "-o", o]); return [o, top / "lib/lean/libleanrt.a", *(top / "lib" / f"lib{x}.a" for x in ("c++", "c++abi", "unwind"))]
def rattle_files(): return [RATTLE / "build/rattle"] + [RATTLE / f"bazel-bin/library/{c}/{c}.rti" for c in RATTLE_LIBS]
RATTLE_LIBS = ["core", "os", "access", "heap", "global", "alloc", "std"]
TOOLS = {"c_naive": ["clang"], "c_naive_lean_alloc": ["clang", "lean"], "c_expert": ["clang"], "rust": ["rustc"], "zig": ["zig"], "lean_stock": ["lean"], "lean_native": ["lean", "lean-native"], "rattle": ["rattle"], "cuda": ["nvcc"]}
IMPLS = ("c_naive", "c_naive_lean_alloc", "c_expert", "rust", "zig", "lean_stock", "lean_native", "rattle", "cuda")
def commands(p, t): return [(i, c) for i, c in all_commands(p, t) if wanted(i)] + ([("c_naive_lean_alloc", [[t["clang"], "-O3", *CFLAGS, "-pthread", ROOT / f"programs/{p}/naive.c", *lean_allocator(t, B), "-lm", "-o", B / f"{p}.c_naive_lean_alloc"]])] if EXTRA else [])
def all_commands(p, t):
    d = ROOT / "programs" / p
    c = [t["clang"], "-O3", *CFLAGS, "-pthread", "-lm"]
    yield "c_naive", [c + [d / "naive.c", "-o", B / f"{p}.c_naive"]]
    yield "c_expert", [c + [d / ("expert_x86.c" if X86 and (d / "expert_x86.c").exists() else "expert.c"), "-o", B / f"{p}.c_expert"]]
    yield "rust", [[t["rustc"], "-C", "opt-level=3", "-C", f"target-cpu={CPU}", "-C", "codegen-units=1", "-o", B / f"{p}.rust", d / "naive.rs"]]
    yield "zig", [[t["zig"], "build-exe", "-O", "ReleaseFast", f"-mcpu={CPU.replace(chr(45), chr(95))}", "-lc", "--dep", "harness", f"-Mroot={d}/naive.zig", f"-Mharness={ROOT}/common/harness.zig", f"-femit-bin={B}/{p}.zig"]]
    src = lean_source(p)
    yield "lean_stock", [[t["lean"], "-c", f"{src}.c", src], [t["leanc"], "-O3", "-DNDEBUG", f"-march={CPU}" if X86 else f"-mcpu={CPU}", "-o", B / f"{p}.lean_stock", f"{src}.c"]]
    yield "lean_native", [[t["lean_native"], "build-exe", src, "-o", B / f"{p}.lean_native", "--backend=hybrid", "--lto=thin", "--enable-dataflow", "--no-kernel", "--backend-receipt", B / f"{p}.receipt.json"]]
    for i in MORE: yield i, [[compiler(i), "build-exe", src, "-o", B / f"{p}.{i}", "--backend=hybrid", "--lto=thin", "--enable-dataflow", "--backend-receipt", B / f"{p}.{i}.receipt.json"]]
    if USE_RATTLE:
        libs = RATTLE_LIBS
        yield "rattle", [[RATTLE / "build/rattle", "build", "--unproved", "-O3", "--crate-name", p, "--output", B / f"{p}.rattle", "--library-crates", ",".join(libs),
                          *[f"{c}={RATTLE}/bazel-bin/library/{c}/{c}.rti" for c in libs], f"{p}={rattle_source(p)},core,std"]]
    if p in GPU:
        yield "cuda", [[t["nvcc"], "-O3", "-std=c++17", "--extended-lambda", "-arch=sm_121", "-Xcompiler", "-Wno-unused-function", "-o", B / f"{p}.cuda", d / "expert.cu"]]
def replaced(receipt):
    """Whether lean-native put a prepared kernel in place of a loop. The production lane says that it does not."""
    return receipt.exists() and json.loads(receipt.read_text()).get("kernel", {}).get("path") == "kernel"
def may_fail(i):
    """A prototype that cannot compile a program does not stop a run: the reason is recorded in place of a time."""
    return i in MORE
NON_SWITCH_ENV = (
    "LEAN_NATIVE_DIR", "LEAN_NATIVE_TELEMETRY", "LEAN_NATIVE_CACHE_DISABLE",
    "LEAN_NATIVE_CACHE_DIR", "LEAN_NATIVE_REMOTE_READONLY",
    "LEAN_NATIVE_COLAB_TOKEN", "LEAN_NATIVE_COLAB_API_URL",
)
SAFE_VALUE_SWITCHES = (
    "LEAN_NATIVE_E2", "LEAN_NATIVE_GPU", "LEAN_NATIVE_MARCH", "LEAN_NATIVE_RULES",
    "LEAN_NATIVE_USE_PREBUILT_OLEAN", "LEAN_NATIVE_INGEST_MUTANT", "LEAN_NATIVE_PGO", "LEAN_NATIVE_LTO",
)
def switches():
    """Settings that change what lean-native generates. Unknown or credential-like values are redacted fail-closed."""
    def fmt(k, v): return v if k in SAFE_VALUE_SWITCHES and v.isascii() and 0 < len(v) <= 32 and all(c.isalnum() or c in "_.-" for c in v) else "<redacted>"
    return {k: fmt(k, v) for k, v in sorted(os.environ.items()) if k.startswith("LEAN_NATIVE_") and k not in NON_SWITCH_ENV and not k.startswith("LEAN_NATIVE_COLAB_")}
def check_lanes(git):
    """A run to be published is made with exactly the commits and settings that lanes.json names."""
    if switches(): raise SystemExit(f"PUBLISH=1 sets the switches itself: unset {', '.join(switches())}")
    for l in LANES:
        if (l["id"] in MORE or l is LANES[0]) and wanted(l["id"]) and (have := git(checkout(l["id"]))) != l["commit"]: raise SystemExit(f"{checkout(l['id'])} is at {have}, and lanes.json names {l['commit']} for {l['id']}")
def check_fresh(t, LEAN_NATIVE=LEAN_NATIVE, targets=("lean-native",), files=()):
    """The compiler, and what it reads when it runs, has to come from the commit that is recorded, not from what was checked out before."""
    if gone := [f for f in files if not (LEAN_NATIVE / f).exists()]: raise SystemExit(f"{LEAN_NATIVE} has no {', '.join(gone)}: see \"Publish a run\" in README.md")
    r = subprocess.run([str(Path(t["lean"]).parent / "lake"), "build", "--no-build", *targets], cwd=LEAN_NATIVE, capture_output=True, text=True, env={**os.environ, "PATH": f"{Path(t['lean']).parent}:{os.environ['PATH']}"})
    if r.returncode: raise SystemExit(f"lean-native in {LEAN_NATIVE} is not built from the files checked out there: run `lake build {' '.join(targets)}`\n{(r.stdout + r.stderr)[-600:]}")
def main(only):
    B.mkdir(exist_ok=True); (ROOT / "results").mkdir(exist_ok=True)
    check_cpu(); t = tools(); git = lambda d: sh(["git", "-C", d, "describe", "--always", "--dirty", "--abbrev=40"]).strip()
    if USE_RATTLE and (have := git(RATTLE)) != RATTLE_COMMIT: raise SystemExit(f"Rattle is at {have}, the suite pins {RATTLE_COMMIT}")
    if unknown := set(only) - set(PROGRAMS): raise SystemExit(f"no such program: {', '.join(sorted(unknown))}")
    if wanted("lean_native") or wanted("lean_stock") or EXTRA: check_lean(t)
    if PUBLISH: check_lanes(git)
    if wanted("lean_native"): check_fresh(t, LEAN_NATIVE, *([LANES[0]["build"], LANES[0].get("files", [])] if PUBLISH else []))
    for i in MORE:
        if (a := (checkout(i) / "lean-toolchain").read_text()) != (b := (LEAN_NATIVE / "lean-toolchain").read_text()): raise SystemExit(f"{i} needs {a.strip()} and lean_native {b.strip()}: they cannot share one run")
        check_fresh(t, checkout(i), MORE[i]["build"], MORE[i].get("files", []))
    env = {**os.environ, "LEAN_NATIVE_TELEMETRY": "off", "LEAN_NUM_THREADS": "1",
           "PATH": f"{Path(t['lean']).parent}:{os.environ['PATH']}", "ZIG_LOCAL_CACHE_DIR": str(B / "zig-cache"), "ZIG_GLOBAL_CACHE_DIR": str(B / "zig-cache")}
    for f in [B / "build.json", B / "probe"] + [B / f"{p}.{i}{x}" for p in PROGRAMS for i in (*IMPLS, *(l["id"] for l in LANES[1:])) for x in ("", ".receipt.json")]: f.unlink(missing_ok=True)
    for p in PROGRAMS: (B / f"{p}.receipt.json").unlink(missing_ok=True)
    jobs = [(p, i, cs) for p in only or PROGRAMS for i, cs in commands(p, t)]; failed = {}
    def job(j):
        out = B / f"{j[0]}.{j[1]}"
        try:
            for c in j[2]: sh(c, env={**env, "LEAN_NATIVE_CACHE_DISABLE": "1", **MORE[j[1]]["switches"]} if j[1] in MORE else env, cwd=checkout(j[1]) if j[1].startswith("lean_native") else ROOT)
            if not out.exists(): raise SystemExit("the compiler wrote no program")
            if j[1].startswith("lean_native") and not (out.parent / f"{out.name.removesuffix('.lean_native')}.receipt.json").exists(): raise SystemExit("lean-native wrote no receipt, so nothing says whether a kernel replaced a loop")
            if j[1] == "lean_native" and replaced(B / f"{j[0]}.receipt.json"): raise SystemExit("a loop was replaced by a kernel, although --no-kernel was given")
        except SystemExit as e: out.unlink(missing_ok=True); failed[f"{j[0]}/{j[1]}"] = "\n".join(l[:300] for l in (str(e).split("\n", 1)[-1].strip() or "failed without a message").splitlines()[:8])
    if X86: sh([t["clang"], "-O2", "-pthread", "-o", B / "probe", ROOT / "common/probe.c"])
    with cf.ThreadPoolExecutor(int(os.environ.get("JOBS", 4))) as ex: list(ex.map(job, jobs))
    rel = lambda c: str(c).replace(str(ROOT), ".").replace(str(LEAN_NATIVE), "$LEAN_NATIVE_DIR").replace(str(LANES_DIR), "$LANES_DIR")
    version = {"clang": lambda: sh([t["clang"], "--version"]).splitlines()[0], "rustc": lambda: sh([t["rustc"], "--version"]).strip(), "zig": lambda: sh([t["zig"], "version"]).strip(),
               "lean": lambda: lean_version(t), "rattle": lambda: git(RATTLE), "nvcc": lambda: sh([t["nvcc"], "--version"]).splitlines()[-1], "lean-native": lambda: git(LEAN_NATIVE)}
    used = {x for i, xs in TOOLS.items() if wanted(i) and (i != "c_naive_lean_alloc" or EXTRA) and (i != "rattle" or USE_RATTLE) and (i != "cuda" or GPU) for x in xs}
    info = {"versions": {**{k: v() for k, v in version.items() if k in used}, "python": sys.version.split()[0]},
            "target_cpu": os.environ.get("TARGET_CPU") or "default",
            **({"lean_native": {"sha256": sha256(t["lean_native"]), "switches": switches()}} if wanted("lean_native") else {}),
            **({"lanes": {l["id"]: {"commit": l["commit"], "kind": l["kind"], "switches": l["switches"], "sha256": sha256(compiler(l["id"]))} for l in LANES if (l["id"] in MORE or l is LANES[0]) and wanted(l["id"])}} if PUBLISH else {}),
            "binaries": {f"{p}/{i}": sha256(B / f"{p}.{i}") for p, i, _ in jobs if f"{p}/{i}" not in failed}, "failed": dict(sorted(failed.items())),
            **({"rattle_files": {str(f.relative_to(RATTLE)): sha256(f) for f in rattle_files()}} if USE_RATTLE else {}),
            "commands": {f"{p}/{i}": [" ".join(map(rel, c)) for c in cs] for p, i, cs in jobs}}
    (B / "build.json").write_text(json.dumps(info, indent=1))
    print(f"built {len(jobs) - len(failed)} of {len(jobs)} binaries"); print(json.dumps(info["versions"], indent=1))
    for k, why in sorted(failed.items()): print(f"NOT BUILT {k}: " + why.splitlines()[0].strip())
    if none := [i for i in MORE if all(f"{p}/{i}" in failed for p in only or PROGRAMS)]: print(f"{', '.join(none)} compiled nothing: is everything that it needs built? See README.md")
    return bool(none) or any(not may_fail(k.split("/")[1]) for k in failed)
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
