#!/usr/bin/env python3
"""Independent same-digest lookup phase attribution, no release gate waiver."""
from pathlib import Path
import json,re,sys
NAMES=("localIndex","activeSpool","historical","fallbackIndex","fallbackSpool","locator","cowPage","cowRead","cowRow","nativeFrame","semantic")
D="P121_STAGE661_DIGEST_DIR"
T="P121_STAGE667_LOOKUP"
DRE=re.compile(D+r" n=(\d+) tid=(\d+) single=true x=(-?\d+) z=(-?\d+) count=(\d+) rows=(\d+) pages=(\d+) dirs=1 lookups=(\d+) lookupNs=(\d+) hashNs=(\d+) elapsedNs=(\d+)")
TRE=re.compile(T+r" n=(\d+) tid=(\d+) x=(-?\d+) z=(-?\d+) rows=(\d+) lookupNs=(\d+)"+''.join(r" "+k+r"=(\d+):(\d+)" for k in NAMES))
def scan(log,enabled):
    base={};events={}
    for line in log.splitlines():
        if D in line:
            m=DRE.fullmatch(line.strip());assert m,("malformed exact directory marker",line[:400])
            n,tid,x,z,count,rows,pages,lookups,lookup,hash_ns,elapsed=map(int,m.groups())
            assert n>0 and tid>0 and count==rows==lookups<=250000 and 0<=pages<=min(16,count) and (count==0)==(pages==0)
            assert lookup+hash_ns<=elapsed and elapsed>0 and ((count>0)==(lookup>0)) and ((count>0)==(hash_ns>0))
            assert n not in base
            base[n]=(tid,x,z,rows,lookup,hash_ns,elapsed)
        if T in line:
            m=TRE.fullmatch(line.strip());assert m,("malformed lookup trace",line[:400])
            vals=list(map(int,m.groups()));n=vals[0];assert n not in events
            events[n]=(tuple(vals[1:6]),dict(zip(NAMES,zip(vals[6::2],vals[7::2]))))
    assert sorted(base)==list(range(1,len(base)+1)),("directory sequence incomplete",len(base))
    if enabled:assert set(base)==set(events),("trace coverage differs",len(base),len(events))
    else:assert not events,("unexpected baseline trace",len(events))
    counts={k:0 for k in NAMES};wall={k:0 for k in NAMES};rows=lookup_ns=hash_ns=elapsed_ns=0
    for n,b in base.items():
        tid,x,z,nrows,lookup,hashv,elapsed=b
        rows+=nrows;lookup_ns+=lookup;hash_ns+=hashv;elapsed_ns+=elapsed
        if not enabled:continue
        prefix,p=events[n];assert prefix==(tid,x,z,nrows,lookup),(n,"actual digest identity mismatch")
        c=lambda k:p[k][0];t=lambda k:p[k][1]
        assert c("localIndex")+c("fallbackIndex")==nrows
        assert c("activeSpool")+c("historical")==c("localIndex") and c("fallbackSpool")<=c("fallbackIndex")
        assert c("locator")<=c("historical") and c("cowPage")<=c("locator")
        assert c("cowRead")==c("cowRow")<=c("cowPage") and c("nativeFrame")==c("semantic")<=c("locator")
        assert t("localIndex")+t("activeSpool")+t("historical")+t("fallbackIndex")+t("fallbackSpool")<=lookup
        assert t("cowPage")+t("cowRead")+t("cowRow")<=t("locator")
        assert t("locator")+t("nativeFrame")+t("semantic")<=t("historical")
        for k in NAMES:
            assert c(k)>=0 and t(k)>=0 and (c(k)!=0 or t(k)==0),(n,k,p[k])
            counts[k]+=c(k);wall[k]+=t(k)
    total_top=sum(wall[k] for k in NAMES[:5])
    return dict(calls=len(base),rows=rows,lookupWallNs=lookup_ns,canonicalConsumerWallNs=hash_ns,totalDigestWallNs=elapsed_ns,traceCalls=len(events),
                phases={k:dict(calls=counts[k],inclusiveWallNs=wall[k]) for k in NAMES},
                outerResidualNs=lookup_ns-total_top if enabled else None,
                historicalResidualNs=wall["historical"]-wall["locator"]-wall["nativeFrame"]-wall["semantic"] if enabled else None,
                locatorResidualNs=wall["locator"]-wall["cowPage"]-wall["cowRead"]-wall["cowRow"] if enabled else None)
