"""Native fixed-input cache witness, CRC/WAL and motion comparisons. Functional and strict motion gates distinct."""
import json,re,sys,pathlib,math
base=pathlib.Path(sys.argv[1])
r={}
issues=[];motionIssues=[]
CORE='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
observer=json.loads((base/'observer-proof.json').read_text())
assert observer['baseAdapter']=='7f70a68cc6dbdebde2ec78c36d08d76d281524c6cd6efb4bf35eac5f43d294a6' and observer['baseClass']=='5181dd5c78646a5e93010b8d7139bfaab7ef40830ccf0ce7e20d09c8359c6f2f' and observer['overlayClass']=='383dd48c7818ab043890af1741c98ece5af428a02b612d22ed8d572a1541bd01' and observer['changedClasses']==['org/powernukkitx/terra/RleDetachedCache.class'] and observer['unchangedEntries']==6338 and not observer['productionAcceptance']
ADAPTER=observer['observerAdapter'];assert re.fullmatch('[a-f0-9]{64}',ADAPTER) and ADAPTER!=observer['baseAdapter']
PHASES=('survival-walk','survival-sprint')
caches={};hardware={};closeWitness={}
for mode in ('off','on'):
    p=base/mode
    try:d=json.loads((p/'result.json').read_text())
    except Exception as e:
        issues.append(f'{mode}: missing native driver result {type(e).__name__}');continue
    r[mode]=d
    if d.get('arm')!=mode or d.get('seed') not in (999,20261228) or d.get('frozenCoreSha')!=CORE or d.get('adapterSha')!=ADAPTER or not re.fullmatch('[a-f0-9]{64}',d.get('localFixtureCoreSha','')):issues.append(f'{mode}: wrong pinned input')
    if not d.get('cloudPathMarkerBound') or not d.get('localLoopbackOnly'):issues.append(f'{mode}: missing cloud-only path/network guard')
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
    if d.get('walError') or d.get('rawError') or d.get('durableError') or not d.get('walFrames') or not d.get('raw') or not d.get('acks'):issues.append(f'{mode}: raw or WAL durable evidence red')
    elif not set(d['acks'])<=set(d['raw']):issues.append(f'{mode}: stopped ACK without observed native raw proof')
    expected=[["true","false","true","true"]]
    if len(d.get('names',[]))!=2:issues.append(f'{mode}: actual dual co-travel required')
    if d.get('scratchModes')!=[["true" if mode=='on' else "false","false"]] or d.get('scratchTraceUnexpected'):
        issues.append(f'{mode}: exact loaded Stage713 scratch flag or trace-OFF proof absent')
    if d.get('cacheModes')!=expected or d.get('cacheModeError') or d.get('hiddenCandidateMarkers') or d.get('rleError'):issues.append(f'{mode}: native cache/header/close owner flag/shadow/other candidate scope failed')
    log=(p/'server.log').read_text(errors='replace')
    re_pos=r'ChunkPos\[x=(-?\d+), z=(-?\d+)\]'
    skip={','.join(v) for v in re.findall(r'P121_STAGE696_SCHEDULED_CLOSE_OWNER chunk='+re_pos,log)}
    callback={','.join(v) for v in re.findall(r'Cross-chunk target persisted chunk='+re_pos,log)}
    fallback={','.join(v) for v in re.findall(r'Prepared target durably persisted during shutdown chunk='+re_pos,log)}
    duplicate={','.join(v) for v in re.findall(r'Missing prepared cross-chunk finalization for '+re_pos,log)}
    exact={v for v in skip if v in callback and v in d.get('raw',{}) and v in d.get('acks',{}) and v not in fallback}
    # A prior normal persistence message for the same coordinate cannot prove a deferred close callback.
    rawLines=log.splitlines();ordered=set()
    for v in exact:
        x,z=v.split(',');pos=f'ChunkPos[x={x}, z={z}]'
        skips=[i for i,l in enumerate(rawLines) if 'P121_STAGE696_SCHEDULED_CLOSE_OWNER chunk='+pos in l]
        confirms=[i for i,l in enumerate(rawLines) if 'Cross-chunk target persisted chunk='+pos in l]
        proofs=[i for i,l in enumerate(rawLines) if 'DURABLE_PREPHYSICS_PROJECTION_PASS '+pos in l]
        if skips and any(min(skips)<p<c for p in proofs for c in confirms):ordered.add(v)
    exact=ordered
    closeWitness[mode]={'scheduledCloseTargets':sorted(skip),'confirmedCallbackRawAckTargets':sorted(exact),'shutdownFallbackTargets':sorted(fallback),'duplicateMissingTargets':sorted(duplicate),'durableError':d.get('durableError')}
    if d.get('durableError') or duplicate or skip!=exact or not fallback<=set(d.get('raw',{})) or not fallback<=set(d.get('acks',{})):
        issues.append(f'{mode}: actual close owner durable gate red (no waiver)')
    closeWitness[mode]['naturalSpecificWitnessObserved']=bool(exact)
    closeWitness[mode]['actualRawAckTargets']={v:{'raw':d['raw'][v],'ack':d['acks'][v]} for v in sorted(exact)}
    rows=d.get('rleRows',[])
    if mode in ('off','on'):
        if not rows or not any(v['hits']>0 for v in rows) or not any(v['captures']>0 for v in rows):issues.append(mode+': actual positive detached cache reuse absent')
        if any(v['shadowCells'] or v['shadowMismatches'] or v['entries']>2048 or v['bytes']>67108864 or v['phase']=='shadowMismatch' for v in rows):issues.append(mode+': shadow unexpectedly active/mismatch/cache bounds violated')
        if not any(v['phase']=='close' and v['entries']==v['bytes']==0 and v['hits']>0 and v['captures']>0 for v in rows):issues.append(mode+': exact RLE close clear witness absent')
    caches[mode]={'markers':len(rows),'hitsLowerBound':max((v['hits'] for v in rows),default=0),'capturesLowerBound':max((v['captures'] for v in rows),default=0),
        'maxObservedBytes':max((v['bytes'] for v in rows),default=0),'maxObservedEntries':max((v['entries'] for v in rows),default=0),
        'closeCleared':any(v['phase']=='close' and v['entries']==v['bytes']==0 for v in rows),
        'shadowCells':max((v['shadowCells'] for v in rows),default=0),'shadowMismatches':max((v['shadowMismatches'] for v in rows),default=0)}
