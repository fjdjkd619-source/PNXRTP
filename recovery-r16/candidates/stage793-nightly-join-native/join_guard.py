#!/usr/bin/env python3
"""Stage793 hosted local-only admission test. No world edits, no synthetic online count."""
import gzip,hashlib,json,math,os,pathlib,re,shutil,subprocess,time
from fixture_config import sha,snapshot,canonical
import physical_proof as physical

PLUGIN='4a721156fbb33b182a4ce8ae5757ade17695b38135f151e35e98084ed3719182'
RADIUS=256
DISK={f'{x},{z}' for x in range(-16,17) for z in range(-16,17) if x*x+z*z<=256}
assert len(DISK)==797
MARK='PNXRTP: requested spawn area has verified persisted finalization records.'
COUNTS=r'Обёртки запросов: (\d+); входов в ядро: (\d+); отложено до входа: (\d+); COMPLETE\+lighting без hold: (\d+); ошибок/отмен: (\d+)'
PERSIST=r'Подтверждённые записи DONE в LevelDB \(наблюдения, не уникальный итог мира\): (\d+); готовые в памяти: (\d+)'
PENDING=r'Незавершённые собственные запросы: (\d+)/(\d+); память (\d+)%; TPS ([\d.]+)'
LIST=r'There are (\d+)/(\d+) players online:'
MAP=r'P121_LOCAL_DUAL connected=(\d+) distinct=(\d+) online=(\d+)'
BAD=('Permanent chunk generation failure','Durable prephysics projected-cell hash mismatch','generation halted','GENERATION_IDENTITY_REFUSED','Durable target persistence failed','Exception while unloading/saving level','failure circuit opened')
FRESH_SECONDS=5400 # complete finite plan or retain red; no extending while running
COLD_SECONDS=900
NAME='R16FixtureA'

def pins(root):
    paths=['powernukkitx.jar','engine/powernukkitx.jar','plugins/PNX-Terra-1.0.0.jar','plugins/NetworkReadinessProbe.jar','plugins/PNXRTP-1.2.0-P121.jar']
    for rel in ('plugins/PNX-Terra/packs','plugins/PNX-Terra/addons'):
        paths.extend(p.relative_to(root).as_posix() for p in (root/rel).rglob('*') if p.is_file())
    out={p:sha(root/p) for p in sorted(paths)}
    assert out['plugins/PNXRTP-1.2.0-P121.jar']==PLUGIN
    return out

def plugin_state(root):
    data=root/'plugins/PNXRTP'
    assert data.is_dir() and not data.is_symlink()
    out={}
    for p in sorted(data.rglob('*')):
        assert not p.is_symlink()
        if p.is_file():out[p.relative_to(data).as_posix()]={'bytes':p.stat().st_size,'sha256':sha(p)}
        else:assert p.is_dir()
    assert out
    return out

def restore(root,e,arm):
    fresh=e.parent/arm
    f=json.loads((fresh/'result.json').read_text())
    assert f['cold'] is False and f['state']=='JOIN_GUARD_COMPLETE' and not f['error'] and f['serverExit']==0 and f['persistencePass']
    assert f['policyBefore']==f['policyAfter'] and f['policyAfter'] and f['pins']==pins(root)
    state=plugin_state(root);assert state==f['pluginStoppedState']
    assert (fresh/'driver-exit.txt').read_text().strip()=='0'
    q=f['checkpointProof'];p=fresh/'stopped-world-inputs.json';original=fresh/'preboot-pnx.yml'
    assert sha(p)==q['stoppedStateSha256'] and sha(original)==q['prebootPnxSha256']
    before=canonical(snapshot(root));assert before==p.read_bytes()
    target=root/'pnx.yml';assert sha(target)==q['postPnxSha256']
    old=original.read_bytes()
    assert all(x in old for x in (b'  ip: 127.0.0.1\n',b'    signalingMode: builtin\n',b'    stun-servers: []\n',b'    ice-servers: []\n',b'    advertise-addresses: ["127.0.0.1"]\n'))
    (e/'preboot-pnx.yml').write_bytes(old);target.write_bytes(old)
    after=canonical(snapshot(root));assert target.read_bytes()==old and after==before
    assert (root/'logs').is_dir() and not (root/'logs').is_symlink()
    shutil.move(str(root/'logs'),str(fresh/'native-root-logs'))
    assert canonical(snapshot(root))==before and plugin_state(root)==state
    return {'freshStoppedStateSha256':q['stoppedStateSha256'],'actualBeforeRestoreSha256':hashlib.sha256(before).hexdigest(),'actualAfterRestoreSha256':hashlib.sha256(after).hexdigest(),'beforePnxSha256':q['postPnxSha256'],'restoredPnxSha256':sha(target),'freshPrebootPnxSha256':q['prebootPnxSha256'],'entries':q['entries'],'onlyRootPnxRestored':True,'pluginStoppedStateBeforeCold':state}

