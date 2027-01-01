#!/usr/bin/env python3
"""Independent exact operation/wall-time attribution, never a survival acceptance waiver."""
from pathlib import Path
import json,re,sys

MARK="P121_STAGE661_DIGEST_DIR"
ROW=re.compile(MARK+r" n=(\d+) tid=(\d+) single=(true|false) x=(-?\d+) z=(-?\d+) count=(\d+) rows=(\d+) pages=(\d+) dirs=(\d+) lookups=(\d+) lookupNs=(\d+) hashNs=(\d+) elapsedNs=(\d+)")
def scan(text,single):
    rows=[]
    for line in text.splitlines():
        if MARK not in line:continue
        m=ROW.fullmatch(line.strip())
        assert m,("malformed actual digest directory marker",line)
        n,tid=map(int,m.groups()[:2])
        enabled=m[3]=="true"
        x,z,count,read,pages,dirs,lookups,lookup,hash_ns,elapsed=map(int,m.groups()[3:])
        assert enabled==single and n>0 and tid>0 and count==read==lookups<=250000
        assert dirs==(1 if enabled else 2) and 0<=pages<=min(16,count) and (count==0)==(pages==0)
        assert lookup+hash_ns<=elapsed and elapsed>0 and ((count>0)==(lookup>0)) and ((count>0)==(hash_ns>0))
        rows.append(dict(n=n,tid=tid,x=x,z=z,count=count,pages=pages,dirs=dirs,lookup=lookup,hash=hash_ns,elapsed=elapsed))
    seq=sorted(r["n"] for r in rows)
    assert seq==list(range(1,len(seq)+1)),("missing/duplicate actual native markers",seq[:20],seq[-20:])
    def stat(values):
        values=sorted(values)
        return dict(n=len(values),sum=sum(values),p50=values[len(values)//2] if values else 0,
                    p95=values[min(len(values)-1,int(.95*len(values)))] if values else 0)
    return dict(calls=len(rows),positive=sum(r["count"]>0 for r in rows),records=sum(r["count"] for r in rows),
                pages=sum(r["pages"] for r in rows),directoryReads=sum(r["dirs"] for r in rows),
                avoidedDirectoryReads=sum(2-r["dirs"] for r in rows),lookupWallNs=stat([r["lookup"] for r in rows]),
                consumerWallNs=stat([r["hash"] for r in rows]),totalWallNs=stat([r["elapsed"] for r in rows]),
                otherWallNs=stat([r["elapsed"]-r["lookup"]-r["hash"] for r in rows]),
                distinctThreads=len(set(r["tid"] for r in rows)))
def selftest():
    base="P121_STAGE661_DIGEST_DIR n=1 tid=3 single=true x=-8 z=50 count=17 rows=17 pages=4 dirs=1 lookups=17 lookupNs=100 hashNs=70 elapsedNs=200"
    got=scan(base,True);assert got["calls"]==1 and got["records"]==17 and got["avoidedDirectoryReads"]==1
    assert scan(base.replace("single=true","single=false").replace("dirs=1","dirs=2"),False)["avoidedDirectoryReads"]==0
    assert scan("",False)["calls"]==0
    zero=base.replace("count=17","count=0").replace("rows=17","rows=0").replace("pages=4","pages=0").replace("lookups=17","lookups=0").replace("lookupNs=100","lookupNs=0").replace("hashNs=70","hashNs=0")
    assert scan(zero,True)["positive"]==0
    for bad in [base+" junk",base.replace("n=1","n=2"),base+"\n"+base,base.replace("dirs=1","dirs=2"),
                base.replace("rows=17","rows=16"),base.replace("pages=4","pages=17"),base.replace("hashNs=70","hashNs=101"),
                base.replace("lookupNs=100","lookupNs=0"),base.replace("single=true","single=false")]:
        try:scan(bad,True)
        except AssertionError:pass
        else:raise AssertionError(("invalid witness accepted",bad))
    print("P121_STAGE661_ANALYZER_CONTRACT exact=true negatives=9")
def main(root):
    result={};actual={}
    for mode in ("off","on"):
        arm=root/mode;single=mode=="on"
        assert (arm/"exit.txt").read_text().strip()=="0",(mode,"native process exit")
        r=json.loads((arm/"result.json").read_text());result[mode]=r
        assert r["nativeSurvivalProfile"] and not r["teleports"] and r["dual"]
        assert r["functionalPass"] and r["offlineIdentityAcceptance"] and r["inventoryAcceptance"] and r["combinedRecoveryAcceptance"]
        assert not r["generationErrors"] and not r["coldGenerationErrors"]
        assert r["persistPreflight"]["requested"] and r["cowObjectStat"]["requested"] and r["selectedPageAscii"]["requested"],"both arms same exact baseline"
        assert r["targetCgroup"]==dict(memoryMax=6442450944,swapMax=0,cpuMax="300000 100000",heapMiB=3328,freshAttached=True,coldAttached=True)
        ev=dict(line.split() for line in (arm/"cgroup-memory-events.txt").read_text().splitlines())
        assert int(ev.get("oom","-1"))==int(ev.get("oom_kill","-1"))==0 and int((arm/"cgroup-memory-peak.txt").read_text())<=5905580032
        fresh=scan((arm/"server.log").read_text(errors="replace"),single)
        cold=scan((arm/"cold-server.log").read_text(errors="replace"),single)
        assert fresh["positive"]>0 and fresh["records"]>0 and fresh["pages"]>0,(mode,"no actual populated directory witness")
        for p in (fresh,cold):
            assert p["directoryReads"]==p["calls"]*(1 if single else 2)
            assert p["avoidedDirectoryReads"]==(p["calls"] if single else 0)
        actual[mode]=dict(seed=r["seed"],functional=r["functionalPass"],recovery=r["combinedRecoveryAcceptance"],
                survival=r["survivalMotionGate"],historicalFreshMountable=bool(r["freshMountableBytes"]),
                historicalColdMountable=bool(r["coldMountableBytes"]),tps=r["minTickTps"],p95=r["p95TickIntervalMs"],
                players={k:v["phases"] for k,v in r["players"].items()},fresh=fresh,cold=cold)
    assert result["off"]["seed"]==result["on"]["seed"] and result["off"]["cpuAffinity"]==result["on"]["cpuAffinity"]
    eq={}
    for key in ("fixedRawProof","fixedAckProof"):
        a=result["off"][key];b=result["on"][key];common=sorted(set(a)&set(b))
        assert len(common)>=9 and not any(a[k]!=b[k] for k in common),(key,"independent actual fixed-coordinate mismatch")
        eq[key]=dict(common=len(common),off=len(a),on=len(b),mismatches=0)
    out=dict(scope="Exact native completed digest observations; only same-call under-lock directory read is removed. All pages, placement bytes, full digest and post-save ACK still required. Timings are inclusive wall time, not exclusive CPU; not a survival, Nexuz, or release acceptance.",fixedEquivalence=eq,arms=actual)
    (root/"target-directory-digest-actual.json").write_text(json.dumps(out,indent=2))
    print("P121_STAGE661_DIRECTORY_ACTUAL",json.dumps(out,sort_keys=True))
if __name__=="__main__":
    if "--selftest" in sys.argv:selftest()
    else:main(Path(sys.argv[1]))
