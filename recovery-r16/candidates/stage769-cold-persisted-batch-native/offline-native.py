#!/usr/bin/env python3
"""Cloud-only no-client bounded offline spawn pre-generation on the exact Stage680 kit.
No external host/panel access, no player login/auth bridge, no production promotion.
"""
from pathlib import Path
import collections,hashlib,json,math,os,re,shutil,struct,subprocess,sys,threading,time,zipfile

zip_path=Path(sys.argv[1]).resolve()
candidate=Path(sys.argv[2]).resolve()
base=Path(sys.argv[3]).resolve()
out=Path(sys.argv[4]).resolve()
seed=int(sys.argv[5]);assert seed==20261228
prior_report_path=Path(sys.argv[6]).resolve()
order=(True,False)
# Second seed; reverse Stage766 order. No archived DB exists.
RADIUS=96
MIXED_RADIUS=112
CURSOR_COUNT=113
MIXED_COUNT=149
FRESH_DEADLINE=1600
COLD_DEADLINE=600
def circle(radius):
    r=radius//16
    return {f'{x},{z}' for x in range(-r,r+1) for z in range(-r,r+1) if x*x+z*z<=r*r}
EXPECTED_CURSOR=circle(RADIUS)
MIXED_CURSOR=circle(MIXED_RADIUS)
NEW_CURSOR=MIXED_CURSOR-EXPECTED_CURSOR
assert len(EXPECTED_CURSOR)==CURSOR_COUNT and len(MIXED_CURSOR)==MIXED_COUNT and len(NEW_CURSOR)==36
assert EXPECTED_CURSOR<MIXED_CURSOR<circle(192)
assert os.environ.get("GITHUB_ACTIONS")=="true", "Stage769 may run only in isolated GitHub Actions fixtures"
run_id=os.environ["GITHUB_RUN_ID"]; run_attempt=os.environ["GITHUB_RUN_ATTEMPT"]
assert run_id.isdecimal() and run_attempt.isdecimal()
world=f'world|{seed}|dimension=0'
base.mkdir(parents=True,exist_ok=False); out.mkdir(parents=True,exist_ok=True)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
pins={
    'powernukkitx.jar':'4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569',
    'plugins/PNX-Terra-1.0.0.jar':'0acba9210ef38084026b4785369de4c37e9425fb1cf6e75b9421dc4bc27ada74',
    'plugins/PNXRTP-1.2.0-P121.jar':'51eb621df7ec3ea634f00ac01467a135f390d5e9030db16ec09aa8dc4fc9b8e7',
}
assert sha(zip_path)=='b7eae2f52df5f183d3d6bc16b9eeceead913d95bca960e61f088b74a17010b72'
assert candidate.is_file() and sha(candidate)=='2a909b52574b8e081b274a26e3bd602a2f74ea71d455c4d1a7cbd65280851941'
assert prior_report_path.is_file() and sha(prior_report_path)=='7e591c2099c314bf010bf88afe93846245b84da7ba969a12b87758fff394073b'
prior=json.loads(prior_report_path.read_text())
assert prior['seed']==20261228 and prior['exactFreshRawAckCommon']==113 and not prior['productionAcceptance']
prior_durable=prior['arms']['on']['fresh']['nativeDurability']
prior_off=prior['arms']['off']['fresh']['nativeDurability']
assert prior_durable['acks']==prior_off['acks'] and prior_durable['raw']==prior_off['raw'] and prior_durable['receiptSha256']==prior_off['receiptSha256']
PRIORS=EXPECTED_CURSOR
assert len(PRIORS)==113 and set(prior_durable['acks'])==set(prior_durable['raw'])==PRIORS and PRIORS<MIXED_CURSOR
assert prior_durable['receiptSha256']=='268e1c46d2f1355de56b3f9f00ce29e494b0cbeee01543f821a08e9c34888d58' and prior_durable['ackWorlds']==[world]
assert hashlib.sha256(json.dumps({k:[world,v] for k,v in prior_durable['acks'].items()},sort_keys=True,separators=(',',':')).encode()).hexdigest()=='ff3621f1dd51cd8b1e0465175b80524c7c32c56289ff166253ccc7b35350154f'
assert hashlib.sha256(json.dumps(prior_durable['raw'],sort_keys=True,separators=(',',':')).encode()).hexdigest()=='9009d7997a29d3975dcd10c6ef99cc268eb2da419410f1af4afc0123ecd2a85f'
assert sum(v[0] for v in prior_durable['raw'].values())==133406

