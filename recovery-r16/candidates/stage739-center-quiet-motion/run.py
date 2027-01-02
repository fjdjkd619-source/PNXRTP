"""Disposable loopback, exact Stage703 RLE+header A/B grounded motion. Actor cleanup unconditional and close ownership enabled in each arm.
Native auth and raw logger are fixture-only, never an operator kit."""
import hashlib,json,math,os,pathlib,re,shutil,socket,struct,subprocess,sys,time,uuid
from fixture_config import checkpoint,restore
ROOT=pathlib.Path(sys.argv[1]).resolve(); ARM=sys.argv[2]; E=pathlib.Path(sys.argv[3]).resolve()
PROBE=pathlib.Path(sys.argv[4]).resolve(); java=shutil.which('java')
COLD=os.getenv('PNX_STAGE712_COLD')=='1'
assert ARM in ('off','on') and ROOT.is_dir() and E.is_dir()
assert ROOT.name=='paired-'+ARM and ROOT.parent.name=='build705', 'local disposable fixture only'
marker=ROOT/'.pnxterra-stage695-cloud-test'
assert marker.is_file() and not marker.is_symlink() and marker.read_text()=='PNXRTP-STAGE695-CLOUD-TEST-v1\n'+str(ROOT)+'\n'
assert (ROOT/'.pnxterra-nexuz-bench').read_bytes()==b'PNXRTP-NEXUZ-BENCH-v1\n' and not (ROOT/'.pnxterra-nexuz-bench').is_symlink()
assert not (ROOT/'start.sh').exists() and not (ROOT/'NEXUZ-root-start.sh').exists()
CG=pathlib.Path(os.environ['PNX_CGROUP'])
assert CG.parent==pathlib.Path('/sys/fs/cgroup') and CG.name.startswith('pnx-r16-')
assert (CG/'memory.max').read_text().strip()=='6442450944'
assert (CG/'memory.swap.max').read_text().strip()=='0' and (CG/'cpu.max').read_text().strip()=='300000 100000'
affinity=sorted(os.sched_getaffinity(0));assert len(affinity)>=3
server_affinity=set(affinity[:3])
env=os.environ.copy()
for key in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS'):env.pop(key,None)
seed=int(os.environ['PNX_STAGE705_SEED']);assert seed in (999,20261228)
restoreProof=None
assert all(not (ROOT/n).is_symlink() for n in ('pnx.yml','server.properties'))
if COLD:
    restoreProof=restore(ROOT,E,ARM)
    port=int(re.search(r'^  port: (\d+)$',(ROOT/'pnx.yml').read_text(),re.M).group(1))
    media=int(re.search(r'^    udpPort: (\d+)$',(ROOT/'pnx.yml').read_text(),re.M).group(1))
    cfg=ROOT/'worlds/world/config.json';j=json.loads(cfg.read_text())
    assert all(g['seed']==seed for g in j['generators'].values())
    assert (ROOT/'worlds/world/db').is_dir()
    for p in [ROOT/'.stage705-ground', ROOT/'.begin-native-motion', *ROOT.glob('.native-ground-*'), *ROOT.glob('.stage732-peer-*')]:
        if p.exists():assert p.is_file() and not p.is_symlink();p.unlink()
