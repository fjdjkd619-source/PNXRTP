#!/usr/bin/env python3
"""Stage780 design-only persistence window parser; consumes actual paired Stage776-style owner witness
adapted to profile ON both arms, never a native driver. It must not be used without exact audited donor."""
import collections,json,pathlib,re,sys
MODES=("survival-walk","survival-sprint")
ARMS=("off","off-cold","on","on-cold")
PHASES=("outerPre","preflight","save","entity","blockEntity","physics","ack","coordinatorTail","outerPost")
READY=re.compile(r"^P121_STAGE779B_READY atMs=(\d+) serverTick=(\d+) exact775b=true levelOwner=true$")
ARM=re.compile(r"^P121_STAGE779B_ARM atMs=(\d+) serverTick=(\d+) sameLevel=true sameOwner=true actualProfiler=true$")
REFUSE=re.compile(r"^P121_STAGE779B_REFUSE guard=([A-Za-z0-9_-]+)$")
PERSIST=re.compile(r"^P121_STAGE779_PERSIST id=(\d+) startAtMs=(\d+) endAtMs=(\d+) elapsedNs=(\d+) phaseNs=(\d+(?:,\d+){8}) terminal=(\d+) coordinatorReturn=(\d+) originalReturned=(true|false) valid=(true|false)$")
OWNERARM=re.compile(r"^P121_STAGE763_PROFILE_ARM atMs=(\d+) serverTick=(\d+)$")
OWNERWINDOW=re.compile(r"^P121_STAGE763_PROFILE_WINDOW n=(\d+) startAtMs=(\d+) endAtMs=(\d+) elapsedNs=(\d+) firstServerTick=(\d+) endServerTick=(\d+) ownerSamples=(\d+) lastOwnerTickNs=(\d+) rate=(\d+) phases=([A-Za-z,]+) avgNs=([\d,]+) maxNs=([\d,]+)$")
CAP=512
MAX_WINDOWS_PER_MODE=32
MARGIN_MS=2
def req(b,why):
 if not b:raise AssertionError(why)
def parse(lines):
 ready=[];armed=[];refused=[];limits=[];rows=[];oa=[];ow=[]
 for i,line in enumerate(lines,1):
  if line.startswith("P121_STAGE779B_READY "):
   m=READY.fullmatch(line);req(m,"malformed READY");ready.append((i,int(m[1]),int(m[2])))
  elif line.startswith("P121_STAGE779B_ARM "):
   m=ARM.fullmatch(line);req(m,"malformed ARM");armed.append((i,int(m[1]),int(m[2])))
  elif line.startswith("P121_STAGE779B_REFUSE "):
   m=REFUSE.fullmatch(line);req(m,"malformed REFUSE");refused.append((i,m[1]))
  elif line.startswith("P121_STAGE779_LIMIT "):
   req(line=="P121_STAGE779_LIMIT cap=512","malformed LIMIT");limits.append(i)
  elif line.startswith("P121_STAGE779_PERSIST "):
   m=PERSIST.fullmatch(line);req(m,"malformed persistence row")
   ident,a,b,elapsed=map(int,m.groups()[:4]);ns=list(map(int,m[5].split(',')));term,ret=map(int,m.groups()[5:7]);returned=m[8]=="true";valid=m[9]=="true"
   req(ident==len(rows)+1 and ident<=CAP and 0<a<=b and elapsed>0 and sum(ns)==elapsed and 0<=term<=8 and ret in (0,1,2),"noncontiguous id, invalid interval/phase sum or state")
   req(not rows or a>=rows[-1]["endAtMs"],"serial owner intervals overlap")
   # Valid successful rows have either exact early preflight return (skip phases 2..7) or exact ACK return.
   if valid and returned:
    req(term==8 and ret in (1,2),"returned without original coordinator terminal")
    if ret==1:req(not any(ns[2:8]),"early return claims skipped phases")
   rows.append({"line":i,"id":ident,"startAtMs":a,"endAtMs":b,"elapsedNs":elapsed,"phaseNs":ns,"terminal":term,"return":ret,"returned":returned,"valid":valid,"wallDriftNs":abs((b-a)*10**6-elapsed)})
  elif line.startswith("P121_STAGE779") and not line.startswith("P121_STAGE779B_"):
   raise AssertionError("unknown Stage779 marker")
  elif line.startswith("P121_STAGE779B_"):raise AssertionError("unknown Stage779b marker")
  elif (m:=OWNERARM.fullmatch(line)):oa.append((i,int(m[1]),int(m[2])))
  elif (m:=OWNERWINDOW.fullmatch(line)):
   req(m[10].split(",")[0]=="heartbeat","native owner phase schema")
   ow.append({"line":i,"n":int(m[1]),"startAtMs":int(m[2]),"endAtMs":int(m[3]),"ownerSamples":int(m[7]),"heartbeatAvgNs":int(m[11].split(",")[0]),"heartbeatMaxNs":int(m[12].split(",")[0])})
 req(len(ready)<=1 and len(armed)<=1 and len(refused)<=1 and len(limits)<=1 and len(oa)==1 and len(ow)<=80,"bounded marker counts; original owner profile active both arms")
 req(all(r["n"]==n for n,r in enumerate(ow,1)),"native owner windows contiguous")
 return ready,armed,refused,limits,rows,oa[0],ow