def prior_exact(actual, prior, expected, expected_raw):
    assert actual['receiptSha256']==prior['receiptSha256'] and actual['ackWorlds']==prior['ackWorlds']
    assert set(actual['acks'])==expected and set(actual['raw'])==expected_raw
    assert set(prior['acks'])==set(prior['raw'])==PRIORS
    old_ack=expected&PRIORS; old_raw=expected_raw&PRIORS
    assert {k:actual['acks'][k] for k in old_ack}=={k:prior['acks'][k] for k in old_ack}
    assert {k:actual['raw'][k] for k in old_raw}=={k:prior['raw'][k] for k in old_raw}
    return len(old_ack),len(old_raw)
ansi=re.compile(r'\x1b\[[0-?]*[ -/]*[@-~]')

def exact_replace(path, pairs):
    s=path.read_text()
    for a,b in pairs:
        assert s.count(a)==1,(str(path),a)
        s=s.replace(a,b)
    path.write_text(s)

# Exact stopped native journal verification; same framing/CRC/version used in Stage705.
CRC_TABLE=[]
for i in range(256):
    c=i
    for _ in range(8):c=(c>>1)^(0x82f63b78 if c&1 else 0)
    CRC_TABLE.append(c)
def crc(data):
    c=0xffffffff
    for byte in data:c=CRC_TABLE[(c^byte)&255]^(c>>8)
    return c^0xffffffff

def stopped_native(root,rows):
    wals=list((root/'plugins/PNX-Terra/journal').rglob('*.wal'))
    assert len(wals)==1,wals
    receipts=list((root/'plugins/PNX-Terra/journal').rglob('*.wal.generation-policy'))
    assert len(receipts)==1 and receipts[0].is_file() and not receipts[0].is_symlink(),receipts
    acks={};worlds=set();frames=0
    with wals[0].open('rb') as f:
        while h:=f.read(8):
            assert len(h)==8
            magic,size=struct.unpack('>II',h);assert magic==0x50584a31 and size>=14
            data=f.read(size);tail=f.read(4);assert len(data)==size and len(tail)==4
            assert crc(data)==struct.unpack('>I',tail)[0]
            ver,k,seq=struct.unpack_from('>BBq',data);frames+=1;assert ver==4 and seq==frames
            if k!=4:continue
            worldlen=struct.unpack_from('>i',data,10)[0];assert worldlen>0 and 14+worldlen+12<=len(data)
            world=data[14:14+worldlen].decode();worlds.add(world)
            x,z,n=struct.unpack_from('>iii',data,14+worldlen)
            pos=14+worldlen+12
            assert n>0 and pos+n==len(data)
            digest=data[pos:].decode();assert re.fullmatch('[a-f0-9]{64}',digest),digest
            coord=f'{x},{z}';assert coord not in acks or acks[coord]==digest
            acks[coord]=digest
    assert len(worlds)==1 and frames>0 and acks
    raw={}
    for x,z,n,digest in re.findall(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})','\n'.join(rows)):
        coord=f'{x},{z}';row=[int(n),digest];assert coord not in raw or raw[coord]==row
        raw[coord]=row
    return {'walFrames':frames,'walSha256':sha(wals[0]),'receiptSha256':sha(receipts[0]),'ackWorlds':sorted(worlds),'acks':acks,'raw':raw}

COUNTS=re.compile(r'Обёртки запросов: (\d+); входов в ядро: (\d+); отложено до входа: (\d+); COMPLETE\+lighting без hold: (\d+); ошибок/отмен: (\d+)')
PENDING=re.compile(r'Незавершённые собственные запросы: (\d+)/(\d+); память (\d+)%; TPS ([\d.]+)')
def status_summary(rows):
    samples=[];malformed=0
    starts=[i for i,line in enumerate(rows) if 'Статус:' in line]
    for i,j in zip(starts,starts[1:]+[len(rows)]):
        detail=rows[i].split('Статус: ',1)[-1]
        block='\n'.join(rows[i:j])
        c=COUNTS.findall(block);p=PENDING.findall(block)
        if len(c)!=1 or len(p)!=1:
            malformed+=1;continue
        w,e,d,comp,err=map(int,c[0]);pending,cap,mem=map(int,p[0][:3]);tps=float(p[0][3])
        assert 0<=pending<=cap==2 and 0<=mem<=100 and math.isfinite(tps)
        if 'native-pressure' in detail:reason='native-pressure'
        elif 'автопауза' in detail:reason='autopause'
        elif 'ограничение частоты' in detail:reason='frequency-or-pending'
        elif 'проверка LevelDB' in detail:reason='storage-read'
        elif 'выдан запрос' in detail:reason='issued'
        elif 'готовые/занятые' in detail:reason='already-ready/busy'
        else:reason=detail
        samples.append({'line':i+1,'reason':reason,'detail':detail,'wrappers':w,'entries':e,'deferred':d,'complete':comp,'errors':err,'pending':pending,'cap':cap,'memoryPercent':mem,'globalTps':tps})
    assert samples
    return {'samples':samples,'malformed':malformed,'reasons':dict(collections.Counter(v['reason'] for v in samples)),'pendingHistogram':dict(collections.Counter(v['pending'] for v in samples)),'maxSampleMemoryPercent':max(v['memoryPercent'] for v in samples),'minSampleGlobalTps':min(v['globalTps'] for v in samples)}