def tail(path,start):
    with path.open('rb') as f:
        f.seek(start)
        b=f.read()
    # Do not consume a partial stdout line; command snapshots are replayable by byte offset.
    stop=b.rfind(b'\n')+1
    return b[:stop].decode('utf-8',errors='strict'),start+stop

def status_parse(block):
    block=re.sub(r'§.','',block)
    c=re.findall(COUNTS,block);p=re.findall(PERSIST,block);q=re.findall(PENDING,block)
    disk=re.findall(r'Ночной диск: (.*)',block);detail=re.findall(r'Статус: (.*)',block);deadline=re.findall(r'Ночной срок: (.*)',block)
    assert len(c)==len(p)==len(q)==len(disk)==len(detail)==len(deadline)==1,block
    w,n,d,complete,err=map(int,c[0]);pending,cap,mem=map(int,q[0][:3]);tps=float(q[0][3])
    assert 0<=pending<=cap==2 and 0<=mem<=100 and math.isfinite(tps) and n>=complete and not err
    assert deadline[0]=='off',deadline
    return {'wrappers':w,'entries':n,'deferred':d,'complete':complete,'errors':err,'pending':pending,
            'persisted':int(p[0][0]),'readySkips':int(p[0][1]),'detail':detail[0],'disk':disk[0],
            'deadline':deadline[0],'tps':tps,'onlineHold':disk[0].endswith('; nightly-players-online') and 'nightly-players-online' in detail[0]}

def list_parse(block):
    rows=re.sub(r'§.','',block).splitlines()
    headers=[(i,re.search(LIST,l)) for i,l in enumerate(rows) if re.search(LIST,l)]
    assert len(headers)==1,block
    i,m=headers[0];online,maximum=map(int,m.groups());assert maximum==2 and online in (0,1),block
    # Console emits the exact player-name-only line after its translated count.
    named=any(re.search(r'(?:^|[:>\]]\s*)R16FixtureA$',l.strip()) for l in rows[i+1:])
    if online and not named:return None
    return {'online':online,'named':named,'maximum':maximum}

