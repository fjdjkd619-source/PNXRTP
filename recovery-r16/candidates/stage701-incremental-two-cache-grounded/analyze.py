"""Native fixed-input cache witness, CRC/WAL and motion comparisons. Functional and strict motion gates distinct."""
import json,re,sys,pathlib,math
base=pathlib.Path(sys.argv[1])
r={}
issues=[];motionIssues=[]
CORE='4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569'
ADAPTER='1d1fd65d75c6ea757b0713a24ecd67c6227d8ed1a36c4f36d7486496a57900e6'
PHASES=('survival-walk','survival-sprint')
caches={};rleCaches={};hardware={}
for mode in ('off','on'):
    p=base/mode
    try:d=json.loads((p/'result.json').read_text())
    except Exception as e:
        issues.append(f'{mode}: missing native driver result {type(e).__name__}');continue
    r[mode]=d
    if d.get('arm')!=mode or d.get('seed') not in (999,20261228) or d.get('frozenCoreSha')!=CORE or d.get('adapterSha')!=ADAPTER or not re.fullmatch('[a-f0-9]{64}',d.get('localFixtureCoreSha','')):issues.append(f'{mode}: wrong pinned input')
    if not d.get('policyBefore') or d.get('policyBefore')!=d.get('policyAfter'):issues.append(f'{mode}: immutable policy receipt changed')
    if d.get('state')!='CLIENT_MOTION_COMPLETE' or d.get('error') or d.get('serverExit')!=0 or d.get('clientExit')!={n:0 for n in d.get('names',[])} or not d.get('dualIdentityWitness') or not d.get('armed'):issues.append(f'{mode}: actual native complete motion or clean close absent')
    if len(d.get('names',[]))!=2 or d.get('fixtureIdentityRows')!=d.get('expectedFixtureIdentity') or set(d.get('fixtureIndexWitness',{}))!=set(d.get('names',[])) or not all(d.get('fixtureIndexWitness',{}).values()):issues.append(f'{mode}: actual local fixture identities and native name index consistency absent')
    try:
        assert int((p/'driver-exit.txt').read_text())==0
        assert d['nativeCgroupAttached'] and len(d['cpus'])==3
        events=dict(l.split() for l in (p/'cgroup-memory-events.txt').read_text().splitlines())
        cpu=dict(l.split() for l in (p/'cgroup-cpu-stat.txt').read_text().splitlines())
        peak=int((p/'cgroup-memory-peak.txt').read_text())
        assert int(events['oom'])==int(events['oom_kill'])==0 and 0<peak<=5905580032
        samples=d['cgroupSamples'];assert len(samples)>10
        assert all(s['usageUsec']<=t['usageUsec'] and s['throttledUsec']<=t['throttledUsec'] and s['atMs']<=t['atMs'] for s,t in zip(samples,samples[1:]))
        assert int(cpu['usage_usec'])>=samples[-1]['usageUsec']>samples[0]['usageUsec']
        assert all(0<=s['memoryBytes']<=peak and 0<=s['peakMemoryBytes']<=peak for s in samples)
        res=d['allResources'];assert res and res['cpuUsec']>0 and res['tickSamples']>0 and res['computeModes']==[2]
        assert 0<res['peakHeapUsedBytes']<=res['heapMaxBytes']<=2684354560
        hardware[mode]={'cgroupPeakBytes':peak,'cpuUsec':int(cpu['usage_usec']),'throttledUsec':int(cpu['throttled_usec']),'resourceSamples':res,'startupSeconds':d['startupSeconds'],'spawnSeconds':d['spawnSeconds']}
    except Exception as e:issues.append(f'{mode}: native CPU/heap/affinity/cgroup proof failed {type(e).__name__}')
    if d.get('walError') or d.get('rawError') or d.get('durableError') or not d.get('walFrames') or not d.get('raw') or not d.get('acks'):issues.append(f'{mode}: raw or WAL durable evidence red')
    elif not set(d['acks'])<=set(d['raw']):issues.append(f'{mode}: stopped ACK without observed native raw proof')
    expected=[["true" if mode=='on' else "false","false","true","true","false","false"]]
    if d.get('cacheModes')!=expected or d.get('cacheModeError') or d.get('hiddenCandidateMarkers') or d.get('memoError'):issues.append(f'{mode}: actual original provider/cache flag/full-shadow/other candidate scope failed')
    rleRows=d.get('rleRows',[])
    closeRows=[v for v in rleRows if v.get('phase')=='close']
    try:
        assert not d.get('rleError') and rleRows
        assert any(v['hits']>0 for v in rleRows) and any(v['captures']>0 for v in rleRows)
        assert all(v['phase'] in ('hit','capture','refuse','close') and v['shadowCells']==v['shadowMismatches']==0
            and 0<=v['entries']<=2048 and 0<=v['bytes']<=67108864 for v in rleRows)
        assert all(v[k]<=w[k] for v,w in zip(rleRows,rleRows[1:]) for k in ('hits','captures','refusals','shadowCells','shadowMismatches','evictions'))
        # No early identity-retirement is accepted; this guard is stronger than old Stage694.
        assert len(closeRows)==1 and closeRows[0] is rleRows[-1] and closeRows[0]['afterStop']
        assert closeRows[0]['entries']==closeRows[0]['bytes']==0 and closeRows[0]['hits']>0 and closeRows[0]['captures']>0
    except (AssertionError,KeyError,TypeError):issues.append(f'{mode}: actual RLE ON reuse/capture/bounds/zero shadow or post-stop clear witness absent')
    rleCaches[mode]={'markers':len(rleRows),'hitsLowerBound':max((v.get('hits',0) for v in rleRows),default=0),
        'capturesLowerBound':max((v.get('captures',0) for v in rleRows),default=0),'refusalsLowerBound':max((v.get('refusals',0) for v in rleRows),default=0),
        'maxObservedBytes':max((v.get('bytes',0) for v in rleRows),default=0),'maxObservedEntries':max((v.get('entries',0) for v in rleRows),default=0),
        'closeClearedAfterStop':len(closeRows)==1 and closeRows[0].get('afterStop') is True and closeRows[0].get('entries')==closeRows[0].get('bytes')==0,
        'shadowCells':max((v.get('shadowCells',0) for v in rleRows),default=0),'shadowMismatches':max((v.get('shadowMismatches',0) for v in rleRows),default=0)}
    rows=d.get('memoRows',[])
    gates=d.get('cacheGates',[])
    closes=d.get('cacheCloses',[])
    last={}
    counters=('hits','misses','stored','shadows','unknown','raceMismatch','shadowMismatch')
    if mode=='off' and (rows or gates or closes or d.get('cacheBinds') or d.get('cacheClassPins')):
        issues.append('OFF unexpected Column memo activity')
    if mode=='on':
        try:
            assert len(gates)==1 and 0<gates[0]['dictionary']<4096 and gates[0]['groups']==256 and gates[0]['bytes']==67108864 and gates[0]['fullShadow']=='false'
            assert d['cacheBinds']==d['cacheClassPins']==1
            assert closes==[{'groups':0,'bytes':0,'afterStop':True}]
        except (KeyError,TypeError,AssertionError):issues.append('ON actual exact provider/receipt/column and close-after-stop/clear witness absent')
        for v in rows:
            try:
                tid=v['tid'];h=v['hits'];expectedShadows=1+h//65536 if h>0 else 0
                assert v['fullShadow']=='false' and v['shadows']==expectedShadows
                assert v['raceMismatch']==v['shadowMismatch']==0 and v['stored']<=v['misses']
                assert v['groups']<=256 and v['bytes']<=67108864
                if tid in last:assert all(v[k]>=last[tid][k] for k in counters)
                last[tid]=v
            except (KeyError,TypeError,AssertionError):issues.append('ON native sampled guard count/mismatch/cache bounds or monotonic counters failed');break
        if not rows or not any(v.get('hits',0)>0 for v in rows) or not any(v.get('stored',0)>0 for v in rows):issues.append('ON actual original Column cache hit/store absent')
        if not any(v.get('hits',0)>v.get('shadows',0) for v in last.values()):issues.append('ON no positive avoided original Column.get(y) lower bound')
    totals={k:sum(v[k] for v in last.values()) for k in counters}
    caches[mode]={'markers':len(rows),'observedWorkers':len(last),'hitsLowerBound':totals['hits'],'storesLowerBound':totals['stored'],
        'sampledShadowChecksLowerBound':totals['shadows'],'avoidedOriginalGetCallsLowerBound':totals['hits']-totals['shadows'],
        'maxObservedBytes':max((v['bytes'] for v in rows),default=0),'maxObservedGroups':max((v['groups'] for v in rows),default=0),
        'closeClearedAfterStop':closes==[{'groups':0,'bytes':0,'afterStop':True}],
        'raceMismatch':max(totals['raceMismatch'],max((v.get('raceMismatch',0) for v in rows),default=0)),
        'shadowMismatch':max(totals['shadowMismatch'],max((v.get('shadowMismatch',0) for v in rows),default=0))}
