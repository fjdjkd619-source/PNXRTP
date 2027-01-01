"""Disposable loopback, exact Stage680 production-shaped A/B FIFO queue experiment.
Native auth and raw logger are fixture-only, never an operator kit."""
import hashlib,json,math,os,pathlib,re,shutil,socket,struct,subprocess,sys,time,uuid
ROOT=pathlib.Path(sys.argv[1]).resolve(); ARM=sys.argv[2]; E=pathlib.Path(sys.argv[3]).resolve()
PROBE=pathlib.Path(sys.argv[4]).resolve(); java=shutil.which('java')
assert ARM in ('off','on') and ROOT.is_dir() and E.is_dir()
assert ROOT.name=='paired-'+ARM and ROOT.parent.name=='build693', 'local disposable fixture only'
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
assert all(g['seed']==999 for g in json.loads((ROOT/'worlds/world/config.json').read_text())['generators'].values())
(ROOT/'.pnxterra-local-protocol-fixture').write_text('pnxterra-local-protocol-fixture-v1\n'+str(ROOT)+'\n')
assert (ROOT/'.pnxterra-local-protocol-fixture').read_text()=='pnxterra-local-protocol-fixture-v1\n'+str(ROOT)+'\n'
assert '  ip: 127.0.0.1\n' in (ROOT/'pnx.yml').read_text() and 'server-ip=127.0.0.1\n' in (ROOT/'server.properties').read_text()
JAR=ROOT/'engine/powernukkitx.jar';ADDON=ROOT/'plugins/PNX-Terra-1.0.0.jar'
assert JAR.is_file() and ADDON.is_file()
subprocess.run([java,'-Xmx384m','-XX:ActiveProcessorCount=2','-cp',f'{JAR}:{ADDON}','org.powernukkitx.terra.crosschunk.identity.PrepareNewImmutableWorld','new-world-immutable-base-v1',str(ROOT),'config'],cwd=ROOT,env=env,check=True)
native=['bash','-ec','printf "%s\\n" "$$" | sudo tee "$1/cgroup.procs" >/dev/null; test "$(cat /proc/$$/cgroup)" = "0::/${1##*/}"; echo P121_HARD_TARGET_CGROUP_ATTACHED; shift; exec "$@"','pnx-cgroup',str(CG)]
server=None;clients={};spawn={};armed=False;startup=None;error=None;state='STARTUP_TIMEOUT'
names=['R16FixtureA','R16FixtureB'] if os.getenv('PNX_STAGE693_DUAL')=='true' else ['R16FixtureA']
# Exact Stage378 identity mapping is confined to this local fixture jar; never an operator core.
def text(path):return path.read_text(errors='replace') if path.exists() else ''
def sample_ready(name):
    rows=text(ROOT/('.native-ground-'+name)).splitlines()
    if not rows:return False
    h=rows[0].split()
    if len(h)!=7 or h[-3:]!=['true','false','true']:return False
    x,y,z=map(float,h[:3]);cx,cz=math.floor(x),math.floor(z)
    return any(len(t)==4 and int(t[0])==cx and int(t[2])==cz and abs(int(t[1])-y)<=0.35 for t in (l.split() for l in rows[1:]))
