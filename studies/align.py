"""Alignment settings x (normal + 8 random function orders) for lean-native's programs, small input, one core.
Run after runner/layouts.py, whose objects it links again. Usage: align.py <native-benchmarks checkout> <out.json>"""
import sys,os,subprocess,random,json,statistics as st,concurrent.futures as cf
from pathlib import Path
N=Path(sys.argv[1]).resolve(); out=Path(sys.argv[2]).resolve(); sys.path.insert(0,str(N/"runner")); import bench,build; from suite import PROGRAMS,ONE,X86
f=lambda *a:["-Wl,-mllvm,"+x for x in a]
S={"none":[],"loops32":f("-align-loops=32"),"loops64":f("-align-loops=64"),"funcs64":f("-align-all-functions=6"),"both64":f("-align-loops=64","-align-all-functions=6")}
L=N/"build/layouts"; O=N/"build/align"; O.mkdir(parents=True,exist_ok=True); leanc=build.tools()["leanc"]
def link(a):
    p,k,s=a; w=L/p/"work"
    r=subprocess.run([leanc,"-O3","-flto=thin","-ffat-lto-objects","-Wl,--fat-lto-objects",w/"lnir.o",w/"stock.o",*S[k],*([f"-Wl,--shuffle-sections=.text*={s}"] if s else []),"-o",O/f"{p}.{k}.{s}"],capture_output=True,text=True)
    if r.returncode: raise SystemExit(r.stderr[-800:])
with cf.ThreadPoolExecutor(6) as ex: list(ex.map(link,[(p,k,s) for p in PROGRAMS for k in S for s in range(9)]))
for p in PROGRAMS:
    assert (O/f"{p}.none.0").read_bytes()==(L/f"{p}.lean_native").read_bytes(),p
    if len({(O/f"{p}.{k}.0").read_bytes() for k in S})<len(S): print(f"note: {p}: two settings give the same program")
if X86: subprocess.run(["cp",L/"probe",O/"probe"],check=True)
os.sched_setaffinity(0,bench.away()); bench.B=O; probe=bench.Probe() if X86 else None; random.seed(3); res={}
def run(p,name,n,k):
    for _ in range(40):
        a=probe(ONE) if probe else 0; r,why=bench.execute(p,name,n,k,ONE); a=max(a,probe(ONE)) if probe else 0
        if not why and probe and probe.slowdown(a,1)>bench.PROBE_LIMIT: why="slow probe"
        if not why: return r,a
        bench.wait_quiet(ONE)
    raise SystemExit(f"{p}/{name}: disturbed 40 times in a row: {why}")
todo=list(PROGRAMS); worst={}
for turn in range(5):
    for p in todo:
        n=PROGRAMS[p][0]; k=4
        while (ns:=int(run(p,"none.0",n,k)[0][3]))<5e6: k*=4
        k=1+max(3,round(18e6*(k-1)/ns)); t={(a,s):[] for a in S for s in range(9)}; dig=set(); w=0
        for _ in range(5):
            q=list(t); random.shuffle(q)
            for a,s in q: r,x=run(p,f"{a}.{s}",n,k); w=max(w,x); t[a,s].append(int(r[3])/(k-1)); dig.add(r[2])
        if len(dig)!=1: raise SystemExit(f"WRONG ANSWER {p}")
        m={a:[st.median(t[a,s]) for s in range(9)] for a in S}; res[p]=m; worst[p]=w; base=st.median(m["none"][1:])
        print(f"ALIGN {p:15}"+" | ".join(f"{a} {st.median(x[1:])/base:.2f} worst {max(x)/base:.2f} spread {max(x)/min(x):.2f}" for a,x in m.items()),flush=True); out.write_text(json.dumps(res))
    todo=[p for p in todo if probe and probe.slowdown(worst[p],1)>bench.PROBE_LIMIT]
    if not todo: break
else: raise SystemExit("not quiet")
print("ALIGN DONE")
