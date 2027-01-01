#!/usr/bin/env python3
"""Cloud-only no-client startup smoke on the exact Stage680 kit.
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
    root=base/'pnx.fix'/('nexuz-bench-stage686-'+mode);root.mkdir(parents=True)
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
    m.update(pregenPlugin=sha(plug),productionAcceptance=False,status='CI-only-no-client-startup',networkBinding='127.0.0.1:27052',accessDefaults={'allowList':True,'xboxAuth':True})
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
               PNX_NEXUZ_FULL_INLINE='true',JDK_JAVA_OPTIONS='-Dpnxrtp.stage686.autoTravel='+str(mode=='on').lower())
    cpus=sorted(os.sched_getaffinity(0))[:3]
    assert len(cpus)==3,'need 3 independent allowed CPUs for this profile'
    cmd=['taskset','-c',','.join(map(str,cpus)),'bash','start-immutable-new-world.sh','fresh']
    p=subprocess.Popen(cmd,cwd=root,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1)
    rows=[]
    def consume():
        with (out/('idle-'+mode+'.log')).open('w',encoding='utf-8') as log:
            for line in p.stdout:
                line=ansi.sub('',line.rstrip('\r\n'));rows.append(line);log.write(line+'\n');log.flush()
    reader=threading.Thread(target=consume,daemon=True);reader.start()
    try:
        until=time.monotonic()+240
        while not any('Done (' in row for row in rows):
            if p.poll() is not None or time.monotonic()>until:raise RuntimeError('native startup incomplete')
            time.sleep(.25)
        time.sleep(20)
        assert p.poll() is None
        p.stdin.write('rtpgen status\n');p.stdin.flush();time.sleep(2)
        p.stdin.write('stop\n');p.stdin.flush()
        rc=p.wait(timeout=180)
        reader.join(timeout=10)
        state=[x for x in rows if 'P121_TRAVEL_STATUS' in x]
        auto=[x for x in rows if 'P121_STAGE686_AUTO_START' in x]
        assert rc==0,rc
        assert not any('Permanent chunk generation failure' in x or 'generation halted' in x.lower() for x in rows)
        assert any('PNXRTP Stage686 foreground-first travel; optIn='+str(mode=='on').lower() in x for x in rows)
        assert not any('P121_STAGE686_ENTRY' in x or 'P121_TRAVEL_REQUEST' in x for x in rows)
        if mode=='on':
            assert len(auto)==1 and 'active=true' in auto[0],auto
            assert len(state)>=2,state
            assert all(re.search(r'\bnativeEntries=0\b',x) and re.search(r'\bnativeOutstanding=0\b',x) for x in state),state
        else:
            assert not auto and not state,(auto,state)
        return {'scope':'no clients; not movement or cold login or speed acceptance','mode':mode,'nativeExit':rc,'startupReady':True,'autoStarted':mode=='on','statusSamples':len(state),'nativeTravelEntries':0,'physicalCpuAffinity':cpus}
    finally:
        if p.poll() is None:
            p.terminate()
            try:p.wait(timeout=15)
            except subprocess.TimeoutExpired:p.kill();p.wait()

result={mode:fixture(mode) for mode in ('off','on')}
(out/'idle-native-result.json').write_text(json.dumps(result,indent=2)+'\n')
print('P121_STAGE686_IDLE_NATIVE',json.dumps(result,sort_keys=True))
