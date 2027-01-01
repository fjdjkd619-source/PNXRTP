#!/usr/bin/env python3
"""Cloud-only no-client bounded offline spawn pre-generation on the exact Stage680 kit.
No external host/panel access, no player login/auth bridge, no production promotion.
"""
from pathlib import Path
import hashlib,json,os,re,subprocess,sys,threading,time,zipfile

zip_path=Path(sys.argv[1]).resolve()
candidate=Path(sys.argv[2]).resolve()
base=Path(sys.argv[3]).resolve()
out=Path(sys.argv[4]).resolve()
base.mkdir(parents=True,exist_ok=False); out.mkdir(parents=True,exist_ok=True)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
pins={
    'powernukkitx.jar':'4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569',
    'plugins/PNX-Terra-1.0.0.jar':'0acba9210ef38084026b4785369de4c37e9425fb1cf6e75b9421dc4bc27ada74',
    'plugins/PNXRTP-1.2.0-P121.jar':'51eb621df7ec3ea634f00ac01467a135f390d5e9030db16ec09aa8dc4fc9b8e7',
}
assert sha(zip_path)=='b7eae2f52df5f183d3d6bc16b9eeceead913d95bca960e61f088b74a17010b72'
assert candidate.is_file()
ansi=re.compile(r'\x1b\[[0-?]*[ -/]*[@-~]')

def exact_replace(path, pairs):
    s=path.read_text()
    for a,b in pairs:
        assert s.count(a)==1,(str(path),a)
        s=s.replace(a,b)
    path.write_text(s)

def fixture(mode):
    # The frozen launch script insists on this naming convention. These are
    # LOCAL GitHub-runner directories, not a Nexuz host or panel target.
    root=base/'pnx.fix'/('nexuz-bench-stage729-'+mode);root.mkdir(parents=True)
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
    plug=root/'plugins/PNXRTP-1.2.0-P121.jar';plug.write_bytes(candidate.read_bytes())
    # No public/auth-disabled server in CI; restore loopback and access gates.
    exact_replace(root/'pnx.yml',[('ip: 0.0.0.0','ip: 127.0.0.1'),('allowList: false','allowList: true'),('xboxAuth: false','xboxAuth: true')])
    exact_replace(root/'server.properties',[('server-ip=0.0.0.0','server-ip=127.0.0.1'),('white-list=false','white-list=true'),('xbox-auth=false','xbox-auth=true')])
    manifest=root/'MANIFEST.json';m=json.loads(manifest.read_text())
    m.update(pregenPlugin=sha(plug),productionAcceptance=False,status='CI-only-offline-bounded-pregen',networkBinding='127.0.0.1:27052',accessDefaults={'allowList':True,'xboxAuth':True})
    manifest.write_text(json.dumps(m,indent=2)+'\n')
    def rewrite_sum(path):
        complete=[]
        for row in path.read_text().splitlines():
            old,rel=row.split('  ',1)
            assert (root/rel).is_file()
            actual=sha(root/rel)
            if actual!=old:
                assert rel in ('plugins/PNXRTP-1.2.0-P121.jar','pnx.yml','server.properties','MANIFEST.json','ENGINE_SHA256SUMS'),rel
            complete.append(actual+'  '+rel+'\n')
        path.write_text(''.join(complete))
    rewrite_sum(root/'ENGINE_SHA256SUMS')
    rewrite_sum(root/'SHA256SUMS')
    for name,pin in pins.items():
        if not name.startswith('plugins/PNXRTP'):assert sha(root/name)==pin
    env=os.environ.copy()
    for key in ('JAVA_TOOL_OPTIONS','_JAVA_OPTIONS','JDK_JAVA_OPTIONS'):env.pop(key,None)
    env.update(PNX_JAVA=str(Path(env['JAVA_HOME'])/'bin/java'),PNX_TERRA_ACTIVE_PROCESSORS='3',
               PNX_NEXUZ_FULL_INLINE='true',JDK_JAVA_OPTIONS='-Dpnxrtp.stage686.autoTravel=false')
    # Freeze exact local loopback fixture root config for the later resume. Never touch the world tree.
    preboot_pnx=(root/'pnx.yml').read_bytes()
    preboot_props=(root/'server.properties').read_bytes()
    cpus=sorted(os.sched_getaffinity(0))[:3]
    assert len(cpus)==3,'need 3 independent allowed CPUs for this profile'
    def size(directory):
        return sum(f.stat().st_size for f in directory.rglob('*') if f.is_file() and not f.is_symlink())
    def session(phase):
        launch=time.monotonic()
        cmd=['taskset','-c',','.join(map(str,cpus)),'bash','start-immutable-new-world.sh',phase]
        proc=subprocess.Popen(cmd,cwd=root,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1)
        rows=[]
        def consume():
            with (out/('offline-'+phase+'.log')).open('w',encoding='utf-8') as log:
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
        record={'phase':phase,'radiusBlocks':96,'expectedUniqueCursorTargets':113,'physicalCpuAffinity':cpus}
        try:
            wait_until(lambda:any('Done (' in row for row in rows),240)
            record['startupSeconds']=round(time.monotonic()-launch,3)
            for cmd in ('rtpgen world world','rtpgen mode spawn','rtpgen radius 96','rtpgen speed 1'):
                issue(cmd);time.sleep(.35)
            begin=time.monotonic();issue('rtpgen start')
            marker='PNXRTP: requested spawn area has verified persisted finalization records.'
            end=begin+900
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
            assert record['persistedObservations']>=113,record
            assert (record['requests']>0 if phase=='fresh' else record['requests']==0),record
            issue('rtpgen stop');time.sleep(1);issue('stop')
            rc=proc.wait(timeout=180);reader.join(timeout=10)
            assert rc==0 and not any('Permanent chunk generation failure' in x or 'generation halted' in x.lower() for x in rows)
            record.update(nativeExit=rc,worldDbBytes=size(root/'worlds/world/db'),worldTreeBytes=size(root/'worlds'),runtimeTotalBytes=size(root),nativeCursorVerified=True)
            assert record['worldDbBytes']>0,record
            return record
        finally:
            (out/('offline-'+phase+'-partial.json')).write_text(json.dumps(record,indent=2)+'\n')
            if proc.poll() is None:
                # Best-effort native stop on an isolated diagnostic failure, rather than tearing down during storage.
                try:
                    issue('rtpgen stop');issue('stop');proc.wait(timeout=180)
                except (BrokenPipeError, OSError, subprocess.TimeoutExpired):
                    proc.terminate()
                    try:proc.wait(timeout=15)
                    except subprocess.TimeoutExpired:proc.kill();proc.wait()
    fresh=session('fresh')
    # Same immutable engine/receipt and world; native runtime may reformat root operator settings.
    # Restore only the two exact local preboot network/fixture configs before the second launch.
    # The world DB and journal are byte-for-byte untouched by this code.
    for path,preboot in ((root/'pnx.yml',preboot_pnx),(root/'server.properties',preboot_props)):
        if path.read_bytes()!=preboot:path.write_bytes(preboot)
        assert path.read_bytes()==preboot
    return {'scope':'No clients; actual native bounded spawn requests and persisted audit, not movement or cold login or production acceptance', 'fresh':fresh,'resume':session('resume')}
result=fixture('manual')
(out/'offline-native-result.json').write_text(json.dumps(result,indent=2)+'\n')
print('P121_STAGE729_OFFLINE_NATIVE',json.dumps(result,sort_keys=True))
