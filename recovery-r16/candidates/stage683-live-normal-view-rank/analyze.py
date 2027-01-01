"""Fail closed independently: original direct durable checks, real raw/ACK common
coordinates, native accepted stronger-rank witness, separate motion acceptance."""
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
    for f in d['focus']:
        if not {'ring','roots','outsideHint','baseline','validNormal','noNormalRef','noPhysicalOrHeld','publication11','sourceState','states'}<=f.keys():issues.append(f'{mode}: malformed focus marker');continue
        if not 0<=int(f['outsideHint'])<=int(f['roots'])<=50 or not 0<=int(f['baseline'])<=128 or int(f['validNormal'])<int(f['roots']):issues.append(f'{mode}: invalid bounded actual owner observation')
    for l in d['nativeLaunch']:
        if l.get('nativeLaunch')!='true' or l.get('oldRank')!='MAX' or l.get('newRank') not in ('0','1') or l.get('ring') not in ('1','2') or int(l['outsideHint'])<=0 or int(l['state']) not in (4,6,8,10) or (l['atCap']=='true')!=(int(l['oldHintCount'])==128):issues.append(f'{mode}: malformed strong native launch witness')
if r['off']['cpus']!=r['on']['cpus']:issues.append('unequal actual CPU affinity')
if r['off']['focus'] or r['off']['nativeLaunch']:issues.append('OFF unexpected ON focus/trace logic')
strong=len(r['on']['nativeLaunch'])>0
capStrong=any(l.get('atCap')=='true' and l.get('oldHintCount')=='128' for l in r['on']['nativeLaunch'])
outside=any(int(f.get('outsideHint','0'))>0 for f in r['on']['focus'])
if not strong:issues.append('actual native accepted task with stronger rank from an existing normal root outside old registry not observed')
# The separate focus sample's cadence may miss the exact same launch, but the
# launch trace itself explicitly contains positive outsideHint and rank.
rawCommon=sorted(set(r['off']['raw'])&set(r['on']['raw'])&set(r['off']['acks'])&set(r['on']['acks']))
rawDiff=[k for k in rawCommon if r['off']['raw'][k]!=r['on']['raw'][k]]
ackDiff=[k for k in rawCommon if r['off']['acks'][k]!=r['on']['acks'][k]]
nonempty=sum(r['off']['raw'][k][0]>0 for k in rawCommon)
if len(rawCommon)<9 or not nonempty or rawDiff or ackDiff:issues.append('common fixed-coordinate prephysics raw and stopped WAL ACK evidence not exact')
def phasePass(p):return p['seconds']>=30 and p['radialBlocks']>=32 and p['receivedPerSecond']>=1 and p['rolling6sWindows']>0 and p['rollingBelow1']==0 and p['maxReceiveGapSeconds']<6 and p['samples']>=25 and p['nearReadyMin']==p['nearUsedMin']==9 and p['minHealth']>0 and p['allSurvivalNonflight']
motions={m:{'phases':d['phases'],'strictNearMotion':all(len(d['phases'].get(n,[]))==2 and all(phasePass(p) for p in d['phases'][n]) for n in d['names'])} for m,d in r.items()}
report={'issues':issues,'actualOutsideOriginalHintRankWitness':strong,'actualFullRegistryStrongerRankWitness':capStrong,'sampledOutsideHintFocusWitness':outside,'rawAckCommon':len(rawCommon),'rawNonemptyCommon':nonempty,'rawDifferences':rawDiff,'ackDifferences':ackDiff,'nativeLaunchSamples':r['on']['nativeLaunch'][:8],'motion':motions,'specificRankProofPass':not issues,'productionAcceptance':False}
(base/'paired-stage683.json').write_text(json.dumps(report,indent=2))
print('P121_STAGE683_PAIR',json.dumps(report,indent=2))
assert not issues,issues
assert capStrong,'full original registry at actual stronger dispatch not observed; cap-specific witness inconclusive'
assert motions['on']['strictNearMotion'],'native motion remains red; not release'