else:
    with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as tcp:
        tcp.bind(('127.0.0.1',0));port=tcp.getsockname()[1]
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as udp:
        udp.bind(('127.0.0.1',0));media=udp.getsockname()[1]
    (ROOT/'pnx.yml').write_text(f"""settings:
  ip: 127.0.0.1
  port: {port}
  defaultLevelName: world
  language: eng
  allowList: false
  xboxAuth: false
  maxPlayers: 2
player-settings:
  spawnRadius: 2
gameplay-settings:
  viewDistance: 6
  forceResources: false
level-settings:
  levelThread: false
chunk-settings:
  tickRadius: 4
  generationQueueSize: -1
network-settings:
  enableQuery: false
  nethernet:
    signalingMode: builtin
    signalingPort: {port}
    udpPort: {media}
    ice-servers: []
    stun-servers: []
    advertise-addresses: ["127.0.0.1"]
""")
    (ROOT/'server.properties').write_text(f'server-ip=127.0.0.1\nserver-port={port}\nwhite-list=false\nxbox-auth=false\nlevel-name=world\nforce-resources=false\n')
    cfg=ROOT/'worlds/world/config.json';j=json.loads(cfg.read_text())
    assert set(j['generators'])=={'0','1','2'}
    assert j['generators']['0']['preset']['generation-policy']=='immutable-base-v1'
    for g in j['generators'].values():g['seed']=seed
    cfg.write_text(json.dumps(j,indent=2)+'\n')
    (E/'preboot-pnx.yml').write_bytes((ROOT/'pnx.yml').read_bytes())
    (ROOT/'.pnxterra-local-protocol-fixture').write_text('pnxterra-local-protocol-fixture-v1\n'+str(ROOT)+'\n')
assert (ROOT/'.pnxterra-local-protocol-fixture').read_text()=='pnxterra-local-protocol-fixture-v1\n'+str(ROOT)+'\n'
pnx=(ROOT/'pnx.yml').read_text();props=(ROOT/'server.properties').read_text()
assert pnx.count('  ip: 127.0.0.1\n')==1 and props.count('server-ip=127.0.0.1\n')==1
assert all(pnx.count(v)==1 for v in ('    signalingMode: builtin\n','    stun-servers: []\n','    ice-servers: []\n','    advertise-addresses: ["127.0.0.1"]\n'))
assert not any((ROOT/n).is_symlink() for n in ('pnx.yml','server.properties','.pnxterra-stage695-cloud-test','.pnxterra-local-protocol-fixture'))
JAR=ROOT/'engine/powernukkitx.jar';ADDON=ROOT/'plugins/PNX-Terra-1.0.0.jar'
assert JAR.is_file() and ADDON.is_file()
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
ADAPTER_SHA=os.environ['PNX_STAGE712_ADAPTER_SHA'];assert re.fullmatch('[a-f0-9]{64}',ADAPTER_SHA)
CORE_SHA='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
assert sha(ADDON)==ADAPTER_SHA=='5998618454b003730a2b151a1860a303ec3f963af0f76c50c4f353a40b304155' and sha(ROOT/'powernukkitx.jar')==CORE_SHA
NOISE=ROOT/'plugins/PNX-Terra/addons/Terra-chunk-generator-noise-3d-1.2.1-BETA+016961c19-all.jar'
NOISE_SHA='ef9955daf92dcbf903a53fb89cbbec13c0d113727c687b65d5b208366f672856'
assert NOISE.is_file() and not NOISE.is_symlink() and sha(NOISE)==NOISE_SHA
centerMarker=ROOT/'.stage724-cloud-only'
assert centerMarker.is_file() and not centerMarker.is_symlink() and centerMarker.read_text()=='stage724-local-center-v1\n'+str(ROOT)+'\n'
fixture_core_sha=sha(JAR)
assert not (ROOT/'.fixture-write-inventory').exists() and not (ROOT/'.begin-native-motion').exists()
if not COLD:subprocess.run([java,'-Xmx384m','-XX:ActiveProcessorCount=2','-cp',f'{JAR}:{ADDON}','org.powernukkitx.terra.crosschunk.identity.PrepareNewImmutableWorld','new-world-immutable-base-v1',str(ROOT),'config'],cwd=ROOT,env=env,check=True)
policy=list((ROOT/'plugins/PNX-Terra/journal').glob('*.wal.generation-policy'))
assert len(policy)==1 and policy[0].is_file() and not policy[0].is_symlink(),policy
receipt_sha=sha(policy[0])
native=['bash','-ec','printf "%s\\n" "$$" | sudo tee "$1/cgroup.procs" >/dev/null; test "$(cat /proc/$$/cgroup)" = "0::/${1##*/}"; echo P121_HARD_TARGET_CGROUP_ATTACHED; shift; exec "$@"','pnx-cgroup',str(CG)]
server=None;clients={};spawn={};armed=False;startup=None;error=None;state='STARTUP_TIMEOUT'
names=['R16FixtureA','R16FixtureB'] if os.getenv('PNX_STAGE705_DUAL')=='true' else ['R16FixtureA']
# Exact Stage378 identity mapping is confined to this local fixture jar; never an operator core.
def text(path):return path.read_text(errors='replace') if path.exists() else ''
cgroupSamples=[]
def sample_cgroup():
    fields=dict(l.split() for l in (CG/'cpu.stat').read_text().splitlines())
    row={'atMs':time.time_ns()//1_000_000,'usageUsec':int(fields['usage_usec']),
         'throttledUsec':int(fields['throttled_usec']),'memoryBytes':int((CG/'memory.current').read_text()),
         'peakMemoryBytes':int((CG/'memory.peak').read_text())}
    assert not cgroupSamples or row['atMs']>=cgroupSamples[-1]['atMs'] and row['usageUsec']>=cgroupSamples[-1]['usageUsec']
    cgroupSamples.append(row)
