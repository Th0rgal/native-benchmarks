"""Build every program and record exactly how. Usage: runner/build.py [program ...]"""
import concurrent.futures as cf, json, os, subprocess, sys
from pathlib import Path
from suite import PROGRAMS, GPU, X86, NO_RATTLE
ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "build"
LEAN_NATIVE = Path(os.environ.get("LEAN_NATIVE_DIR", ROOT.parent / "lean-native")).resolve()
NIXPKGS = "a349d4b3ce421fa2a68b233bf13609665ebf0884"  # clang 23.1.5
CPU = "znver5" if X86 else "cortex-x925"
CFLAGS = [f"-march={CPU}"] if X86 else [f"-mcpu={CPU}+crc+aes+sha2+sha3"]
RATTLE = Path(os.environ.get("RATTLE_DIR", ROOT.parent / "rattle/rattle")).resolve()
def sh(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    if r.returncode: raise SystemExit(f"FAILED: {' '.join(map(str, cmd))}\n{(r.stdout + r.stderr)[-3000:]}")
    return r.stdout + r.stderr
def nix_clang():
    # Unwrapped: the Nix wrapper adds -march=armv8-a and frame pointers, which would slow C down.
    out = sh(["nix", "build", "--no-link", "--print-out-paths", f"nixpkgs/{NIXPKGS}#llvmPackages_latest.clang-unwrapped"]).split()
    return next(f"{o}/bin/clang" for o in out if os.path.exists(f"{o}/bin/clang"))
def tools():
    clang = os.environ.get("CLANG") or nix_clang()
    lean = Path(os.environ.get("LEAN_TOOLCHAIN") or Path(os.environ["ELAN_HOME"]) / "toolchains/leanprover--lean4---v4.36.0") / "bin"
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
def commands(p, t):
    d = ROOT / "programs" / p
    c = [t["clang"], "-O3", *CFLAGS, "-pthread", "-lm"]
    yield "c_naive", [c + [d / "naive.c", "-o", B / f"{p}.c_naive"]]
    yield "c_expert", [c + [d / ("expert_x86.c" if X86 and (d / "expert_x86.c").exists() else "expert.c"), "-o", B / f"{p}.c_expert"]]
    yield "rust", [[t["rustc"], "-C", "opt-level=3", "-C", f"target-cpu={CPU}", "-C", "codegen-units=1", "-o", B / f"{p}.rust", d / "naive.rs"]]
    yield "zig", [[t["zig"], "build-exe", "-O", "ReleaseFast", f"-mcpu={CPU.replace(chr(45), chr(95))}", "-lc", "--dep", "harness", f"-Mroot={d}/naive.zig", f"-Mharness={ROOT}/common/harness.zig", f"-femit-bin={B}/{p}.zig"]]
    src = lean_source(p)
    yield "lean_stock", [[t["lean"], "-c", f"{src}.c", src], [t["leanc"], "-O3", f"-march={CPU}" if X86 else f"-mcpu={CPU}", "-o", B / f"{p}.lean_stock", f"{src}.c"]]
    yield "lean_native", [[t["lean_native"], "build-exe", src, "-o", B / f"{p}.lean_native", "--backend=hybrid", "--lto=thin", "--enable-dataflow", "--backend-receipt", B / f"{p}.receipt.json"]]
    if X86 and not NO_RATTLE:
        libs = ["core", "os", "access", "heap", "global", "alloc", "std"]
        yield "rattle", [[RATTLE / "build/rattle", "build", "--unproved", "-O3", "--crate-name", p, "--output", B / f"{p}.rattle", "--library-crates", ",".join(libs),
                          *[f"{c}={RATTLE}/bazel-bin/library/{c}/{c}.rti" for c in libs], f"{p}={rattle_source(p)},core,std"]]
    if p in GPU:
        yield "cuda", [[t["nvcc"], "-O3", "-std=c++17", "--extended-lambda", "-arch=sm_121", "-Xcompiler", "-Wno-unused-function", "-o", B / f"{p}.cuda", d / "expert.cu"]]
def main(only):
    B.mkdir(exist_ok=True); (ROOT / "results").mkdir(exist_ok=True)
    t = tools()
    env = {**os.environ, "LEAN_NATIVE_TELEMETRY": "off", "LEAN_NUM_THREADS": "1",
           "PATH": f"{Path(t['lean']).parent}:{os.environ['PATH']}", "ZIG_LOCAL_CACHE_DIR": str(B / "zig-cache"), "ZIG_GLOBAL_CACHE_DIR": str(B / "zig-cache")}
    jobs = [(p, i, cs) for p in only or PROGRAMS for i, cs in commands(p, t)]
    def job(j):
        for c in j[2]: sh(c, env=env, cwd=LEAN_NATIVE if j[1] == "lean_native" else ROOT)
    with cf.ThreadPoolExecutor(int(os.environ.get("JOBS", 4))) as ex: list(ex.map(job, jobs))
    git = lambda d: sh(["git", "-C", d, "describe", "--always", "--dirty", "--abbrev=40"]).strip()
    rel = lambda c: str(c).replace(str(ROOT), ".").replace(str(LEAN_NATIVE), "$LEAN_NATIVE_DIR")
    info = {"versions": {"clang": sh([t["clang"], "--version"]).splitlines()[0], "rustc": sh([t["rustc"], "--version"]).strip(), "zig": sh([t["zig"], "version"]).strip(),
                         "lean": sh([t["lean"], "--version"]).strip(), **(({} if NO_RATTLE else {"rattle": git(RATTLE)}) if X86 else {"nvcc": sh([t["nvcc"], "--version"]).splitlines()[-1]}), "lean-native": git(LEAN_NATIVE), "python": sys.version.split()[0]},
            "commands": {f"{p}/{i}": [" ".join(map(rel, c)) for c in cs] for p in PROGRAMS for i, cs in commands(p, t)}}
    old = B / "build.json"
    old.write_text(json.dumps(info, indent=1))
    print(f"built {len(jobs)} binaries"); print(json.dumps(info["versions"], indent=1))
if __name__ == "__main__": main(sys.argv[1:])
