"""Disposable loopback, exact Stage703 stationary native receipt, diagnostic OFF/ON only.
Native auth and raw logger are fixture-only, never an operator kit."""
import hashlib,json,math,os,pathlib,re,shutil,socket,struct,subprocess,sys,time,uuid
ROOT=pathlib.Path(sys.argv[1]).resolve(); ARM=sys.argv[2]; E=pathlib.Path(sys.argv[3]).resolve()
PROBE=pathlib.Path(sys.argv[4]).resolve(); java=shutil.which('java')
assert ARM in ('off','on') and ROOT.is_dir() and E.is_dir()
assert ROOT.name=='paired-'+ARM and ROOT.parent.name=='build730', 'local disposable fixture only'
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
seed=int(os.environ['PNX_STAGE730_SEED']);assert seed in (999,20261228)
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
names=['R16FixtureA']; assert not os.getenv('PNX_STAGE698_DUAL')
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
try:
    with (E/'server.log').open('wb') as log:
        began=time.monotonic()
        server=subprocess.Popen(native+[java,'-Xms512m','-Xmx2560m','-XX:+UseG1GC','-XX:ActiveProcessorCount=3','-Djava.awt.headless=true',
            '-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.stable.hotPair=true','-Dpnxterra.stable.hotPairTrace=true',
            '-Dpnxterra.nearHoleFocus=true','-Dpnxterra.nearHoleTrace=true','-Dpnxterra.nexuz.fullInline=true','-Dpnxterra.nexuz.entityTrace=true',
            '-Dpnxterra.detachedRleCache=false','-Dpnxterra.detachedRleCache.shadow=false',
            '-Dpnxterra.readback.stage689.headerReuse=false','-Dpnxterra.nexuz.actorLifecycleTrace=false',
            '-Dpnxterra.stage696.closeScheduled=false','-Dpnxterra.stage730.delivery='+str(ARM=='on').lower(),
            '-Dpnxterra.fixture.computeWorkers=2','-jar',str(JAR),'--disable-ansi'],
            cwd=ROOT,env=env,stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT,preexec_fn=lambda:os.sched_setaffinity(0,server_affinity))
        while server.poll() is None and time.monotonic()-began<180:
            sample_cgroup();s=text(E/'server.log')
            if 'Done (' in s and 'Opening server on' in s:startup=round(time.monotonic()-began,3);break
            time.sleep(.5)
        if startup is None:raise RuntimeError('native server did not start')
        begin=time.monotonic();state='CLIENT_REFUSED_OR_TIMEOUT';name=names[0]
        with (E/(name+'.log')).open('wb') as f:
            clients[name]=subprocess.Popen([java,'-XX:ActiveProcessorCount=2','-Xmx512m',
                '-Dpnx.fixture.stage730ReceiptOnly=true','-Dpnxterra.stage730.client=true','-cp',f'{PROBE}:{JAR}',
                'NativeTerraOfflineSpawnProbe',str(ROOT),str(port),name],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT)
        while server.poll() is None and time.monotonic()-begin<780:
            sample_cgroup();cl=text(E/(name+'.log'))
            if name not in spawn and 'LOCAL_TERRA_SPAWN_PACKET_PASS' in cl:spawn[name]=round(time.monotonic()-begin,3)
            if clients[name].poll() is not None:
                state='NATIVE_DECODE_COMPLETE' if clients[name].returncode==0 and 'LOCAL_STAGE730_NATIVE_RECEIPT_PASS' in cl else 'CLIENT_FAILED'
                break
            if 'Permanent chunk generation failure' in text(E/'server.log'):state='PERMANENT_GENERATION_FAILURE';break
            time.sleep(.5)
except Exception as exc:error=type(exc).__name__+': '+str(exc)
finally:
    for c in clients.values():
        if c.poll() is None:c.terminate()
    for c in clients.values():
        try:c.wait(timeout=10)
        except subprocess.TimeoutExpired:c.kill();c.wait(timeout=10)
    if server is not None and server.poll() is None:
        try:server.stdin.write(b'stop\n');server.stdin.flush();server.wait(timeout=180)
        except Exception as exc:
            error=error or 'native graceful stop: '+str(exc)
            if server.poll() is None:server.kill();server.wait(timeout=10)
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
cl=text(E/(name+'.log')) if 'name' in locals() else ''
proof={'scope':'actual local NetherNet stationary receipt-only fixture; no motion/mobile/release','arm':ARM,'seed':seed,'adapterSha':ADAPTER_SHA,'frozenCoreSha':CORE_SHA,'localFixtureCoreSha':fixture_core_sha,'policyBefore':receipt_sha,'policyAfter':receipt_after,'startupSeconds':startup,'spawnSeconds':spawn,'state':state,'error':error,'serverExit':None if server is None else server.returncode,'clientExit':{n:c.returncode for n,c in clients.items()},'nativeCgroupAttached':'P121_HARD_TARGET_CGROUP_ATTACHED' in log,'raw':raw,'acks':acks,'walFrames':frames,'walError':wal_error,'rawError':raw_error,'nativeClientTransport':all(m in cl for m in ('NETHERNET_HTTP_ADVERTISEMENT','NETHERNET_NETWORK_SETTINGS_PASS','LOCAL_START_GAME','LOCAL_STAGE730_NATIVE_RECEIPT_PASS')),'cgroupSamples':cgroupSamples,'durableError':any(s in rawLog for s in ('Permanent chunk generation failure','Durable prephysics projected-cell hash mismatch','generation halted','GENERATION_IDENTITY_REFUSED','Durable target persistence failed','Exception while unloading/saving level'))}
(E/'driver.json').write_text(json.dumps(proof,indent=2)+'\n')
print('P121_STAGE730_DRIVER',json.dumps({k:v for k,v in proof.items() if k not in ('cgroupSamples','raw','acks')},sort_keys=True),flush=True)