def selftest():
    b=D+" n=1 tid=3 single=true x=-8 z=50 count=17 rows=17 pages=4 dirs=1 lookups=17 lookupNs=100 hashNs=70 elapsedNs=200"
    t=T+" n=1 tid=3 x=-8 z=50 rows=17 lookupNs=100 localIndex=17:20 activeSpool=7:25 historical=10:50 fallbackIndex=0:0 fallbackSpool=0:0 locator=10:20 cowPage=10:5 cowRead=10:4 cowRow=10:5 nativeFrame=10:15 semantic=10:5"
    r=scan(b+"\n"+t,True);assert r["outerResidualNs"]==5 and r["historicalResidualNs"]==10 and r["locatorResidualNs"]==6
    assert scan(b,False)["rows"]==17
    assert scan("",True)["calls"]==0
    for bad in [t+" junk",t.replace("n=1","n=2"),t.replace("tid=3","tid=4"),t.replace("activeSpool=7:25","activeSpool=8:25"),
                t.replace("historical=10:50","historical=10:90"),t.replace("cowRow=10:5","cowRow=9:5"),t.replace("cowRead=10:4","cowRead=10:30"),
                t.replace("semantic=10:5","semantic=10:40"),t.replace("fallbackSpool=0:0","fallbackSpool=0:1"),t+"\n"+t,""]:
        try:scan(b+"\n"+bad,True)
        except AssertionError:pass
        else:raise AssertionError(("invalid witness accepted",bad))
    try:scan(b+"\n"+t,False)
    except AssertionError:pass
    else:raise AssertionError("baseline trace accepted")
    print("P121_STAGE667_ANALYZER_CONTRACT exact=true negatives=12")
def main(root):
    actual={};result={}
    for mode in ("off","on"):
        arm=root/mode;enabled=mode=="on"
        assert (arm/"exit.txt").read_text().strip()=="0"
        r=json.loads((arm/"result.json").read_text());result[mode]=r
        assert r["nativeSurvivalProfile"] and not r["teleports"] and r["dual"]
        assert r["persistPreflight"]["requested"] and r["cowObjectStat"]["requested"] and r["selectedPageAscii"]["requested"]
        assert r["targetCgroup"]==dict(memoryMax=6442450944,swapMax=0,cpuMax="300000 100000",heapMiB=3328,freshAttached=True,coldAttached=True)
        ev=dict(line.split() for line in (arm/"cgroup-memory-events.txt").read_text().splitlines())
        assert int(ev.get("oom","-1"))==int(ev.get("oom_kill","-1"))==0 and int((arm/"cgroup-memory-peak.txt").read_text())<=5905580032
        fresh=scan((arm/"server.log").read_text(errors="replace"),enabled)
        cold=scan((arm/"cold-server.log").read_text(errors="replace"),enabled)
        assert fresh["rows"]>0 and fresh["calls"]>0
        if enabled:assert fresh["phases"]["localIndex"]["calls"]>0
        actual[mode]=dict(seed=r["seed"],functional=r["functionalPass"],inventory=r["inventoryAcceptance"],identity=r["offlineIdentityAcceptance"],recovery=r["combinedRecoveryAcceptance"],survival=r["survivalMotionGate"],generationErrors=len(r["generationErrors"])+len(r["coldGenerationErrors"]),tps=r["minTickTps"],p95=r["p95TickIntervalMs"],fresh=fresh,cold=cold)
    assert result["off"]["seed"]==result["on"]["seed"] and result["off"]["cpuAffinity"]==result["on"]["cpuAffinity"]
    eq={}
    for key in ("fixedRawProof","fixedAckProof"):
        a=result["off"][key];b=result["on"][key];common=sorted(set(a)&set(b))
        eq[key]=dict(common=len(common),off=len(a),on=len(b),mismatches=sum(a[k]!=b[k] for k in common))
    out=dict(scope="Inclusive actual wall attribution within completed raw digests; only within selected placement read, nested phases not additive; same algorithms both arms, trace on only. No optimization, no timings as exclusive CPU, no release acceptance.",arms=actual,fixedEquivalence=eq)
    (root/"selected-lookup-attribution-actual.json").write_text(json.dumps(out,indent=2))
    print("P121_STAGE667_LOOKUP_ACTUAL",json.dumps(out,sort_keys=True))
    assert all(v["common"]>=9 and v["mismatches"]==0 for v in eq.values())
    assert all(v["functional"] and v["inventory"] and v["identity"] and v["recovery"] and not v["generationErrors"] for v in actual.values()),"diagnostic available, strict native acceptance still red"
if __name__=="__main__":
    if "--selftest" in sys.argv:selftest()
    else:main(Path(sys.argv[1]))
