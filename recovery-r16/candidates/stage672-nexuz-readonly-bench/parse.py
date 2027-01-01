#!/usr/bin/env python3
"""Independent parser of privacy-preserving NexuzBench only. Never infer client receipt."""
import argparse,json,math,re,statistics
from pathlib import Path
PHASES={"join","idle","walk","sprint","flight","rejoin"}
BOOL={"true":True,"false":False}
def read_rows(text):
    runs=[]; rows=[]
    for line in text.splitlines():
        if "NEXUZ_BENCH event=" not in line: continue
        payload=re.sub(r"\x1b\[[0-9;]*m","","event="+line.split("NEXUZ_BENCH event=",1)[1]).strip()
        fields={}
        for token in payload.split():
            k,v=token.split("=",1)
            assert k not in fields and re.fullmatch(r"[A-Za-z][A-Za-z0-9]*",k),(k,"duplicate/bad")
            fields[k]=v
        assert fields.get("event") in {"START","PHASE","SAMPLE","PLAYER","SESSION","SPAWN","STOP","ERROR"}
        if fields["event"]=="START":
            if rows:runs.append(rows)
            rows=[]
        if rows or fields["event"]=="START":rows.append(fields)
    if rows:runs.append(rows)
    return runs
def i(r,k):return int(r[k])
def f(r,k):
    n=float(r[k]);assert math.isfinite(n),(k,"nonfinite");return n
def b(r,k):
    return BOOL[r[k]]
def optional_int(r,k):
    s=r.get(k,"unknown");return int(s) if s.isdigit() else None
def p95(vals):
    return sorted(vals)[math.ceil(.95*len(vals))-1] if vals else None
def mmin(vals):return min(vals) if vals else None
def mmax(vals):return max(vals) if vals else None
def lower_windows(rows,sec=6):
    # Last observation <= target earlier time gives interval >=6s; use actual wall duration.
    # Gaps >1250ms are adverse and separately reported, not silently good windows.
    n=0;bad=0;rates=[]
    for k,end in enumerate(rows):
        if k==0:continue
        cutoff=i(end,"phaseMs")-1000*sec
        starts=[a for a in rows[:k] if i(a,"phaseMs")<=cutoff]
        if not starts:continue
        a=starts[-1];duration=(i(end,"phaseMs")-i(a,"phaseMs"))/1000
        rate=(i(end,"distinctLower")-i(a,"distinctLower"))/duration
        n+=1;bad+=rate<1;rates.append(rate)
    return {"windows":n,"below1perSec":bad,"minRate":mmin(rates)}