sample_cgroup()
def sample_ready(name,allow_cold_settle=False):
    rows=text(ROOT/('.native-ground-'+name)).splitlines()
    if not rows:return False
    h=rows[0].split()
    if len(h)!=7 or h[-3:-1]!=['true','false']:return False
    if not allow_cold_settle and h[-1]!='true':return False
    x,y,z=map(float,h[:3]);cx,cz=math.floor(x),math.floor(z)
    if allow_cold_settle:
        return any(len(t)==4 and int(t[0])==cx and int(t[2])==cz and 0<=y-int(t[1])<=1.0 for t in (l.split() for l in rows[1:]))
    return any(len(t)==4 and int(t[0])==cx and int(t[2])==cz and abs(int(t[1])-y)<=0.35 for t in (l.split() for l in rows[1:]))
try:
    with (E/'server.log').open('wb') as log:
        began=time.monotonic()
        server=subprocess.Popen(native+[java,'-Xms512m','-Xmx2560m','-XX:+UseG1GC','-XX:ActiveProcessorCount=3','-Djava.awt.headless=true',
            '-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.stable.hotPair=true','-Dpnxterra.stable.hotPairTrace=true',
            '-Dpnxterra.nearHoleFocus=true','-Dpnxterra.nearHoleTrace=true','-Dpnxterra.nexuz.fullInline=true','-Dpnxterra.nexuz.entityTrace=true',
            '-Dpnxterra.detachedRleCache=true','-Dpnxterra.detachedRleCache.shadow=false',
            '-Dpnxterra.readback.stage689.headerReuse=true','-Dpnxterra.nexuz.actorLifecycleTrace=false','-Dpnxterra.stage696.closeScheduled=true',
            '-Dpnxterra.stage712.verifyMirror=false','-Dpnxterra.stage712.verifyTrace=false',
            '-Dpnxterra.stage724.cloudOnly=true','-Dpnxterra.stage724.centerReuse='+str(ARM=='on').lower(),'-Dpnxterra.stage724.centerShadow=false','-Dpnxterra.stage724.seed='+str(seed),
            '-Dpnxterra.stage712b.phase='+('cold' if COLD else 'fresh'),'-Dpnxterra.stage712b.port='+str(port),'-Dpnxterra.stage712b.udp='+str(media),
            '-Dpnxterra.fixture.computeWorkers=2','-jar',str(JAR),'--disable-ansi'],
            cwd=ROOT,env=env,stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT,preexec_fn=lambda:os.sched_setaffinity(0,server_affinity))
        while server.poll() is None and time.monotonic()-began<180:
            sample_cgroup();s=text(E/'server.log')
            if 'Done (' in s and 'Opening server on' in s:startup=round(time.monotonic()-began,3);break
            time.sleep(.5)
        if startup is None:raise RuntimeError('native server did not start')
        begin=time.monotonic();state='CLIENT_REFUSED_OR_TIMEOUT'
        for name in names:
            f=(E/(name+'.log')).open('wb')
            try:clients[name]=subprocess.Popen([java,'-XX:ActiveProcessorCount=2','-Xmx512m','-Dpnx.fixture.coTravel=true','-Dpnx.fixture.stage720ColdSettle='+str(COLD).lower(),'-cp',f'{PROBE}:{JAR}','NativeTerraOfflineSpawnProbe',str(ROOT),str(port),name],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT)
            finally:f.close()
        joint=None
        while server.poll() is None and time.monotonic()-begin<780:
            sample_cgroup();logs={n:text(E/(n+'.log')) for n in names}
            for n in names:
                if n not in spawn and 'LOCAL_TERRA_SPAWN_PACKET_PASS' in logs[n]:
                    spawn[n]=round(time.monotonic()-begin,3);print('P121_STAGE705_SPAWN',ARM,n,spawn[n],flush=True)
            if len(spawn)==len(names) and joint is None:
                joint=time.monotonic()
                # Enable ONLY read-only route sampling, not seed inventory or teleport/modes.
                (ROOT/'.stage705-ground').write_text('read-only real native route samples\n')
            if joint is not None and not armed and COLD:
                for n in names:
                    sample=ROOT/('.native-ground-'+n)
                    if sample.is_file(): (E/('stage720-ground-'+n+'.txt')).write_text(text(sample))
                if time.monotonic()-joint>=15:
                    state='COLD_NATIVE_GROUND_PRELUDE_UNAVAILABLE';break
            if joint is not None and not armed and time.monotonic()-joint>=2 and all(sample_ready(n,COLD) for n in names):
                (ROOT/'.begin-native-motion').write_text('ordinary native survival steps; no teleport\n');armed=True;state='MOTION_ARMED'
            if all(c.poll() is not None for c in clients.values()):
                state='CLIENT_MOTION_COMPLETE' if all(c.returncode==0 and 'LOCAL_CLIENT_DECODE_GATE_PASS' in logs[n] for n,c in clients.items()) else 'CLIENT_FAILED'
                break
            if any(c.poll() not in (None,0) for c in clients.values()):state='CLIENT_FAILED';break
            if 'Permanent chunk generation failure' in text(E/'server.log'):state='PERMANENT_GENERATION_FAILURE';break
            time.sleep(.5)
