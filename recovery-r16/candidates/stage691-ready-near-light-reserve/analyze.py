"""Actual hosted native reserve admission, exact raw/ACK, separate real survival motion."""
import json,re,sys,pathlib,statistics
base=pathlib.Path(sys.argv[1])
r={mode:json.loads((base/mode/'result.json').read_text()) for mode in ('off','on')}
issues=[];gates={};witness={}
for mode,d in r.items():
    p=base/mode
    if d['arm']!=mode or d['state']!='CLIENT_MOTION_COMPLETE' or d['error'] or d['serverExit']!=0 or d['clientExit']!={n:0 for n in d['names']} or not d['dualIdentityWitness']:issues.append(f'{mode}: actual native complete motion or clean close absent')
    if not d['nativeCgroupAttached'] or len(d['cpus'])!=3:issues.append(f'{mode}: cgroup/three-core affinity absent')
    events=dict(l.split() for l in (p/'cgroup-memory-events.txt').read_text().splitlines())
    if int(events.get('oom','-1'))!=0 or int(events.get('oom_kill','-1'))!=0:issues.append(f'{mode}: OOM')
    if int((p/'cgroup-memory-peak.txt').read_text())>5905580032:issues.append(f'{mode}: memory margin')
    if d['walError'] or d['rawError'] or d['durableError'] or not d['walFrames'] or not d['raw'] or not d['acks']:issues.append(f'{mode}: raw or WAL durable evidence red')
    if not set(d['acks'])<=set(d['raw']):issues.append(f'{mode}: stopped ACK without observed native raw proof')
    count=0;reserve=0;oldest=0;capFull=0;ageSlot=0
    for f in d['focus']:
        try:
            active,low,high,age,near=[int(f[k]) for k in ('active','low','high','selectedAgeMs','near')]
            assert f['enabled']==str(mode=='on').lower() and active>=low and low>0 and high>=low
            assert f['eligible'] in ('true','false') and f['ageSlot'] in ('true','false')
            assert f['reserveAllowed']==str(active<high and high>low and f['ageSlot']=='false').lower()
            if f['eligible']=='true':
                assert age>=250 and 0<=near<=1
                count+=1;oldest=max(oldest,age)
                reserve+=f['reserveAllowed']=='true';capFull+=active>=high;ageSlot+=f['ageSlot']=='true'
            else:assert age==-1 and near==-1
        except (ValueError,KeyError,AssertionError):issues.append(f'{mode}: invalid actual guard observation')
    gates[mode]={'sampledRows':len(d['focus']),'eligible':count,'eligibleReservedGap':reserve,'oldestAgeMs':oldest,'eligibleCapFull':capFull,'eligibleAgeSlot':ageSlot}
    def unique(rows):
        out={}
        for v in rows:
            key=v.get('id')
            if not key or key in out:issues.append(f'{mode}: missing/duplicate native reserve id')
            out[key]=v
        return out
    sub=unique(d['reserveSubmits']);launch=unique(d['nativeLaunch']);entry=unique(d['reserveEntries'])
    if mode=='off' and (sub or launch or entry):issues.append('OFF unexpected reserve worker submission')
    if set(sub)!=set(launch) or not set(entry)<=set(sub):issues.append(f'{mode}: incomplete reserve trace correlation')
    accepted=0;entered=0;queue=[];w=[]
    for key,s in sub.items():
        try:
            assert s['state']=='8' and s['normalView']=='true' and s['exact3x3']=='true'
            active,low,high,age,near,op=[int(s[k]) for k in ('active','low','high','ageMs','near','opportunity')]
            assert 0<low<=active<high and age>=250 and near in (0,1) and op&7!=7
            l=launch[key];assert l['accepted'] in ('true','false') and 0<=int(l['activeAfter'])<=high
            if l['accepted']=='true':
                accepted+=1
                e=entry.get(key)
                if e is not None:
                    assert e['same']=='true' and e['state']=='9' and int(e['queueNs'])>=0
                    entered+=1;queue.append(int(e['queueNs'])/1e6)
                    w.append({'submit':s,'launch':l,'entry':e})
            else:assert key not in entry
        except (KeyError,ValueError,AssertionError):issues.append(f'{mode}: invalid native reserve admission/accounting/worker witness')
    witness[mode]={'submits':len(sub),'accepted':accepted,'exactState9Entries':entered,'queueMs':{'median':statistics.median(queue),'max':max(queue)} if queue else None,'samples':w[:12]}
if r['off']['cpus']!=r['on']['cpus'] or r['off']['seed']!=r['on']['seed']:issues.append('unequal actual CPU affinity or seed')
rawCommon=sorted(set(r['off']['raw'])&set(r['on']['raw'])&set(r['off']['acks'])&set(r['on']['acks']))
rawDiff=[k for k in rawCommon if r['off']['raw'][k]!=r['on']['raw'][k]]
ackDiff=[k for k in rawCommon if r['off']['acks'][k]!=r['on']['acks'][k]]
nonempty=sum(r['off']['raw'][k][0]>0 for k in rawCommon)
if len(rawCommon)<9 or not nonempty or rawDiff or ackDiff:issues.append('common fixed-coordinate prephysics raw and stopped WAL ACK evidence not exact')
def phasePass(p):return p['seconds']>=30 and p['radialBlocks']>=32 and p['receivedPerSecond']>=1 and p['rolling6sWindows']>0 and p['rollingBelow1']==0 and p['maxReceiveGapSeconds']<6 and p['samples']>=25 and p['nearReadyMin']==p['nearUsedMin']==9 and p['minHealth']>0 and p['allSurvivalNonflight']
motions={m:{'phases':d['phases'],'strictNearMotion':all(len(d['phases'].get(n,[]))==2 and all(phasePass(p) for p in d['phases'][n]) for n in d['names'])} for m,d in r.items()}
positive=witness['on']['exactState9Entries']>0 and witness['on']['accepted']>=witness['on']['exactState9Entries']
offGap=gates['off']['eligibleReservedGap']>0
report={'scope':'native hosted loopback synthetic clients only; no Nexuz, no phone rendering, cold recovery not run by this fixture',
        'issues':issues,'actualOffReadyNearLowHighGapObserved':offGap,'actualReservedLaunchAndWorkerEntry':positive,
        'guardSamples':gates,'nativeReserveWitness':witness,'rawAckCommon':len(rawCommon),'rawNonemptyCommon':nonempty,
        'rawDifferences':rawDiff,'ackDifferences':ackDiff,'motion':motions,'functionalRawAckPass':not issues,'reserveWitnessPass':positive and offGap and not issues,'productionAcceptance':False}
(base/'paired-stage691.json').write_text(json.dumps(report,indent=2))
print('P121_STAGE691_PAIR',json.dumps(report,indent=2))
assert not issues,issues
assert positive,'no actual reserved native stage8 launch and matching stage9 worker entry; inconclusive'
assert offGap,'no actual eligible OFF low/high guard sample; counterfactual unobserved, inconclusive'
assert motions['on']['strictNearMotion'],'native motion remains red; not release'