def analyze_arm(lines,state,owner,on):
 ready,armed,refused,limits,rows,oa,ow=parse(lines)
 req(state["stage780ConfiguredFlags"]=={"stage771PrearmTrace":True,"ownerPhaseProfile":True,"ownerPersistProfile":on,"verifyMirror":True,"behaviorChanged":False},"only persistence flag differs")
 req(not owner.get("issues"),"underlying native owner profile issue")
 raw=owner["profileRows"]
 req(len(raw)==len(ow) and all((a["line"],a["n"],a["startAtMs"],a["endAtMs"],a["ownerSamples"],a["avgNs"]["heartbeat"],a["maxNs"]["heartbeat"])==(b["line"],b["n"],b["startAtMs"],b["endAtMs"],b["ownerSamples"],b["heartbeatAvgNs"],b["heartbeatMaxNs"]) for a,b in zip(raw,ow)),"actual owner report rows must match exact raw markers")
 for a,b in zip(ow,ow[1:]):req(a["endAtMs"]==b["startAtMs"],"owner window continuity")
 shared=owner["sharedWindows"];req(set(shared)==set(MODES),"missing actual shared phases")
 selected={m:[r for r in raw if r["sharedPhase"]==m][:MAX_WINDOWS_PER_MODE] for m in MODES}
 req(all(len(v)>=8 for v in selected.values()),"original strict owner witness needs >=8 whole windows/mode")
 if not on:
  req(not ready and not armed and not refused and not limits and not rows,"default OFF must have zero persistence observation markers")
  return {"offZero":True,"selectedOwnerWindows":{m:[r["n"] for r in v] for m,v in selected.items()}}
 req(len(ready)==len(armed)==1 and rows,"actual guard READY/ARM and persistence rows required")
 r,a=ready[0],armed[0]
 req(r[0]<oa[0]<a[0]<rows[0]["line"] and r[1]<=oa[1]<=a[1]<=rows[0]["startAtMs"] and r[2]<=oa[2]<=a[2],"prearm/actual original profiler ARM/explicit exact Level owner ARM ordering")
 req(r[1]<min(lo for lo,hi in shared.values()),"late prearm, not selected")
 req(not limits,"trace cap reached; incomplete coverage is not positive")
 if refused:
  q,guard=refused[0]
  prior=[w for w in ow if w["line"]<q]
  req(guard in ("native-profiler-ended","native-owner") and prior and prior[-1]["endAtMs"]>=max(hi for lo,hi in shared.values()) and all(x["line"]<q for x in rows),"unexpected/early refusal or sample after refusal")
 issues=[];by={};selected_ids=set();partial=set();ambiguous=set();reasons=collections.defaultdict(set)
 for x in rows:
  if not (x["valid"] and x["returned"]):
   reasons[x["id"]].add("invalid-or-failed-original");issues.append("invalid or failed original persistence row "+str(x["id"]))
 for mode,windows in selected.items():
  lower=sum(w["avgNs"]["heartbeat"]*w["ownerSamples"] for w in windows)
  upper=lower+sum(w["ownerSamples"]-1 for w in windows)
  contained=[];ack=[];early=[];per=[]
  for w in windows:
   n=w["n"];lo,hi=w["startAtMs"],w["endAtMs"];prev=oa[0] if n==1 else ow[n-2]["line"]
   actual=[]
   for x in rows:
    st,en=x["startAtMs"],x["endAtMs"]
    if en<lo or st>hi:continue
    if not (x["valid"] and x["returned"]):continue
    if not (lo+MARGIN_MS<st<=en<hi-MARGIN_MS):
     partial.add(x["id"]);reasons[x["id"]].add("boundary-or-margin");continue
    # Synchronous same owner prints between exact adjacent coarse profile records.
    good=True
    if not (prev<x["line"]<w["line"]):
     ambiguous.add(x["id"]);reasons[x["id"]].add("raw-profile-line-bracket");good=False
    if x["wallDriftNs"]>MARGIN_MS*10**6:
     ambiguous.add(x["id"]);reasons[x["id"]].add("wall-monotonic-clock-drift");good=False
    if not good:continue
    req(x["id"] not in selected_ids,"one row selected in multiple windows")
    selected_ids.add(x["id"]);actual.append(x);contained.append(x)
    (ack if x["return"]==2 else early).append(x)
   wl=w["avgNs"]["heartbeat"]*w["ownerSamples"];wu=wl+w["ownerSamples"]-1
   used=sum(x["elapsedNs"] for x in actual)
   if used>wu:issues.append(f"window {n}: selected synchronous wrapper time exceeds native heartbeat integer-average upper bound")
   per.append({"window":n,"rows":[x["id"] for x in actual],"ackRows":sum(x["return"]==2 for x in actual),"heartbeatLowerNs":wl,"heartbeatUpperNs":wu,"wrapperElapsedNs":used,"actualNear":w["physicalNear"],"globalTPS":w["globalTPS"],"levelTPS":w["levelTPS"]})
  if len(ack)<3 or sum(p["ackRows"]>0 for p in per)<2:issues.append(f"{mode}: insufficient successful actual ACK calls in distinct whole motion windows")
  used=sum(x["elapsedNs"] for x in contained)
  if used>upper:issues.append(f"{mode}: selected wrapper timing exceeds native heartbeat upper bound")
  by[mode]={"selectedWindows":[w["n"] for w in windows],"selectedWindowCount":len(windows),"allSharedOwnerWindows":sum(w["sharedPhase"]==mode for w in raw),"perWindow":per,"completeACKCount":len(ack),"earlyCount":len(early),"wrapperElapsedNs":used,"heartbeatLowerNs":lower,"heartbeatUpperNs":upper,"wrapperShareLowerPct":100*used/upper if upper else 0,"ackPhaseSumNs":dict(zip(PHASES,[sum(x["phaseNs"][i] for x in ack) for i in range(9)])),"ackPhaseMaxNs":dict(zip(PHASES,[max((x["phaseNs"][i] for x in ack),default=0) for i in range(9)]))}
 if ambiguous-selected_ids:issues.append("wall/ordinal ambiguity in strictly enclosed candidate rows")
 excluded={}
 for x in rows:
  ident=x["id"]
  if ident in selected_ids:continue
  if not reasons[ident]:
   inside=[w for w in raw if w["startAtMs"]+MARGIN_MS<x["startAtMs"]<=x["endAtMs"]<w["endAtMs"]-MARGIN_MS]
   reasons[ident].add("predeclared-window-cap" if any(w["sharedPhase"] in MODES for w in inside) else "outside-selected-shared-windows")
  excluded[str(ident)]=sorted(reasons[ident])
 return {"ready":r,"armed":a,"refused":refused,"totalRows":len(rows),"allRows":rows,"selectedRows":sorted(selected_ids),"excludedReasons":excluded,"boundaryOrMarginRows":sorted(partial-selected_ids),"ambiguousRows":sorted(ambiguous-selected_ids),"byMode":by,"issues":issues}