except Exception as exc:error=type(exc).__name__+': '+str(exc)
finally:
    for c in clients.values():
        if c.poll() is None:c.terminate()
    for c in clients.values():
        try:c.wait(timeout=10)
        except subprocess.TimeoutExpired:c.kill();c.wait(timeout=10)
    if server is not None:
        if server.poll() is None:
            try:server.stdin.write(b'stop\n');server.stdin.flush();server.wait(timeout=180)
            except Exception as exc:
                error=error or 'native graceful stop: '+str(exc)
                if server.poll() is None:server.kill();server.wait(timeout=10)
sample_cgroup()
assert sha(ADDON)==ADAPTER_SHA and sha(JAR)==fixture_core_sha and sha(ROOT/'powernukkitx.jar')==CORE_SHA
receipt_after=sha(policy[0])
checkpointProof=checkpoint(ROOT,E) if server is not None and server.returncode==0 and receipt_after==receipt_sha else None
# Independent stopped WAL parse: exact version/sequence and CRC per frame.
table=[]
for i in range(256):
    c=i
    for _ in range(8):c=(c>>1)^(0x82f63b78 if c&1 else 0)
    table.append(c)
def crc(data):
    c=0xffffffff
    for byte in data:c=table[(c^byte)&255]^(c>>8)
    return c^0xffffffff