# Exact cloud fixture quotas; no host/panel paths, no existing cgroup changes.
CGROOT=Path('/sys/fs/cgroup')
LIMITS={'cpu.max':'300000 100000','memory.max':'6442450944','memory.swap.max':'0'}
def cgroup_read(group):
    assert group.parent==CGROOT and group.name.startswith('pnx-r16-stage769-') and not group.is_symlink()
    return {key:(group/key).read_text().strip() for key in LIMITS}
def cgroup_limits(pid,group):
    membership=Path(f'/proc/{pid}/cgroup').read_text().splitlines()
    assert membership==['0::/'+group.name],membership
    actual=cgroup_read(group)
    assert actual==LIMITS,actual
    return actual
def group_snapshot(group):
    actual=cgroup_read(group);assert actual==LIMITS,actual
    fields=lambda name:{k:int(v) for k,v in (line.split() for line in (group/name).read_text().splitlines())}
    return {'limits':actual,'memoryCurrentBytes':int((group/'memory.current').read_text()),
            'memoryPeakBytes':int((group/'memory.peak').read_text()),
            'swapCurrentBytes':int((group/'memory.swap.current').read_text()),
            'memoryEvents':fields('memory.events'),'cpuStat':fields('cpu.stat'),'events':fields('cgroup.events')}
def stopped_group_proof(before,after):
    assert before['limits']==after['limits']==LIMITS
    assert before['events']['populated']==after['events']['populated']==0
    assert 0<after['memoryPeakBytes']<=int(LIMITS['memory.max']) and after['swapCurrentBytes']==0
    assert all(after['memoryEvents'][k]==0 and before['memoryEvents'][k]==0 for k in ('oom','oom_kill'))
    assert before['memoryEvents'].get('oom_group_kill',0)==after['memoryEvents'].get('oom_group_kill',0)==0
    assert after['cpuStat']['usage_usec']>before['cpuStat']['usage_usec']
def actual_java_membership(group,cpus):
    pids=[int(s) for s in (group/'cgroup.procs').read_text().split()]
    java=[]
    for pid in pids:
        try:
            if Path(f'/proc/{pid}/exe').resolve(strict=True).name!='java':continue
            actual=cgroup_limits(pid,group)
            affinity=sorted(os.sched_getaffinity(pid))
            assert affinity==cpus,(affinity,cpus)
            java.append({'limits':actual,'cpuAffinity':affinity,'actualJavaExecutable':True})
        except (FileNotFoundError,ProcessLookupError):
            # A transient non-Java helper may exit between the process list and the read.
            continue
    assert len(java)==1,java
    return java[0]
def in_capped_fixture(seed,pipeline,phase,launch):
    assert seed==20261228 and type(pipeline) is bool and phase in ('fresh','resume','mixed','mixed-resume')
    group=CGROOT/f"pnx-r16-stage769-{run_id}-{run_attempt}-{os.getpid()}-{seed}-{'on' if pipeline else 'off'}-{phase}"
    assert group.parent==CGROOT and not group.exists() and not group.is_symlink(),group
    subprocess.run(['sudo','-n','mkdir','--',str(group)],check=True)
    try:
        # Only the just-created, empty, run-specific native cgroup may be configured.
        for key,val in LIMITS.items():
            subprocess.run(['sudo','-n','tee',str(group/key)],input=val+'\n',text=True,stdout=subprocess.DEVNULL,check=True)
        assert cgroup_read(group)==LIMITS and 'populated 0' in (group/'cgroup.events').read_text().splitlines()
        return launch(phase,group)
    finally:
        # Never kill arbitrary processes or remove a populated group; preserve a red fixture.
        assert 'populated 0' in (group/'cgroup.events').read_text().splitlines(),group
        subprocess.run(['sudo','-n','rmdir','--',str(group)],check=True)


