"""Keep what was measured. Usage: runner/pack.py OUT_DIR results/runs/FILE.json [more result or log files]

Writes OUT_DIR/native-benchmarks-<date>.tar.xz with the binaries, build.json, receipts and the given files,
split into parts of at most 19 MiB, and SHA256SUMS. Refuses if a result file was measured with other binaries.
Restore with: cat *.tar.xz.part-* | tar xJ"""
import hashlib, json, os, sys, tarfile
import host
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
B = ROOT / os.environ.get("BUILD", "build"); PART = 19 << 20
def main(out, files):
    out = Path(out); out.mkdir(parents=True, exist_ok=True); files = [Path(f).resolve() for f in files]
    info = json.loads((B / "build.json").read_text()); date = "unmeasured"
    for f in files:
        if f.suffix == ".json" and "cells" in (r := json.loads(f.read_text())):
            if r.get("binaries") != info["binaries"]: raise SystemExit(f"{f}: measured with other binaries than {B}")
            date = r["date"].replace(":", "")
    bins = [B / k.replace("/", ".") for k in info["binaries"]]
    bad = [b.name for b, h in zip(bins, info["binaries"].values()) if hashlib.sha256(b.read_bytes()).hexdigest() != h]
    if bad: raise SystemExit(f"changed since runner/build.py: {', '.join(bad)}")
    name = out / f"native-benchmarks-{date}.tar.xz"
    with tarfile.open(name, "w:xz") as t:
        for f in sorted({*bins, B / "build.json", *B.glob("*.receipt.json"), *([B / "probe"] if (B / "probe").exists() else [])}): t.add(f, f"build/{f.name}")
        for f in files: t.add(f, f"files/{f.name}")
    data = name.read_bytes(); name.unlink(); parts = []
    for i in range(0, len(data), PART): p = Path(f"{name}.part-{i // PART:02}"); p.write_bytes(data[i:i + PART]); parts.append(p)
    (out / "SHA256SUMS").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in parts))
    for f in files:
        if f.suffix == ".json" and "cells" in (r := json.loads(f.read_text())) and (gone := host.missing(r)): print(f"NOTE {f.name} is INCOMPLETE: {', '.join(gone)}")
    print(f"{len(bins)} binaries, {len(data) >> 20} MiB in {len(parts)} part(s) in {out}")
if __name__ == "__main__": main(sys.argv[1], sys.argv[2:])
