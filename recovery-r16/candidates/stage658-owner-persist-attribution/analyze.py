#!/usr/bin/env python3
"""Stage658: exact owner persistence call boundaries, no inferred scheduler cause.
Fresh motion uses intersection of native client wall-time phase markers; excludes
calls/ticks straddling a boundary. Same hosted clock, not a remote sync assumption.
"""
from pathlib import Path
import json,re,sys,math

MARK="P121_OWNER_PERSIST_TRACE "
TICK="P121_OWNER_HEARTBEAT "
ROW=re.compile(r"^P121_OWNER_PERSIST_TRACE tid=(\d+) x=(-?\d+) z=(-?\d+) beginMs=(\d+) endMs=(\d+) elapsedNs=(\d+) cpuNs=(-?\d+) result=(\w+) valid=(true|false) preLocks=(\d+) preWaitNs=(\d+) preHoldNs=(\d+) rootWall=([\d,-]+) rootCpu=([\d,-]+) ackWall=([\d,-]+) ackCpu=([\d,-]+)$")
HB=re.compile(r"^P121_OWNER_HEARTBEAT tid=(\d+) wallMs=(\d+) intervalNs=(\d+)$")
START=re.compile(r"LOCAL_MOTION_PHASE_START mode=(\S+) [^\n]* startNanos=(\d+) wallMs=(\d+)")
END=re.compile(r"LOCAL_MOTION_PHASE_END mode=(\S+) [^\n]* endNanos=(\d+) wallMs=(\d+)")
PHASE=("survival-walk","survival-sprint")
ROOT=("preflight","nativeSave","intentConfirmPhysics","postSaveAck")
ACK=("lockWait","digest","readApplied","capacityPreflight","appendFrameHistory","indexAndFinally")
def arr(v,n):
 a=list(map(int,v.split(",")));assert len(a)==n
 assert all(x>=-1 for x in a)
 seq=[x for x in a if x!=-1]
 assert seq==sorted(seq)
 return a
def read(log):
 rows=[];ticks=[]
 for line in log.splitlines():
  if MARK in line:
   m=ROW.fullmatch(line.strip());assert m,("malformed owner row",line)
   tid,x,z,a,b,w,c,result,valid,n,wait,hold,rw,rc,aw,ac=m.groups()
   tid,x,z,a,b,w,c,n,wait,hold=map(int,(tid,x,z,a,b,w,c,n,wait,hold))
   assert valid=="true" and result in ("saved","applied","stale","failed") and a<=b and c>=0
   rw,rc,aw,ac=arr(rw,5),arr(rc,5),arr(aw,7),arr(ac,7)
   assert rw[0]==rc[0]==0 and max(rw+aw)<=w and max(rc+ac)<=c
   assert all((u==-1)==(v==-1) for u,v in zip(rw+aw,rc+ac))
   if result=="saved":
    assert min(rw+rc)>=0 and min(aw[:4]+ac[:4]+[aw[-1],ac[-1]])>=0 and aw[0]>=rw[3] and aw[-1]<=rw[4]
    assert n in (1,2) and wait+hold<=rw[1]
    assert (aw[4]<0)==(aw[5]<0),"partial append"
   if result=="applied":
    assert rw[1]>=0 and all(v==-1 for v in rw[2:]+aw)
   rows.append(dict(tid=tid,coord=[x,z],beginMs=a,endMs=b,elapsedNs=w,cpuNs=c,result=result,
    preLocks=n,preWaitNs=wait,preHoldNs=hold,rootWall=rw,rootCpu=rc,ackWall=aw,ackCpu=ac))
  if TICK in line:
   m=HB.fullmatch(line.strip());assert m,("malformed heartbeat",line)
   tid,b,interval=map(int,m.groups());assert interval>0
   ticks.append(dict(tid=tid,endMs=b,intervalNs=interval))
 return rows,ticks
def stat(v):
 if not v:return {"n":0,"totalNs":0}
 v=sorted(v)
 return {"n":len(v),"totalNs":sum(v),"p50Ns":v[math.ceil(.5*len(v))-1],"p95Ns":v[math.ceil(.95*len(v))-1],"maxNs":v[-1]}
def summarize(rows,ticks,bounds=None):
 if bounds:
  a,b=bounds
  rows=[r for r in rows if a<r["beginMs"]<=r["endMs"]<b]
  ticks=[t for t in ticks if a<t["endMs"]-t["intervalNs"]/1e6<t["endMs"]<b]
 owner={t["tid"] for t in ticks}
 saved=[r for r in rows if r["result"]=="saved"]
 # tick thread identity mandatory to infer owner-thread attribution in actual motion.
 same=all(r["tid"] in owner for r in saved) if bounds else None
 out={"boundsMs":bounds,"saved":len(saved),"rows":len(rows),"results":{k:sum(r["result"]==k for r in rows) for k in ("saved","applied","stale","failed")},
      "ownerThreads":sorted({r["tid"] for r in rows}),"heartbeatThreads":sorted(owner),"sameOwnerThread":same,
      "heartbeatInterval":stat([t["intervalNs"] for t in ticks]),"totalWall":stat([r["elapsedNs"] for r in saved]),
      "totalCpu":stat([r["cpuNs"] for r in saved]),"preLockWait":stat([r["preWaitNs"] for r in saved]),
      "preLockHold":stat([r["preHoldNs"] for r in saved]),"preLockCount":sum(r["preLocks"] for r in saved),
      "ackLockHold":stat([r["ackWall"][-1]-r["ackWall"][1] for r in saved]),
      "root":{},"ack":{},"newAppendCalls":sum(r["ackWall"][4]>=0 for r in saved)}
 for names,field in ((ROOT,"root"),(ACK,"ack")):
  for i,name in enumerate(names):
   eligible=[r for r in saved if r[field+"Wall"][i]>=0 and r[field+"Wall"][i+1]>=0]
   out[field][name]={"wall":stat([r[field+"Wall"][i+1]-r[field+"Wall"][i] for r in eligible]),
     "cpu":stat([r[field+"Cpu"][i+1]-r[field+"Cpu"][i] for r in eligible])}
 if bounds:out["completePersistWallFraction"]=out["totalWall"]["totalNs"]/((bounds[1]-bounds[0])*1e6)
 return out
