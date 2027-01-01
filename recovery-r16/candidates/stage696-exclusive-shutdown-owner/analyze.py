"""Native fixed-input cache witness, CRC/WAL and motion comparisons. Functional and strict motion gates distinct."""
import json,re,sys,pathlib,math
base=pathlib.Path(sys.argv[1])
r={}
issues=[];motionIssues=[]
CORE='4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569'
ADAPTER=pathlib.Path('stage696-output/stage696-adapter.sha').read_text().strip()
PHASES=('survival-walk','survival-sprint')
caches={};hardware={}
for mode in ('off','on'):
    p=base/mode
    try:d=json.loads((p/'result.json').read_text())
    except Exception as e:
        issues.append(f'{mode}: missing native driver result {type(e).__name__}');continue
    r[mode]=d
    if d.get('arm')!=mode or d.get('seed') not in (999,20261228) or d.get('frozenCoreSha')!=CORE or d.get('adapterSha')!=ADAPTER or not re.fullmatch('[a-f0-9]{64}',d.get('localFixtureCoreSha','')):issues.append(f'{mode}: wrong pinned input')
    if not d.get('policyBefore') or d.get('policyBefore')!=d.get('policyAfter'):issues.append(f'{mode}: immutable policy receipt changed')
    if d.get('state')!='CLIENT_MOTION_COMPLETE' or d.get('error') or d.get('serverExit')!=0 or d.get('clientExit')!={n:0 for n in d.get('names',[])} or not d.get('dualIdentityWitness') or not d.get('armed'):issues.append(f'{mode}: actual native complete motion or clean close absent')
    if len(d.get('names',[])) not in (1,2) or d.get('fixtureIdentityRows')!=d.get('expectedFixtureIdentity') or set(d.get('fixtureIndexWitness',{}))!=set(d.get('names',[])) or not all(d.get('fixtureIndexWitness',{}).values()):issues.append(f'{mode}: actual local fixture identities and native name index consistency absent')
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
    if d.get('walError') or d.get('rawError') or not d.get('walFrames') or not d.get('raw') or not d.get('acks'):issues.append(f'{mode}: raw or WAL durable evidence red')
    elif not set(d['acks'])<=set(d['raw']):issues.append(f'{mode}: stopped ACK without observed native raw proof')
    if d.get('cacheModes')!=[["false","false"]] or d.get('cacheModeError') or d.get('hiddenCandidateMarkers') or d.get('rleError') or d.get('rleRows'):issues.append(f'{mode}: unexpected cache or unrelated candidate')
    log=(p/'server.log').read_text(errors='replace')
    re_pos=r'ChunkPos\[x=(-?\d+), z=(-?\d+)\]'
    skip={','.join(v) for v in re.findall(r'P121_STAGE696_SCHEDULED_CLOSE_OWNER chunk='+re_pos,log)}
    callback={','.join(v) for v in re.findall(r'Cross-chunk target persisted chunk='+re_pos,log)}
    fallback={','.join(v) for v in re.findall(r'Prepared target durably persisted during shutdown chunk='+re_pos,log)}
    duplicate={','.join(v) for v in re.findall(r'Missing prepared cross-chunk finalization for '+re_pos,log)}
    exact={v for v in skip if v in callback and v in d.get('raw',{}) and v in d.get('acks',{}) and v not in fallback}
    caches[mode]={'scheduledCloseTargets':sorted(skip),'confirmedCallbackRawAckTargets':sorted(exact),'shutdownFallbackTargets':sorted(fallback),'duplicateMissingTargets':sorted(duplicate),'durableError':d.get('durableError')}
    if mode=='off' and skip:issues.append('OFF unexpected candidate witness')
    if mode=='off' and d.get('durableError'):
        other=any(s in log for s in ('Permanent chunk generation failure','Durable prephysics projected-cell hash mismatch','generation halted','GENERATION_IDENTITY_REFUSED','Exception while unloading/saving level'))
        errors={','.join(v) for v in re.findall(r'Durable target persistence failed chunk='+re_pos,log)}
        if other or not duplicate or errors!=duplicate or not duplicate<=fallback or not duplicate<=set(d.get('raw',{})) or not duplicate<=set(d.get('acks',{})):issues.append('OFF unexplained durable error not expected duplicate with raw+ACK')

    if mode=='on' and (d.get('durableError') or duplicate or skip!=exact):issues.append('ON durability or ownership error, no waiver')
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
    if len(d.get('names',[]))==1:return True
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
report={'scope':'actual native hosted loopback synthetic clients, exact Stage680 core with disposable local auth+identity only, identical Stage696 flag-only adapter; cache disabled in both, no phone/Nexuz or release',
        'issues':issues,'motionIssues':motionIssues,'allNativeDurableClean':all(not v.get('durableError') for v in r.values()) and set(r)=={'off','on'},'specificShutdownOwnershipProofPass':not issues and set(r)=={'off','on'} and bool(caches.get('on',{}).get('confirmedCallbackRawAckTargets')),
        'shutdownOwnershipWitness':caches,'hardware':hardware,'rawAckCommon':len(common),'rawNonemptyCommon':nonempty,
        'rawDifferences':rawDiff,'ackDifferences':ackDiff,'motion':motions,'routeStartComparable':routeStartComparable,
        'comparisons':comparisons,'productionAcceptance':False}
(base/'paired-stage696.json').write_text(json.dumps(report,indent=2))
print('P121_STAGE696_PAIR',json.dumps(report,indent=2))
assert not issues and set(r)=={'off','on'},issues
# No candidate speed claim on red/partial grounded routes. Preserve actual measurements.
assert report['specificShutdownOwnershipProofPass'],'no naturally observed native scheduled-close target completed with exact raw+ACK; inconclusive, not release'
