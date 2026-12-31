from collections import Counter, defaultdict
from pathlib import Path
import json,re,sys,statistics
root=Path(sys.argv[1])
POS=re.compile(r'R16_MOTION_POS name=(R16Fixture[AB]) x=[-\d.]+ y=[-\d.]+ z=[-\d.]+ flying=(true|false)')
NEAR=re.compile(r'P121_NEAR_SAMPLE center=(-?\d+),(-?\d+) ready=(\d+) sent=(\d+) demand=(\d+) holes=\[(.*)\]')
HOLE=re.compile(r'(-?\d+),(-?\d+):([^/]+)/r(-?\d+)/d([01])/s([01])/q([^/]+)/queued([^/]+)/drive([^/]+)/wait(.*?)/age(-?\d+)(?=, |$)')
def audit(path):
 out=defaultdict(lambda: {"samples":0,"readyDeficit":0,"sentDeficit":0,"readyButUnsentLowerBound":0,"nearDemand":0,"holes":0,"unparsedSamples":0,"states":Counter(),"wait":Counter(),"queue":Counter(),"stateDemand":Counter(),"waitDemand":Counter(),"age":defaultdict(list)})
 player=None; flying=False
 for line in path.read_text(errors="replace").splitlines():
  m=POS.search(line)
  if m:
   player=m[1];flying=m[2]=="true";continue
  near=NEAR.search(line)
  if not (player and flying and near):continue
  v=out[player];ready,sent,demand=map(int,near.group(3,4,5))
  v["samples"]+=1;v["readyDeficit"]+=9-ready;v["sentDeficit"]+=9-sent
  v["readyButUnsentLowerBound"]+=max(0,ready-sent);v["nearDemand"]+=demand
  payload=near[6];matches=list(HOLE.finditer(payload))
  if payload and (not matches or ', '.join(m[0] for m in matches)!=payload):
   v["unparsedSamples"]+=1
  for m in matches:
   _,_,state,ceiling,d,s,req,queued,drive,wait,age=m.groups()
   v["holes"]+=1;v["states"][state]+=1;v["wait"][wait]+=1;v["queue"][req+"/"+queued]+=1
   v["stateDemand"][state+"/d"+d]+=1;v["waitDemand"][wait+"/d"+d]+=1
   if int(age)>=0:v["age"][state].append(int(age))
 for p,v in out.items():
  v["age"]={state:{"count":len(a),"p50":statistics.median(a),"p90":sorted(a)[int(.9*(len(a)-1))],"max":max(a)} for state,a in v["age"].items() if a}
  for k in ("states","wait","queue","stateDemand","waitDemand"):v[k]=dict(v[k].most_common(16))
  v["readyDeficitMean"]=round(v["readyDeficit"]/max(1,v["samples"]),3)
  v["sentDeficitMean"]=round(v["sentDeficit"]/max(1,v["samples"]),3)
 return dict(out)
result={}
paths=sorted(root.rglob("server.log"))
assert len(paths)==2,paths
for path in paths:
 r=json.loads(path.with_name("result.json").read_text())
 assert r["dual"] and r["firstJoinNoPrewarm"] and len(r["cpuAffinity"])==3
 observations=audit(path)
 assert set(observations)=={"R16FixtureA","R16FixtureB"} and all(x["samples"]>10 for x in observations.values()),observations
 result[path.parent.name]={"seed":r["seed"],"coTravel":r["coTravel"],"strict":r["strictMotionGate"],"near":observations}
print(json.dumps(result,indent=2))
