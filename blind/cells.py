"""What failed or was disturbed, without a time. Usage: blind/cells.py RESULT.json

The custodian decides about repeats from this list alone (PROTOCOL.md). It leaves out the details of a timeout and of a wrong answer, which would tell a time or the number of iterations."""
import collections, json, re, sys
from pathlib import Path
def lines(res):
    out = []
    for p in res["programs"]:
        out += [f"{p}: {v}: does not compile: {why}" for v, why in res["built"].get(p, {}).get("failed", {}).items()]
        for size in "small", "large":
            c = res["cells"].get(f"{p}/{size}")
            if not c: out.append(f"{p}/{size}: not measured"); continue
            out += [f"{p}/{size}: {v}: {r['failed']}" + (f": {r['detail']}" if r["failed"] == "crash" and r.get("detail") else "") for v, r in c["versions"].items() if "failed" in r]
            why = collections.Counter(re.sub(r"\d+(\.\d+)?", "N", d.split(": ", 1)[1]) for d in c.get("dropped", []))
            if why: out.append(f"{p}/{size}: runs dropped and repeated: " + "; ".join(f"{n} because {w}" for w, n in why.items()))
    return out + [f"{a['cell']}: measured again: {a['why']}" for a in res.get("again", [])]
if __name__ == "__main__": print("\n".join(lines(json.loads(Path(sys.argv[1]).read_text()))) or "Every version of every cell finished, and no run was dropped.")
