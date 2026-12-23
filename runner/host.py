"""Which machine is this? Only the two published kinds may be named, from evidence that the machine itself gives."""
import os, platform, subprocess
from pathlib import Path
LEAN_CI, SPARK = "lean.ci virtual machine", "NVIDIA DGX Spark (GB10)"
def machine(arch, cmdline, flags, gpu):
    # The lean.ci engine boots its virtual machines with this kernel argument.
    if arch == "x86_64" and "boost.mode=custom_vm" in cmdline.split(): return LEAN_CI
    if arch == "aarch64" and "GB10" in gpu: return SPARK
    return f"other {arch} {'virtual machine' if 'hypervisor' in flags.split() else 'machine'}"
def field(name): return next((l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.split(":")[0].strip() == name), "")
def gpu_name():
    try: return subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
    except OSError: return ""
def describe():
    arch, cpu = platform.machine(), field("model name"); gpu = "" if arch == "x86_64" else gpu_name()
    m = machine(arch, Path("/proc/cmdline").read_text(), field("flags"), gpu)
    if m == SPARK: return {"machine": m, "cpu": "10x Cortex-X925 + 10x Cortex-A725", "kernel": platform.release(), "gpu": gpu}
    return {"machine": m, **({"core": "Zen 5"} if field("vendor_id") == "AuthenticAMD" and field("cpu family") == "26" else {}), "cpu": cpu or arch, "vcpus": os.cpu_count(), "kernel": platform.release(), **({"gpu": gpu} if gpu else {})}
def problem(result, expected=None):
    """Why a result file cannot stand for a published machine, or None."""
    m = result["host"]["machine"]
    if m not in ((expected,) if expected else (LEAN_CI, SPARK)): return f"measured on: {m} ({result['host'].get('cpu')})"
    if result.get("target_cpu", "default") != "default": return f"built with TARGET_CPU={result['target_cpu']}"
def missing(result):
    """Planned cells without a complete measurement. A file that does not say what was planned is not complete either."""
    if "planned" not in result: return ["the file does not say which cells were planned"]
    done = {f"{c['program']}/{c['cell']}" for c in result["cells"] if c["complete"]}
    return [c for c in result["planned"] if c not in done]