acks={};frames=0;wal_error=None
try:
    wals=list((ROOT/'plugins/PNX-Terra/journal').rglob('*.wal'))
    assert len(wals)==1,wals
    with wals[0].open('rb') as f:
        while h:=f.read(8):
            assert len(h)==8
            magic,size=struct.unpack('>II',h);assert magic==0x50584a31 and size>=14
            data=f.read(size);tail=f.read(4);assert len(data)==size and len(tail)==4
            assert crc(data)==struct.unpack('>I',tail)[0]
            ver,k,seq=struct.unpack_from('>BBq',data);frames+=1
            assert ver==4 and seq==frames
            if k!=4:continue
            worldlen=struct.unpack_from('>i',data,10)[0];assert worldlen>=0
            pos=14+worldlen;x,z,n=struct.unpack_from('>iii',data,pos)
            assert n>0 and pos+12+n==len(data)
            digest=data[pos+12:].decode();assert re.fullmatch('[a-f0-9]{64}',digest),digest
            coord=f'{x},{z}';assert coord not in acks or acks[coord]==digest
            acks[coord]=digest
except Exception as exc:wal_error=type(exc).__name__+': '+str(exc)
log=text(E/'server.log');rawLog=log+'\n'+text(ROOT/'logs/server.log');raw={};raw_error=None
try:
    for x,z,n,digest in re.findall(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})',rawLog):
        coord=f'{x},{z}';row=[int(n),digest];assert coord not in raw or raw[coord]==row
        raw[coord]=row
except Exception as exc:raw_error=str(exc)
rleRows=[];rleError=None;tickRows=[];levelRows=[]
try:
    lines=log.splitlines();tickAt=[];cacheAt=[]
    fmt=r'P121_STAGE688_RLE phase=(\w+) hits=(\d+) captures=(\d+) refusals=(\d+) shadowCells=(\d+) shadowMismatches=(\d+) entries=(\d+) bytes=(\d+) evictions=(\d+)(?:\s|$)'
    for i,line in enumerate(lines):
        if 'P121_TICK_SAMPLE ' in line:
            m=re.search(r'P121_TICK_SAMPLE intervalMs=([\d.]+) tps=([\d.]+) compute=(\d+) active=(\d+) queued=(\d+) atMs=(\d+) heapUsed=(\d+) heapMax=(\d+)',line)
            assert m,line
            v=m.groups();tickRows.append({'intervalMs':float(v[0]),'tps':float(v[1]),'compute':int(v[2]),'active':int(v[3]),'queued':int(v[4]),'atMs':int(v[5]),'heapUsed':int(v[6]),'heapMax':int(v[7])})
            tickAt.append((i,int(v[5])))
        if 'P121_ACTUAL_LEVEL_CADENCE ' in line:
            m=re.search(r'levelTps=([\d.]+) atMs=(\d+)',line);assert m,line
            levelRows.append({'levelTps':float(m[1]),'atMs':int(m[2])})
        if 'P121_STAGE688_RLE ' in line:
            m=re.search(fmt,line);assert m,line
            d=dict(zip(('hits','captures','refusals','shadowCells','shadowMismatches','entries','bytes','evictions'),map(int,m.groups()[1:])))
            cacheAt.append((i,{'phase':m[1],**d}))
    # Bounding tick timestamps, not inferred exact cache-event times. Counts
    # are cumulative per cache. Motion bracket only if both observed bounds lie inside phase.
    import bisect
    tickLines=[v[0] for v in tickAt]
    for i,row in cacheAt:
        idx=bisect.bisect_left(tickLines,i)
        row['beforeTickMs']=tickAt[idx-1][1] if idx else None
        row['afterTickMs']=tickAt[idx][1] if idx<len(tickAt) else None
        rleRows.append(row)