def main(root):
 p=pathlib.Path(root)
 owner=json.loads((p/"stage780-owner-phase-witness.json").read_text())
 trace=json.loads((p/"stage780-prearm-trace.json").read_text())
 strict=json.loads((p/"paired-stage780-strict.json").read_text())
 req(owner["specificDiagnosticPositive"] and not owner["issues"] and trace["allActualPrearmSuccess"],"previous exact native owner and prearm parsers must actually pass their diagnostic gate")
 req(strict["allNativeDurableClean"] and not strict["issues"] and not strict["rawDifferences"] and not strict["ackDifferences"],"original strict physical raw/ACK/cold gates must remain")
 arms={};issues=[]
 for m in ARMS:
  d=p/m
  try:arms[m]=analyze_arm((d/"server.log").read_text(errors="replace").splitlines(),json.loads((d/"result.json").read_text()),owner["arms"][m],m.startswith("on"))
  except Exception as e:arms[m]={"issues":[type(e).__name__+": "+str(e)]}
  issues.extend(f"{m}: {x}" for x in arms[m].get("issues",[]))
 return {"scope":"actual exact guarded persistence phase timing only; sampled contribution lower bound not causal or exclusive CPU","arms":arms,"issues":issues,"specificDiagnosticPositive":not issues,"strictPass":owner["strictPass"],"productionAcceptance":False,"selectedForPerformance":False}