def speculative_markers(rows):
    reads=[];results=[];abandoned=[];pending_read=None
    for line in rows:
        if 'P121_STAGE762_BATCH_READ' in line:
            m=re.search(r'P121_STAGE762_BATCH_READ tick=(\d+) coords=(\d+) pending=(\d+) cap=(\d+)$',line)
            assert m,line
            t,n,p,c=map(int,m.groups())
            assert 1<=n<=24 and p==0 and c==2,line
            if pending_read is not None:abandoned.append(pending_read)
            pending_read={'tick':t,'coords':n};reads.append(pending_read)
        elif 'P121_STAGE762_BATCH_RESULT' in line:
            m=re.search(r'P121_STAGE762_BATCH_RESULT tick=(\d+) accepted=(true|false)$',line)
            assert m and pending_read is not None,line
            t=int(m.group(1));assert t>pending_read['tick'],line
            results.append({'tick':t,'readTick':pending_read['tick'],'coords':pending_read['coords'],'accepted':m.group(2)=='true'})
            pending_read=None
    if pending_read is not None:abandoned.append(pending_read)
    assert len({v['tick'] for v in reads})==len(reads)
    assert len({v['tick'] for v in results})==len(results)
    return {'reads':reads,'results':results,'abandoned':abandoned}

def cold_equal(prior,cold):
    a=prior['nativeDurability'];b=cold['nativeDurability']
    assert a['receiptSha256']==b['receiptSha256'] and a['ackWorlds']==b['ackWorlds']
    assert b['walFrames']==a['walFrames'] and a['walSha256']==b['walSha256']
    assert a['acks']==b['acks'] and b['raw']=={} and cold['wrappers']==cold['requests']==cold['complete']==0
    assert cold['deferredBeforeEntry']==0 and cold['errors']==cold['pending']==0
    assert prior['radiusBlocks']==cold['radiusBlocks']
    assert cold['priorStage747NewRawExact']==0 and cold['priorStage747AckExact']==len(PRIORS)

