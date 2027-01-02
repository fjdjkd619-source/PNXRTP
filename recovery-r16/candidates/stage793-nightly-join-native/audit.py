#!/usr/bin/env python3
"""Independent Stage793 physical and transcript replay; never changes runtime or accepts gameplay."""
import gzip,hashlib,json,pathlib,re,shutil,sys,tempfile
import physical_proof as physical

TARGETS={f'{x},{z}' for x in range(-16,17) for z in range(-16,17) if x*x+z*z<=256}
assert len(TARGETS)==797
MARK='PNXRTP: requested spawn area has verified persisted finalization records.'
COUNTS=r'Обёртки запросов: (\d+); входов в ядро: (\d+); отложено до входа: (\d+); COMPLETE\+lighting без hold: (\d+); ошибок/отмен: (\d+)'
PERSIST=r'Подтверждённые записи DONE в LevelDB \(наблюдения, не уникальный итог мира\): (\d+); готовые в памяти: (\d+)'
PENDING=r'Незавершённые собственные запросы: (\d+)/(\d+); память (\d+)%; TPS ([\d.]+)'
LIST=r'There are (\d+)/(\d+) players online:'
MAP=r'P121_LOCAL_DUAL connected=(\d+) distinct=(\d+) online=(\d+)'
NAME='R16FixtureA'
BAD=('Permanent chunk generation failure','Durable prephysics projected-cell hash mismatch','generation halted','GENERATION_IDENTITY_REFUSED','Durable target persistence failed','Exception while unloading/saving level','failure circuit opened')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def single(pattern,s):
    matches=re.findall(pattern,s)
    assert len(matches)==1,(pattern,matches)
    return matches[0]
def status(b):
    b=re.sub(r'§.','',b)
    w,n,d,c,e=map(int,single(COUNTS,b))
    p,cap,mem,tps=single(PENDING,b);a,k=map(int,single(PERSIST,b))
    detail=single(r'Статус: (.*)',b);disk=single(r'Ночной диск: (.*)',b);deadline=single(r'Ночной срок: (.*)',b)
    assert 0<=int(p)<=int(cap)==2 and 0<=int(mem)<=100 and e==0 and n>=c and deadline=='off'
    return {'wrappers':w,'entries':n,'deferred':d,'complete':c,'errors':e,'pending':int(p),'persisted':a,'readySkips':k,
            'detail':detail,'disk':disk,'deadline':deadline,'tps':float(tps),
            'onlineHold':'nightly-players-online' in detail and disk.endswith('; nightly-players-online')}
def online(b):
    b=re.sub(r'§.','',b);m=re.search(LIST,b);assert m
    n,mx=map(int,single(LIST,b))
    assert n in (0,1) and mx==2
    named=any(re.search(r'(?:^|[:>\]]\s*)R16FixtureA$',l.strip()) for l in b[m.end():].splitlines())
    assert n==0 or named
    return {'online':n,'maximum':mx,'named':named}
def replay(p):
    data=(p/'server.log').read_bytes();rows=[json.loads(s) for s in (p/'command-transcript.jsonl').read_text().splitlines()]
    assert rows and all(a['monotonic']<=b['monotonic'] for a,b in zip(rows,rows[1:]))
    pending=None;responses=[];prior_end=0;commands=[]
    for r in rows:
        kind=r['event']
        if kind in ('sent','sent-unscored'):
            assert pending is None
            commands.append(r['cmd'])
            if kind=='sent':pending=r
            else:assert r['cmd'] in ('rtpgen world world','rtpgen mode spawn')
        else:
            assert kind=='response' and pending and r['cmd']==pending['cmd'] and r['startByte']==pending['startByte']
            a,b=r['startByte'],r['endByte'];assert prior_end<=a<b<=len(data) and data[b-1:b]==b'\n'
            block=data[a:b].decode('utf-8')
            assert not any(x in block for x in BAD)
            if r['cmd']=='rtpgen status':parsed=status(block)
            elif r['cmd']=='list':parsed=online(block)
            else:
                assert 'native' in r and r['native'] in block.splitlines()
                parsed={'native':r['native']}
            assert all(r[k]==v for k,v in parsed.items()),(r,parsed)
            prior_end=b;responses.append(r);pending=None
    assert pending is None
    assert commands.count('rtpgen start')==1 and not any(c=='rtpgen resume' for c in commands)
    assert commands.count('rtpgen radius 256')==commands.count('rtpgen speed 4')==1
    assert commands[:6]==['list','rtpgen world world','rtpgen mode spawn','rtpgen radius 256','rtpgen speed 4','rtpgen start']
    for c,m in (('rtpgen radius 256','Радиус генерации: 256 блоков.'),('rtpgen speed 4','Скорость генератора установлена: 4.'),
                ('rtpgen start','Режим SPAWN; максимум 2 собственных незавершённых запросов. Радиус спавна: 256 блоков.'),
                ('rtpgen stop','Новые запросы остановлены; уже выданные ядру завершаются штатно.')):
        assert commands.count(c)==1 and any(r['cmd']==c and m in r['native'] for r in responses)
    assert commands[-1]=='rtpgen stop'
    return data,responses,commands