except Exception as exc:rleError=type(exc).__name__+': '+str(exc)
cacheModes=re.findall(r'P121_STAGE705_CACHE_MODE enabled=(true|false) shadow=(true|false) header=(true|false) closeOwner=(true|false)',log)
phases={};phaseStates={};coopWitness={};finalHealth={};trailWitness={}
def resource_window(a,b):
    points=[v for v in cgroupSamples if a<=v['atMs']<=b]
    ticks=[v for v in tickRows if a<=v['atMs']<=b]
    levels=[v for v in levelRows if a<=v['atMs']<=b]
    if len(points)<2 or points[-1]['atMs']<=points[0]['atMs']:return None
    t0,t1=points[0],points[-1];delta=t1['atMs']-t0['atMs']
    return {'cgroupSampleCount':len(points),'cgroupSampledSeconds':delta/1000,'cpuUsec':t1['usageUsec']-t0['usageUsec'],
            'throttledUsec':t1['throttledUsec']-t0['throttledUsec'],'averageCpuCores':(t1['usageUsec']-t0['usageUsec'])/(delta*1000),
            'peakResidentSampleBytes':max(v['memoryBytes'] for v in points),'tickSamples':len(ticks),
            'computeModes':sorted(set(v['compute'] for v in ticks)),'minGlobalTPS':min((v['tps'] for v in ticks),default=None),'minLevelTPS':min((v['levelTps'] for v in levels),default=None),
            'peakHeapUsedBytes':max((v['heapUsed'] for v in ticks),default=0),'heapMaxBytes':max((v['heapMax'] for v in ticks),default=0),
            'maxIntervalMs':max((v['intervalMs'] for v in ticks),default=0)}

