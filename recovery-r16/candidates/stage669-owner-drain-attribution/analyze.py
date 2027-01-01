#!/usr/bin/env python3
"""Read actual native owner drains without interpreting schedule delay as chunk-generation cost."""
from pathlib import Path
import json,re,sys,math

MARK="P121_STAGE669_DRAIN "
OUTSIDE="P121_STAGE669_OWNER_OUTSIDE "
HB="P121_STAGE669_HEARTBEAT "
PHASES=("survival-walk","survival-sprint")
FIELDS="id seq tid scheduled beginMs endMs elapsedNs remainingBudgetNs limit before after commands queueSeen queueMaxNs commandSumNs maxCommandNs firstCommandNs persistCommands attempts saved already persistNs maxCommandPersistNs firstPersistNs overrunOrdinal overrunStartedLate overrunNs overrunCommandNs overrunPersistNs overrunAttempts overrunSaved".split()

def kv(line,prefix,fields):
    assert line.startswith(prefix),(prefix,line)
    pairs=[x.split("=",1) for x in line[len(prefix):].split()]
    assert all(len(x)==2 for x in pairs),("malformed fields",line)
    row=dict(pairs)
    assert len(pairs)==len(row) and set(row)==set(fields),("fields",row,fields)
    return row

def boolean(s):
    assert s in ("true","false")
    return s=="true"

def read(s):
    drains=[];outside=[];ticks=[]
    for line in s.splitlines():
        if MARK in line:
            row=kv(line.strip(),MARK,FIELDS)
            for k,v in row.items():
                row[k]=boolean(v) if k in ("scheduled","overrunStartedLate") else int(v)
            assert all(v>=0 for k,v in row.items() if k not in ("remainingBudgetNs",)),row
            assert row["id"]>0 and row["seq"]>0 and row["tid"]>0 and row["endMs"]>=row["beginMs"]
            assert row["commands"]<=row["limit"] and row["queueSeen"]==row["commands"],row
            assert 0<=row["firstCommandNs"]<=row["maxCommandNs"]<=row["commandSumNs"]<=row["elapsedNs"],row
            assert row["persistCommands"]<=row["commands"] and row["attempts"]>=row["persistCommands"] and row["saved"]+row["already"]<=row["attempts"],row
            assert 0<=row["firstPersistNs"]<=row["maxCommandPersistNs"]<=row["persistNs"]<=row["commandSumNs"],row
            assert row["firstPersistNs"]<=row["firstCommandNs"] and row["maxCommandPersistNs"]<=row["maxCommandNs"],row
            if row["scheduled"]:
                assert row["limit"]==4 and row["remainingBudgetNs"]<=2_000_000,row
            if row["overrunOrdinal"]:
                assert row["overrunOrdinal"]==row["commands"],("deadline did not stop subsequent command",row)
                assert 0<=row["overrunPersistNs"]<=row["overrunCommandNs"]<=row["maxCommandNs"],row
                assert row["overrunAttempts"]<=row["attempts"] and row["overrunSaved"]<=row["saved"] and row["overrunSaved"]<=row["overrunAttempts"],row
                if not row["overrunStartedLate"]:assert row["overrunNs"]<=row["overrunCommandNs"],row
            else:
                assert not row["overrunStartedLate"] and not any(row[k] for k in ("overrunNs","overrunCommandNs","overrunPersistNs","overrunAttempts","overrunSaved")),row
            if row["commands"]==0:assert not any(row[k] for k in ("queueMaxNs","commandSumNs","persistNs","attempts")),row
            drains.append(row)
        if OUTSIDE in line:
            row=kv(line.strip(),OUTSIDE,("tid","wallMs","elapsedNs","result"))
            assert row["result"] in ("saved","already","failed")
            row={k:int(v) if k!="result" else v for k,v in row.items()}
            assert row["elapsedNs"]>=0 and row["tid"]>0
            outside.append(row)
        if HB in line:
            row=kv(line.strip(),HB,("tid","wallMs","intervalNs"));row={k:int(v) for k,v in row.items()}
            assert row["tid"]>0 and row["intervalNs"]>0
            ticks.append(row)
    for ident in {r["id"] for r in drains}:
        seq=sorted(r["seq"] for r in drains if r["id"]==ident)
        assert seq==list(range(1,1+len(seq))),("drain prefix incomplete",ident,len(seq))
    return drains,outside,ticks