common=[];rawDiff=[];ackDiff=[];nonempty=0;routeStartComparable=False
if set(r)=={'off','on'}:
    a,b=r['off'],r['on']
    for k in ('seed','cpus','names','adapterSha','frozenCoreSha','localFixtureCoreSha','policyBefore'):
        if a.get(k)!=b.get(k):issues.append('unequal actual paired input: '+k)
    common=sorted(set(a.get('raw',{}))&set(b.get('raw',{}))&set(a.get('acks',{}))&set(b.get('acks',{})))
    rawDiff=[k for k in common if a['raw'][k]!=b['raw'][k]]
    ackDiff=[k for k in common if a['acks'][k]!=b['acks'][k]]
    nonempty=sum(a['raw'][k][0]>0 for k in common)
    if len(common)<9 or not nonempty or rawDiff or ackDiff:issues.append('common fixed-coordinate native prephysics raw and stopped CRC WAL ACK evidence not exact')
def phasePass(p):
    try:
        res=p['resources']
        gait= p['sprintSamples']==0 if p['mode']=='survival-walk' else p['sprintSamples']>=0.75*p['samples']
        return (p['seconds']>=30 and p['radialBlocks']>=32 and p['receivedPerSecond']>=1 and p['receivedLogCount']/p['seconds']>=1
            and p['rolling6sWindows']>0 and p['rollingBelow1']==0 and p['maxReceiveGapSeconds']<6 and p['samples']>=25
            and p['groundedSamples']>=0.6*p['samples'] and gait and p['nearReadyMin']==p['nearUsedMin']==9 and p['minHealth']>0 and p['allSurvivalNonflight']
            and res and res['cgroupSampledSeconds']>=25 and res['tickSamples']>=20 and res['computeModes']==[2]
            and res['minGlobalTPS']>=18 and res['minLevelTPS']>=18)
    except (KeyError,TypeError,ZeroDivisionError):return False