def bounds(root,names):
 all_bounds={}
 for name in names:
  log=(root/(name+".log")).read_text(errors="replace")
  s=START.findall(log); e=END.findall(log)
  assert len(s)==len(e)==2
  begin={m:int(t) for m,_,t in s};end={m:int(t) for m,_,t in e}
  assert set(begin)==set(end)==set(PHASE) and begin[PHASE[0]]<end[PHASE[0]]<=begin[PHASE[1]]<end[PHASE[1]]
  all_bounds[name]={m:[begin[m],end[m]] for m in PHASE}
 overlap={}
 for m in PHASE:
  lo=max(d[m][0] for d in all_bounds.values());hi=min(d[m][1] for d in all_bounds.values())
  assert hi>lo,(m,"nonoverlapping actual phase")
  overlap[m]=[lo,hi]
 return overlap
def arm(root):
 r=json.loads((root/"result.json").read_text())
 names=sorted(r["players"]);b=bounds(root,names)
 fresh,ticks=read((root/"server.log").read_text(errors="replace"))
 cold,ct=read((root/"cold-server.log").read_text(errors="replace"))
 result={"seed":r["seed"],"players":{name:[{k:t.get(k) for k in ("mode","packetRate","actualForwardBlocks","minNear3x3","groundedSamples","sampleCount","route")} for t in v["phases"]] for name,v in r["players"].items()},
         "nativeFunctional":r["functionalPass"],"survivalGate":r["survivalMotionGate"],"minTickTps":r["minTickTps"],"p95TickIntervalMs":r["p95TickIntervalMs"],
         "fresh":summarize(fresh,ticks),"cold":summarize(cold,ct),"motion":{m:summarize(fresh,ticks,b[m]) for m in PHASE}}
 return result
def main():
 root=Path(sys.argv[1]);out={"off":arm(root/"off"),"on":arm(root/"on"),
  "scope":"Actual inclusive owner-call time; lock wait and hold measured at native acquisition/exit; root CPU and wall not exclusive server-wide shares. Exact same-thread heartbeat identity required. ACK data operations retained; CPU vs wall does not identify OS deschedule vs native I/O. Only complete calls within overlapping client phase times; ground route stalls are not successful sprint evidence."}
 print("P121_STAGE658_OWNER_PERSIST_ACTUAL",json.dumps(out,sort_keys=True))
 (root/"owner-persist-actual.json").write_text(json.dumps(out,indent=2))
 for m in ("off","on"):
  walk=out[m]["motion"]["survival-walk"]
  assert walk["saved"]>0 and walk["preLockCount"]>=walk["saved"] and walk["newAppendCalls"]>0 and walk["sameOwnerThread"],(m,"no actual grounded owner persistence walk witness",walk)
  assert any(t["mode"]=="survival-walk" and t["actualForwardBlocks"]>=90 for ps in out[m]["players"].values() for t in ps),(m,"walk route not proven")
def selftest():
 row="P121_OWNER_PERSIST_TRACE tid=7 x=1 z=-2 beginMs=100 endMs=102 elapsedNs=2000000 cpuNs=900000 result=saved valid=true preLocks=1 preWaitNs=100000 preHoldNs=300000 rootWall=0,500000,900000,1000000,1900000 rootCpu=0,200000,400000,480000,850000 ackWall=1050000,1100000,1400000,1450000,1500000,1700000,1850000 ackCpu=490000,500000,600000,620000,640000,700000,820000"
 hb="P121_OWNER_HEARTBEAT tid=7 wallMs=108 intervalNs=6000000"
 rs,ts=read(row+"\n"+hb)
 q=summarize(rs,ts,[90,115])
 assert q["saved"]==1 and q["sameOwnerThread"] and q["preLockWait"]["totalNs"]==100000
 assert q["root"]["nativeSave"]["wall"]["totalNs"]==400000
 assert q["ack"]["lockWait"]["wall"]["totalNs"]==50000 and q["ack"]["digest"]["cpu"]["totalNs"]==100000
 assert summarize(rs,ts,[101,115])["saved"]==0
 try:read(row.replace("valid=true","valid=false"))
 except AssertionError:pass
 else:raise AssertionError("invalid row accepted")
 print("P121_STAGE658_ANALYZER_CONTRACT_PASS")
if __name__=="__main__":
 if len(sys.argv)==2 and sys.argv[1]=="--selftest":selftest()
 else:main()