def stat(xs):
    if not xs:return {"n":0,"sumNs":0}
    xs=sorted(xs);return {"n":len(xs),"sumNs":sum(xs),"p50Ns":xs[math.ceil(len(xs)*.5)-1],"p95Ns":xs[math.ceil(len(xs)*.95)-1],"maxNs":xs[-1]}

def phase_bounds(root,names):
    all_bounds={}
    for name in names:
        p=root/(name+".log")
        if not p.exists():return {}
        s=p.read_text(errors="replace")
        starts=re.findall(r"^LOCAL_MOTION_PHASE_START mode=(\S+) [^\n]* startNanos=\d+ wallMs=(\d+)$",s,re.M)
        ends=re.findall(r"^LOCAL_MOTION_PHASE_END mode=(\S+) [^\n]* endNanos=\d+ wallMs=(\d+)$",s,re.M)
        if len(starts)!=2 or len(ends)!=2:return {}
        a,b=dict(starts),dict(ends)
        if set(a)!=set(b) or set(a)!=set(PHASES):return {}
        all_bounds[name]={m:[int(a[m]),int(b[m])] for m in PHASES}
    out={}
    for mode in PHASES:
        lo=max(x[mode][0] for x in all_bounds.values());hi=min(x[mode][1] for x in all_bounds.values())
        if hi>lo:out[mode]=[lo,hi]
    return out

def summarize(drains,outside,ticks,window=None):
    if window:
        a,b=window
        drains=[r for r in drains if a<r["beginMs"]<=r["endMs"]<b]
        outside=[r for r in outside if a<r["wallMs"]<b]
        ticks=[r for r in ticks if a<r["wallMs"]-r["intervalNs"]/1e6<r["wallMs"]<b]
    scheduled=[r for r in drains if r["scheduled"]]
    active=[r for r in scheduled if r["commands"]]
    over=[r for r in active if r["overrunOrdinal"]]
    first=[r for r in over if r["overrunOrdinal"]==1]
    later=[r for r in over if r["overrunOrdinal"]>1]
    hp={r["tid"] for r in ticks};dp={r["tid"] for r in active}
    same=bool(hp and dp) and dp<=hp
    out={"windowMs":window,"allDrains":len(drains),"scheduled":len(scheduled),"closing":len(drains)-len(scheduled),
      "empty":sum(not r["commands"] for r in scheduled),"single":sum(r["commands"]==1 for r in scheduled),"multi":sum(r["commands"]>1 for r in scheduled),
      "commandCount":sum(r["commands"] for r in scheduled),"persistCommands":sum(r["persistCommands"] for r in scheduled),
      "persistAttempts":sum(r["attempts"] for r in scheduled),"saved":sum(r["saved"] for r in scheduled),
      "already":sum(r["already"] for r in scheduled),"outside":outside,
      "drainThreads":sorted(dp),"heartbeatThreads":sorted(hp),"sameOwnerThread":same,
      "scheduledDuration":stat([r["elapsedNs"] for r in active]),"maxCommand":stat([r["maxCommandNs"] for r in active]),
      "queueMax":stat([r["queueMaxNs"] for r in active]),"persistDuration":stat([r["persistNs"] for r in active if r["attempts"]]),
      "heartbeatInterval":stat([r["intervalNs"] for r in ticks]),"deadlineOverruns":len(over),
      "overrunFirst":len(first),"overrunLater":len(later),"overrunStartedLate":sum(r["overrunStartedLate"] for r in over),
      "firstPersistenceOverrun":sum(r["overrunAttempts"]>0 for r in first),"laterPersistenceOverrun":sum(r["overrunAttempts"]>0 for r in later),
      "firstSavedOverrun":sum(r["overrunSaved"]>0 for r in first),"laterSavedOverrun":sum(r["overrunSaved"]>0 for r in later),
      "firstOverrun":stat([r["overrunNs"] for r in first]),"laterOverrun":stat([r["overrunNs"] for r in later]),
      "firstPersistenceOverrunDuration":stat([r["overrunNs"] for r in first if r["overrunAttempts"]]),
      "laterPersistenceOverrunDuration":stat([r["overrunNs"] for r in later if r["overrunAttempts"]])}
    return out

