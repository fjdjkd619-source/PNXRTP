#!/usr/bin/env python3
"""Stage678: additive real-host interpretation of immutable Stage672 marker protocol."""
import argparse,hashlib,importlib.util,json,math,statistics
from pathlib import Path

LEGACY_SHA256="ebcce5c2d23b3d5984491b08c14c917578cf83aa874b452414d24702bd7da976"
PANEL_TARGET={"cpuQuotaPercent":300,"memoryMiB":6144,"diskMiB":25600,"swapMiB":0}
MIB=2**20
def require(ok,why):
    if not ok: raise ValueError(why)
def load_legacy(path):
    require(__debug__,"Stage672 parser assertions must be enabled")
    path=Path(path)
    require(hashlib.sha256(path.read_bytes()).hexdigest()==LEGACY_SHA256,"Stage672 parser byte pin mismatch")
    spec=importlib.util.spec_from_file_location("stage672_exact",path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module
def integer(r,k):return int(r[k])
def number(r,k):
    n=float(r[k]);require(math.isfinite(n),k+" non-finite");return n
def flag(r,k):
    require(r[k] in ("true","false"),k+" boolean");return r[k]=="true"
def observed_int(r,k):
    s=r.get(k,"unknown");return int(s) if s.isdigit() else None
def p95(vals):return sorted(vals)[math.ceil(.95*len(vals))-1] if vals else None

def hardware(rows,panel):
    """Panel evidence is explicitly supplied by the operator, not inferred from cgroup."""
    if panel is not None:
        require(isinstance(panel,dict) and set(panel)==set(PANEL_TARGET),"panel record must have exactly the four numeric limit fields")
        require(all(type(v) is int and v>=0 for v in panel.values()),"panel limits must be nonnegative integers")
    cg=[r for r in rows if r["event"] in ("START","SAMPLE","STOP")]
    fields=("cgMemory","cgMax","cgCpuQuota","cgCpuPeriod","cgOomKill","cgUsageUs","cgThrottleUs")
    a={k:[observed_int(r,k) for r in cg] for k in fields}
    exact=all(None not in v for v in a.values())
    stable_limits=exact and all(len(set(a[k]))==1 for k in ("cgMax","cgCpuQuota","cgCpuPeriod"))
    quota3=stable_limits and a["cgCpuPeriod"][0]>0 and a["cgCpuQuota"][0]==3*a["cgCpuPeriod"][0] and integer(rows[0],"cpus")==3
    panel_matches=panel==PANEL_TARGET
    peak=max((x for x in a["cgMemory"] if x is not None),default=None)
    cap=a["cgMax"][0]
    no_oom=exact and len(set(a["cgOomKill"]))==1
    monotonic=exact and all(all(y>=x for x,y in zip(a[k],a[k][1:])) for k in ("cgUsageUs","cgThrottleUs"))
    memory_ok=stable_limits and cap>=PANEL_TARGET["memoryMiB"]*MIB and peak<=PANEL_TARGET["memoryMiB"]*MIB and peak<=cap
    bounded=rows[-1]["event"]=="STOP" and rows[-1]["reason"]=="operator"
    passed=bool(panel_matches and exact and quota3 and memory_ok and no_oom and monotonic and bounded)
    return {"panelLimitsSuppliedByOperator":panel,"panelEvidenceScope":"operator-provided control-panel limits, not independently authenticated by parser; disk/swap are panel claims, not sampled cgroup",
            "panelMatchesUserTarget":panel_matches,"allCgroupFieldsObserved":exact,"stableActualCgroupLimits":stable_limits,
            "actualQuotaThreeCpu":bool(quota3),"actualCgroupMemoryLimitBytes":cap,
            "actualCgroupLimitMiB":cap/MIB if cap is not None else None,"actualMemorySamplePeakMiB":peak/MIB if peak is not None else None,
            "memorySamplePeakWithinPanel6144MiB":bool(memory_ok),"oomKillUnchanged":bool(no_oom),"usageCountersMonotonic":bool(monotonic),
            "boundedOperatorStop":bounded,"realNexuzPanelHardwareEvidence":passed}

def live(p):
    return p is not None and p.get("waiting")!="true" and all(flag(p,k) for k in ("spawned","alive","inDimension","survival")) and number(p,"health")>0 and not flag(p,"fly")
def death(p):
    return p is not None and p.get("waiting")!="true" and (not flag(p,"alive") or number(p,"health")<=0)
def demand(p):
    return integer(p,"nearDemand")>0 or integer(p,"nearReady")<9 or integer(p,"nearUsed")<9

def six_windows(ps):
    """Only contiguous observed rows; a sampled demand condition is not continuous proof."""
    times=[integer(r,"phaseMs") for r in ps]
    count=bad=zero=zero_any=zero_all=0;rates=[]
    for j,end in enumerate(ps):
        candidates=[k for k in range(j) if times[k]<=times[j]-6000]
        if not candidates:continue
        k=candidates[-1];dt=(times[j]-times[k])/1000
        change=integer(end,"distinctLower")-integer(ps[k],"distinctLower")
        sent_change=integer(end,"phaseSent")-integer(ps[k],"phaseSent")
        count+=1;bad+=change/dt<1;rates.append(change/dt)
        if sent_change==0:
            zero+=1;ds=[demand(p) for p in ps[k:j+1]]
            zero_any+=any(ds);zero_all+=all(ds)
    return {"windows":count,"below1DistinctPerSec":bad,"minDistinctRate":min(rates) if rates else None,
            "zeroServerSendWindows":zero,"zeroSendWithAnyObservedDemandOrMissingNear":zero_any,
            "zeroSendWithAllSamplesDemandOrMissingNear":zero_all}
def zero_plateaus(ps):
    # A cumulative send counter unchanged across endpoints is actual evidence of no
    # completed sends between samples. Demand/near is observed only at samples.
    longest=any_demand=all_demand=0
    start=0
    for j in range(len(ps)):
        if j==0 or integer(ps[j],"phaseSent")!=integer(ps[j-1],"phaseSent"):start=j
        span=ps[start:j+1];dt=integer(ps[j],"phaseMs")-integer(ps[start],"phaseMs")
        longest=max(longest,dt)
        if any(demand(p) for p in span):any_demand=max(any_demand,dt)
        # Longest consecutive suffix of unchanged counter with all observed demand.
        dstart=j
        while dstart>start and demand(ps[dstart]) and demand(ps[dstart-1]):dstart-=1
        if demand(ps[j]):all_demand=max(all_demand,integer(ps[j],"phaseMs")-integer(ps[dstart],"phaseMs"))
    return {"longestObservedUnchangedSendCounterMs":longest,
            "longestSuchSpanWithAnyObservedDemandOrMissingNearMs":any_demand,
            "longestSuchSpanWithAllSamplesDemandOrMissingNearMs":all_demand}

def interval(ps):
    if not ps:return None
    t=[integer(r,"phaseMs") for r in ps];duration=(t[-1]-t[0])/1000
    delta=integer(ps[-1],"distinctLower")-integer(ps[0],"distinctLower")
    sends=integer(ps[-1],"phaseSent")-integer(ps[0],"phaseSent")
    gaps=[y-x for x,y in zip(t,t[1:])]
    # Net is scalar radial displacement from the phase's initial observed position.
    # It is not path distance or evidence of motion throughout the interval.
    net0=number(ps[0],"net");net1=number(ps[-1],"net")
    gait=sum(flag(p,"sprint") for p in ps)
    return {"samples":len(ps),"firstPhaseMs":t[0],"lastPhaseMs":t[-1],"sampledSeconds":duration,
            "netAtFirstSample":net0,"netAtLastSample":net1,"radialProgressFromFirstSample":net1-net0,
            "distinctServerUsedLowerBound":delta,"serverLevelChunkSends":sends,
            "distinctServerUsedLowerBoundPerSec":delta/duration if duration>0 else None,
            "serverLevelChunkSendsPerSec":sends/duration if duration>0 else None,
            "nearReadyMin":min(integer(p,"nearReady") for p in ps),"nearUsedMin":min(integer(p,"nearUsed") for p in ps),
            "nearDemandSamples":sum(integer(p,"nearDemand")>0 for p in ps),"demandOrMissingNearSamples":sum(demand(p) for p in ps),
            "groundedSamples":sum(flag(p,"grounded") for p in ps),"sprintSamples":gait,
            "observedGait":"no_sprint_flags" if gait==0 else "sprint_flags_all" if gait==len(ps) else "mixed_sprint_flags",
            "minHealth":min(number(p,"health") for p in ps),"minGlobalTPS":min(number(p,"globalTps") for p in ps),
            "minLevelTPS":min(number(p,"levelTps") for p in ps),"maxSampleGapMs":max(gaps,default=0),"sampleGapP95Ms":p95(gaps),
            "pendingPeak":max(integer(p,"pending") for p in ps),"suspendedPeak":max(integer(p,"suspended") for p in ps),"inFlightPeak":max(integer(p,"inFlight") for p in ps),
            "approxRolling6s":six_windows(ps),"zeroSendPlateaus":zero_plateaus(ps)}

def analyze(rows,legacy,panel=None):
    original=legacy.parse(rows) # all structural validation and old hard gate unchanged
    hw=hardware(rows,panel)
    by_phase={};players={}
    for r in rows:
        if r["event"]=="SAMPLE":
            by_phase.setdefault(integer(r,"phaseNo"),[]).append(r)
            players[integer(r,"index")]={}
        elif r["event"]=="PLAYER":players[integer(r,"index")][r["id"]]=r
    out=[]
    for old in original["phases"]:
        phase=old["label"];sr=by_phase.get(old["phaseNo"],[]);m={}
        ids=sorted({pid for r in sr for pid in players[integer(r,"index")]})
        for pid in ids:
            seq=[]
            for r in sr:
                p=players[integer(r,"index")].get(pid)
                seq.append((r,{**p,"phaseMs":r["phaseMs"],"globalTps":r["tps"]} if p else None))
            first_death=next((integer(r,"phaseMs") for r,p in seq if death(p)),None)
            first_live=next((j for j,(_,p) in enumerate(seq) if live(p)),None)
            valid=[]
            first_break=None
            if first_live is not None:
                for j,(r,p) in enumerate(seq[first_live:],first_live):
                    if not live(p) or (first_death is not None and integer(r,"phaseMs")>=first_death):
                        first_break=j;break
                    valid.append(p)
            pre=interval(valid)
            first32=interval([r for r in valid if integer(r,"phaseMs")<=32000])
            after_break=first_break is not None and any(live(p) for _,p in seq[first_break+1:])
            full=first_live==0 and first_break is None and len(valid)==len(sr) and bool(valid)
            reasons=[]
            def gate(ok,label):
                if not ok:reasons.append(label)
            gate(phase in ("walk","sprint"),"not_designated_survival_motion_phase")
            gate(hw["realNexuzPanelHardwareEvidence"],"real_host_hardware_evidence_missing_or_failed")
            gate(not original["errors"] and original["boundedStop"]=="operator","instrument_error_or_incomplete_stop")
            gate(full and first_death is None,"not_full_alive_spawned_survival_nonflight_phase")
            if pre is None:
                reasons.append("no_live_prebreak_samples")
            else:
                gate(pre["samples"]>=25 and pre["sampledSeconds"]>=30 and pre["lastPhaseMs"]>=31000,"short_motion_observation")
                gate(pre["netAtFirstSample"]<=1 and pre["radialProgressFromFirstSample"]>=(115 if phase=="sprint" else 90),"insufficient_observed_radial_displacement")
                gate(pre["groundedSamples"]/pre["samples"]>=.6,"grounded_fraction_low")
                gate((pre["sprintSamples"]/pre["samples"]>=.6) if phase=="sprint" else pre["sprintSamples"]==0,"observed_gait_does_not_match_designated_phase")
                gate(pre["nearReadyMin"]==9 and pre["nearUsedMin"]==9,"missing_near_ready_or_used")
                gate(pre["distinctServerUsedLowerBoundPerSec"] is not None and pre["distinctServerUsedLowerBoundPerSec"]>=1,"distinct_server_used_rate_low")
                gate(pre["approxRolling6s"]["windows"]>0 and pre["approxRolling6s"]["below1DistinctPerSec"]==0,"rolling_server_used_rate_low")
                gate(pre["minGlobalTPS"]>=18 and pre["minLevelTPS"]>=18,"global_or_level_TPS_low")
                gate(pre["sampleGapP95Ms"] is not None and pre["sampleGapP95Ms"]<=1250 and pre["maxSampleGapMs"]<=2500,"sample_gap_excessive")
            if len(ids)>1:
                gate(len(ids)==2 and len(sr)>0 and old["maxSeparation"] is not None and old["maxSeparation"]<=48
                     and all(number(r,"separation")>=0 for r in sr) and old["lastDirectionCosine"] is not None and old["lastDirectionCosine"]>=.5,"actual_co_travel_not_established")
            m[pid]={"firstObservedDeathPhaseMs":first_death,
                    "firstInvalidAfterLivePhaseMs":integer(seq[first_break][0],"phaseMs") if first_break is not None else None,
                    "laterLiveSamplesAfterInvalidObserved":after_break,
                    "fullContiguousAliveSurvivalNonflightPhase":full,
                    "preDeathOrFirstInvalidInterval":pre,"first32SecondsPreDeathOrFirstInvalid":first32,
                    "realNexuzServerSideMotionEvidence":not reasons,"failedConditions":reasons}
        # A two-player claim needs both participants; no individually cherry-picked pass.
        group=bool(m) and all(v["realNexuzServerSideMotionEvidence"] for v in m.values())
        out.append({"label":phase,"phaseNo":old["phaseNo"],"players":m,"wholePhaseRealNexuzServerSideMotionEvidence":group})
    return {"scope":"actual host-native send-completion and distinct server-used lower bound. NOT client receipt/rendering, path distance, continuous demand or durable proof.",
            "legacyStage672StrictSynthetic":original,
            "realNexuzHardware":hw,"realNexuzPhases":out,"releaseAccepted":False}

def selftest(legacy):
    legacy.selftest()
    panel=PANEL_TARGET.copy()
    rows=[];seq=0
    def add(event,t,fields):
        nonlocal seq
        seq+=1;rows.append("NEXUZ_BENCH event="+event+" seq="+str(seq)+" elapsedMs="+str(t)+" "+fields)
    cap=6764572672
    cg=f"cgMemory={2300*MIB} cgMax={cap} cgCpuQuota=300000 cgCpuPeriod=100000 cgUsageUs=100 cgThrottleUs=0 cgOomKill=0"
    add("START",0,"phase=walk phaseNo=1 cpus=3 maxHeap=2684354560 "+cg)
    add("SESSION",0,"id=P1 loginEvent=false")
    add("SPAWN",0,"id=P1 loginToObservedSpawnMs=-1 health=20 inDimension=true")
    for x in range(34):
        add("SAMPLE",x*1000,f"phase=walk phaseNo=1 index={x+1} phaseIndex={x+1} phaseMs={x*1000} intervalMs={0 if x==0 else 1000} online=1 tps=20 serverTick=100 workers=2 activeWorkers=1 queuedWorkers=0 heapUsed=100 separation=-1 direction=-2 probeMs=0.1 "+cg)
        add("PLAYER",x*1000,f"phase=walk phaseNo=1 index={x+1} id=P1 spawned=true alive=true inDimension=true survival=true fly=false grounded=true sprint=false health=20 net={3*x} nearReady=9 nearUsed=9 nearDemand=2 sentTotal={3*x} sentDelta={3 if x else 0} phaseSent={3*x} distinctLower={2*x} pending=8 suspended=1 inFlight=1 levelTps=20 levelMs=20")
    add("STOP",34000,"reason=operator samples=34 "+cg)
    raw="\n".join(rows)
    def run(txt=raw,p=panel):return analyze(legacy.read_rows(txt)[0],legacy,p)
    def player(o):return o["realNexuzPhases"][0]["players"]["P1"]
    o=run();assert o["realNexuzHardware"]["realNexuzPanelHardwareEvidence"]
    assert o["realNexuzHardware"]["actualCgroupMemoryLimitBytes"]==cap
    assert not o["legacyStage672StrictSynthetic"]["hardware"]["matches3cpu6GiB_noOomKill"]
    assert player(o)["realNexuzServerSideMotionEvidence"] and not o["releaseAccepted"]
    for p in (None,{**panel,"memoryMiB":4096},{**panel,"diskMiB":24576},{**panel,"swapMiB":1}):
        assert not run(p=p)["realNexuzHardware"]["realNexuzPanelHardwareEvidence"]
    for a,z in [(f"cgMemory={2300*MIB}",f"cgMemory={6144*MIB+1}"),("cgCpuQuota=300000","cgCpuQuota=200000"),("cgOomKill=0","cgOomKill=unknown")]:
        assert not run(raw.replace(a,z))["realNexuzHardware"]["realNexuzPanelHardwareEvidence"]
    assert not run(raw.replace("reason=operator samples=34 "+cg,"reason=operator samples=34 "+cg.replace("cgOomKill=0","cgOomKill=1")))["realNexuzHardware"]["realNexuzPanelHardwareEvidence"]
    assert not player(run(raw.replace("health=20 net=30 ","health=20 net=30 ").replace("sprint=false health=20 net=30 ","sprint=true health=20 net=30 ")))["realNexuzServerSideMotionEvidence"]
    assert not player(run(raw.replace("levelTps=20","levelTps=5")))["realNexuzServerSideMotionEvidence"]
    dead=raw.replace("spawned=true alive=true inDimension=true survival=true fly=false grounded=true sprint=false health=20 net=60 ",
                     "spawned=true alive=false inDimension=true survival=true fly=false grounded=true sprint=false health=0 net=60 ")
    p=player(run(dead));assert not p["realNexuzServerSideMotionEvidence"] and p["firstObservedDeathPhaseMs"]==20000 and p["laterLiveSamplesAfterInvalidObserved"]
    assert p["preDeathOrFirstInvalidInterval"]["distinctServerUsedLowerBound"]==38
    # First 12 sample counters unchanged, missing-near witness all samples; original
    # parser still sees nonnegative monotone counters.
    slow=[]
    for l in raw.splitlines():
        if "event=PLAYER" in l:
            fields=dict(t.split("=",1) for t in l.split()[2:])
            x=int(fields["index"])-1
            if x<=12:
                for k,v in (("sentTotal",str(3*x)),("sentDelta",str(3 if x else 0)),("phaseSent",str(3*x)),("distinctLower",str(2*x))):
                    l=l.replace(k+"="+v+" ",k+"=0 ")
                l=l.replace("nearReady=9","nearReady=6")
        slow.append(l)
    p=player(run("\n".join(slow)));d=p["first32SecondsPreDeathOrFirstInvalid"]
    assert d["zeroSendPlateaus"]["longestSuchSpanWithAllSamplesDemandOrMissingNearMs"]>=12000
    assert d["approxRolling6s"]["zeroSendWithAllSamplesDemandOrMissingNear"]>0 and not p["realNexuzServerSideMotionEvidence"]
    try:run("\n".join(raw.splitlines()[:-2]+raw.splitlines()[-1:]));raise AssertionError("missing row accepted")
    except AssertionError as e:assert "lost/duplicate" in str(e)
    print("STAGE678_REAL_HOST_ANALYZER_CONTRACT_PASS")
if __name__=="__main__":
    default=Path(__file__).parent.parent/"stage672-nexuz-readonly-bench"/"parse.py"
    ap=argparse.ArgumentParser();ap.add_argument("log",nargs="?");ap.add_argument("--legacy-parser",default=str(default));ap.add_argument("--panel-json");ap.add_argument("--selftest",action="store_true");args=ap.parse_args()
    base=load_legacy(args.legacy_parser)
    if args.selftest:selftest(base)
    else:
        require(args.log is not None,"one complete retained marker log required")
        records=base.read_rows(Path(args.log).read_text(errors="strict"));require(bool(records),"no marker runs")
        panel=json.loads(Path(args.panel_json).read_text()) if args.panel_json else None
        print(json.dumps(analyze(records[-1],base,panel),ensure_ascii=False,indent=2))