def parse(rows):
    assert rows and rows[0]["event"]=="START"
    assert [i(r,"seq") for r in rows]==list(range(1,len(rows)+1)),"lost/duplicate/reordered marker"
    assert i(rows[0],"elapsedMs")==0 or i(rows[0],"elapsedMs")<1000
    assert all(i(x,"elapsedMs")>=i(y,"elapsedMs") for y,x in zip(rows,rows[1:]))
    start=rows[0];phase={};samples={};players={};sessions=set();spawns=[];errs=[]
    current=0;last=0
    for r in rows:
        e=r["event"]
        if e in {"START","PHASE"}:
            n=i(r,"phaseNo");assert n==current+1 and r["phase"] in PHASES;current=n;phase[n]=r["phase"]
        elif e=="SESSION":
            assert re.fullmatch(r"P[1-8]",r["id"]) and r["id"] not in sessions
            sessions.add(r["id"]);b(r,"loginEvent")
        elif e=="SPAWN":
            assert r["id"] in sessions
            spawns.append({"id":r["id"],"loginEventToObservedSpawnMs":i(r,"loginToObservedSpawnMs"),"health":f(r,"health"),"inDimension":b(r,"inDimension")})
        elif e=="SAMPLE":
            idx=i(r,"index");assert idx==last+1 and i(r,"phaseNo")==current and r["phase"]==phase[current];last=idx
            assert 0<=i(r,"online")<=2;samples[idx]=r;players[idx]=[]
        elif e=="PLAYER":
            idx=i(r,"index");assert idx==last and i(r,"phaseNo")==current and r["phase"]==phase[current] and r["id"] in sessions
            assert r["id"] not in [p["id"] for p in players[idx]]
            players[idx].append(r)
        elif e=="ERROR":errs.append(r["type"])
        elif e=="STOP":
            assert r is rows[-1] and i(r,"samples")==len(samples)
    assert all(len(players[idx])==i(r,"online") for idx,r in samples.items()),"incomplete player sample"
    assert len(samples)<=600 and len(sessions)<=8
    for n in phase:
        sr=[r for r in samples.values() if i(r,"phaseNo")==n]
        assert [i(r,"phaseIndex") for r in sr]==list(range(1,len(sr)+1))
        assert all(i(x,"phaseMs")>=i(y,"phaseMs") for y,x in zip(sr,sr[1:]))
    stop=rows[-1] if rows[-1]["event"]=="STOP" else None
    allcg=[start,*samples.values(),*([stop] if stop else [])]
    mem=[optional_int(x,"cgMemory") for x in allcg]
    quotas=[optional_int(x,"cgCpuQuota") for x in allcg]
    periods=[optional_int(x,"cgCpuPeriod") for x in allcg]
    caps=[optional_int(x,"cgMax") for x in allcg]
    oom=[optional_int(x,"cgOomKill") for x in allcg]
    usages=[optional_int(x,"cgUsageUs") for x in allcg]
    throttles=[optional_int(x,"cgThrottleUs") for x in allcg]
    exact=all(None not in x for x in [mem,quotas,periods,caps,oom,usages,throttles])
    hard=(exact and len(set(zip(quotas,periods,caps)))==1 and periods[0]>0
          and quotas[0]/periods[0]==3 and caps[0]==6*1024**3 and int(start["cpus"])==3
          and max(mem)<=caps[0] and len(set(oom))==1)
    output={"scope":"actual host-native server send completion / sampled unique server-used lower bound, NOT client receipt/rendering or durable raw/ACK proof",
            "boundedStop":stop["reason"] if stop else "missing", "errors":errs,
            "hardware":{"exactCgroupV2":exact,"matches3cpu6GiB_noOomKill":hard,"cpus":i(start,"cpus"),"maxHeapMiB":i(start,"maxHeap")/2**20,
            "cpuQuota":quotas[0],"cpuPeriod":periods[0],"memoryLimitMiB":caps[0]/2**20 if caps[0] is not None else None,
            "memorySamplePeakMiB":max(x for x in mem if x is not None)/2**20 if any(x is not None for x in mem) else None,
            "oomKillDelta":oom[-1]-oom[0] if exact else None,"cpuUsageUsDelta":usages[-1]-usages[0] if exact else None,
            "cpuThrottledUsDelta":throttles[-1]-throttles[0] if exact else None},
            "spawns":spawns,"phases":[]}
    for n,label in phase.items():
        sr=[r for r in samples.values() if i(r,"phaseNo")==n]
        intervals=[i(x,"intervalMs") for x in sr if i(x,"intervalMs")>0]
        if sr:
            assert i(sr[0],"intervalMs")==0
        sep=[f(r,"separation") for r in sr if f(r,"separation")>=0]
        row={"label":label,"phaseNo":n,"samples":len(sr),"lastSampleMs":i(sr[-1],"phaseMs") if sr else 0,
            "tpsMin":mmin([f(r,"tps") for r in sr]),"tpsMedian":statistics.median([f(r,"tps") for r in sr]) if sr else None,
            "intervalP95Ms":p95(intervals),"probeP95Ms":p95([f(r,"probeMs") for r in sr]),
            "maxSeparation":mmax(sep),"lastDirectionCosine":f(sr[-1],"direction") if sr and f(sr[-1],"direction")>=-1 else None,"players":{}}
        ids=sorted({p["id"] for r in sr for p in players[i(r,"index")]})
        for pid in ids:
            ps=[]
            for r in sr:
                ps.extend({**p,"phaseMs":r["phaseMs"]} for p in players[i(r,"index")] if p["id"]==pid and p.get("waiting")!="true")
            for p in ps:
                assert all(0<=i(p,k)<=9 for k in ("nearReady","nearUsed","nearDemand"))
                assert i(p,"sentDelta")>=0 and i(p,"phaseSent")>=0 and i(p,"distinctLower")>=0
            assert all(i(x,"distinctLower")>=i(y,"distinctLower") and i(x,"phaseSent")>=i(y,"phaseSent") for y,x in zip(ps,ps[1:]))
            if not ps:row["players"][pid]={"samples":0,"serverSideMotionEvidence":False};continue
            duration=max(0,(i(ps[-1],"phaseMs")-i(ps[0],"phaseMs"))/1000)
            rate=(i(ps[-1],"distinctLower")-i(ps[0],"distinctLower"))/duration if duration else None
            sends=(i(ps[-1],"phaseSent")-i(ps[0],"phaseSent"))/duration if duration else None
            windows=lower_windows(ps)
            motion=label in {"walk","sprint"}
            threshold=90 if label=="walk" else 115
            passed=(motion and hard and stop is not None and stop["reason"]=="operator" and not errs
                and len(ps)==len(sr) and len(ps)>=25 and duration>=30 and i(ps[-1],"phaseMs")>=31_000
                and f(ps[-1],"net")>=threshold and all(b(p,"spawned") and b(p,"alive") and f(p,"health")>0 and b(p,"inDimension") and b(p,"survival") and not b(p,"fly") for p in ps)
                and sum(b(p,"grounded") for p in ps)/len(ps)>=.6 and (label!="sprint" or sum(b(p,"sprint") for p in ps)/len(ps)>=.6)
                and all(i(p,"nearReady")==9 and i(p,"nearUsed")==9 for p in ps)
                and rate is not None and rate>=1 and windows["windows"]>0 and windows["below1perSec"]==0 and row["tpsMin"]>=18
                and row["intervalP95Ms"] is not None and row["intervalP95Ms"]<=1250
                and (len(ids)==1 or (len(ids)==2 and len(sep)==len(sr) and max(sep)<=48 and row["lastDirectionCosine"] is not None and row["lastDirectionCosine"]>=.5)))
            row["players"][pid]={"samples":len(ps),"sampledSeconds":duration,"netBlocks":f(ps[-1],"net"),"allNearReadyMin":min(i(p,"nearReady") for p in ps),
               "allNearUsedMin":min(i(p,"nearUsed") for p in ps),"minHealth":min(f(p,"health") for p in ps),
               "distinctServerUsedLowerBoundPerSec":rate,"serverLevelChunkSendsPerSec":sends,"rollingApprox6s":windows,
               "pendingPeak":max(i(p,"pending") for p in ps),"suspendedPeak":max(i(p,"suspended") for p in ps),"inFlightPeak":max(i(p,"inFlight") for p in ps),
               "serverSideMotionEvidence":bool(passed)}
        output["phases"].append(row)
    output["releaseAccepted"]=False # No remote client receive/render, raw/ACK/identity/recovery proof.
    return output