def actual(root):
    out={};fixed={}
    for mode in ("off","on"):
        p=root/mode;r=json.loads((p/"result.json").read_text())
        ds,os,ts=read((p/"server.log").read_text(errors="replace"))
        cd,co,ct=read((p/"cold-server.log").read_text(errors="replace"))
        names=sorted(r["players"]);windows=phase_bounds(p,names)
        motion={m:summarize(ds,os,ts,w) for m,w in windows.items()}
        out[mode]={"seed":r["seed"],"nativeFunctional":r["functionalPass"],"survivalGate":r["survivalMotionGate"],
          "identity":r["offlineIdentityAcceptance"],"inventory":r["inventoryAcceptance"],"recovery":r["combinedRecoveryAcceptance"],
          "tps":r["minTickTps"],"p95":r["p95TickIntervalMs"],"phaseWitnessComplete":set(windows)==set(PHASES),
          "fresh":summarize(ds,os,ts),"cold":summarize(cd,co,ct),"motion":motion,
          "players":{n:[{k:x.get(k) for k in ("mode","packetRate","actualNetBlocks","minNear3x3","minNativeHealth","window6sBelowSix")} for x in r["players"][n]["phases"]] for n in names}}
        fixed[mode]={k:r[k] for k in ("fixedRawProof","fixedAckProof")}
    eq={}
    for key in ("fixedRawProof","fixedAckProof"):
        a,b=fixed["off"][key],fixed["on"][key]
        common=set(a)&set(b)
        eq[key]={"common":len(common),"mismatch":sorted(k for k in common if a[k]!=b[k])}
    out["fixedEquivalence"]=eq
    out["scope"]="Exact observed owner command/batch boundaries; no async, budget change, scheduler optimization or speed claim. Later overrun could only be deferred to another heartbeat; no causal improvement inferred. Tick trace is actual owner identity, not exclusive CPU. Grounded protocol surrogate, not real Bedrock/Nexuz."
    (root/"stage669-drain-attribution.json").write_text(json.dumps(out,indent=2))
    print("P121_STAGE669_DRAIN_ACTUAL",json.dumps(out,sort_keys=True))
    for mode in ("off","on"):
        assert out[mode]["fresh"]["scheduled"]>0,("missing actual owner drain",mode)
        assert any(p["saved"]>0 and p["sameOwnerThread"] and p["deadlineOverruns"]>0 for p in out[mode]["motion"].values()),("no actual in-motion owner save/overrun witness",mode)
    assert all(v["common"]>0 and not v["mismatch"] for v in eq.values()),eq

def selftest():
    row={k:0 for k in FIELDS}
    row.update(id=1,seq=1,tid=7,scheduled="true",beginMs=100,endMs=110,elapsedNs=10_000_000,remainingBudgetNs=1_900_000,limit=4,before=3,after=2,commands=1,queueSeen=1,queueMaxNs=50,commandSumNs=9_000_000,maxCommandNs=9_000_000,firstCommandNs=9_000_000,persistCommands=1,attempts=1,saved=1,persistNs=8_000_000,maxCommandPersistNs=8_000_000,firstPersistNs=8_000_000,overrunOrdinal=1,overrunStartedLate="false",overrunNs=7_000_000,overrunCommandNs=9_000_000,overrunPersistNs=8_000_000,overrunAttempts=1,overrunSaved=1)
    def line(r):return MARK+" ".join(f"{k}={v}" for k,v in r.items())
    hb=HB+"tid=7 wallMs=120 intervalNs=15000000"
    ds,os,ts=read(line(row)+"\n"+hb)
    q=summarize(ds,os,ts,[90,130]);assert q["sameOwnerThread"] and q["saved"]==1 and q["firstSavedOverrun"]==1 and q["laterSavedOverrun"]==0
    assert summarize(ds,os,ts,[101,130])["saved"]==0
    two=dict(row,seq=2,beginMs=130,endMs=140,commands=2,queueSeen=2,firstCommandNs=100_000,firstPersistNs=0,overrunOrdinal=2)
    ds,os,ts=read(line(row)+"\n"+line(two)+"\n"+hb)
    assert summarize(ds,os,ts)["laterSavedOverrun"]==1
    bad=(dict(row,commands=2,queueSeen=2),dict(row,seq=2),dict(row,queueSeen=0),dict(row,persistNs=11_000_000),dict(row,limit=5),dict(row,overrunNs=10_000_000))
    for r in bad:
        try:read(line(r))
        except AssertionError:pass
        else:raise AssertionError(("false trace accepted",r))
    print("P121_STAGE669_ANALYZER_CONTRACT_PASS")
if __name__=="__main__":
    selftest() if sys.argv[1]=="--selftest" else actual(Path(sys.argv[1]))
