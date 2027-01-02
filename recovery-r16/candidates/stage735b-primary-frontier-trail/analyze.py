"""Native fixed-input cache witness, CRC/WAL and motion comparisons. Functional and strict motion gates distinct."""
import json,re,sys,pathlib,math,os
base=pathlib.Path(sys.argv[1])
r={}
issues=[];motionIssues=[]
CORE='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
ADAPTER=os.environ['PNX_STAGE712_ADAPTER_SHA'];assert re.fullmatch('[a-f0-9]{64}',ADAPTER)
PHASES=('survival-walk','survival-sprint')
caches={};hardware={};closeWitness={};mirrorWitness={};coldWitness={};configWitness={};coldResults={}

def typed(log,d,phase):
    lines=[l for l in log.splitlines() if 'P121_STAGE712B_CONFIG ' in l]
    assert len(lines)==1 and lines[0].startswith('P121_STAGE712B_CONFIG '),f'{phase}: exact native typed config row missing'
    pairs=[x.split('=',1) for x in lines[0].split()[1:]]
    actual=dict(pairs); assert len(actual)==len(pairs)
    port=d['expectedPort'];udp=d['expectedUdp'];assert type(port) is int and type(udp) is int and 0<port<=65535 and 0<udp<=65535
    want={'phase':phase,'ip':'127.0.0.1','port':str(port),'maxPlayers':'2','world':'world','lang':'eng','allowList':'false','xboxAuth':'false','spawnRadius':'2','viewDistance':'6','forceResources':'false','levelThread':'false','tickRadius':'4','queue':'-1','query':'false','mode':'builtin','signaling':str(port),'udp':str(udp),'stun':'0','ice':'0','advertise':'127.0.0.1'}
    assert actual==want,(phase,actual,want)
    assert not any(x in log for x in ('STUN message send failed','stun.cloudflare.com:3478','stun.l.google.com:19302'))
    return actual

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
    if d.get('cacheModes')!=expected or d.get('cacheModeError') or d.get('hiddenCandidateMarkers') or d.get('rleError'):issues.append(f'{mode}: native cache/header/close owner flag/shadow/other candidate scope failed')
    log=(p/'server.log').read_text(errors='replace')
    try:
        assert d['cold'] is False
        configWitness[mode]={'fresh':typed(log,d,'fresh'),'cold':None,'restore':None}
        q=d['checkpointProof'];assert q['entries']>0 and all(re.fullmatch('[a-f0-9]{64}',q[k]) for k in ('stoppedStateSha256','prebootPnxSha256','postPnxSha256'))
    except Exception as exc:
        issues.append(f'{mode}: actual fresh typed settings / stopped snapshot proof red: {exc}')

    fmt=r'^P121_STAGE712_BYPASS n=(\d+) hits=(\d+) misses=(\d+) shadows=(\d+) evicted=(\d+) seed=(-?\d+) x=(-?\d+) z=(-?\d+) thread=(\S+) atMs=(\d+)$'
    rows=[dict(zip(('n','hits','misses','shadows','evicted','seed','x','z','thread','atMs'),[int(v) if i!=8 else v for i,v in enumerate(m.groups())])) for l in log.splitlines() if (m:=re.fullmatch(fmt,l))]
    flag=str(mode=='on').lower()
    modes=re.findall(r'^P121_STAGE712_MODE enabled=(true|false) trace=true$',log,re.M)
    malformed=sum('P121_STAGE712_BYPASS ' in l for l in log.splitlines())!=len(rows)
    windows=[(q['wallStartMs'],q['wallEndMs']) for ps in d.get('phases',{}).values() for q in ps]
    positive=[q for q in rows if q['thread'].startswith('ComputeThreadPool-') and any(a<=q['atMs']<=b for a,b in windows)]
    valid=modes==[flag] and not malformed and all(q['seed']==d.get('seed') and q['n']>0 and q['hits']>=q['n'] and q['hits']>=q['shadows'] for q in rows)
    valid=valid and (bool(positive) if mode=='on' else not rows)
    mirrorWitness[mode]={'valid':valid,'mode':modes,'rows':rows,'movingComputeRows':positive,'bypassLowerBound':max((q['n'] for q in rows),default=0),'shadowLowerBound':max((q['shadows'] for q in rows),default=0),'evictionLowerBound':max((q['evicted'] for q in rows),default=0)}
    if not valid:issues.append(f'{mode}: actual verify-only sparse moving compute bypass proof absent or malformed')
    try:
        c=json.loads((base/(mode+'-cold')/'result.json').read_text())
        coldLog=(base/(mode+'-cold')/'server.log').read_text(errors='replace')
        coldTyped=typed(coldLog,c,'cold')
        assert {k:v for k,v in coldTyped.items() if k!='phase'}=={k:v for k,v in configWitness[mode]['fresh'].items() if k!='phase'}
        q=d['checkpointProof'];rproof=c['restoreProof']
        assert rproof['onlyRootPnxRestored'] is True and rproof['entries']==q['entries']
        assert rproof['freshStoppedStateSha256']==rproof['actualBeforeRestoreSha256']==rproof['actualAfterRestoreSha256']==q['stoppedStateSha256']
        assert rproof['beforePnxSha256']==q['postPnxSha256'] and rproof['restoredPnxSha256']==rproof['freshPrebootPnxSha256']==q['prebootPnxSha256']
        configWitness[mode]['cold']=coldTyped;configWitness[mode]['restore']=rproof
        assert re.findall(r'^P121_STAGE712_MODE enabled=(true|false) trace=true$',(base/(mode+'-cold')/'server.log').read_text(errors='replace'),re.M)==[flag]
        assert c['cold'] is True and c['arm']==mode and c['seed']==d['seed'] and c['adapterSha']==d['adapterSha'] and c['frozenCoreSha']==d['frozenCoreSha'] and c['policyBefore']==c['policyAfter']==d['policyAfter']
        coldResults[mode]=c
        assert c['state']=='CLIENT_MOTION_COMPLETE' and not c['error'] and c['serverExit']==0 and c['clientExit']=={n:0 for n in d['names']}
        for n in d['names']:
            cl=(base/(mode+'-cold')/(n+'.log')).read_text(errors='replace')
            assert len(re.findall(r'^LOCAL_STAGE720_SETTLE_BEGIN ',cl,re.M))==1 and len(re.findall(r'^LOCAL_STAGE720_SETTLE_GROUNDED ticks=[1-9]\d* ',cl,re.M))==1
            assert cl.index('LOCAL_TERRA_SPAWN_PACKET_PASS')<cl.index('LOCAL_STAGE720_SETTLE_BEGIN')<cl.index('LOCAL_STAGE720_SETTLE_GROUNDED')<cl.index('LOCAL_MOTION_PHASE_START')
        assert c['dualIdentityWitness'] and c['fixtureIdentityRows']==d['fixtureIdentityRows'] and c['fixtureIndexWitness']==d['fixtureIndexWitness']
        assert c['spawnSeconds'] and set(c['spawnSeconds'])==set(d['names']) and c['nativeCgroupAttached'] and c['cpus']==d['cpus']
        assert not c['walError'] and not c['rawError'] and not c['durableError'] and c['walFrames']>=d['walFrames']
        assert all(c['acks'].get(k)==v for k,v in d['acks'].items())
        assert all(c['raw'][k]==d['raw'][k] for k in set(c['raw'])&set(d['raw']))
        assert set(c['acks'])<=set(c['raw'])|set(d['raw'])
        assert int((base/(mode+'-cold')/'driver-exit.txt').read_text())==0
        ce=dict(l.split() for l in (base/(mode+'-cold')/'cgroup-memory-events.txt').read_text().splitlines()); assert int(ce['oom'])==int(ce['oom_kill'])==0
        assert 0<int((base/(mode+'-cold')/'cgroup-memory-peak.txt').read_text())<=5905580032
        coldWitness[mode]={'pass':True,'spawnSeconds':c['spawnSeconds'],'startupSeconds':c['startupSeconds'],'priorAckRetained':len(d['acks']),'rawCommonObserved':len(set(c['raw'])&set(d['raw'])),'newAckCount':len(set(c['acks'])-set(d['acks'])),'identityRows':c['fixtureIdentityRows'],'scope':'cold real reconnect and stopped WAL retained; no claim of unobserved cold raw physical cells'}
    except Exception as exc:
        coldWitness[mode]={'pass':False,'error':str(exc)}
        issues.append(f'{mode}: exact cold reconnect / prior ACK preservation red')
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
        if not rows or not any(v['hits']>0 for v in rows) or not any(v['captures']>0 for v in rows):issues.append(f'{mode}: actual positive detached cache reuse absent')
        if any(v['shadowCells'] or v['shadowMismatches'] or v['entries']>2048 or v['bytes']>67108864 or v['phase']=='shadowMismatch' for v in rows):issues.append(f'{mode}: shadow unexpectedly active/mismatch/cache bounds violated')
        if not any(v['phase']=='close' and v['entries']==v['bytes']==0 and v['hits']>0 and v['captures']>0 for v in rows):issues.append(f'{mode}: exact close clear witness absent')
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
    if set(d.get('names',[]))!={'R16FixtureA','R16FixtureB'}:return False
    witness=d.get('cooperativeWitness',{});health=d.get('finalDrainHealth',{})
    if set(witness)!={'R16FixtureA','R16FixtureB'} or set(health)!=set(witness):return False
    for n,role in [('R16FixtureA','leader'),('R16FixtureB','follower')]:
        rows=witness[n];h=health[n]
        if [x.get('mode') for x in rows]!=list(PHASES) or any(x.get('role')!=role or x.get('steps',0)<=0 or x.get('distinctPairedSamples',0)<20 or x.get('maxNativeSeparation',100)>16 for x in rows):return False
        if h.get('samples',0)<5 or h.get('minHealth',-1)<=0 or h.get('durationSeconds',0)<9:return False
    trails=d.get('attemptedTrailWitness',{})
    if set(trails)!={'R16FixtureA','R16FixtureB'} or trails['R16FixtureB']!=[]:return False
    rows=trails['R16FixtureA']
    if [x.get('mode') for x in rows]!=list(PHASES):return False
    total=0;lastEdges=0;lastTargets=0;lastRepeats=0
    for row,coop in zip(rows,witness['R16FixtureA']):
        total+=coop['steps']
        e,t,r=row.get('distinctEdges',-1),row.get('distinctTargets',-1),row.get('repeatedAttempts',-1)
        if row.get('edgeAttempts')!=total or not(0<total<=1280 and e>=lastEdges and t>=lastTargets and r>=lastRepeats and 0<t<=e<=total and e+r==total):return False
        lastEdges,lastTargets,lastRepeats=e,t,r
    pairs=d.get('coTravel',{})
    if set(pairs)!=set(PHASES):return False
    return all(v.get('matchedNativeSamples',0)>=20 and v.get('matchedSeconds',0)>=25 and v.get('maxHorizontalSeparation') is not None
        and v['maxHorizontalSeparation']<=16 and v.get('maxVerticalSeparation') is not None and v['maxVerticalSeparation']<=8 and v.get('netDirectionCosine') is not None and v['netDirectionCosine']>=0.8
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
    motions[mode]={'phases':phases,'coTravel':d.get('coTravel',{}),'routeProtocolComplete':routeOK,'strictNearMotion':bool(phaseOK),'coTravelPass':bool(pairOK),'cooperativeWitness':d.get('cooperativeWitness',{}),'finalDrainHealth':d.get('finalDrainHealth',{}),'attemptedTrailWitness':d.get('attemptedTrailWitness',{})}
coldMotion={}
for mode,d in coldResults.items():
    p=d.get('phases',{});names=set(d.get('names',[]))
    routeOK=bool(names) and set(p)==names and all([x.get('mode') for x in p[n]]==list(PHASES) for n in names)
    nearOK=routeOK and all(phasePass(x) for n in names for x in p[n])
    pairOK=pairPass(d)
    if not nearOK:motionIssues.append(mode+'-cold: strict normal motion receipt/near9/gait/TPS/health gate red')
    if not pairOK:motionIssues.append(mode+'-cold: actual co-travel gate red')
    coldMotion[mode]={'phases':p,'routeProtocolComplete':routeOK,'strictNearMotion':bool(nearOK),'coTravelPass':bool(pairOK),'cooperativeWitness':d.get('cooperativeWitness',{}),'finalDrainHealth':d.get('finalDrainHealth',{}),'attemptedTrailWitness':d.get('attemptedTrailWitness',{})}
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
report={'scope':'actual native hosted loopback synthetic clients, Stage703b adapter plus exact verify-only sparse mirror; identical adapter both arms, local auth+identity only; no phone/Nexuz or release',
        'issues':issues,'motionIssues':motionIssues,'specificSparseVerifyProofPass':not issues and set(r)=={'off','on'},'mirrorWitness':mirrorWitness,'coldWitness':coldWitness,'typedConfigAndRestoreWitness':configWitness,
        'cacheWitness':caches,'shutdownOwnershipWitness':closeWitness,'allNativeDurableClean':set(r)=={'off','on'} and all(not x.get('durableError') and not x.get('rawError') and not x.get('walError') for x in r.values()),'positiveNaturalCloseWitnessEitherArm':any(v['naturalSpecificWitnessObserved'] for v in closeWitness.values()),'hardware':hardware,'rawAckCommon':len(common),'rawCommon':len(rawCommon),'ackCommon':len(ackCommon),'rawNonemptyCommon':nonempty,
        'rawDifferences':rawDiff,'ackDifferences':ackDiff,'motion':motions,'coldMotion':coldMotion,'routeStartComparable':routeStartComparable,
        'comparisons':comparisons,'productionAcceptance':False,'actorLifetimeVerifiedSeparatelyStage684b':True,'combinedFlags':'Only sparse verify mirror differs; RLE/header/close/full-inline ON both; both use exact adapter overlay'}
(base/'paired-stage735b.json').write_text(json.dumps(report,indent=2))
print('P121_STAGE735B_PAIR',json.dumps(report,indent=2))
assert not issues and set(r)=={'off','on'},issues
# No candidate speed claim on red/partial grounded routes. Preserve actual measurements.
assert routeStartComparable and set(motions)==set(coldMotion)=={'off','on'} and not motionIssues and all(v['strictNearMotion'] and v['coTravelPass'] for x in (motions,coldMotion) for v in x.values()),'strict fresh/cold native cooperative motion remains red; not release'