for name in names:
    cl=text(E/(name+'.log'))
    starts=re.findall(r'LOCAL_MOTION_PHASE_START mode=(\S+) coords=(\d+) x=([-\d.]+) z=([-\d.]+) startNanos=(\d+) wallMs=(\d+)',cl)
    ends=re.findall(r'LOCAL_MOTION_PHASE_END mode=(\S+) before=(\d+) after=(\d+) seconds=([\d.]+) x=([-\d.]+) z=([-\d.]+) corrections=\d+ endNanos=(\d+) wallMs=(\d+)',cl)
    phases[name]=[];phaseStates[name]={}
    coopWitness[name]=[{'role':role,'mode':mode,'steps':int(steps),'waits':int(waits),'distinctPairedSamples':int(samples),'maxNativeSeparation':float(distance)} for role,mode,steps,waits,samples,distance in re.findall(r'^LOCAL_STAGE732_COOP role=(leader|follower) mode=(survival-walk|survival-sprint) steps=(\d+) waits=(\d+) samples=(\d+) maxNativeSeparation=([\d.]+)$',cl,re.M)]
    trailWitness[name]=[{'mode':mode,'edgeAttempts':int(total),'distinctEdges':int(edges),'distinctTargets':int(targets),'repeatedAttempts':int(repeats)} for mode,total,edges,targets,repeats in re.findall(r'^LOCAL_STAGE735_TRAIL mode=(survival-walk|survival-sprint) edgeAttempts=(\d+) distinctEdges=(\d+) distinctTargets=(\d+) repeatedAttempts=(\d+)$',cl,re.M)]
    final=re.findall(r'^LOCAL_STAGE732_FINAL_DRAIN startMs=(\d+) endMs=(\d+)$',cl,re.M)
    if len(final)==1:
        t0,t1=map(int,final[0]);points=[float(h) for t,h in re.findall(r'P121_SURVIVAL_STATE name='+name+r' .*? atMs=(\d+) health=([-\d.]+)',log) if t0<=int(t)<=t1]
        finalHealth[name]={'samples':len(points),'minHealth':min(points,default=-1),'durationSeconds':(t1-t0)/1000}
    else:finalHealth[name]={'samples':0,'minHealth':-1,'durationSeconds':0}
    for m,b,x,z,startns,t in starts:
        matches=[row for row in ends if row[0]==m and row[1]==b]
        if len(matches)!=1:continue
        _,_,a,seconds,xx,zz,endns,tt=matches[0]
        rows=[]
        for r in re.findall(r'P121_SURVIVAL_STATE name='+name+r' x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) survival=(true|false) flying=(true|false) grounded=(true|false) sprint=(true|false) nearReady=(\d+) nearUsed=(\d+) atMs=(\d+) health=([-\d.]+)',log):
            if int(t)<=int(r[9])<=int(tt):rows.append(r)
        recv=sorted(int(n) for n in re.findall(r'LOCAL_RECEIVED_COORD -?\d+ -?\d+ bytes=\d+ atNanos=(\d+)',cl) if int(startns)<=int(n)<=int(endns))
        windows=[sum(1 for n in recv if w<n<=w+6_000_000_000) for w in range(int(startns),int(endns)-6_000_000_000+1,1_000_000_000)]
        gaps=[b-a for a,b in zip([int(startns)]+recv,recv+[int(endns)])]
        phaseStates[name][m]=[{'x':float(r[0]),'y':float(r[1]),'z':float(r[2]),'atMs':int(r[9])} for r in rows]
        phaseRle=[v for v in rleRows if v['beforeTickMs'] is not None and v['afterTickMs'] is not None and int(t)<=v['beforeTickMs']<=v['afterTickMs']<=int(tt)]
        phases[name].append({'mode':m,'wallStartMs':int(t),'wallEndMs':int(tt),'seconds':float(seconds),'received':int(a)-int(b),'receivedLogCount':len(recv),'receivedPerSecond':(int(a)-int(b))/float(seconds),'rolling6sWindows':len(windows),'rollingBelow1':sum(v<6 for v in windows),'rollingZero':sum(v==0 for v in windows),'maxReceiveGapSeconds':max(gaps,default=0)/1e9,'radialBlocks':math.hypot(float(xx)-float(x),float(zz)-float(z)),'startXZ':[float(x),float(z)],'endXZ':[float(xx),float(zz)],'samples':len(rows),'groundedSamples':sum(r[5]=='true' for r in rows),'sprintSamples':sum(r[6]=='true' for r in rows),'nearReadyMin':min((int(r[7]) for r in rows),default=-1),'nearUsedMin':min((int(r[8]) for r in rows),default=-1),'minHealth':min((float(r[10]) for r in rows),default=-1),'allSurvivalNonflight':bool(rows) and all(r[3:5]==('true','false') for r in rows),
            'resources':resource_window(int(t),int(tt)),'boundedCacheHitMarkers':sum(v['phase']=='hit' for v in phaseRle),'boundedCacheCaptureMarkers':sum(v['phase']=='capture' for v in phaseRle)})
coTravel={}
if len(names)==2:
    a,b=names
    for p in (v['mode'] for v in phases[a] if v['mode'] in phaseStates[b]):
        left=phaseStates[a][p];right=phaseStates[b][p];matched=[];lastRight=-1
        for x in left:
            candidates=[(abs(x['atMs']-z['atMs']),i,z) for i,z in enumerate(right) if i>lastRight]
            if not candidates:continue
            dist,i,z=min(candidates)
            if dist<=1500:matched.append((x,z));lastRight=i
        if len(matched)>=2:
            x0,z0=matched[0];x1,z1=matched[-1]
            u=(x1['x']-x0['x'],x1['z']-x0['z']);v=(z1['x']-z0['x'],z1['z']-z0['z'])
            denom=math.hypot(*u)*math.hypot(*v)
            cosine=(u[0]*v[0]+u[1]*v[1])/denom if denom else None
            coTravel[p]={'matchedNativeSamples':len(matched),
                'matchedSeconds':min(x1['atMs']-x0['atMs'],z1['atMs']-z0['atMs'])/1000,
                'maxHorizontalSeparation':max(math.hypot(x['x']-z['x'],x['z']-z['z']) for x,z in matched),
                'maxVerticalSeparation':max(abs(x['y']-z['y']) for x,z in matched),
                'netDirectionCosine':cosine,'matchedRadialBlocks':[math.hypot(*u),math.hypot(*v)]}
        else:coTravel[p]={'matchedNativeSamples':len(matched),'matchedSeconds':0,'maxHorizontalSeparation':None,'maxVerticalSeparation':None,'netDirectionCosine':None,'matchedRadialBlocks':[]}
