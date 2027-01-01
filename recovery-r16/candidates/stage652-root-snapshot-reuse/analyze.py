from pathlib import Path
import json,re,sys

base=Path(sys.argv[1])
pattern=re.compile(r"P121_ROOT_SNAPSHOT fast=(true|false) thread=(\d+) phase=([012]) n=(\d+) rows=(\d+) avoided=(\d+) avoidedRows=(\d+) shadow=(\d+) shadowRows=(\d+)")
names=("n","rows","avoided","avoidedRows","shadow","shadowRows")
def parse(path,fast,required):
 assert path.is_file(),path
 last={}
 markers=0
 for line in path.read_text(errors="replace").splitlines():
  if "P121_ROOT_SNAPSHOT fast=" not in line:continue
  match=pattern.search(line)
  assert match,(path,line)
  f,thread,phase,*vals=match.groups()
  assert (f=="true")==fast,(path,line)
  row=dict(zip(names,map(int,vals)));key=(int(thread),int(phase))
  n=row["n"]
  assert n>0 and (n==1 or n%1024==0)
  assert 0<=row["shadowRows"]<=row["rows"] and 0<=row["avoidedRows"]<=row["rows"]
  if fast:
   assert row["avoided"]+row["shadow"]==n and row["shadow"]==1+n//256
   assert row["avoidedRows"]+row["shadowRows"]==row["rows"]
  else:
   assert row["avoided"]==row["avoidedRows"]==row["shadow"]==row["shadowRows"]==0
  if key in last:
   assert all(row[k]>=last[key][k] for k in names) and n>last[key]["n"],(path,key,row,last[key])
  last[key]=row;markers+=1
 totals={str(i):{k:sum(r[k] for (t,p),r in last.items() if p==i) for k in names} for i in range(3)}
 if required:
  assert all(t["n"]>0 and t["rows"]>0 for t in totals.values()),(path,"missing actual nonempty phase",totals)
  if fast:
   assert all(t["avoided"]>0 and t["avoidedRows"]>0 and t["shadow"]>0 for t in totals.values()),(path,"missing positive actual snapshot reuse",totals)
 return {"markers":markers,"completedPrefixTotals":totals,"workerPrefixes":{f"{t}:{p}":r for (t,p),r in last.items()}}
results={}
for mode in ("off","on"):
 results[mode]={"fresh":parse(base/mode/"server.log",mode=="on",True),"cold":parse(base/mode/"cold-server.log",mode=="on",False)}
out={"actual":results,"scope":"Per-worker/callsite completed sampled prefixes; no extrapolation to unsampled tails. Native root record factory and initial snapshot unchanged."}
print("P121_STAGE652_ROOT_SNAPSHOT_ACTUAL",json.dumps(out,sort_keys=True))
(base/"root-snapshot-actual.json").write_text(json.dumps(out,indent=2,sort_keys=True))