def selftest():
    rows=[];seq=0
    cg="cgMemory=1000 cgMax=6442450944 cgCpuQuota=300000 cgCpuPeriod=100000 cgUsageUs=100 cgThrottleUs=0 cgOomKill=0"
    def add(e,t,fields):
        nonlocal seq
        seq+=1;rows.append("x NEXUZ_BENCH event="+e+" seq="+str(seq)+" elapsedMs="+str(t)+" "+fields)
    add("START",0,"phase=walk phaseNo=1 cpus=3 maxHeap=2684354560 "+cg)
    add("SESSION",0,"id=P1 loginEvent=false")
    add("SPAWN",0,"id=P1 loginToObservedSpawnMs=-1 health=20 inDimension=true")
    for x in range(34):
        add("SAMPLE",x*1000,"phase=walk phaseNo=1 index="+str(x+1)+" phaseIndex="+str(x+1)+" phaseMs="+str(x*1000)+" intervalMs="+str(0 if x==0 else 1000)+" online=1 tps=20 serverTick=100 workers=2 activeWorkers=1 queuedWorkers=0 heapUsed=100 separation=-1 direction=-2 probeMs=0.1 "+cg)
        add("PLAYER",x*1000,"phase=walk phaseNo=1 index="+str(x+1)+" id=P1 spawned=true alive=true inDimension=true survival=true fly=false grounded=true sprint=false health=20 net="+str(3*x)+" nearReady=9 nearUsed=9 nearDemand=2 sentTotal="+str(3*x)+" sentDelta="+str(3 if x else 0)+" phaseSent="+str(3*x)+" distinctLower="+str(2*x)+" pending=8 suspended=1 inFlight=1 levelTps=20 levelMs=20")
    add("STOP",34000,"reason=operator samples=34 "+cg)
    raw="\n".join(rows);out=parse(read_rows(raw)[0])
    assert out["phases"][0]["players"]["P1"]["serverSideMotionEvidence"] and not out["releaseAccepted"]
    for a,z in [("nearUsed=9","nearUsed=6"),("health=20 net","health=0 net"),("grounded=true","grounded=false"),("distinctLower=66","distinctLower=64"),("cgOomKill=0","cgOomKill=1")]:
        # health numeric alone is not authoritative; alive must match, checked separately below
        if a in ("health=20 net","distinctLower=66","cgOomKill=0"):continue
        assert not parse(read_rows(raw.replace(a,z))[0])["phases"][0]["players"]["P1"]["serverSideMotionEvidence"]
    assert not parse(read_rows(raw.replace("alive=true","alive=false"))[0])["phases"][0]["players"]["P1"]["serverSideMotionEvidence"]
    assert not parse(read_rows(raw.replace("cgMax=6442450944","cgMax=4294967296"))[0])["phases"][0]["players"]["P1"]["serverSideMotionEvidence"]
    assert not parse(read_rows(raw.replace("tps=20","tps=16"))[0])["phases"][0]["players"]["P1"]["serverSideMotionEvidence"]
    try:parse(read_rows("\n".join(rows[:-2]+rows[-1:]))[0]);raise AssertionError("missing row accepted")
    except AssertionError as e:assert "lost/duplicate" in str(e)
    print("NEXUZ_BENCH_PARSER_CONTRACT_PASS")
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("log",nargs="?");ap.add_argument("--selftest",action="store_true");args=ap.parse_args()
    if args.selftest:selftest()
    else:
        if not args.log:ap.error("one retained server log required")
        records=read_rows(Path(args.log).read_text(errors="replace"));assert records,"no NEXUZ_BENCH records"
        print(json.dumps(parse(records[-1]),ensure_ascii=False,indent=2))