def selftest():
 # Raw marker grammar only, synthetic proof of exact phase sums and boundaries; never actual native.
 l=["P121_STAGE779B_READY atMs=900 serverTick=99 exact775b=true levelOwner=true",
    "P121_STAGE763_PROFILE_ARM atMs=1000 serverTick=100",
    "P121_STAGE779B_ARM atMs=1001 serverTick=100 sameLevel=true sameOwner=true actualProfiler=true",
    "P121_STAGE779_PERSIST id=1 startAtMs=1010 endAtMs=1012 elapsedNs=2000000 phaseNs=2000000,0,0,0,0,0,0,0,0 terminal=8 coordinatorReturn=2 originalReturned=true valid=true",
    "P121_STAGE763_PROFILE_WINDOW n=1 startAtMs=1000 endAtMs=2000 elapsedNs=1000000000 firstServerTick=100 endServerTick=120 ownerSamples=20 lastOwnerTickNs=2000000 rate=1 phases=heartbeat,blockLight,timeWeather,mobSpawn,blockUpdates,entities,blockEntities,tickChunks,netSync,cleanup avgNs=200000,1,1,1,1,1,1,1,1,1 maxNs=2000000,1,1,1,1,1,1,1,1,1"]
 req(len(parse(l)[4])==1,"synthetic parse")
 for bad in [l[:3]+[l[3].replace("id=1","id=2")]+l[4:],l[:3]+[l[3].replace("elapsedNs=2000000","elapsedNs=2000001")]+l[4:],l[:3]+[l[3].replace("terminal=8","terminal=9")]+l[4:],l[:3]+[l[3].replace("valid=true","valid=unknown")]+l[4:]]:
  try:parse(bad)
  except AssertionError:pass
  else:raise AssertionError("bad synthetic marker accepted")

 # Full synthetic owner selection, chronological 8+8, ACK coverage and boundary reason.
 def fake(on):
  lines=[];raw=[];ids=0
  if on:lines.append("P121_STAGE779B_READY atMs=900 serverTick=99 exact775b=true levelOwner=true")
  lines.append("P121_STAGE763_PROFILE_ARM atMs=1000 serverTick=100")
  if on:lines.append("P121_STAGE779B_ARM atMs=1001 serverTick=100 sameLevel=true sameOwner=true actualProfiler=true")
  for n in range(1,17):
   lo=1000+(n-1)*1000;hi=lo+1000;mode=MODES[n>8]
   if on and n in (1,2,9,10):
    for j in (10,20):
     ids+=1;st=lo+j
     lines.append(f"P121_STAGE779_PERSIST id={ids} startAtMs={st} endAtMs={st+1} elapsedNs=1000000 phaseNs=0,0,1000000,0,0,0,0,0,0 terminal=8 coordinatorReturn=2 originalReturned=true valid=true")
   if on and n==3:
    ids+=1
    lines.append(f"P121_STAGE779_PERSIST id={ids} startAtMs={lo} endAtMs={lo+1} elapsedNs=1000000 phaseNs=0,1000000,0,0,0,0,0,0,0 terminal=8 coordinatorReturn=1 originalReturned=true valid=true")
   t=100+n*20
   lines.append(f"P121_STAGE763_PROFILE_WINDOW n={n} startAtMs={lo} endAtMs={hi} elapsedNs=1000000000 firstServerTick={t-20} endServerTick={t} ownerSamples=20 lastOwnerTickNs=2000000 rate=1 phases=heartbeat,blockLight,timeWeather,mobSpawn,blockUpdates,entities,blockEntities,tickChunks,netSync,cleanup avgNs=1000000,1,1,1,1,1,1,1,1,1 maxNs=2000000,1,1,1,1,1,1,1,1,1")
   raw.append({"line":len(lines),"n":n,"startAtMs":lo,"endAtMs":hi,"ownerSamples":20,"avgNs":{"heartbeat":1000000},"maxNs":{"heartbeat":2000000},"sharedPhase":mode,"physicalNear":9,"globalTPS":20,"levelTPS":20})
  state={"stage780ConfiguredFlags":{"stage771PrearmTrace":True,"ownerPhaseProfile":True,"ownerPersistProfile":on,"verifyMirror":True,"behaviorChanged":False}}
  owner={"issues":[],"profileRows":raw,"sharedWindows":{MODES[0]:[1000,9000],MODES[1]:[9000,17000]}}
  return lines,state,owner,on
 pos=analyze_arm(*fake(True));req(not pos["issues"] and len(pos["selectedRows"])==8 and pos["excludedReasons"]=={"5":["boundary-or-margin"]},"synthetic full positive/explicit boundary exclusion")
 req(analyze_arm(*fake(False))["offZero"],"synthetic OFF exact")
 print("P121_STAGE780_DESIGN_PARSER synthetic grammar valid+4 negatives, full ON chronological enclosure+boundary and OFF zero; no native")
if __name__=="__main__":
 if sys.argv[1]=="--self-test":selftest()
 else:
  p=pathlib.Path(sys.argv[1])
  try:report=main(p)
  except Exception as e:report={"issues":[type(e).__name__+": "+str(e)],"specificDiagnosticPositive":False,"productionAcceptance":False,"selectedForPerformance":False}
  (p/"stage780-owner-persist-witness.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
  print("P121_STAGE780_PERSIST_RESULT "+json.dumps({k:v for k,v in report.items() if k=="issues" or not isinstance(v,dict)},sort_keys=True))
  req(report["specificDiagnosticPositive"],"owner persistence scope/coverage or prerequisite inconclusive; no retry-to-pass")
