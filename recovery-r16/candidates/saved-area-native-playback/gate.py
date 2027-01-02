#!/usr/bin/env python3
"""Actual distinct pregen/play proof; old strict movement functions used verbatim."""
import hashlib, json, os, pathlib, re, sys, math
import proof
import trace_original
base=pathlib.Path(sys.argv[1]); A=base/'off'; B=base/'off-cold'
a=json.loads((A/'pregen-result.json').read_text()); b=json.loads((B/'result.json').read_text())
strict=(pathlib.Path(__file__).parent/'strict.py').read_text()
assert hashlib.sha256(strict.encode()).hexdigest()=='f631fe90b88eeca88f2ad60cb173cef9010686ccbe75d2310f94dcbfe6b81107'
PHASES=('survival-walk','survival-sprint')
exec(strict[strict.index('def typed('):strict.index("\nfor mode in ('off','on'):")])
exec(strict[strict.index('def phasePass('):strict.index('motions={}')])
issues=[]
def check(name,fn):
    try: result=fn(); assert result is not False;return True
    except Exception as exc:issues.append(name+': '+type(exc).__name__+': '+str(exc));return False
def log(p):return p.read_text(errors='replace')
al=log(A/'server.log');bl=log(B/'server.log')
if (B.parent/'off-cold-root-logs').exists():raise RuntimeError('unexpected root-log path')
blraw=bl+'\n'+log(B/'native-root-logs'/'server.log')
cl={n:log(B/(n+'.log')) for n in proof.NAMES}
def base_guard():
    assert a['pass'] and a['state']=='OFFLINE_PREGEN_COMPLETE' and not a['error'] and a['serverExit']==0
    assert b['state']=='CLIENT_MOTION_COMPLETE' and not b['error'] and b['serverExit']==0 and b['armed']
    assert b['clientExit']=={n:0 for n in proof.NAMES} and b['dualIdentityWitness']
    assert b['fixtureIdentityRows']==b['expectedFixtureIdentity'] and all(b['fixtureIndexWitness'].values())
    assert a['pins']==b['savedAreaPins'] and a['seed']==b['seed']==999
    assert a['policyBefore']==a['policyAfter']==b['policyBefore']==b['policyAfter']
    assert a['cloudPathMarkerBound'] and b['cloudPathMarkerBound'] and a['localLoopbackOnly'] and b['localLoopbackOnly']
    assert a['cold'] is False and b['cold'] is True
    assert b['savedAreaIdle'] and (B/'pregen-idle.json').is_file()
    assert all(not x['walError'] and not x['rawError'] and not x['durableError'] and x['checkpointProof'] for x in (a,b))
    assert a['physical']['acks']==a['acks'] and b['physical']['acks']==b['acks']
def configs():
    x,y=typed(al,a,'fresh'),typed(bl,b,'cold')
    assert {k:v for k,v in x.items() if k!='phase'}=={k:v for k,v in y.items() if k!='phase'}
    q=a['checkpointProof'];r=b['restoreProof']
    assert r['onlyRootPnxRestored'] and r['entries']==q['entries']
    assert r['freshStoppedStateSha256']==r['actualBeforeRestoreSha256']==r['actualAfterRestoreSha256']==q['stoppedStateSha256']
    assert r['beforePnxSha256']==q['postPnxSha256'] and r['restoredPnxSha256']==r['freshPrebootPnxSha256']==q['prebootPnxSha256']
    assert re.findall(r'^P121_STAGE712_MODE enabled=(true|false) trace=true$',al,re.M)==re.findall(r'^P121_STAGE712_MODE enabled=(true|false) trace=true$',bl,re.M)==['true']
