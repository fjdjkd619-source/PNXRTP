"""Check actual native phase witness alongside Stage645 anchor rows.
Usage: python3 analyze.py path/to/server.log [more logs...]
Pass fresh native logs for the enabled (not control) arm separately by seed.
"""
import json,re,sys
N=13
STAGES=(0,5,10,11)
KINDS=("begin","commit","read","write")
def parse(line,prefix,dims):
 line=line[line.index(prefix):].strip()
 tokens=dict(t.split("=",1) for t in line.split()[1:])
 row={k:int(tokens[k]) for k in ("n","x","z")}
 for k,n in dims.items():
  values=[int(x) for x in tokens[k].split(",")]
  assert len(values)==n,(k,len(values),n)
  row[k]=values
 return row
for file in sys.argv[1:]:
 sources={};roots={}
 for line in open(file,errors="replace"):
  if "P121_SOURCE_STAGE n=" in line:
   r=parse(line,"P121_SOURCE_STAGE ",{"attempts":N,"accepted":N,"nonempty":N,"writes":N,"cpu":16,"wall":16})
   assert r["n"] not in sources
   sources[r["n"]]=r
  if "P121_ROOT_PHASE n=" in line:
   r=parse(line,"P121_ROOT_PHASE ",{"calls":4*N,"samples":4*N,"cpuSamples":4*N,"wall":4*N,"cpu":4*N,"blank":N,"unsupported":N,"waterDecisions":N,"waterOld":N,"waterWrite":N,"waterClear":N})
   assert r["n"] not in roots
   roots[r["n"]]=r
 assert roots and roots.keys()==sources.keys(),("anchor witness mismatch",file,len(roots),len(sources))
 totals={s:{k:{"calls":0,"samples":0,"wallNs":0,"cpuNs":0,"cpuSamples":0} for k in KINDS} for s in STAGES}
 reject={s:{"blank":0,"unsupported":0,"attempts":0,"accepted":0,"nonempty":0,"writes":0,"waterDecisions":0,"waterOld":0,"waterWrite":0,"waterClear":0} for s in STAGES}
 for n,r in roots.items():
  src=sources[n]
  assert (r["x"],r["z"])==(src["x"],src["z"])
  for s in range(N):
   assert 0<=r["blank"][s]+r["unsupported"][s]<=src["attempts"][s]
   if s in STAGES:
    assert r["calls"][s]==src["attempts"][s],("root begin count",n,s)
    assert 0<=r["waterClear"][s]<=r["waterOld"][s]<=r["waterDecisions"][s]<=r["calls"][3*N+s]
    assert 0<=r["waterWrite"][s]<=r["waterDecisions"][s]
    for k in ("blank","unsupported","waterDecisions","waterOld","waterWrite","waterClear"):reject[s][k]+=r[k][s]
    for k in ("attempts","accepted","nonempty","writes"):reject[s][k]+=src[k][s]
   for i,k in enumerate(KINDS):
    slot=i*N+s;c=r["calls"][slot];m=r["samples"][slot];cs=r["cpuSamples"][slot];wall=r["wall"][slot];cpu=r["cpu"][slot]
    assert 0<=cs<=m<=c and wall>=0 and cpu>=0
    if not m:assert wall==0 and cpu==0
    if s not in STAGES: assert c==0
    else:
     if i<2:assert m==c
     else:assert c//16<=m<=(c+15)//16
     t=totals[s][k]
     for key,value in dict(calls=c,samples=m,cpuSamples=cs,wallNs=wall,cpuNs=cpu).items():t[key]+=value
 for s in (0,5):
  for k in ("begin","commit"):
   assert totals[s][k]["calls"]>0 and totals[s][k]["cpuSamples"]>0,("missing actual witness",file,s,k)
 for s in STAGES:
  for k,v in totals[s].items():
   v["estimatedCpuNs"]=(round(v["cpuNs"]*v["calls"]/v["cpuSamples"]) if v["cpuSamples"] else None)
 print("P121_ROOT_PHASE_ACTUAL",json.dumps(dict(file=file,anchors=len(roots),timing=totals,reject=reject),sort_keys=True))