def holds(first,last,samples):
    assert first['entries']>0 and first['onlineHold'] and last['onlineHold']
    assert first in samples and last in samples
    interval=[s for s in samples if first['monotonic']<=s['monotonic']<=last['monotonic']]
    assert len(interval)>=2 and interval[0]==first and interval[-1]==last
    assert last['monotonic']-first['monotonic']>=5 and all(s['entries']==first['entries'] and s['onlineHold'] and s['errors']==0 for s in interval)
    assert last['pending']==0 and last['complete']==first['entries']
    return {'statusSamples':len(interval),'seconds':last['monotonic']-first['monotonic'],'entriesHeld':first['entries'],
            'acceptedDrainObserved':first['entries']>first['complete'] and first['pending']>0}
def replay_phase(p,cold,crc):
    r=json.loads((p/'result.json').read_text());j=r['join']
    assert r['cold'] is cold and r['state']=='JOIN_GUARD_COMPLETE' and not r['error'] and r['serverExit']==0
    assert r['persistencePass'] and not r['durableError'] and r['walError'] is None and r['rawError'] is None and not r['productionAcceptance']
    assert r['originalStrictMovementNotRun'] and r['localLoopbackOnly'] and r['cloudPathMarkerBound']
    assert r['nativeCgroupAttached'] and len(r['cpus'])==3 and j['actualCgroupLimits']=={'cpu.max':'300000 100000','memory.max':'6442450944','memory.swap.max':'0'}
    assert j['completedArea'] and j['radius']==256 and j['diskTargets']==797 and not j['productionAcceptance']
    events=dict(l.split() for l in (p/'cgroup-memory-events.txt').read_text().splitlines())
    assert events['oom']==events['oom_kill']=='0' and events.get('oom_group_kill','0')=='0'
    assert 0<int((p/'cgroup-memory-peak.txt').read_text())<=6442450944
    assert (p/'driver-exit.txt').read_text().strip()=='0'
    data,rows,commands=replay(p);log=data.decode('utf-8');assert not any(b in log for b in BAD)
    assert log.count(MARK)==1
    statuses=[s for s in rows if s['cmd']=='rtpgen status'];lists=[s for s in rows if s['cmd']=='list']
    assert lists and lists[0]['online']==lists[-1]['online']==0
    final=j['final'];assert final==statuses[-1]
    assert final['pending']==final['errors']==0 and final['entries']==final['complete'] and final['wrappers']==final['entries']+final['deferred'] and final['persisted']>=797
    assert j['start'] in rows
    markers=[tuple(map(int,m)) for m in re.findall(r'P121_STAGE738_PIPELINE_READ tick=(\d+) pending=(\d+) cap=(\d+) candidates=(\d+) memory=(\d+)',log)]
    assert all(pending==1 and cap==2 and 1<=n<=24 and 0<=mem<65 for _,pending,cap,n,mem in markers)
    assert len({v[0] for v in markers})==len(markers)
    hold=None
    if cold:
        assert not r['actualJoinGuardGate'] and not r['clientExit'] and not markers
        assert all(s['entries']==s['complete']==s['wrappers']==0 for s in statuses)
        assert all(l['online']==0 for l in lists) and not re.search(r'P121_LOCAL_IDENTITY name=',log)
    else:
        assert r['actualJoinGuardGate'] and r['clientExit']=={NAME:0} and markers
        first,last=j['firstHold'],j['lastHold'];hold=holds(first,last,statuses)
        assert hold['acceptedDrainObserved']==j['acceptedDrainObserved'] and j['heldNoNewEntries']
        before=j['beforeJoin'];assert before in statuses and before['pending']>0 and before['entries']>before['complete'] and before['disk'].endswith('; null')
        launch=j['clientLaunchedMonotonic'];spawn=j['clientSpawned']['monotonic']
        assert j['start']['monotonic']<before['monotonic']<launch<=first['monotonic']<=spawn<=last['monotonic']
        assert last['monotonic']-spawn>=5
        outlet=j['onlineList'];assert outlet in lists and outlet['online']==1 and outlet['named'] and last['monotonic']<=outlet['monotonic']<j['deliberateCloseMonotonic']
        assert any(c==i==o=='1' for c,i,o in re.findall(MAP,data[first['startByte']:outlet['endByte']].decode('utf-8'))),'no actual map size during confirmed hold'
        cl=(p/(NAME+'.log')).read_text();m=single(r'LOCAL_TERRA_SPAWN_PACKET_PASS distinctChunks=(\d+)',cl)
        assert int(m)==j['clientSpawned']['distinctChunks']>0 and cl.count('LOCAL_RECONNECT_PASS')==1
        assert 'LOCAL_MOTION_INPUT_COMPLETE' not in cl and 'LOCAL_MOTION_PHASE_START' not in cl
        logged=single(r'P121_LOCAL_IDENTITY name=(\S+) uuid=[0-9a-f-]+',log);assert logged==NAME
        assert j['clientExit']==0 and j['automaticResumeObserved']
        logout=j['logoutList'];after=j['afterLogout'];resumed=j['resumedEntry']
        assert logout in lists and logout['online']==0 and logout['monotonic']>j['deliberateCloseMonotonic']
        assert after in statuses and resumed in statuses and after['monotonic']>=logout['monotonic'] and not after['disk'].endswith('; nightly-players-online')
        # The first post-logout positive status may be the very status following list(0).
        assert resumed['entries']>first['entries'] and resumed['monotonic']>=logout['monotonic']
        assert final['entries']>=resumed['entries']
        hold.update(actualClientSpawn=True,actualOnlineList=True,actualOnlineMap=True,automaticResumeObserved=True,
                    finalPluginNativeEntries=final['entries'])
    archive=p/'stopped-native.wal.gz';w=r['physical']
    assert sha(archive)==w['archive']['sha256'] and archive.stat().st_size==w['archive']['bytes']
    with tempfile.TemporaryDirectory(prefix='stage793-replay-') as tmp:
        wal=pathlib.Path(tmp)/'proof.wal'
        with gzip.open(archive,'rb') as f,wal.open('xb') as z:shutil.copyfileobj(f,z,1024*1024)
        independently=physical.wal(wal,crc)
    assert independently=={k:v for k,v in w.items() if k!='archive'}
    assert sha(p/'stopped-native.generation-policy')==r['policyAfter']==r['policyBefore']
    assert TARGETS<=independently['acks'].keys()
    raw=physical.raw(log)
    assert raw==r['raw'], 'direct stdout raw differs from driver combined native logs'
    if cold:assert not raw
    else:assert TARGETS<=raw.keys() and set(raw)==set(independently['acks'])
    assert r['checkpointProof']['stoppedStateSha256']==sha(p/'stopped-world-inputs.json')
    return {'result':r,'raw':raw,'physical':independently,'hold':hold,'statusSamples':len(statuses),'listSamples':len(lists),'pipelineMarkers':len(markers)}