def hardware():
    for path,d in ((A,a),(B,b)):
        assert int((path/'driver-exit.txt').read_text())==0 and d['nativeCgroupAttached'] and len(d['cpus'])==3
        events=dict(l.split() for l in (path/'cgroup-memory-events.txt').read_text().splitlines())
        cpu=dict(l.split() for l in (path/'cgroup-cpu-stat.txt').read_text().splitlines())
        peak=int((path/'cgroup-memory-peak.txt').read_text())
        assert int(events['oom'])==int(events['oom_kill'])==0 and 0<peak<=5905580032
        samples=d['cgroupSamples'];assert len(samples)>10
        assert all(s['usageUsec']<=t['usageUsec'] and s['throttledUsec']<=t['throttledUsec'] and s['atMs']<=t['atMs'] for s,t in zip(samples,samples[1:]))
        assert int(cpu['usage_usec'])>=samples[-1]['usageUsec']>samples[0]['usageUsec']
        assert all(0<=s['memoryBytes']<=peak and 0<=s['peakMemoryBytes']<=peak for s in samples)
        res=d['allResources'];assert res and res['cpuUsec']>0 and res['tickSamples']>0 and res['computeModes']==[2]
        assert 0<res['peakHeapUsedBytes']<=res['heapMaxBytes']<=2684354560
    assert a['cpus']==b['cpus']
def prearm():
    assert trace_original.arm(B,'off-cold')['exactSuccessfulTrace']
    for n in proof.NAMES:
        s=cl[n]
        assert len(re.findall(r'^LOCAL_STAGE720_SETTLE_BEGIN ',s,re.M))==1 and len(re.findall(r'^LOCAL_STAGE720_SETTLE_GROUNDED ticks=[1-9]\d* ',s,re.M))==1
        assert s.index('LOCAL_TERRA_SPAWN_PACKET_PASS')<s.index('LOCAL_STAGE720_SETTLE_BEGIN')<s.index('LOCAL_STAGE720_SETTLE_GROUNDED')<s.index('LOCAL_MOTION_PHASE_START')
checks={k:check(k,fn) for k,fn in (('baseGuard',base_guard),('configRestore',configs),('hardware',hardware),('actualPrearm',prearm))}
bound=proof.playback_boundary(bl,cl,a['acks'])
for n in proof.NAMES:
    for p in b['phases'][n]:
        for tag in ('startXZ','endXZ'):
            c=proof.coord(*p[tag])
            if c not in proof.SAFE:bound['outside'].append((n,tag,*c))
bound['allObservedCentersInConservativeEnvelope'] &= not bound['outside']
persist=proof.play_persistence(a['physical'],b['physical'],blraw,a['raw'])
phases=b['phases'];route=set(phases)==set(proof.NAMES) and all([x['mode'] for x in phases[n]]==list(PHASES) for n in proof.NAMES)
motion=route and all(phasePass(x) for n in proof.NAMES for x in phases[n])
pair=pairPass(b)
# Login target explicit; original trace and ground settle still separately required.
login=all(0<v<=20 for v in b['spawnSeconds'].values()) and set(b['spawnSeconds'])==set(proof.NAMES)
# Positive moving compute/cache witnesses do not apply on the no-new-generation path.
# Keep original positive witness visible rather than redefining original paired strict gate.
cache={label:{'configured':d['cacheModes']==[['true','false','true','true']] and not d['cacheModeError'] and not d['hiddenCandidateMarkers'] and not d['rleError'],
             'bounded':not any(v['shadowCells'] or v['shadowMismatches'] or v['entries']>2048 or v['bytes']>67108864 or v['phase']=='shadowMismatch' for v in d['rleRows']),
             'positiveHitsCaptures':any(v['hits']>0 and v['captures']>0 for v in d['rleRows'])}
       for label,d in (('pregen',a),('play',b))}
checks['cacheBounds']=all(v['configured'] and v['bounded'] for v in cache.values())
saved=all(checks.values()) and bound['allObservedCentersInConservativeEnvelope'] and bound['allReceivedPreviouslyAcknowledged'] and persist['savedOnlyEvidencePass']
report={'scope':'native two-player saved-area loopback only; no Nexuz/mobile/new-territory acceptance or comparative gain','checks':checks,'issues':issues,'pregen':a['persistenceProof'],'boundary':bound,'persistence':persist,'routeProtocolComplete':route,'originalStrictMotion':motion,'originalCoTravelGate':pair,'login20s':login,'cache':cache,'phases':phases,'spawnSeconds':b['spawnSeconds'],'startupSeconds':b['startupSeconds'],'savedAreaOnlyEvidencePass':bool(saved),'savedAreaStrictGameplayPass':bool(saved and motion and pair and login),'productionAcceptance':False}
(base/'saved-area-report.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
assert report['savedAreaStrictGameplayPass'],'saved-area evidence incomplete or strict actual gameplay red'