identityRows=dict(re.findall(r'P121_LOCAL_IDENTITY name=(\S+) uuid=([0-9a-f-]+)',log))
expectedIdentity={n:str(uuid.UUID(bytes=hashlib.md5(('pnx-offline-name-v1:'+n.lower()).encode()).digest(),version=3)) for n in names}
indexWitness={n:bool(re.search(r'P121_LOCAL_NAME_INDEX name='+re.escape(n)+r' uuid='+re.escape(expectedIdentity[n])+r' matched=true',log)) for n in names}
result={'scope':'Stage739 exact center reuse bounded startup witness, native hosted loopback; controlled cold resume retains same world and seed, no Nexuz or release','cold':COLD,'expectedPort':port,'expectedUdp':media,'restoreProof':restoreProof,'checkpointProof':checkpointProof,'cloudPathMarkerBound':marker.read_text()=='PNXRTP-STAGE695-CLOUD-TEST-v1\n'+str(ROOT)+'\n','localLoopbackOnly':True,'arm':ARM,'seed':seed,'adapterSha':ADAPTER_SHA,'noiseAddonSha':NOISE_SHA,'frozenCoreSha':CORE_SHA,'localFixtureCoreSha':fixture_core_sha,'policyBefore':receipt_sha,'policyAfter':receipt_after,'names':names,'fixtureIdentityRows':identityRows,'expectedFixtureIdentity':expectedIdentity,'fixtureIndexWitness':indexWitness,'dualIdentityWitness':any(int(a)>=len(names) and int(b)>=len(names) and int(c)>=len(names) for a,b,c in re.findall(r'P121_LOCAL_DUAL connected=(\d+) distinct=(\d+) online=(\d+)',log)),'cpus':sorted(server_affinity),'startupSeconds':startup,'spawnSeconds':spawn,'armed':armed,'state':state,'error':error,'serverExit':None if server is None else server.returncode,'clientExit':{n:c.returncode for n,c in clients.items()},'nativeCgroupAttached':'P121_HARD_TARGET_CGROUP_ATTACHED' in log,'raw':raw,'acks':acks,'walFrames':frames,'walError':wal_error,'rawError':raw_error,'rleRows':rleRows,'rleError':rleError,'cacheModes':cacheModes,'cacheModeError':'P121_STAGE705_CACHE_MODE_ERROR' in log,'hiddenCandidateMarkers':any(m in log for m in ('P121_STAGE682_SELECTIVE ','P121_STAGE687_RAW ','P121_STAGE693_POOL ','P121_STAGE683_RANK ')),'cgroupSamples':cgroupSamples,'allResources':resource_window(cgroupSamples[0]['atMs'],cgroupSamples[-1]['atMs']),'phases':phases,'coTravel':coTravel,'cooperativeWitness':coopWitness,'finalDrainHealth':finalHealth,'attemptedTrailWitness':trailWitness,'durableError':any(s in rawLog for s in ('Permanent chunk generation failure','Durable prephysics projected-cell hash mismatch','generation halted','GENERATION_IDENTITY_REFUSED','Durable target persistence failed','Exception while unloading/saving level'))}
(E/'result.json').write_text(json.dumps(result,indent=2))
print('P121_STAGE705_RESULT',json.dumps({k:v for k,v in result.items() if k not in ('raw','acks','rleRows','cgroupSamples')}),flush=True)