def main():
    out=pathlib.Path(sys.argv[1]);crc=sys.argv[2];priorpath=pathlib.Path(sys.argv[3])
    proof={'scope':'hosted native real fixture join/guard/logout + finite physical persistence; no motion/Nexuz/mobile/release','productionAcceptance':False,'nativeJoinGuardGate':False}
    try:
        f=replay_phase(out/'off',False,crc);c=replay_phase(out/'off-cold',True,crc)
        a,b=f['physical'],c['physical'];assert a==b
        fr,cr=f['result'],c['result'];assert fr['pins']==cr['pins'] and fr['policyAfter']==cr['policyAfter']
        restore=cr['restoreProof'];assert restore['onlyRootPnxRestored'] and restore['freshStoppedStateSha256']==restore['actualBeforeRestoreSha256']==restore['actualAfterRestoreSha256']==fr['checkpointProof']['stoppedStateSha256']
        assert restore['restoredPnxSha256']==restore['freshPrebootPnxSha256']==fr['checkpointProof']['prebootPnxSha256']
        assert restore['pluginStoppedStateBeforeCold']==fr['pluginStoppedState'] and cr['pluginStoppedState']
        assert sha(priorpath)=='228377b40e8d042ba70a88c5bc180500e47cf3818332bd4902bd6e5d0d0cea1d'
        prior=json.loads(priorpath.read_text());x=prior['arms']['on']['fresh']['nativeDurability'];y=prior['arms']['off']['fresh']['nativeDurability']
        assert x['raw']==y['raw'] and x['acks']==y['acks'] and len(x['raw'])==len(x['acks'])==113
        assert {k:f['raw'][k] for k in x['raw']}==x['raw'] and {k:a['acks'][k] for k in x['acks']}==x['acks']
        proof.update(nativeJoinGuardGate=True,acceptedDrainAtActualOnlineBoundaryObserved=f['hold']['acceptedDrainObserved'],join=f['hold'],
                     exactCommonPriorRawAck=113,finiteDiskTargets=797,physicalAcks=len(a['acks']),extraNativeAcks=len(set(a['acks'])-TARGETS),
                     freshPhysicalFrames=a['frames'],physicalWalBytes=a['bytes'],coldWalByteIdentical=True,coldZeroNativeEntries=True,
                     freshStatusSamples=f['statusSamples'],freshListSamples=f['listSamples'],coldStatusSamples=c['statusSamples'],coldListSamples=c['listSamples'],
                     freshPipelineMarkers=f['pipelineMarkers'],coldPipelineMarkers=c['pipelineMarkers'])
    except Exception as exc:
        proof['error']=type(exc).__name__+': '+str(exc)
        raise
    finally:
        (out/'stage793-independent-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
        print('P121_STAGE793_INDEPENDENT',json.dumps(proof),flush=True)
if __name__=='__main__':main()