def pairPass(d):
    if len(d.get('names',[]))!=2:return False
    pairs=d.get('coTravel',{})
    if set(pairs)!=set(PHASES):return False
    return all(v.get('matchedNativeSamples',0)>=20 and v.get('matchedSeconds',0)>=25 and v.get('maxHorizontalSeparation') is not None
        and v['maxHorizontalSeparation']<=32 and v.get('netDirectionCosine') is not None and v['netDirectionCosine']>=0.5
        and len(v.get('matchedRadialBlocks',[]))==2 and min(v['matchedRadialBlocks'])>=32 for v in pairs.values())
motions={}
for mode,d in r.items():
    phases=d.get('phases',{})
    expectedNames=set(d.get('names',[]))
    routeOK=bool(expectedNames) and set(phases)==expectedNames and all([p.get('mode') for p in phases[n]]==list(PHASES) for n in expectedNames)
    phaseOK=routeOK and all(phasePass(p) for n in expectedNames for p in phases[n])
    pairOK=pairPass(d)
    if not routeOK:motionIssues.append(mode+': two native grounded designated phase records absent')
    if not phaseOK:motionIssues.append(mode+': strict normal motion receipt/near9/gait/TPS/health gate red')
    if not pairOK:motionIssues.append(mode+': actual co-travel overlap/separation/direction gate red')
    motions[mode]={'phases':phases,'coTravel':d.get('coTravel',{}),'routeProtocolComplete':routeOK,'strictNearMotion':bool(phaseOK),'coTravelPass':bool(pairOK)}
