"""Disposable loopback, exact Stage695 combination RLE+header A/B grounded motion. Actor cleanup is unconditional in each arm.
Native auth and raw logger are fixture-only, never an operator kit."""
import hashlib,json,math,os,pathlib,re,shutil,socket,struct,subprocess,sys,time,uuid
ROOT=pathlib.Path(sys.argv[1]).resolve(); ARM=sys.argv[2]; E=pathlib.Path(sys.argv[3]).resolve()
PROBE=pathlib.Path(sys.argv[4]).resolve(); java=shutil.which('java')
assert ARM in ('off','on') and ROOT.is_dir() and E.is_dir()
assert ROOT.name=='paired-'+ARM and ROOT.parent.name=='build698', 'local disposable fixture only'
marker=ROOT/'.pnxterra-stage695-cloud-test'
assert marker.is_file() and not marker.is_symlink() and marker.read_text()=='PNXRTP-STAGE695-CLOUD-TEST-v1\n'+str(ROOT)+'\n'
assert not (ROOT/'start.sh').exists() and not (ROOT/'NEXUZ-root-start.sh').exists()
CG=pathlib.Path(os.environ['PNX_CGROUP'])
assert CG.parent==pathlib.Path('/sys/fs/cgroup') and CG.name.startswith('pnx-r16-')
assert (CG/'memory.max').read_text().strip()=='6442450944'
assert (CG/'memory.swap.max').read_text().strip()=='0' and (CG/'cpu.max').read_text().strip()=='300000 100000'
affinity=sorted(os.sched_getaffinity(0));assert len(affinity)>=3
server_affinity=set(affinity[:3])
env=os.environ.copy()
for key in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS'):env.pop(key,None)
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
    stun-servers: []
    advertise-addresses: ["127.0.0.1"]