class Driver:
    def __init__(self,server,e,sample):
        self.server=server;self.log=e/'server.log';self.sample=sample
        self.transcript=e/'command-transcript.jsonl';assert not self.transcript.exists()
        self.pos=0;self.mark=False;self.map_samples=[]
    def record(self,row):
        with self.transcript.open('a',encoding='utf-8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
    def scan(self):
        block,end=tail(self.log,self.pos);self.pos=end
        assert not any(b in block for b in BAD),'native durable failure'
        self.mark=self.mark or MARK in block
        self.map_samples.extend(tuple(map(int,m)) for m in re.findall(MAP,block))
        assert self.server.poll() is None,'native process exited'
    def command(self,cmd,parse,timeout=30):
        self.scan()
        start=self.pos;sent=time.monotonic()
        self.record({'event':'sent','cmd':cmd,'startByte':start,'monotonic':sent})
        self.server.stdin.write((cmd+'\n').encode());self.server.stdin.flush()
        stop=sent+timeout
        while time.monotonic()<stop:
            self.scan();block,end=tail(self.log,start)
            row=parse(block)
            if row is not None:
                assert isinstance(row,dict)
                row.update(event='response',cmd=cmd,startByte=start,endByte=end,monotonic=time.monotonic())
                self.record(row);return row
            time.sleep(.2)
        raise RuntimeError('command response missing: '+cmd)
    def expect(self,cmd,marker):
        def parser(s):
            match=[r for r in s.splitlines() if marker in r]
            return {'native':match[0]} if len(match)==1 else None
        return self.command(cmd,parser)
    def status(self):
        return self.command('rtpgen status',lambda b:status_parse(b) if 'Ночной срок:' in b else None)
    def online(self):
        return self.command('list',lambda b:list_parse(b) if re.search(LIST,b) else None)
    def ensure(self,deadline,stage):
        self.scan()
        if time.monotonic()>deadline:raise RuntimeError('bounded '+stage+' cutoff')
        self.sample()

def run(root,e,server,clients,java,probe,jar,port,env,sample,cold):
    d=Driver(server,e,sample)
    result={'scope':'real hosted Bedrock fixture login/guard/logout only; not movement/mobile/Nexuz','cold':cold,
            'radius':RADIUS,'diskTargets':len(DISK),'productionAcceptance':False}
    group=pathlib.Path(os.environ['PNX_CGROUP'])
    assert pathlib.Path(f'/proc/{server.pid}/cgroup').read_text().splitlines()==['0::/'+group.name]
    result['actualCgroupLimits']={k:(group/k).read_text().strip() for k in ('cpu.max','memory.max','memory.swap.max')}
    assert result['actualCgroupLimits']=={'cpu.max':'300000 100000','memory.max':'6442450944','memory.swap.max':'0'}
    assert len(os.sched_getaffinity(server.pid))==3
    path=e/'join-partial.json'
    def save():path.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    try:
        assert d.online()['online']==0
        # These are the same manual operator commands used in Stage791. No automatic travel.
        for cmd in ('rtpgen world world','rtpgen mode spawn'):
            d.record({'event':'sent-unscored','cmd':cmd,'monotonic':time.monotonic()})
            server.stdin.write((cmd+'\n').encode());server.stdin.flush();time.sleep(.4)
        d.expect(f'rtpgen radius {RADIUS}',f'Радиус генерации: {RADIUS} блоков.')
        d.expect('rtpgen speed 4','Скорость генератора установлена: 4.')
        result['start']=d.expect('rtpgen start',f'Режим SPAWN; максимум 2 собственных незавершённых запросов. Радиус спавна: {RADIUS} блоков.')
        begin=time.monotonic();end=begin+(COLD_SECONDS if cold else FRESH_SECONDS)
        if not cold:
            setupEnd=min(end,begin+180)
            while True:
                d.ensure(setupEnd,'prior active admission');assert not d.mark
                s=d.status()
                if s['entries']>s['complete'] and s['pending']>0 and s['disk'].endswith('; null'):
                    result['beforeJoin']=s;break
                time.sleep(.8)
            assert not (root/'.end-reconnect').exists()
            # Exact existing reconnect path: native handshake and spawn, then waits for
            # local end marker before closing its actual channel. No motion is armed.
            f=(e/(NAME+'.log')).open('wb')
            launched=time.monotonic()
            try:
                clients[NAME]=subprocess.Popen([java,'-XX:ActiveProcessorCount=2','-Xmx512m',
                    '-Dpnx.fixture.coTravel=true','-Dpnxterra.stage771.prearmTrace=true','-Dpnx.fixture.stage720ColdSettle=false',
                    '-cp',f'{probe}:{jar}','NativeTerraOfflineSpawnProbe',str(root),str(port),NAME,'reconnect'],
                    cwd=root,env=env,stdout=f,stderr=subprocess.STDOUT)
            finally:f.close()
            result['clientLaunchedMonotonic']=launched;save()
            joinEnd=min(end,launched+780);first=None;spawnAt=None;listProof=None;last=None
            while True:
                d.ensure(joinEnd,'actual join/held admission')
                assert not d.mark,'finite area already completed before join boundary'
                assert clients[NAME].poll() is None,'client exited before deliberate disconnect'
                s=d.status()
                d.scan()
                if s['onlineHold'] and first is None:
                    first=s;result['firstHold']=s;save()
                if first is not None:
                    assert s['onlineHold'] and s['entries']==first['entries'] and not s['errors'],(first,s)
                    last=s
                cl=(e/(NAME+'.log')).read_text(errors='strict')
                if 'LOCAL_TERRA_SPAWN_PACKET_PASS distinctChunks=' in cl and spawnAt is None:
                    m=re.findall(r'LOCAL_TERRA_SPAWN_PACKET_PASS distinctChunks=(\d+)',cl)
                    assert len(m)==1 and int(m[0])>0
                    spawnAt=time.monotonic();result['clientSpawned']={'monotonic':spawnAt,'distinctChunks':int(m[0]),'secondsObserved':spawnAt-launched};save()
                if spawnAt is not None:
                    online=d.online()
                    assert online['online']==1 and online['named'],online
                    listProof=online
                    assert first is not None and last is not None
                    assert any(c==i==o==1 for c,i,o in d.map_samples),'no authoritative online fixture metrics'
                    if last['pending']==0 and last['complete']==first['entries'] and last['monotonic']-spawnAt>=5:
                        assert last['monotonic']-first['monotonic']>=5
                        result['lastHold']=last;result['onlineList']=online
                        result['acceptedDrainObserved']=first['entries']>first['complete'] and first['pending']>0
                        result['heldNoNewEntries']=True;save();break
                time.sleep(.8)
            assert listProof and first and last and spawnAt
            # The exact client's reconnect branch closes channel in finally; do not kick it.
            end_marker=root/'.end-reconnect'
            with end_marker.open('x') as f:f.write('Stage793 deliberate close after actual guard hold\n')
            result['deliberateCloseMonotonic']=time.monotonic();save()
            client=clients[NAME]
            client.wait(timeout=45)
            assert client.returncode==0
            cl=(e/(NAME+'.log')).read_text(errors='strict')
            assert cl.count('LOCAL_RECONNECT_PASS')==1 and 'LOCAL_MOTION_INPUT_COMPLETE' not in cl
            assert 'LOCAL_MOTION_PHASE_START' not in cl and not (root/'.begin-native-motion').exists()
            result['clientExit']=client.returncode
            logoutEnd=min(end,time.monotonic()+120)
            while True:
                d.ensure(logoutEnd,'actual logout')
                online=d.online();s=d.status()
                if online['online']==0 and not s['disk'].endswith('; nightly-players-online'):
                    result['logoutList']=online;result['afterLogout']=s;save();break
                if s['onlineHold']:assert s['entries']==first['entries'],s
                time.sleep(.8)
            # No stop/start/resume command after logout. Native plugin itself must resume.
            held=first['entries'];result['automaticResumeObserved']=False
            while not d.mark:
                d.ensure(end,'post-logout finite area')
                s=d.status()
                assert not s['errors']
                if s['entries']>held and not result['automaticResumeObserved']:
                    result['automaticResumeObserved']=True;result['resumedEntry']=s;save()
                time.sleep(2)
        else:
            while not d.mark:
                d.ensure(end,'cold finite audit')
                s=d.status()
                assert s['entries']==0 and s['wrappers']==0 and s['complete']==0
                time.sleep(2)
        # Exact completion marker plus final persisted observations; native player's
        # own generation can add WAL records but is NOT a PNXRTP admission.
        final=d.status()
        assert final['wrappers']==final['entries']+final['deferred'] and final['errors']==final['pending']==0
        assert final['entries']==final['complete'] and final['persisted']>=len(DISK),final
        assert (final['entries']==0 if cold else final['entries']>0)
        if not cold and final['entries']>result['firstHold']['entries'] and not result['automaticResumeObserved']:
            result['automaticResumeObserved']=True;result['resumedEntry']=final
        result['final']=final;result['verifiedCursorSeconds']=time.monotonic()-begin
        assert d.online()['online']==0
        result['completedArea']=True
        d.expect('rtpgen stop','Новые запросы остановлены; уже выданные ядру завершаются штатно.')
        if cold:
            assert not clients
        else:
            # Positive join/guard/logout is separate from observed in-flight drain.
            # If native view completed all remaining targets, no new admission is observed.
            assert result['heldNoNewEntries'] and result['automaticResumeObserved'],result
        return result
    finally:
        save()

def stopped_physical(root,e):
    wals=list((root/'plugins/PNX-Terra/journal').rglob('*.wal'))
    assert len(wals)==1 and wals[0].is_file() and not wals[0].is_symlink()
    p=wals[0];w=physical.wal(p,os.environ['PNX_JOIN_CRC'])
    assert 0<w['bytes']<=4*1024**3
    out=e/'stopped-native.wal.gz'
    with p.open('rb') as f,out.open('xb') as z:
        with gzip.GzipFile(filename='',mode='wb',fileobj=z,mtime=0,compresslevel=1) as g:shutil.copyfileobj(f,g,1024*1024)
    assert sha(p)==w['sha256']
    receipts=list((root/'plugins/PNX-Terra/journal').rglob('*.wal.generation-policy'))
    assert len(receipts)==1 and not receipts[0].is_symlink()
    shutil.copyfile(receipts[0],e/'stopped-native.generation-policy')
    w['archive']={'bytes':out.stat().st_size,'sha256':sha(out)}
    return w

def finish(root,e,result,log,rawlog):
    # Physical proof is independent of plugin 'DONE' status.
    result['persistencePass']=False
    try:
        w=result['physical'];raw=result['raw'];acks=w['acks']
        assert result['state']=='JOIN_GUARD_COMPLETE' and not result['error'] and result['serverExit']==0
        assert not result['durableError'] and not result['walError'] and not result['rawError']
        assert result['policyBefore']==result['policyAfter'] and result['checkpointProof']
        result['pluginStoppedState']=plugin_state(root)
        assert result['nativeCgroupAttached'] and len(result['cpus'])==3
        assert len([l for l in log.splitlines() if 'IMMUTABLE_BASE_V1_RUNTIME_OPEN ' in l and 'world=world|999|dimension=0 ' in l])==1
        assert all(g['seed']==999 for g in json.loads((root/'worlds/world/config.json').read_text())['generators'].values())
        assert not (root/'.fixture-write-inventory').exists() and not (root/'.begin-native-motion').exists()
        assert DISK<=acks.keys()
        if result['cold']:
            old=json.loads((e.parent/result['arm']/'result.json').read_text())
            assert old['persistencePass'] and old['pins']==result['pins']
            assert old['physical']['acks']==acks and old['physical']['frames']==w['frames'] and old['physical']['sha256']==w['sha256']
            assert old['policyAfter']==result['policyAfter'] and raw=={} and not result['clientExit']
            assert not re.search(r'P121_LOCAL_IDENTITY name=',log)
        else:
            assert DISK<=raw.keys() and set(raw)==set(acks) and any(v[0]>0 for v in raw.values())
            assert result['clientExit']=={NAME:0}
            prior=json.loads(pathlib.Path(os.environ['PNX_JOIN_PRIOR']).read_text())
            a=prior['arms']['on']['fresh']['nativeDurability'];b=prior['arms']['off']['fresh']['nativeDurability']
            assert a['raw']==b['raw'] and a['acks']==b['acks'] and len(a['raw'])==len(a['acks'])==113
            assert {k:raw[k] for k in a['raw']}==a['raw'] and {k:acks[k] for k in a['acks']}==a['acks']
            result['commonPriorRawAckExact']=113
            result['extraNativeAcks']=sorted(set(acks)-DISK)
        result['persistencePass']=True
    finally:
        (e/'result.json').write_text(json.dumps(result,indent=2))
    return result['persistencePass']