comparisons={}
if set(motions)=={'off','on'} and all(v['routeProtocolComplete'] for v in motions.values()) and r['off']['names']==r['on']['names']:
    routeStartComparable=True
    for n in r['off']['names']:
        comparisons[n]={}
        for a,b in zip(motions['off']['phases'][n],motions['on']['phases'][n]):
            startDelta=math.dist(a['startXZ'],b['startXZ'])
            if a['mode']=='survival-walk' and startDelta>16:routeStartComparable=False
            row={'startSeparationBlocks':startDelta,'sameRouteProtocolNotFixedWaypoints':True,
               'rateDelta':b['receivedPerSecond']-a['receivedPerSecond'],'maxGapSecondsDelta':b['maxReceiveGapSeconds']-a['maxReceiveGapSeconds'],
               'rollingBelow1Off':a['rollingBelow1'],'rollingBelow1On':b['rollingBelow1'],
               'rollingWindowsOff':a['rolling6sWindows'],'rollingWindowsOn':b['rolling6sWindows'],
               'nearReadyOff':a['nearReadyMin'],'nearReadyOn':b['nearReadyMin'],'nearUsedOff':a['nearUsedMin'],'nearUsedOn':b['nearUsedMin'],
               'relativeRadialProgress':b['radialBlocks']/a['radialBlocks'] if a['radialBlocks']>0 else None}
            if a.get('resources') and b.get('resources'):
                row['averageCpuCoresDelta']=b['resources']['averageCpuCores']-a['resources']['averageCpuCores']
                row['peakHeapUsedDeltaBytes']=b['resources']['peakHeapUsedBytes']-a['resources']['peakHeapUsedBytes']
            comparisons[n][a['mode']]=row
if not routeStartComparable:motionIssues.append('paired actual route spawn starts not comparable')
report={'scope':'actual native hosted loopback synthetic clients, exact Stage680 core with disposable local auth+identity only, identical Stage699 two-cache adapter; RLE always ON, incremental original Column flag only; no phone/Nexuz or release',
        'issues':issues,'motionIssues':motionIssues,'specificIncrementalTwoCacheProofPass':not issues and set(r)=={'off','on'},
        'columnCacheWitness':caches,'rleCacheWitness':rleCaches,'hardware':hardware,'rawAckCommon':len(common),'rawNonemptyCommon':nonempty,
        'rawDifferences':rawDiff,'ackDifferences':ackDiff,'motion':motions,'routeStartComparable':routeStartComparable,
        'comparisons':comparisons,'productionAcceptance':False}
(base/'paired-stage701.json').write_text(json.dumps(report,indent=2))
print('P121_STAGE701_PAIR',json.dumps(report,indent=2))
assert not issues and set(r)=={'off','on'},issues
# No candidate speed claim on red/partial grounded routes. Preserve actual measurements.
assert routeStartComparable and motions['on']['strictNearMotion'] and motions['on']['coTravelPass'],'strict native motion remains red; not release'