""")
(ROOT/'server.properties').write_text(f'server-ip=127.0.0.1\nserver-port={port}\nwhite-list=false\nxbox-auth=false\nlevel-name=world\nforce-resources=false\n')
seed=int(os.environ['PNX_STAGE698_SEED']);assert seed in (999,20261228)
cfg=ROOT/'worlds/world/config.json';j=json.loads(cfg.read_text())
assert set(j['generators'])=={'0','1','2'}
assert j['generators']['0']['preset']['generation-policy']=='immutable-base-v1'
for g in j['generators'].values():g['seed']=seed
cfg.write_text(json.dumps(j,indent=2)+'\n')
(ROOT/'.pnxterra-local-protocol-fixture').write_text('pnxterra-local-protocol-fixture-v1\n'+str(ROOT)+'\n')
assert (ROOT/'.pnxterra-local-protocol-fixture').read_text()=='pnxterra-local-protocol-fixture-v1\n'+str(ROOT)+'\n'
pnx=(ROOT/'pnx.yml').read_text();props=(ROOT/'server.properties').read_text()
assert pnx.count('  ip: 127.0.0.1\n')==1 and props.count('server-ip=127.0.0.1\n')==1
assert all(pnx.count(v)==1 for v in ('    signalingMode: builtin\n','    stun-servers: []\n','    advertise-addresses: ["127.0.0.1"]\n'))
assert not any((ROOT/n).is_symlink() for n in ('pnx.yml','server.properties','.pnxterra-stage695-cloud-test','.pnxterra-local-protocol-fixture'))
JAR=ROOT/'engine/powernukkitx.jar';ADDON=ROOT/'plugins/PNX-Terra-1.0.0.jar'
assert JAR.is_file() and ADDON.is_file()
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
ADAPTER_SHA='6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0'
CORE_SHA='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
assert sha(ADDON)==ADAPTER_SHA and sha(ROOT/'powernukkitx.jar')==CORE_SHA
fixture_core_sha=sha(JAR)
assert not (ROOT/'.fixture-write-inventory').exists() and not (ROOT/'.begin-native-motion').exists()
subprocess.run([java,'-Xmx384m','-XX:ActiveProcessorCount=2','-cp',f'{JAR}:{ADDON}','org.powernukkitx.terra.crosschunk.identity.PrepareNewImmutableWorld','new-world-immutable-base-v1',str(ROOT),'config'],cwd=ROOT,env=env,check=True)
policy=list((ROOT/'plugins/PNX-Terra/journal').glob('*.wal.generation-policy'))
assert len(policy)==1 and policy[0].is_file() and not policy[0].is_symlink(),policy
receipt_sha=sha(policy[0])
native=['bash','-ec','printf "%s\\n" "$$" | sudo tee "$1/cgroup.procs" >/dev/null; test "$(cat /proc/$$/cgroup)" = "0::/${1##*/}"; echo P121_HARD_TARGET_CGROUP_ATTACHED; shift; exec "$@"','pnx-cgroup',str(CG)]
server=None;clients={};spawn={};armed=False;startup=None;error=None;state='STARTUP_TIMEOUT'
timeline={}
def now_ms():return time.time_ns()//1_000_000
settings=(ROOT.parent/'stage704-profile.jfc').resolve()
assert settings.is_file() and not settings.is_symlink()
profile_flags=[] if ARM=='off' else ['-XX:FlightRecorderOptions=stackdepth=128',
 '-XX:StartFlightRecording=name=stage704,settings='+str(settings)+',disk=true,dumponexit=false,maxsize=512m']
assert not (E/'server.jfr').exists()
profileDump={'attempted':False,'verified':False,'reason':'unprofiled-control' if ARM=='off' else 'native-client-motion-not-complete'}
def dump_profile_live():
    # The native Pnx main process explicitly Runtime.halt()s after shutdown.
    # Do not rely on VM exit hooks. The Popen PID is OUR bash-exec'd Java,
    # never discovered by process search or attached to another user's server.
    assert ARM=='on' and server is not None and server.poll() is None
    proc=pathlib.Path('/proc')/str(server.pid)
    executable=pathlib.Path(java).resolve()
    assert (proc/'exe').samefile(executable)
    assert (proc/'cgroup').read_text().strip()=='0::/'+CG.name
    jcmd=executable.with_name('jcmd');jfr=executable.with_name('jfr')
    assert jcmd.is_file() and jfr.is_file()
    tmp=E/'server-before-stop.jfr';out=E/'server.jfr'
    assert not tmp.exists() and not tmp.is_symlink() and not out.exists() and not out.is_symlink()
    timeline['profileDumpBeginMs']=now_ms()
    profileDump.update(attempted=True,reason='profiled-native-motion-complete')
    try:
        dumped=subprocess.run([str(jcmd),str(server.pid),'JFR.dump','name=stage704','filename='+str(tmp)],
            cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=60)
        (E/'jfr-live-dump.log').write_text(dumped.stdout)
        assert dumped.returncode==0 and server.poll() is None and tmp.is_file() and not tmp.is_symlink()
        assert 0<tmp.stat().st_size<=600*1024*1024
        checked=subprocess.run([str(jfr),'summary',str(tmp)],cwd=ROOT,env=env,
            stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=60)
        (E/'jfr-live-summary.txt').write_text(checked.stdout)
        assert checked.returncode==0 and server.poll() is None
        forbidden={'jdk.InitialEnvironmentVariable','jdk.InitialSystemProperty','jdk.InitialSecurityProperty',
            'jdk.SystemProcess','jdk.JVMInformation','jdk.ProcessStart','jdk.FileRead','jdk.FileWrite','jdk.SocketRead','jdk.SocketWrite'}
        counts={}
        for line in checked.stdout.splitlines():
            fields=line.split()
            if len(fields)>=2 and fields[0].startswith('jdk.') and fields[1].isdigit():
                counts[fields[0]]=int(fields[1])
        assert counts.get('jdk.ExecutionSample',0)>0 and counts.get('jdk.ObjectAllocationSample',0)>0
        assert not any(counts.get(k,0) for k in forbidden),'unexpected private-context JFR event'
        tmp.replace(out)
        profileDump.update(verified=True,reason='live-before-native-stop',recordingBytes=out.stat().st_size,
            recordingSHA256=sha(out),executionSamples=counts['jdk.ExecutionSample'],
            allocationSamples=counts['jdk.ObjectAllocationSample'])
        timeline['profileDumpCompleteMs']=now_ms()
    except Exception as exc:
        profileDump.update(verified=False,reason=type(exc).__name__+': '+str(exc))
        # Never retain an unchecked recording, including a partial dump.
        for f in (tmp,out):
            if f.exists() or f.is_symlink():f.unlink()
        timeline['profileDumpFailedMs']=now_ms()


names=['R16FixtureA','R16FixtureB'] if os.getenv('PNX_STAGE698_DUAL')=='true' else ['R16FixtureA']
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
def sample_ready(name):
    rows=text(ROOT/('.native-ground-'+name)).splitlines()
    if not rows:return False
    h=rows[0].split()
    if len(h)!=7 or h[-3:]!=['true','false','true']:return False
    x,y,z=map(float,h[:3]);cx,cz=math.floor(x),math.floor(z)
    return any(len(t)==4 and int(t[0])==cx and int(t[2])==cz and abs(int(t[1])-y)<=0.35 for t in (l.split() for l in rows[1:]))
try:
    with (E/'server.log').open('wb') as log:
        began=time.monotonic();timeline['serverBeginMs']=now_ms()
        server=subprocess.Popen(native+[java,*profile_flags,'-Xms512m','-Xmx2560m','-XX:+UseG1GC','-XX:ActiveProcessorCount=3','-Djava.awt.headless=true',
            '-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.stable.hotPair=true','-Dpnxterra.stable.hotPairTrace=true',
            '-Dpnxterra.nearHoleFocus=true','-Dpnxterra.nearHoleTrace=true','-Dpnxterra.nexuz.fullInline=true','-Dpnxterra.nexuz.entityTrace=true',
            '-Dpnxterra.detachedRleCache=true','-Dpnxterra.detachedRleCache.shadow=false',
            '-Dpnxterra.readback.stage689.headerReuse=true','-Dpnxterra.stage696.closeScheduled=true','-Dpnxterra.nexuz.actorLifecycleTrace=false',
            '-Dpnxterra.fixture.computeWorkers=2','-jar',str(JAR),'--disable-ansi'],
            cwd=ROOT,env=env,stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT,preexec_fn=lambda:os.sched_setaffinity(0,server_affinity))
        while server.poll() is None and time.monotonic()-began<180:
            sample_cgroup();s=text(E/'server.log')
            if 'Done (' in s and 'Opening server on' in s:startup=round(time.monotonic()-began,3);break
            time.sleep(.5)
        if startup is None:raise RuntimeError('native server did not start')
        timeline['serverStartupMs']=now_ms()
        begin=time.monotonic();timeline['clientBeginMs']=now_ms();state='CLIENT_REFUSED_OR_TIMEOUT'
        for name in names:
            f=(E/(name+'.log')).open('wb')
            try:clients[name]=subprocess.Popen([java,'-XX:ActiveProcessorCount=2','-Xmx512m','-Dpnx.fixture.coTravel=true','-cp',f'{PROBE}:{JAR}','NativeTerraOfflineSpawnProbe',str(ROOT),str(port),name],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT)
            finally:f.close()
        joint=None
        while server.poll() is None and time.monotonic()-begin<780:
            sample_cgroup();logs={n:text(E/(n+'.log')) for n in names}
            for n in names:
                if n not in spawn and 'LOCAL_TERRA_SPAWN_PACKET_PASS' in logs[n]:
                    spawn[n]=round(time.monotonic()-begin,3);print('P121_STAGE698_SPAWN',ARM,n,spawn[n],flush=True)
            if len(spawn)==len(names) and joint is None:
                joint=time.monotonic();timeline['jointSpawnMs']=now_ms()
                # Enable ONLY read-only route sampling, not seed inventory or teleport/modes.
                (ROOT/'.stage698-ground').write_text('read-only real native route samples\n')
            if joint is not None and not armed and time.monotonic()-joint>=2 and all(sample_ready(n) for n in names):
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
            if ARM=='on' and state=='CLIENT_MOTION_COMPLETE' and not error:
                try:dump_profile_live()
                except Exception as exc:profileDump.update(attempted=True,verified=False,reason=type(exc).__name__+': '+str(exc))
            try:timeline['stopRequestedMs']=now_ms();server.stdin.write(b'stop\n');server.stdin.flush();server.wait(timeout=180)
            except Exception as exc:
                error=error or 'native graceful stop: '+str(exc)
                if server.poll() is None:server.kill();server.wait(timeout=10)
timeline['serverExitMs']=now_ms()
if profileDump['verified']:
    retained=E/'server.jfr'
    assert retained.is_file() and sha(retained)==profileDump['recordingSHA256'] and retained.stat().st_size==profileDump['recordingBytes']
sample_cgroup()
assert sha(ADDON)==ADAPTER_SHA and sha(JAR)==fixture_core_sha and sha(ROOT/'powernukkitx.jar')==CORE_SHA
receipt_after=sha(policy[0])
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
cacheModes=re.findall(r'P121_STAGE698_CACHE_MODE enabled=(true|false) shadow=(true|false) header=(true|false)',log)
phases={};phaseStates={}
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
        phaseStates[name][m]=[{'x':float(r[0]),'z':float(r[2]),'atMs':int(r[9])} for r in rows]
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
                'netDirectionCosine':cosine,'matchedRadialBlocks':[math.hypot(*u),math.hypot(*v)]}
        else:coTravel[p]={'matchedNativeSamples':len(matched),'matchedSeconds':0,'maxHorizontalSeparation':None,'netDirectionCosine':None,'matchedRadialBlocks':[]}
identityRows=dict(re.findall(r'P121_LOCAL_IDENTITY name=(\S+) uuid=([0-9a-f-]+)',log))
expectedIdentity={n:str(uuid.UUID(bytes=hashlib.md5(('pnx-offline-name-v1:'+n.lower()).encode()).digest(),version=3)) for n in names}
indexWitness={n:bool(re.search(r'P121_LOCAL_NAME_INDEX name='+re.escape(n)+r' uuid='+re.escape(expectedIdentity[n])+r' matched=true',log)) for n in names}
def coords(pattern):
    return sorted({f'{x},{z}' for x,z in re.findall(pattern,rawLog)})
coordPattern=r'ChunkPos\[x=(-?\d+), z=(-?\d+)\]'
closeEvents={'scheduled':coords(r'P121_STAGE696_SCHEDULED_CLOSE_OWNER chunk='+coordPattern),
 'callbackPersisted':coords(r'Cross-chunk target persisted chunk='+coordPattern),
 'shutdownFallback':coords(r'Prepared target durably persisted during shutdown chunk='+coordPattern)}
ownerRows=re.findall(r'P121_STAGE704_OWNER tid=(\d+) primary=(true|false) levelThread=(true|false) closeFlag=(true|false)',log)
assert len(names)==2, 'Stage704 requires real co-travel fixture'
result={'profileDump':profileDump,'closeEvents':closeEvents,'profileEnabled':ARM=='on','timeline':timeline,'ownerRows':ownerRows,'profileSettingsSHA':sha(settings),'profileFlags':profile_flags,'scope':'Stage703 combined profiled/control actual native hosted loopback synthetic client, not Nexuz, phone rendering or release','cloudPathMarkerBound':marker.read_text()=='PNXRTP-STAGE695-CLOUD-TEST-v1\n'+str(ROOT)+'\n','localLoopbackOnly':True,'arm':ARM,'seed':seed,'adapterSha':ADAPTER_SHA,'frozenCoreSha':CORE_SHA,'localFixtureCoreSha':fixture_core_sha,'policyBefore':receipt_sha,'policyAfter':receipt_after,'names':names,'fixtureIdentityRows':identityRows,'expectedFixtureIdentity':expectedIdentity,'fixtureIndexWitness':indexWitness,'dualIdentityWitness':any(int(a)>=len(names) and int(b)>=len(names) and int(c)>=len(names) for a,b,c in re.findall(r'P121_LOCAL_DUAL connected=(\d+) distinct=(\d+) online=(\d+)',log)),'cpus':sorted(server_affinity),'startupSeconds':startup,'spawnSeconds':spawn,'armed':armed,'state':state,'error':error,'serverExit':None if server is None else server.returncode,'clientExit':{n:c.returncode for n,c in clients.items()},'nativeCgroupAttached':'P121_HARD_TARGET_CGROUP_ATTACHED' in log,'raw':raw,'acks':acks,'walFrames':frames,'walError':wal_error,'rawError':raw_error,'rleRows':rleRows,'rleError':rleError,'cacheModes':cacheModes,'cacheModeError':'P121_STAGE698_CACHE_MODE_ERROR' in log,'hiddenCandidateMarkers':any(m in log for m in ('P121_STAGE682_SELECTIVE ','P121_STAGE687_RAW ','P121_STAGE693_POOL ','P121_STAGE683_RANK ')),'cgroupSamples':cgroupSamples,'allResources':resource_window(cgroupSamples[0]['atMs'],cgroupSamples[-1]['atMs']),'phases':phases,'coTravel':coTravel,'durableError':any(s in rawLog for s in ('Permanent chunk generation failure','Durable prephysics projected-cell hash mismatch','generation halted','GENERATION_IDENTITY_REFUSED','Durable target persistence failed','Exception while unloading/saving level'))}
(E/'result.json').write_text(json.dumps(result,indent=2))
print('P121_STAGE704_RESULT',json.dumps({k:v for k,v in result.items() if k not in ('raw','acks','rleRows','cgroupSamples')}),flush=True)
