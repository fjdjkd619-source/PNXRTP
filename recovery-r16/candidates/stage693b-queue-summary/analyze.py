"""Fail closed independently: original direct durable checks, real raw/ACK common
coordinates, native queue-entry inversion/delay witness, separate motion acceptance."""
import json,re,sys,pathlib
base=pathlib.Path(sys.argv[1])
r={mode:json.loads((base/mode/'result.json').read_text()) for mode in ('off','on')}
issues=[]
for mode,d in r.items():
    p=base/mode
    if d['arm']!=mode or d['state']!='CLIENT_MOTION_COMPLETE' or d['error'] or d['serverExit']!=0 or d['clientExit']!={n:0 for n in d['names']} or not d['dualIdentityWitness']:issues.append(f'{mode}: actual native complete motion or clean close absent')
    if d.get('fixtureIdentityRows')!=d.get('expectedFixtureIdentity') or set(d.get('fixtureIndexWitness',{}))!=set(d['names']) or not all(d['fixtureIndexWitness'].values()):issues.append(f'{mode}: actual fixture UUID and native name-index consistency absent')
    if not d['nativeCgroupAttached'] or len(d['cpus'])!=3:issues.append(f'{mode}: cgroup/three-core affinity absent')
    events=dict(l.split() for l in (p/'cgroup-memory-events.txt').read_text().splitlines())
    if int(events.get('oom','-1'))!=0 or int(events.get('oom_kill','-1'))!=0:issues.append(f'{mode}: OOM')
    if int((p/'cgroup-memory-peak.txt').read_text())>5905580032:issues.append(f'{mode}: memory margin')
    if d['walError'] or d['rawError'] or d['durableError'] or not d['walFrames'] or not d['raw'] or not d['acks']:issues.append(f'{mode}: raw or WAL durable evidence red')
    # Markers are success-only; every stopped ACK target must also have passed actual native raw proof in this fresh generated run.
    if not set(d['acks'])<=set(d['raw']):issues.append(f'{mode}: stopped ACK without observed native raw proof')
    expectedFifo=str(mode=='on').lower()
    if d['poolModes']!=[expectedFifo]:issues.append(f'{mode}: actual constructor mode absent')
    if d.get('closeRows')!=[{'shutdown':'true','quiescent':'true','fifo':expectedFifo}]:issues.append(f'{mode}: actual compute pool quiescent shutdown snapshot absent')
    sums={int(q['stable']):q for q in d['queueSummary']}
    if not {-1,8}<=set(sums):issues.append(f'{mode}: scheduler or lighting actual start absent')
    for s in (-1,8):
        rows=[q for q in d['queueRows'] if int(q['stable'])==s]
        summary=sums.get(s,{})
        stride=16 if s==-1 else 1
        starts=int(summary.get('starts','-1'))
        if not rows or len(rows)!=starts//stride or len(rows)>4096:issues.append(f'{mode}: incomplete bounded entry trace stage {s}')
        if sorted(int(q['seq']) for q in rows)!=list(range(stride,starts+1,stride)):issues.append(f'{mode}: missing/duplicate sampled native queue start')
        if any(q['fifo']!=expectedFifo or q['worker']!='true' or int(q['waitNs'])<0 or (q['inverted']=='true' and q['sameWorker']!='true') for q in rows):issues.append(f'{mode}: invalid runtime mode/queue trace')
        if s==8 and rows and (int(summary.get('maxNs','-1'))!=max(int(q['waitNs']) for q in rows) or int(summary.get('inverted','-1'))!=sum(q['inverted']=='true' for q in rows)):issues.append(f'{mode}: shutdown accounting mismatch')