def fixture(mode,pipeline):
    assert isinstance(pipeline,bool)
    speed=4
    arm_out=out/('on' if pipeline else 'off');arm_out.mkdir(exist_ok=False)
    # The frozen launch script insists on this naming convention. These are
    # LOCAL GitHub-runner directories, not a Nexuz host or panel target.
    root=base/'pnx.fix'/('nexuz-bench-stage769-'+str(seed)+'-'+mode);root.mkdir(parents=True)
    with zipfile.ZipFile(zip_path) as z:
        names=z.namelist()
        assert len(names)==len(set(names))
        for info in z.infolist():
            p=Path(info.filename)
            assert not p.is_absolute() and '..' not in p.parts
            assert (info.external_attr>>16 & 0o170000)!=0o120000
            z.extract(info,root)
    for name,pin in pins.items():assert sha(root/name)==pin,name
    assert not (root/'worlds/world/db').exists() and not (root/'plugins/PNX-Terra/journal').exists()
    cfg=root/'worlds/world/config.json'
    assert sha(cfg)=='9765f1855a8408b4fe6b97d3149a8237e11a44882f38a740d9f28eb80d8c1fc5'
    spec=json.loads(cfg.read_text());assert set(spec['generators'])=={'0','1','2'}
    assert spec['generators']['0']['preset']['generation-policy']=='immutable-base-v1'
    assert all(g['seed']==999 for g in spec['generators'].values())
    for g in spec['generators'].values():g['seed']=seed
    cfg.write_text(json.dumps(spec,indent=2)+'\n')
    config_sha=sha(cfg)
    assert config_sha=={999:'9765f1855a8408b4fe6b97d3149a8237e11a44882f38a740d9f28eb80d8c1fc5',20261228:'e6ba01ddd7a500ad0f2a457a732d3fd4f0fcca1af52fbb3254fd663b86f97cbc'}[seed]
    plug=root/'plugins/PNXRTP-1.2.0-P121.jar';plug.write_bytes(candidate.read_bytes())
    # No public/auth-disabled server in CI; restore loopback and access gates.
    exact_replace(root/'pnx.yml',[('ip: 0.0.0.0','ip: 127.0.0.1'),('allowList: false','allowList: true'),('xboxAuth: false','xboxAuth: true')])
    exact_replace(root/'server.properties',[('server-ip=0.0.0.0','server-ip=127.0.0.1'),('white-list=false','white-list=true'),('xbox-auth=false','xbox-auth=true')])
    manifest=root/'MANIFEST.json';m=json.loads(manifest.read_text())
    m.update(pregenPlugin=sha(plug),productionAcceptance=False,status='CI-only-offline-bounded-pregen',networkBinding='127.0.0.1:27052',accessDefaults={'allowList':True,'xboxAuth':True})
    assert m['benchmarkProfile']['seed']==999 and m['benchmarkProfile']['freshSeparateDirectory'] is True
    m['benchmarkProfile']['seed']=seed
    manifest.write_text(json.dumps(m,indent=2)+'\n')
    def rewrite_sum(path):
        complete=[]
        for row in path.read_text().splitlines():
            old,rel=row.split('  ',1)
            assert (root/rel).is_file()
            actual=sha(root/rel)
            if actual!=old:
                assert rel in ('plugins/PNXRTP-1.2.0-P121.jar','pnx.yml','server.properties','MANIFEST.json','ENGINE_SHA256SUMS','worlds/world/config.json'),rel
            complete.append(actual+'  '+rel+'\n')
        path.write_text(''.join(complete))
    rewrite_sum(root/'ENGINE_SHA256SUMS')
    rewrite_sum(root/'SHA256SUMS')
    for name,pin in pins.items():
        if not name.startswith('plugins/PNXRTP'):assert sha(root/name)==pin
    env=os.environ.copy()
    for key in ('JAVA_TOOL_OPTIONS','_JAVA_OPTIONS','JDK_JAVA_OPTIONS'):env.pop(key,None)
    env.update(PNX_JAVA=str(Path(env['JAVA_HOME'])/'bin/java'),PNX_TERRA_ACTIVE_PROCESSORS='3',
               PNX_NEXUZ_FULL_INLINE='true',JDK_JAVA_OPTIONS='-Dpnxrtp.stage686.autoTravel=false -Dpnxrtp.stage738.offlineProbePipeline=true -Dpnxrtp.stage762.offlinePersistedBatchPipeline='+str(pipeline).lower())
    # Freeze exact local loopback fixture root config for the later resume. Never touch the world tree.
    preboot_pnx=(root/'pnx.yml').read_bytes()
    preboot_props=(root/'server.properties').read_bytes()
    cpus=sorted(os.sched_getaffinity(0))[:3]
    assert len(cpus)==3,'need 3 independent allowed CPUs for this profile'
    def size(directory):
        return sum(f.stat().st_size for f in directory.rglob('*') if f.is_file() and not f.is_symlink())
    def session(phase,group):
        radius=RADIUS if phase in ('fresh','resume') else MIXED_RADIUS
        expected=EXPECTED_CURSOR if phase in ('fresh','resume') else MIXED_CURSOR
        expected_requests={'fresh':112,'resume':0,'mixed':36,'mixed-resume':0}[phase]
        native_phase='fresh' if phase=='fresh' else 'resume'
        launch=time.monotonic()
        # The exact shell joins its own empty fixture cgroup before any Java child can start.
        native=['bash','-ec','printf "%s\\n" "$$" | sudo -n tee "$1/cgroup.procs" >/dev/null; test "$(cat /proc/$$/cgroup)" = "0::/${1##*/}"; echo P121_STAGE769_CGROUP_ATTACHED; shift; exec "$@"','pnx-cgroup',str(group)]
        cmd=native+['taskset','-c',','.join(map(str,cpus)),'bash','start-immutable-new-world.sh',native_phase]
        beforeGroup=group_snapshot(group)
        assert beforeGroup['events']['populated']==0
        proc=subprocess.Popen(cmd,cwd=root,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1)
        rows=[]
        def consume():
            with (arm_out/('offline-'+phase+'.log')).open('w',encoding='utf-8') as log:
                for line in proc.stdout:
                    line=ansi.sub('',line.rstrip('\r\n'));rows.append(line);log.write(line+'\n');log.flush()
        reader=threading.Thread(target=consume,daemon=True);reader.start()
        def issue(command):
            assert proc.poll() is None
            proc.stdin.write(command+'\n');proc.stdin.flush()
        def wait_until(predicate,timeout):
            end=time.monotonic()+timeout
            while not predicate():
                if proc.poll() is not None or time.monotonic()>end:raise RuntimeError('timeout or exit in '+phase)
                time.sleep(.25)
        record={'phase':phase,'seed':seed,'world':world,'fixtureConfigSha256':config_sha,'speed':speed,'stage738Pipeline':True,'stage762Pipeline':pipeline,'candidatePluginSha256':sha(candidate),'radiusBlocks':radius,'expectedUniqueCursorTargets':len(expected),'physicalCpuAffinity':cpus}
        try:
            wait_until(lambda:any('Done (' in row for row in rows),240)
            record['startupSeconds']=round(time.monotonic()-launch,3)
            assert rows.count('P121_STAGE769_CGROUP_ATTACHED')==1
            record['actualCgroupLimits']=cgroup_limits(proc.pid,group)
            record['actualJavaCgroup']=actual_java_membership(group,cpus)
            for cmd in ('rtpgen world world','rtpgen mode spawn',f'rtpgen radius {radius}',f'rtpgen speed {speed}'):
                issue(cmd);time.sleep(.35)
            wait_until(lambda:any(f'Скорость генератора установлена: {speed}.' in row for row in rows),15)
            begin=time.monotonic();issue('rtpgen start')
            marker='PNXRTP: requested spawn area has verified persisted finalization records.'
            end=begin+(FRESH_DEADLINE if phase in ('fresh','mixed') else COLD_DEADLINE)
            last=0
            while not any(marker in row for row in rows):
                if proc.poll() is not None or time.monotonic()>end:raise RuntimeError('prewarm did not finish in '+phase)
                if time.monotonic()-last>15:
                    issue('rtpgen status');last=time.monotonic()
                if any('Permanent chunk generation failure' in x or 'generation halted' in x.lower() or 'failure circuit opened' in x for x in rows):raise RuntimeError('native durable failure in '+phase)
                time.sleep(.25)
            record['verifiedCursorSeconds']=round(time.monotonic()-begin,3)
            start=len(rows);issue('rtpgen status')
            wait_until(lambda:any('Незавершённые собственные запросы:' in x for x in rows[start:]),15)
            final='\n'.join(rows[start:])
            counts=re.search(r'Обёртки запросов: (\d+); входов в ядро: (\d+); отложено до входа: (\d+); COMPLETE\+lighting без hold: (\d+); ошибок/отмен: (\d+)',final)
            persisted=re.search(r'Подтверждённые записи DONE в LevelDB \(наблюдения, не уникальный итог мира\): (\d+); готовые в памяти: (\d+)',final)
            pending=re.search(r'Незавершённые собственные запросы: (\d+)/',final)
            assert counts and persisted and pending,final
            record.update(wrappers=int(counts[1]),requests=int(counts[2]),deferredBeforeEntry=int(counts[3]),complete=int(counts[4]),errors=int(counts[5]),persistedObservations=int(persisted[1]),runtimeReadySkips=int(persisted[2]),pending=int(pending[1]))
            assert record['wrappers']==record['requests']+record['deferredBeforeEntry'],record
            assert record['errors']==0 and record['pending']==0 and record['requests']==record['complete'],record
            assert record['persistedObservations']>=len(expected),record
            assert record['requests']==expected_requests,record
            if expected_requests==0:assert record['wrappers']==record['deferredBeforeEntry']==record['complete']==0,record
            issue('rtpgen stop');time.sleep(1);issue('stop')
            rc=proc.wait(timeout=180);reader.join(timeout=10)
            assert rc==0 and not any('Permanent chunk generation failure' in x or 'generation halted' in x.lower() for x in rows)
            afterGroup=group_snapshot(group)
            stopped_group_proof(beforeGroup,afterGroup)
            record['actualCgroupBefore']=beforeGroup
            record['actualCgroupAfter']=afterGroup
            record.update(nativeExit=rc,worldDbBytes=size(root/'worlds/world/db'),worldTreeBytes=size(root/'worlds'),runtimeTotalBytes=size(root),nativeCursorVerified=True)
            # Preserve actual stopped physical bytes before any stricter event/CRC assertion.
            wals=list((root/'plugins/PNX-Terra/journal').rglob('*.wal'))
            receipts=list((root/'plugins/PNX-Terra/journal').rglob('*.wal.generation-policy'))
            assert len(wals)==len(receipts)==1 and not wals[0].is_symlink() and not receipts[0].is_symlink(),(wals,receipts)
            archive_wal=arm_out/(phase+'-stopped-native.wal');archive_receipt=arm_out/(phase+'-stopped-native.generation-policy')
            shutil.copyfile(wals[0],archive_wal);shutil.copyfile(receipts[0],archive_receipt)
            record['archiveWalSha256']=sha(archive_wal);record['archivePolicySha256']=sha(archive_receipt)
            record['nativeDurability']=stopped_native(root,rows);record['statusDiagnostic']=status_summary(rows)
            assert record['archiveWalSha256']==record['nativeDurability']['walSha256']
            assert record['archivePolicySha256']==record['nativeDurability']['receiptSha256']
            assert record['nativeDurability']['ackWorlds']==[world]
            prep=[r for r in rows if 'IMMUTABLE_BASE_V1_NEW_WORLD_PREPARED ' in r]
            opened=[r for r in rows if 'IMMUTABLE_BASE_V1_RUNTIME_OPEN ' in r]
            assert len(prep)==(1 if phase=='fresh' else 0) and all(f'world={world} ' in r for r in prep)
            assert len(opened)==1 and f'world={world} ' in opened[0]
            assert all(g['seed']==seed for g in json.loads(cfg.read_text())['generators'].values())
            record['seedIdentityProof']={'prepared':prep,'opened':opened,'postStopConfigSha256':sha(cfg)}
            markers=re.findall(r'P121_STAGE738_PIPELINE_READ tick=(\d+) pending=(\d+) cap=(\d+) candidates=(\d+) memory=(\d+)', '\n'.join(rows))
            record['pipelineMarkers']=[tuple(map(int,m)) for m in markers]
            assert all(p==1 and cap==2 and 1<=n<=24 and 0<=mem<65 for _,p,cap,n,mem in record['pipelineMarkers'])
            assert len({m[0] for m in record['pipelineMarkers']})==len(markers)
            record['stage762Issues']=[]
            def marker_check(condition,description):
                if not condition:record['stage762Issues'].append(description)
            marker_check(bool(markers)==(phase in ('fresh','mixed')),'Stage738 base marker phase mismatch')
            try:record['stage762Diagnostic']=speculative_markers(rows)
            except AssertionError as error:
                record['stage762Diagnostic']={'reads':[],'results':[],'abandoned':[]}
                record['stage762Issues'].append('malformed Stage762 stream: '+str(error))
            events=record['stage762Diagnostic']
            if not pipeline or phase=='fresh':
                marker_check(not events['reads'] and not events['results'],'unexpected Stage762 marker OFF or fresh')
            elif phase in ('resume','mixed-resume'):
                maximum=4 if phase=='resume' else 6
                marker_check(len(events['reads'])<=maximum and not events['abandoned'],'cold marker count or abandoned read')
                marker_check(bool(events['results']) and all(row['accepted'] for row in events['results']),'no all-persisted cold acceptance')
            else:
                # The exact radius112 cursor has three fully persisted old batches
                # followed by its first mixed batch (21/24 old). Require the observed
                # three-read sequence, not merely an isolated rejected event.
                marker_check(len(events['reads'])==3 and not events['abandoned'],'mixed three-read sequence missing')
                marker_check([row['coords'] for row in events['reads']]==[24,24,24],'mixed exact read sizes missing')
                marker_check([row['accepted'] for row in events['results']]==[True,True,False],'mixed two accept then discard missing')
                # No speculative read/result after an observed native-wrapper
                # post-issue pipeline marker. Source no-issued guard covers
                # unobserved (non-pipelined) wrapper issuance too.
                marker_check(bool(events['results']) and bool(record['pipelineMarkers']) and events['results'][-1]['tick']<min(m[0] for m in record['pipelineMarkers']),'mixed result not before observed native wrapper')
            actual=record['nativeDurability']
            expected_raw=EXPECTED_CURSOR if phase=='fresh' else NEW_CURSOR if phase=='mixed' else set()
            assert set(actual['raw'])==expected_raw and set(actual['acks'])==expected,record
            old_ack,old_raw=prior_exact(actual,prior_durable,expected,expected_raw)
            record['priorStage747AckExact']=old_ack
            record['priorStage747NewRawExact']=old_raw
            if expected_requests:
                assert any(v[0]>0 for v in actual['raw'].values())
                record['nativeEntriesPerSecond']=record['requests']/record['verifiedCursorSeconds']
            assert record['worldDbBytes']>0,record
            return record
        finally:
            (arm_out/('offline-'+phase+'-partial.json')).write_text(json.dumps(record,indent=2)+'\n')
            if proc.poll() is None:
                # Best-effort native stop on an isolated diagnostic failure, rather than tearing down during storage.
                try:
                    issue('rtpgen stop');issue('stop');proc.wait(timeout=180)
                except (BrokenPipeError, OSError, subprocess.TimeoutExpired):
                    proc.terminate()
                    try:proc.wait(timeout=15)
                    except subprocess.TimeoutExpired:proc.kill();proc.wait()
    def restore_root_config():
        # Restore only frozen local operator settings; never copy/rebuild the world or WAL.
        for path,preboot in ((root/'pnx.yml',preboot_pnx),(root/'server.properties',preboot_props)):
            if path.read_bytes()!=preboot:path.write_bytes(preboot)
            assert path.read_bytes()==preboot
    fresh=in_capped_fixture(seed,pipeline,'fresh',session)
    restore_root_config()
    resume=in_capped_fixture(seed,pipeline,'resume',session)
    cold_equal(fresh,resume)
    restore_root_config()
    mixed=in_capped_fixture(seed,pipeline,'mixed',session)
    a=fresh['nativeDurability'];c=mixed['nativeDurability']
    assert a['receiptSha256']==c['receiptSha256'] and a['ackWorlds']==c['ackWorlds']
    assert {k:c['acks'][k] for k in EXPECTED_CURSOR}==a['acks']
    assert set(c['acks'])-set(a['acks'])==NEW_CURSOR and set(c['raw'])==NEW_CURSOR
    combined={**a['raw'],**c['raw']}
    assert set(combined)==MIXED_CURSOR and {k:combined[k] for k in PRIORS}==prior_durable['raw']
    restore_root_config()
    mixed_resume=in_capped_fixture(seed,pipeline,'mixed-resume',session)
    cold_equal(mixed,mixed_resume)
    result={'scope':'No clients, native regenerated baseline and same-world cold/mixed cursor audit, not gameplay or real host',
            'seed':seed,'speed':speed,'stage738Pipeline':True,'stage762Pipeline':pipeline,
            'fresh':fresh,'resume':resume,'mixed':mixed,'mixed-resume':mixed_resume,
            'priorAckRetained':len(a['acks']),'newColdAckCount':0,'mixedNewAckCount':len(NEW_CURSOR),
            'mixedCombinedRaw':combined,'coldWalPolicyByteExact':True}
    (arm_out/'offline-native-result.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
arms={}
for pipeline in order:arms['on' if pipeline else 'off']=fixture('manual-'+('on' if pipeline else 'off'),pipeline)
for phase in ('fresh','resume','mixed','mixed-resume'):
    x,y=(arms[k][phase] for k in ('off','on'));a,b=x['nativeDurability'],y['nativeDurability']
    assert x['physicalCpuAffinity']==y['physicalCpuAffinity'] and x['actualCgroupLimits']==y['actualCgroupLimits']==LIMITS
    assert a['receiptSha256']==b['receiptSha256'] and a['ackWorlds']==b['ackWorlds']
    assert a['raw']==b['raw'] and a['acks']==b['acks']
assert arms['off']['mixedCombinedRaw']==arms['on']['mixedCombinedRaw']
comparisons={p:{'offSeconds':arms['off'][p]['verifiedCursorSeconds'],'onSeconds':arms['on'][p]['verifiedCursorSeconds'],
                'ratio':arms['off'][p]['verifiedCursorSeconds']/arms['on'][p]['verifiedCursorSeconds']}
             for p in ('resume','mixed-resume')}
marker_issues={f'{a}/{p}':arms[a][p]['stage762Issues'] for a in ('off','on') for p in ('fresh','resume','mixed','mixed-resume') if arms[a][p]['stage762Issues']}
positive=not marker_issues and all(c['ratio']>=1.05 and c['offSeconds']-c['onSeconds']>=1 for c in comparisons.values())
report={'scope':'Counterbalanced second seed20261228 ON/OFF same-runner, exact Stage762b candidate and base Stage738 ON both; radius96 fresh/cold then radius112 mixed/cold on same unchanged world identity; Stage747 prior113 exact, new mixed36 cross-arm exact only; no saved DB copied; actual capped no players, not Nexuz or release',
        'seed':seed,'order':['on' if p else 'off' for p in order],'arms':arms,
        'exactFreshRawAckCommon':113,'exactMixedCombinedRawAckCommon':149,'mixedNewRawAckCommon':36,'priorStage747RawAckExact':113,'priorMixedNewReferenceCount':0,
        'coldComparisons':comparisons,'markerIssues':marker_issues,'positiveBothColdRadii':positive,'productionAcceptance':False}
(out/'paired-stage769.json').write_text(json.dumps(report,indent=2)+'\n')
print('P121_STAGE769_OFFLINE_PAIR',json.dumps({k:v for k,v in report.items() if k!='arms'},sort_keys=True))
assert positive,'cold-only effect not confirmed on both tested radii; no candidate selection'