try:
    with (E/'server.log').open('wb') as log:
        began=time.monotonic()
        server=subprocess.Popen(native+[java,'-Xms512m','-Xmx2560m','-XX:+UseG1GC','-XX:ActiveProcessorCount=3','-Djava.awt.headless=true',
            '-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.stable.hotPair=true','-Dpnxterra.stable.hotPairTrace=true',
            '-Dpnxterra.nearHoleFocus=true','-Dpnxterra.nearHoleTrace=true','-Dpnxterra.nexuz.fullInline=true','-Dpnxterra.nexuz.entityTrace=true',
            '-Dpnxterra.stage693.fifo='+str(ARM=='on').lower(),'-Dpnxterra.stage693.trace=true',
            '-Dpnxterra.fixture.computeWorkers=2','-jar',str(JAR),'--disable-ansi'],
            cwd=ROOT,env=env,stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT,preexec_fn=lambda:os.sched_setaffinity(0,server_affinity))
        while server.poll() is None and time.monotonic()-began<180:
            s=text(E/'server.log')
            if 'Done (' in s and 'Opening server on' in s:startup=round(time.monotonic()-began,3);break
            time.sleep(.5)
        if startup is None:raise RuntimeError('native server did not start')
        begin=time.monotonic();state='CLIENT_REFUSED_OR_TIMEOUT'
        for name in names:
            f=(E/(name+'.log')).open('wb')
            try:clients[name]=subprocess.Popen([java,'-XX:ActiveProcessorCount=2','-Xmx512m','-Dpnx.fixture.coTravel=true','-cp',f'{PROBE}:{JAR}','NativeTerraOfflineSpawnProbe',str(ROOT),str(port),name],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT)
            finally:f.close()
        joint=None
        while server.poll() is None and time.monotonic()-begin<780:
            logs={n:text(E/(n+'.log')) for n in names}
            for n in names:
                if n not in spawn and 'LOCAL_TERRA_SPAWN_PACKET_PASS' in logs[n]:
                    spawn[n]=round(time.monotonic()-begin,3);print('P121_STAGE693_SPAWN',ARM,n,spawn[n],flush=True)
            if len(spawn)==len(names) and joint is None:
                joint=time.monotonic()
                # Enable ONLY read-only route sampling, not seed inventory or teleport/modes.
                (ROOT/'.stage693-ground').write_text('read-only real native route samples\n')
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
            try:server.stdin.write(b'stop\n');server.stdin.flush();server.wait(timeout=180)
            except Exception as exc:
                error=error or 'native graceful stop: '+str(exc)
                if server.poll() is None:server.kill();server.wait(timeout=10)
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
queueRows=[dict(re.findall(r'(\w+)=([^\s]+)',l)) for l in log.splitlines() if 'P121_STAGE693_ENTRY ' in l]
queueSummary=[dict(re.findall(r'(\w+)=([^\s]+)',l)) for l in log.splitlines() if 'P121_STAGE693_SUMMARY ' in l]
poolModes=re.findall(r'P121_STAGE693_POOL fifo=(true|false)',log)
closeRows=[dict(re.findall(r'(\w+)=([^\s]+)',l)) for l in log.splitlines() if 'P121_STAGE693_CLOSE ' in l]
phases={}
for name in names:
    cl=text(E/(name+'.log'))
    starts=re.findall(r'LOCAL_MOTION_PHASE_START mode=(\S+) coords=(\d+) x=([-\d.]+) z=([-\d.]+) startNanos=(\d+) wallMs=(\d+)',cl)
    ends=re.findall(r'LOCAL_MOTION_PHASE_END mode=(\S+) before=(\d+) after=(\d+) seconds=([\d.]+) x=([-\d.]+) z=([-\d.]+) corrections=\d+ endNanos=(\d+) wallMs=(\d+)',cl)
    phases[name]=[]
    for m,b,x,z,startns,t in starts:
        matches=[row for row in ends if row[0]==m and row[1]==b]
        if len(matches)!=1:continue
        _,_,a,seconds,xx,zz,endns,tt=matches[0]
        rows=[]
        for r in re.findall(r'P121_SURVIVAL_STATE name='+name+r' x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) survival=(true|false) flying=(true|false) grounded=(true|false) sprint=(true|false) nearReady=(\d+) nearUsed=(\d+) atMs=(\d+) health=([-\d.]+)',log):
            if int(t)<=int(r[9])<=int(tt):rows.append(r)
        recv=[int(n) for n in re.findall(r'LOCAL_RECEIVED_COORD -?\d+ -?\d+ bytes=\d+ atNanos=(\d+)',cl) if int(startns)<=int(n)<=int(endns)]
        windows=[sum(1 for n in recv if w<n<=w+6_000_000_000) for w in range(int(startns),int(endns)-6_000_000_000+1,1_000_000_000)]
        gaps=[b-a for a,b in zip([int(startns)]+recv,recv+[int(endns)])]
        phases[name].append({'mode':m,'wallStartMs':int(t),'wallEndMs':int(tt),'seconds':float(seconds),'received':int(a)-int(b),'receivedPerSecond':(int(a)-int(b))/float(seconds),'rolling6sWindows':len(windows),'rollingBelow1':sum(v<6 for v in windows),'rollingZero':sum(v==0 for v in windows),'maxReceiveGapSeconds':max(gaps,default=0)/1e9,'radialBlocks':math.hypot(float(xx)-float(x),float(zz)-float(z)),'samples':len(rows),'sprintSamples':sum(r[6]=='true' for r in rows),'nearReadyMin':min((int(r[7]) for r in rows),default=-1),'nearUsedMin':min((int(r[8]) for r in rows),default=-1),'minHealth':min((float(r[10]) for r in rows),default=-1),'allSurvivalNonflight':bool(rows) and all(r[3:5]==('true','false') for r in rows)})
identityRows=dict(re.findall(r'P121_LOCAL_IDENTITY name=(\S+) uuid=([0-9a-f-]+)',log))
expectedIdentity={n:str(uuid.UUID(bytes=hashlib.md5(('pnx-offline-name-v1:'+n.lower()).encode()).digest(),version=3)) for n in names}
indexWitness={n:bool(re.search(r'P121_LOCAL_NAME_INDEX name='+re.escape(n)+r' uuid='+re.escape(expectedIdentity[n])+r' matched=true',log)) for n in names}
result={'scope':'actual native hosted loopback synthetic client, not Nexuz, phone rendering or release','arm':ARM,'names':names,'fixtureIdentityRows':identityRows,'expectedFixtureIdentity':expectedIdentity,'fixtureIndexWitness':indexWitness,'dualIdentityWitness':any(int(a)>=len(names) and int(b)>=len(names) and int(c)>=len(names) for a,b,c in re.findall(r'P121_LOCAL_DUAL connected=(\d+) distinct=(\d+) online=(\d+)',log)),'cpus':sorted(server_affinity),'startupSeconds':startup,'spawnSeconds':spawn,'armed':armed,'state':state,'error':error,'serverExit':None if server is None else server.returncode,'clientExit':{n:c.returncode for n,c in clients.items()},'nativeCgroupAttached':'P121_HARD_TARGET_CGROUP_ATTACHED' in log,'raw':raw,'acks':acks,'walFrames':frames,'walError':wal_error,'rawError':raw_error,'queueRows':queueRows,'queueSummary':queueSummary,'poolModes':poolModes,'closeRows':closeRows,'phases':phases,'durableError':any(s in log for s in ('Permanent chunk generation failure','Durable prephysics projected-cell hash mismatch','generation halted','GENERATION_IDENTITY_REFUSED','Durable target persistence failed','Exception while unloading/saving level'))}
(E/'result.json').write_text(json.dumps(result,indent=2))
print('P121_STAGE693_RESULT',json.dumps({k:v for k,v in result.items() if k not in ('raw','acks','queueRows','queueSummary')}),flush=True)