if r['off']['cpus']!=r['on']['cpus']:issues.append('unequal actual CPU affinity')
rawCommon=sorted(set(r['off']['raw'])&set(r['on']['raw'])&set(r['off']['acks'])&set(r['on']['acks']))
rawDiff=[k for k in rawCommon if r['off']['raw'][k]!=r['on']['raw'][k]]
ackDiff=[k for k in rawCommon if r['off']['acks'][k]!=r['on']['acks'][k]]
nonempty=sum(r['off']['raw'][k][0]>0 for k in rawCommon)
if len(rawCommon)<9 or not nonempty or rawDiff or ackDiff:issues.append('common fixed-coordinate prephysics raw and stopped WAL ACK evidence not exact')
def phasePass(p):return p['seconds']>=30 and p['radialBlocks']>=32 and p['receivedPerSecond']>=1 and p['rolling6sWindows']>0 and p['rollingBelow1']==0 and p['maxReceiveGapSeconds']<6 and p['samples']>=25 and p['nearReadyMin']==p['nearUsedMin']==9 and p['minHealth']>0 and p['allSurvivalNonflight']
motions={m:{'phases':d['phases'],'strictNearMotion':all(len(d['phases'].get(n,[]))==2 and all(phasePass(p) for p in d['phases'][n]) for n in d['names'])} for m,d in r.items()}
def stats(rows):
    waits=sorted(int(q['waitNs'])/1e6 for q in rows)
    return dict(count=len(waits),p95Ms=waits[(95*len(waits)+99)//100-1] if waits else None,maxMs=max(waits,default=None),over1000Ms=sum(w>=1000 for w in waits),inverted=sum(q['inverted']=='true' for q in rows),sameWorker=sum(q['sameWorker']=='true' for q in rows))
queues={}
for mode,d in r.items():
    queues[mode]={'all':{str(s):stats([q for q in d['queueRows'] if int(q['stable'])==s]) for s in (-1,8)},'phases':{}}
    for n,phases in d['phases'].items():
        queues[mode]['phases'][n]={p['mode']:{str(s):stats([q for q in d['queueRows'] if int(q['stable'])==s and p['wallStartMs']<=int(q['atMs'])<=p['wallEndMs']]) for s in (-1,8)} for p in phases}
actualLifoInversion=queues['off']['all']['8']['inverted']>0
actualLongLightingEntry=queues['off']['all']['8']['over1000Ms']>0
movementLighting=[s['8'] for perClient in queues['off']['phases'].values() for s in perClient.values()]
actualMovementLifoInversion=any(s['inverted']>0 for s in movementLighting)
actualMovementLongLightingEntry=any(s['over1000Ms']>0 for s in movementLighting)
if not actualMovementLifoInversion:issues.append('actual stable8 same-worker inversion during movement absent')
if not actualMovementLongLightingEntry:issues.append('actual stable8 launch-to-worker delay >=1s during movement absent')
if not actualLifoInversion:issues.append('actual same-submitter worker stable8 inversion absent')
if not actualLongLightingEntry:issues.append('actual stable8 launch-to-worker delay >=1s absent')
for mode in ('off','on'):
    for n,phases in queues[mode]['phases'].items():
        for phase,stages in phases.items():
            if stages['8']['count']==0:issues.append(f'{mode}: {n} {phase} native lighting entries absent')
report={'issues':issues,'actualLifoInversion':actualLifoInversion,'actualLongLightingEntry':actualLongLightingEntry,'actualMovementLifoInversion':actualMovementLifoInversion,'actualMovementLongLightingEntry':actualMovementLongLightingEntry,'queueEntry':queues,'rawAckCommon':len(rawCommon),'rawNonemptyCommon':nonempty,'rawDifferences':rawDiff,'ackDifferences':ackDiff,'motion':motions,'specificQueueProofPass':not issues,'productionAcceptance':False}
(base/'paired-stage693.json').write_text(json.dumps(report,indent=2))
print('P121_STAGE693_PAIR',json.dumps(report,indent=2))
assert not issues,issues
assert queues['on']['all']['8']['inverted']<queues['off']['all']['8']['inverted'],'actual stable8 local inversion did not decrease'
assert queues['on']['all']['8']['p95Ms']<queues['off']['all']['8']['p95Ms'],'actual stable8 queue p95 did not decrease'
assert motions['on']['strictNearMotion'],'native motion remains red; not release'