common=[];rawCommon=[];ackCommon=[];rawDiff=[];ackDiff=[];nonempty=0;routeStartComparable=False
if set(r)=={'off','on'}:
    a,b=r['off'],r['on']
    for k in ('seed','cpus','names','adapterSha','frozenCoreSha','localFixtureCoreSha','policyBefore'):
        if a.get(k)!=b.get(k):issues.append('unequal actual paired input: '+k)
    common=sorted(set(a.get('raw',{}))&set(b.get('raw',{}))&set(a.get('acks',{}))&set(b.get('acks',{})))
    rawCommon=sorted(set(a.get('raw',{}))&set(b.get('raw',{})))
    ackCommon=sorted(set(a.get('acks',{}))&set(b.get('acks',{})))
    rawDiff=[k for k in rawCommon if a['raw'][k]!=b['raw'][k]]
    ackDiff=[k for k in ackCommon if a['acks'][k]!=b['acks'][k]]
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
report={'scope':'actual native hosted loopback synthetic co-travel, exact Stage703 production core, exact Stage713 validated scratch adapter plus one Stage709 observer-only local atomic RLE trace method; actor cleanup/RLE/header/close true and shadow OFF in both; no phone/Nexuz or release',
        'observerOverlay':observer,'issues':issues,'motionIssues':motionIssues,'specificCombinedFunctionalProofPass':not issues and set(r)=={'off','on'},
        'cacheWitness':caches,'shutdownOwnershipWitness':closeWitness,'allNativeDurableClean':set(r)=={'off','on'} and all(not x.get('durableError') and not x.get('rawError') and not x.get('walError') for x in r.values()),'positiveNaturalCloseWitnessEitherArm':any(v['naturalSpecificWitnessObserved'] for v in closeWitness.values()),'hardware':hardware,'rawAckCommon':len(common),'rawCommon':len(rawCommon),'ackCommon':len(ackCommon),'rawNonemptyCommon':nonempty,
        'rawDifferences':rawDiff,'ackDifferences':ackDiff,'motion':motions,'routeStartComparable':routeStartComparable,
        'comparisons':comparisons,'productionAcceptance':False,'actorLifetimeVerifiedSeparatelyStage684b':True,'combinedFlags':'Stage713 scratch only OFF/ON, scratch trace OFF both; RLE/header/close ON and shadow OFF both. Actual read count positive in prior fixed/cold Stage713b only, not counted during movement.'}
(base/'paired-stage716.json').write_text(json.dumps(report,indent=2))
print('P121_STAGE716_PAIR',json.dumps(report,indent=2))
assert not issues and set(r)=={'off','on'},issues
# Original strict parser must complete on both arms; no offline reconstruction fallback.
assert all(x.get('rleError') is None for x in r.values()),'native diagnostic record split or malformed'
# No candidate speed claim on red/partial grounded routes. Preserve actual measurements.
assert routeStartComparable and motions['on']['strictNearMotion'] and motions['on']['coTravelPass'],'strict native motion remains red; not release'
