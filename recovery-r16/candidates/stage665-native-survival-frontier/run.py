import os,pathlib,time,subprocess,json,socket,re,resource
p=pathlib.Path(__file__).resolve().parent
cg=pathlib.Path(os.environ['PNX_CGROUP'])
assert cg.parent==pathlib.Path('/sys/fs/cgroup') and cg.name.startswith('pnx-r16-')
assert (cg/'memory.max').read_text().strip()=='6442450944'
assert (cg/'memory.swap.max').read_text().strip()=='0'
assert (cg/'cpu.max').read_text().strip()=='300000 100000'
# Same PID from bash to exec Java. Move only the real server process, not
# the protocol clients or any hosted runner process.
def native_prefix():
 return ['bash','-ec','printf "%s\\n" "$$" | sudo tee "$1/cgroup.procs" >/dev/null; test "$(cat /proc/$$/cgroup)" = "0::/${1##*/}"; echo P121_HARD_TARGET_CGROUP_ATTACHED; shift; exec "$@"','pnx-cgroup',str(cg)]
root=p/'payload';java=p.parent/'jdk25/bin/java';jar=root/'engine/powernukkitx.jar';addon=root/'plugins/PNX-Terra-1.0.0.jar';env=os.environ.copy()
for k in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS'):env.pop(k,None)
with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as tcp:
 tcp.bind(('127.0.0.1',0));port=tcp.getsockname()[1]
with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as udp:
 udp.bind(('127.0.0.1',0));media=udp.getsockname()[1]
task_queue=int(os.environ['PNX_TASK_QUEUE']);assert task_queue==-1
auto_tick_limit=os.environ['PNX_AUTO_TICK_LIMIT'];assert auto_tick_limit=='default'
journal_fair=os.environ['PNX_JOURNAL_FAIR'];assert journal_fair=='false'
persist_combined=os.environ['PNX_PERSIST_COMBINED'];assert persist_combined in ('true','false')
cow_stat=os.environ['PNX_COW_STAT'];assert cow_stat in ('true','false')
selected_page=os.environ['PNX_SELECTED_PAGE_ASCII'];assert selected_page in ('true','false')
assert persist_combined==cow_stat==selected_page, 'Stage649 all three flags must be equal (control off/off/off or candidate on/on/on)'
auto_tick_line='' if auto_tick_limit=='default' else '  autoTickRateLimit: 4\n'
(root/'pnx.yml').write_text(f'settings:\n  ip: 127.0.0.1\n  port: {port}\n  defaultLevelName: world\n  language: eng\n  allowList: false\n  xboxAuth: false\n  maxPlayers: 2\nplayer-settings:\n  spawnRadius: 2\ngameplay-settings:\n  viewDistance: 6\n  forceResources: false\nlevel-settings:\n  levelThread: false\n{auto_tick_line}chunk-settings:\n  tickRadius: 4\n  generationQueueSize: {task_queue}\nnetwork-settings:\n  enableQuery: false\n  nethernet:\n    signalingMode: builtin\n    signalingPort: {port}\n    udpPort: {media}\n    stun-servers: []\n    advertise-addresses: ["127.0.0.1"]\n')
(root/'server.properties').write_text(f'server-ip=127.0.0.1\nserver-port={port}\nwhite-list=false\nxbox-auth=false\nlevel-name=world\nforce-resources=false\n')
config=root/'worlds/world/config.json'
world=json.loads(config.read_text())
assert set(world['generators'])=={'0','1','2'}
seed=int(os.environ['PNX_SEED'])
for gen in world['generators'].values():gen['seed']=seed
config.write_text(json.dumps(world,indent=2)+'\n')
(root/'.pnxterra-local-protocol-fixture').write_text('pnxterra-local-protocol-fixture-v1\n'+str(root)+'\n')
subprocess.run([str(java),'-Xmx384m','-XX:ActiveProcessorCount=2','-cp',f'{jar}:{addon}','org.powernukkitx.terra.crosschunk.identity.PrepareNewImmutableWorld','new-world-immutable-base-v1',str(root),str(seed)],cwd=root,check=True)
affinity=sorted(os.sched_getaffinity(0));assert len(affinity)>=3, 'hosted runner lacks 3 CPUs'; server_affinity=set(affinity[:3]);print('P121_FIXTURE_CPU_AFFINITY',sorted(server_affinity),flush=True)
serverlog=p/'server.log';started=time.monotonic();server=None;clients={};files={};spawn={};samples={};teleports={};lastGroundMarker={};startup=None;state='STARTUP_TIMEOUT';armed=False;error=None;motionLogStart=None;motionLogEnd=None
names=['R16FixtureA','R16FixtureB'] if os.environ['PNX_DUAL']=='true' else ['R16FixtureA']
# Native spawn diagnosis, not a bypass: dead players never arm. Keep failed
# motion red and preserve the original fresh/cold and inventory gates.
armDiagnostic={'initialNative':{},'lastNative':{},'deadBeforeMotion':{},'groundWaitChecks':0}
def native_arm_sample(content,name):
 rows=re.findall(r'P121_SURVIVAL_STATE name='+name+r' x=([-0-9.]+) y=([-0-9.]+) z=([-0-9.]+) survival=(true|false) flying=(true|false) grounded=(true|false) sprint=(true|false) nearReady=(\d+) nearUsed=(\d+) atMs=(\d+) health=([-0-9.]+)',content)
 def convert(r):
  x,y,z,survival,flying,grounded,sprint,rdy,used,ms,health=r
  return {'x':float(x),'y':float(y),'z':float(z),'survival':survival=='true','flying':flying=='true','grounded':grounded=='true','sprint':sprint=='true','nearReady':int(rdy),'nearUsed':int(used),'atMs':int(ms),'health':float(health)}
 if rows:
  armDiagnostic['initialNative'].setdefault(name,convert(rows[0]))
  armDiagnostic['lastNative'][name]=convert(rows[-1])
 return armDiagnostic['lastNative'].get(name)
def ground_spawn_ready(name):
 import math
 path=root/('.native-ground-'+name)
 if not path.is_file():return False
 rows=path.read_text().splitlines()
 if not rows:return False
 h=rows[0].split()
 if len(h)!=7 or h[-3:]!=['true','false','true']:return False
 x,y,z=map(float,h[:3]);cx,cz=math.floor(x),math.floor(z)
 return any(len(t)==4 and int(t[0])==cx and int(t[2])==cz and abs(int(t[1])-y)<=0.35 for t in (line.split() for line in rows[1:]))
def cmd(*lines):
 for line in lines:server.stdin.write((line+'\n').encode())
 server.stdin.flush()
def read(name):return (p/(name+'.log')).read_text(errors='replace')
with serverlog.open('wb') as l:
 server=subprocess.Popen(native_prefix()+[str(java),'-XX:ActiveProcessorCount=3','-Xms512m','-Xmx'+os.environ['PNX_HEAP']+'m','-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.fixture.computeWorkers='+os.environ['PNX_COMPUTE'],'-Dpnxterra.rle.base=true','-Dpnxterra.stable.memo=true','-Dpnxterra.fixture.journalFair='+journal_fair,'-Dpnxterra.fixture.combinedPersistPreflight='+persist_combined,'-Dpnxterra.fixture.combinedPersistPreflightTrace=true','-Dpnxterra.fixture.cowObjectStat='+cow_stat,'-Dpnxterra.fixture.cowObjectStatTrace=true','-Dpnxterra.fixture.selectedPageAscii='+selected_page,'-Dpnxterra.fixture.selectedPageAsciiTrace=true','-Dpnxterra.fixture.journalFairTrace=true','-Dpnxterra.stable.memo.shadow='+str(os.getenv('PNX_MEMO')=='shadow').lower(),'-Dpnxterra.shared.column=true','-Dpnxterra.explicit.view.cap='+os.environ['PNX_CAP'],'-Dpnxterra.explicit.near.reserve='+os.environ['PNX_RESERVE'],'-Dpnxterra.prefetch.near='+os.environ['PNX_PREFETCH_NEAR'],'-Dpnxterra.light.debt='+os.environ['PNX_LIGHT_DEBT'],'-Dpnxterra.fixture.portalTargetLocalTrace=true','-Dpnxterra.light.multiDebt='+os.environ['PNX_MULTI_DEBT'],'-Dpnxterra.light.initialCohort=true','-Dpnxterra.fixture.emptyTailReadmission='+os.getenv('PNX_EMPTY_TAIL_RETRY','false'),'-Dpnxterra.fixture.batchStableDelta=true','-Dpnxterra.fixture.rawTargetDigest='+str(os.environ['PNX_RAW_DIGEST']!='off').lower(),'-Dpnxterra.fixture.rawTargetDigestShadow='+str(os.environ['PNX_RAW_DIGEST']=='shadow').lower(),'-Dpnxterra.fixture.persistTiming=true','-Dpnxterra.fixture.rawFrameRoute='+os.environ['PNX_RAW_ROUTE'],'-Dpnxterra.fixture.rawFrameRouteShadow='+os.environ['PNX_RAW_ROUTE'],'-Dpnxterra.fixture.fastSparseTarget='+os.environ['PNX_SPARSE_FAST'],'-Dpnxterra.fixture.leafBoundaryFence=true','-Dpnxterra.fixture.erosionCertificate=true','-Dpnxterra.fixture.thinPlacementMemory='+os.environ['PNX_THIN_MEMORY'],'-Dpnxterra.fixture.fullTailMemory='+os.environ['PNX_FULL_TAIL_MEMORY'],'-Dpnxterra.fixture.aggregateIndexAdmission='+os.environ['PNX_AGG_ADMISSION'],'-Dpnxterra.fixture.fastSmallMemory='+os.environ['PNX_FAST_SMALL_MEM'],'-Dpnxterra.fixture.rollHeapPressureRelief='+os.environ.get('PNX_ROLL_RELIEF','true'),'-Dpnxterra.fixture.selectedLookupEnvelope='+os.environ['PNX_LOOKUP_ENVELOPE'],'-Dpnxterra.fixture.targetDigestEnvelope='+os.environ['PNX_TARGET_DIGEST'],'-Dpnxterra.fixture.selectedNativeVerify='+os.environ['PNX_SELECTED_VERIFY'],'-Dpnxterra.fixture.fastCanonicalAirType='+os.environ['PNX_FAST_AIR'],'-Dpnxterra.fixture.fastCanonicalAirTypeShadow='+os.environ['PNX_FAST_AIR'],'-Dpnxterra.explicit.fairZeroDemand='+os.environ['PNX_FAIR_ZERO'],'-Dpnxterra.fixture.expressionScalar='+str(os.environ['PNX_EXPR_SCALAR']!='off').lower(),'-Dpnxterra.fixture.seedContextUnused='+os.environ['PNX_SEED_UNUSED'],'-Dpnxterra.fixture.preciseGridSources='+os.environ['PNX_PRECISE_GRID'],'-Dpnxterra.fixture.exactNoiseMemo='+os.environ['PNX_SCOPED_MEMO'],'-Dpnxterra.fixture.exactNoiseMemoNativeMath='+os.environ['PNX_NATIVE_MATH'],'-Dpnxterra.fixture.exactNoiseMemoExtraGraph='+os.environ['PNX_EXTRA_GRAPH'],'-Dpnxterra.fixture.exactNoiseMemoLarger='+os.environ['PNX_MEMO_LARGER'],'-Dpnxterra.fixture.directExpressionMemoCandidate=true','-Dpnxterra.fixture.directExpressionMemo='+os.environ['PNX_DIRECT_EXPR_MEMO'],'-Dpnxterra.fixture.exactNoiseMemoShadow='+os.environ['PNX_SCOPED_MEMO'],'-Dpnxterra.fixture.refinedRootCompare=true','-Dpnxterra.fixture.seedContextUnusedShadow='+os.environ['PNX_SEED_UNUSED'],'-Dpnxterra.fixture.expressionScratch='+str(os.environ['PNX_EXPR_SCRATCH']!='off').lower(),'-Dpnxterra.fixture.expressionScratchShadow='+str(os.environ['PNX_EXPR_SCRATCH']=='shadow').lower(),'-Dpnxterra.fixture.asciiValidation='+os.environ['PNX_ASCII_CONTROL'],'-Dpnxterra.fixture.asciiValidationShadow='+os.environ['PNX_ASCII_CONTROL'],'-Dpnxterra.fixture.controlScratch='+os.environ['PNX_ASCII_CONTROL'],'-Dpnxterra.fixture.routingScratch=true','-Dpnxterra.fixture.anchorWeightSize=true','-Dpnxterra.fixture.anchorStagingWait='+os.environ['PNX_ANCHOR_STAGING_WAIT'],'-Dpnxterra.fixture.incrementalPreflightSize='+os.environ['PNX_PREFLIGHT_DELTA'],'-Dpnxterra.fixture.asciiSelectedRows='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.asciiSelectedRowsShadow='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.reuseSelectedPayload='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.reuseSelectedPayloadShadow='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.stablePlacementIdentity='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.stablePlacementIdentityShadow='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.compactLocator='+os.environ['PNX_COMPACT_FIRST'],'-Dpnxterra.explicit.near.elastic='+os.environ['PNX_ELASTIC'],'-Dpnxterra.explicit.realForward='+os.environ['PNX_REAL_FORWARD'],'-Dpnxterra.explicit.ordinaryNearFirst=true','-Dpnxterra.explicit.ordinaryForwardCap='+os.environ['PNX_FORWARD_CAP'],'-Dpnxterra.fixture.compositeJournal=true','-Dpnxterra.fixture.retireDerived=true','-Dpnxterra.fixture.deferDerived=true','-Dpnxterra.fixture.rollBytes=8388608','-Dpnxterra.completion.lane='+os.environ['PNX_COMPLETION_LANE'],'-Dpnxterra.readback.singlePass='+str(os.getenv('PNX_READBACK')!='off').lower(),'-Dpnxterra.readback.singlePass.shadow='+str(os.getenv('PNX_READBACK')=='shadow').lower(),'-Dpnxterra.cellvalue.vertical.certificate='+os.environ['PNX_CERT'],'-Dpnxterra.shared.column.shadow='+str(os.getenv('PNX_MEMO')=='shadow').lower(),'-Dpnxterra.rle.base.shadow='+str(os.getenv('PNX_MEMO')=='shadow').lower(),'-jar',str(jar),'--disable-ansi'],cwd=root,env=env,stdin=subprocess.PIPE,stdout=l,stderr=subprocess.STDOUT,preexec_fn=lambda:os.sched_setaffinity(0,server_affinity))
 try:
  while time.monotonic()-started<180 and server.poll() is None:
   data=serverlog.read_text(errors='replace')
   if 'Done (' in data and 'Opening server on' in data:state='STARTED';break
   time.sleep(.5)
  if state=='STARTED':
   startup=round(time.monotonic()-started,3)
   # Direct first join; no prewarm/plugin start/manual generation.
   begin=time.monotonic()
   for name in names:
    files[name]=(p/(name+'.log')).open('wb')
    clients[name]=subprocess.Popen([str(java),'-XX:ActiveProcessorCount=2','-Xmx512m','-Dpnx.fixture.coTravel='+os.environ['PNX_COTRAVEL'],'-cp',f'{p/"probe-classes"}:{jar}','NativeTerraOfflineSpawnProbe',str(root),str(port),name],cwd=root,env=env,stdout=files[name],stderr=subprocess.STDOUT)
   state='CLIENT_REFUSED_OR_TIMEOUT'
   joint=None
   jointWallMs=None
   while server.poll() is None and time.monotonic()-begin<620:
    t=time.monotonic()
    logs={name:read(name) for name in names}
    current=serverlog.read_text(errors='replace')
    for name in names:
     if name not in spawn and 'LOCAL_TERRA_SPAWN_PACKET_PASS' in logs[name]:
      spawn[name]=round(t-begin,3);print('DIRECT_SPAWN_SECONDS',name,spawn[name],flush=True)
    if len(spawn)==len(names) and joint is None:
     joint=t
     jointWallMs=int(time.time()*1000)
     (root/'.fixture-write-inventory').write_text('isolated native player inventory witness\n')
     for name in names:
      cmd('gamemode survival '+name)
    if joint is not None and not armed:
     observed={name:native_arm_sample(current,name) for name in names}
     nowMs=int(time.time()*1000)
     postJoin={name:v for name,v in observed.items() if v and jointWallMs<=v['atMs']<=nowMs and nowMs-v['atMs']<4500}
     dead={name:v for name,v in postJoin.items() if v['health']<=0}
     if dead:
      armDiagnostic['deadBeforeMotion']=dead
      state='UNSAFE_NATIVE_SPAWN'
      error='actual native player health zero before movement; fixture refuses to arm'
      print('P121_STAGE665_UNSAFE_NATIVE_SPAWN',json.dumps(armDiagnostic,sort_keys=True),flush=True)
      break
     if t-joint>=5:
      armDiagnostic['groundWaitChecks']+=1
      ready=len(postJoin)==len(names) and all(v['health']>0 and v['survival'] and not v['flying'] and v['grounded'] for v in postJoin.values()) and all(ground_spawn_ready(name) for name in names)
      if ready:
       (root/'.begin-native-motion').write_text('disposable native survival motion; no teleport\n');armed=True;motionLogStart=len(current)
       print('P121_STAGE665_ARMED',json.dumps(armDiagnostic,sort_keys=True),flush=True)
    for name in names:
     data=logs[name];starts=re.findall(r'LOCAL_MOTION_PHASE_START mode=(\S+)',data);ends=re.findall(r'LOCAL_MOTION_PHASE_END mode=(\S+)',data)
     if len(starts)>len(ends):
      mode=starts[-1]
      latest=list(re.finditer(r'P121_SURVIVAL_STATE name='+name+r' x=([-0-9.]+) y=([-0-9.]+) z=([-0-9.]+) survival=(true|false) flying=(true|false) grounded=(true|false) sprint=(true|false) nearReady=(\d+) nearUsed=(\d+) atMs=(\d+) health=([-0-9.]+)',current))
      if latest and latest[-1].start()>lastGroundMarker.get(name,-1):
       lastGroundMarker[name]=latest[-1].start()
       x,y,z,survival,fly,ground,sprint,rdy,used,atMs,health=latest[-1].groups()
       # Clock on same disposable host; reject a prior-phase owner sample.
       phaseStarts=re.findall(r'LOCAL_MOTION_PHASE_START mode='+re.escape(mode)+r' [^\n]* wallMs=(\d+)',data)
       if not phaseStarts or int(atMs)<int(phaseStarts[-1]):continue
       coords={(int(xx),int(zz)) for xx,zz in re.findall(r'LOCAL_RECEIVED_COORD (-?\d+) (-?\d+) bytes=',data)}
       cx,cz=int(float(x)//16),int(float(z)//16)
       near={(cx+dx,cz+dz) for dx in range(-1,2) for dz in range(-1,2)}
       samples.setdefault(name,{}).setdefault(mode,[]).append({'x':float(x),'y':float(y),'z':float(z),'survival':survival=='true','fly':fly=='true','ground':ground=='true','sprint':sprint=='true','nearReady':int(rdy),'nearUsed':int(used),'near3x3':len(near&coords),'atMs':int(atMs),'health':float(health)})
    if any(c.poll() not in (None,0) for c in clients.values()):break
    if all(c.poll() is not None for c in clients.values()):
     motionLogEnd=len(current);state='CLIENT_PASS' if all(c.returncode==0 and 'LOCAL_CLIENT_DECODE_GATE_PASS' in read(name) for name,c in clients.items()) else state;break
    time.sleep(.5)
 except Exception as e:
  error=type(e).__name__+': '+str(e)
 finally:
  for c in clients.values():
   if c.poll() is None:c.terminate()
  for c in clients.values():
   try:c.wait(timeout=15)
   except subprocess.TimeoutExpired:c.kill();c.wait(timeout=15)
  for f in files.values():f.close()
  if server.poll() is None:
   try:cmd('stop');server.wait(timeout=120)
   except Exception as e:
    error=error or type(e).__name__+': '+str(e)
    server.kill();server.wait(timeout=15)
s=serverlog.read_text(errors='replace')
from bisect import bisect_left
def motionEvidence(name):
 c=read(name)
 bounds={mode:int(t) for mode,t in re.findall(r'LOCAL_MOTION_PHASE_START mode=(\S+) [^\n]* startNanos=(\d+)',c)}
 ends={mode:int(t) for mode,t in re.findall(r'LOCAL_MOTION_PHASE_END mode=(\S+) [^\n]* endNanos=(\d+)',c)}
 arrivals=sorted(int(t) for t in re.findall(r'LOCAL_RECEIVED_COORD -?\d+ -?\d+ bytes=\d+ atNanos=(\d+)',c))
 def rolling(mode):
  a=bounds.get(mode);b=ends.get(mode)
  if a is None or b is None or b-a<6_000_000_000:return 0,0,0,0
  step=1_000_000_000;size=6*step
  starts=list(range(a,b-size+1,step))
  if not starts or starts[-1]!=b-size:starts.append(b-size)
  counts=[bisect_left(arrivals,t+size)-bisect_left(arrivals,t) for t in starts]
  return min(counts),len(starts),sum(x<6 for x in counts),sum(x==0 for x in counts)
 phases=[]
 for mode,before,after,seconds,x,z,corrections in re.findall(r'LOCAL_MOTION_PHASE_END mode=(\S+) before=(\d+) after=(\d+) seconds=([0-9.]+) x=([-0-9.]+) z=([-0-9.]+) corrections=(\d+)',c):
  rows=samples.get(name,{}).get(mode,[]);distance=(rows[-1]['x']-rows[0]['x'])*(1 if os.environ['PNX_COTRAVEL']=='true' or name.endswith('A') else -1) if len(rows)>1 else 0
  w,n,below,zero=rolling(mode)
  import math
  displacement=([rows[-1]['x']-rows[0]['x'],rows[-1]['z']-rows[0]['z']] if len(rows)>1 else [0.0,0.0])
  net=math.hypot(*displacement)
  path=sum(math.hypot(b['x']-a['x'],b['z']-a['z']) for a,b in zip(rows,rows[1:]))
  route=re.findall(r'LOCAL_GROUNDED_ROUTE mode='+mode+r' waits=(\d+) jumps=(\d+) rebases=(\d+)',c)
  nav=re.findall(r'LOCAL_ROUTE_NAVIGATION mode='+mode+r' plans=(\d+) detours=(\d+)',c)
  edge=re.findall(r'LOCAL_EDGE_MOTION mode='+mode+r' completed=(\d+) invalidated=(\d+) gravityLandings=(\d+)',c)
  phases.append({'mode':mode,'packetRate':round((int(after)-int(before))/float(seconds),3),'actualForwardBlocks':round(distance,3),'actualNetBlocks':round(net,3),'netVector':displacement,'sampledPathBlocks':round(path,3),'flyingSamples':sum(t['fly'] for t in rows),'survivalSamples':sum(t['survival'] for t in rows),'groundedSamples':sum(t['ground'] for t in rows),'sprintSamples':sum(t['sprint'] for t in rows),'minNativeReady':min((t['nearReady'] for t in rows),default=0),'minNativeUsed':min((t['nearUsed'] for t in rows),default=0),'minNativeHealth':min((t['health'] for t in rows),default=0),'nativeYRange':([min(t['y'] for t in rows),max(t['y'] for t in rows)] if rows else []),'route':list(map(int,route[-1])) if route else [],'routeNavigation':list(map(int,nav[-1])) if len(nav)==1 else [],'edgeMotion':list(map(int,edge[0])) if len(edge)==1 else [],'nativeSamples':rows,'sampleCount':len(rows),'minNear3x3':min((t['near3x3'] for t in rows),default=0),'window6sMin':w,'window6sCount':n,'window6sBelowSix':below,'window6sZero':zero,'corrections':int(corrections)})
 return {'spawnSeconds':spawn.get(name),'clientExit':clients[name].returncode,'receivedCoords':c.count('LOCAL_RECEIVED_COORD'),'decodePass':'LOCAL_CLIENT_DECODE_GATE_PASS' in c,'phases':phases,'clientTail':c.splitlines()[-8:]}
identityRows=re.findall(r'P121_LOCAL_IDENTITY name=(\S+) uuid=([\w-]+)',s)
identities=dict(identityRows)
onlineSamples=[tuple(map(int,m)) for m in re.findall(r'P121_LOCAL_DUAL connected=(\d+) distinct=(\d+) online=(\d+)',s)]
window=s[motionLogStart:motionLogEnd] if motionLogStart is not None else ''
ticks=[(float(ms),float(tps)) for ms,tps in re.findall(r'P121_TICK_SAMPLE intervalMs=([0-9.]+) tps=([0-9.]+)',window)]
jointSamples=[tuple(map(int,m)) for m in re.findall(r'P121_LOCAL_DUAL connected=(\d+) distinct=(\d+) online=(\d+)',window)]
intervals=sorted(t[0] for t in ticks)
result={'scope':'actual fresh no-prewarm isolated Bedrock protocol clients, ordinary native self-signed token with blank XUID, no auth changes beyond frozen diagnostic fixture; no Nexuz or phone','dual':len(names)==2,'startupSeconds':startup,'firstJoinNoPrewarm':True,'state':state,'error':error,'serverExit':server.returncode,'identityRows':identityRows,'distinctIdentityCount':len(set(identities.values())),'maxSimultaneousOnline':max((c for a,b,c in onlineSamples),default=0),'simultaneousDistinctWitness':any(a>=len(names) and b>=len(names) and c>=len(names) for a,b,c in jointSamples),'players':{name:motionEvidence(name) for name in clients},'teleports':teleports,'cpuAffinity':sorted(server_affinity),'minTickTps':min((x[1] for x in ticks),default=0),'p95TickIntervalMs':intervals[min(len(intervals)-1,int(.95*len(intervals)))] if intervals else 99999,'generationErrors':[line[:300] for line in s.splitlines() if ('Chunk generation task ' in line and 'failed for chunk' in line) or 'GENERATION_IDENTITY_REFUSED' in line or 'Durable prephysics projected-cell hash mismatch' in line or 'Detached source plan failed' in line or 'Terra population failed' in line or 'Durable target persistence failed' in line or 'Exception while unloading/saving level' in line or 'severity=ERROR' in line or 'Stage621 authoritative completion receipt differs' in line]}
result['functionalPass']=state=='CLIENT_PASS' and result['serverExit']==0 and result['simultaneousDistinctWitness'] and not result['generationErrors']
result['strictMotionGate']=result['functionalPass'] and all(len(v['phases'])==2 and all(t['packetRate']>=1 and t['window6sMin']>=6 and t['minNear3x3']==9 and t['flyingSamples']>0 and t['actualForwardBlocks']>=(85 if t['mode']=='slow-flight' else 170) for t in v['phases']) for v in result['players'].values()) and result['minTickTps']>=18 and result['p95TickIntervalMs']<=1250
# Historical flight stress gate above is inapplicable here; original Stage649 workflow remains unchanged.
# A real non-flying native survival gate; ground guide cannot generate or edit any chunk.
result['nativeSurvivalProfile']=True
def co_travel_proof(players):
 import math
 if len(players)==1:return {'applicable':False,'pass':True,'phases':{}}
 pair=list(players.values());details={}
 for n in ('survival-walk','survival-sprint'):
  a=next((x for x in pair[0]['phases'] if x['mode']==n),None);b=next((x for x in pair[1]['phases'] if x['mode']==n),None)
  if not a or not b:return {'applicable':True,'pass':False,'phases':details}
  rows=[]
  for x in a['nativeSamples']:
   if not b['nativeSamples']:continue
   y=min(b['nativeSamples'],key=lambda t:abs(t['atMs']-x['atMs']))
   if abs(y['atMs']-x['atMs'])<=1500:rows.append(math.hypot(x['x']-y['x'],x['z']-y['z']))
  av,bv=a['netVector'],b['netVector'];denom=math.hypot(*av)*math.hypot(*bv)
  cos=sum(a*b for a,b in zip(av,bv))/denom if denom else -1
  details[n]={'matchedNativeSamples':len(rows),'maxHorizontalSeparation':round(max(rows),3) if rows else None,'netDirectionCosine':round(cos,6)}
 return {'applicable':True,'pass':all(t['matchedNativeSamples']>=15 and t['maxHorizontalSeparation']<=48 and t['netDirectionCosine']>=0.5 for t in details.values()),'phases':details}
result['nativeArmDiagnostic']=armDiagnostic
result['nativeCoTravelProof']=co_travel_proof(result['players'])
result['survivalMotionGate']=result['functionalPass'] and result['nativeCoTravelProof']['pass'] and not teleports and 'P121_GROUND_SAMPLE_FAILED' not in s and all(
 len(v['phases'])==2 and [t['mode'] for t in v['phases']]==['survival-walk','survival-sprint'] and all(
 t['packetRate']>=1 and t['window6sMin']>=6 and t['minNear3x3']==9 and t['minNativeReady']==9 and t['minNativeUsed']==9 and
 t['sampleCount']>=15 and t['minNativeHealth']>0 and t['survivalSamples']==t['sampleCount'] and t['flyingSamples']==0 and
 t['groundedSamples']>=0.60*t['sampleCount'] and bool(t['route']) and bool(t['routeNavigation']) and t['routeNavigation'][0]>0 and 0<=t['routeNavigation'][1]<=t['routeNavigation'][0] and
 len(t['edgeMotion'])==3 and t['edgeMotion'][0]>0 and
 t['actualNetBlocks']>=(90 if t['mode']=='survival-walk' else 115) and
 (t['sprintSamples']==0 if t['mode']=='survival-walk' else t['sprintSamples']>=0.5*t['sampleCount'])
 for t in v['phases']) for v in result['players'].values()) and result['minTickTps']>=18 and result['p95TickIntervalMs']<=1250

# Reopen same saved test world without changing seed, generator, identity files, or resource state.
# The second pair sends fresh real local login tokens for the same names; both
# must be alive simultaneously and their native name index and UUIDs agree.
def indexMap(log):
 return {name:uuid for name,uuid,ok in re.findall(r'P121_LOCAL_NAME_INDEX name=(\S+) uuid=([\w-]+) matched=(true|false)',log) if ok=='true'}
def inventoryMap(log):
 return {n:[item,int(count)] for n,item,count in re.findall(r'P121_LOCAL_INVENTORY name=(\S+) id=(\S+) count=(\d+)',log)}
def expectedInventory():
 return {k:v for k,v in {'R16FixtureA':['minecraft:apple',3],'R16FixtureB':['minecraft:bread',5]}.items() if k in names}
def owned_bytes():
 import hashlib
 return {str(f.relative_to(root)):hashlib.sha256(f.read_bytes()).hexdigest()
         for f in root.rglob('*') if f.is_file() and (f.name.endswith('.generation-policy') or (f.name.endswith('.wal') and f.stat().st_size>0 and '.epochs' in str(f.parent)))}
def stopped_audit(log):
 cp=f'{p/"probe-classes"}:{root/"plugins"/"PNX-Terra-1.0.0.jar"}:{jar}'
 proc=subprocess.run([str(java),'-XX:ActiveProcessorCount=3','-Xmx512m','-cp',cp,'org.powernukkitx.terra.crosschunk.journal.StoppedEpochAudit',str(root)],capture_output=True,text=True,timeout=180,preexec_fn=lambda:os.sched_setaffinity(0,server_affinity))
 print(proc.stdout,flush=True)
 if proc.returncode!=0:raise RuntimeError('stopped epoch authority audit: '+proc.stderr[-3000:])
 audit={'wal':{},'active':{},'sealedDerived':[]}
 for line in proc.stdout.splitlines():
  f=line.split('\t')
  if f[0] in ('ACTIVE','SEALED'):
   assert len(f)==6 and f[1] not in audit['wal']
   row={'kind':f[0],'first':int(f[2]),'last':int(f[3]),'bytes':int(f[4]),'sha':f[5]}
   audit['wal'][f[1]]=row
   if f[0]=='ACTIVE':audit['active'][f[1]]=row
  elif f[0]=='SEALED_DERIVED':
   assert len(f)==2;audit['sealedDerived'].append(f[1])
 from collections import Counter
 observed=Counter((v['bytes'],v['last']) for v in audit['active'].values() if v['bytes']>0)
 marked=Counter((int(size),int(seq)) for size,seq in re.findall(r'P121_CLOSE_ROLL_DEFER tail=(\d+) seq=(\d+)',log))
 # Only CURRENT-selected, CRC/sequence/world-authenticated active tails may remain
 # nonempty, and each must have an exact guarded close witness in this run.
 assert audit['active'] and 'P121_STOPPED_EPOCH_AUDIT_PASS' in proc.stdout and observed==marked, (observed,marked)
 audit['deferrals']=[{'tailBytes':a,'lastSequence':b,'count':n} for (a,b),n in marked.items()]
 return audit
def prior_bytes_exact(before,after,freshAudit,coldAudit):
 import hashlib
 if not before:return False
 for k,v in before.items():
  if after.get(k)==v:continue
  old=freshAudit['active'].get(k);new=coldAudit['wal'].get(k)
  if not old or not new or old['bytes']<=0 or old['sha']!=v or new['first']!=old['first'] or new['last']<old['last'] or new['bytes']<old['bytes']:return False
  # An active prefix can be extended after reopen. The original complete raw
  # byte sequence must be exactly unchanged and the new entire file must be
  # selected authority, verified by the separate stopped audit above.
  remaining=old['bytes'];digest=hashlib.sha256()
  with (root/k).open('rb') as f:
   while remaining:
    b=f.read(min(1024*1024,remaining))
    if not b:return False
    digest.update(b);remaining-=len(b)
  if digest.hexdigest()!=v:return False
 return True
result['firstNameIndex']=indexMap(s)
result['firstInventory']=inventoryMap(s);result['freshStoppedAudit']=stopped_audit(s);result['freshSealedDerived']=result['freshStoppedAudit']['sealedDerived']
result['freshRolls']=[(int(a),int(b),int(c),float(d)) for a,b,c,d in re.findall(r'COMPOSITE_RUNTIME_ROLL epoch=(\d+) sealed=(\d+) tailBytes=(\d+) ms=([0-9.]+)',s)]
result['rawDirectSections']=max(map(int,re.findall(r'P121_RAW_READBACK n=\d+ directSections=(\d+)',s)),default=0)
result['retiredRoots']=sum(map(int,re.findall(r'COMPOSITE_DERIVED_ASYNC_DONE epoch=\d+ dirs=(\d+)',s)))
result['multiDebtWitness']=max(map(int,re.findall(r'P121_MULTI_DEBT n=(\d+)',s)),default=0)
result['firstInventoryGate']=result['firstInventory']==expectedInventory()
result['identityGate']=len(identities)==len(names) and len(set(identities.values()))==len(names) and result['maxSimultaneousOnline']==len(names) and all(result['firstNameIndex'].get(name)==identities.get(name) for name in names)
result['coldReconnect']=None
result['coldMountableBytes']=[]
if result['identityGate'] and len(spawn)==len(names) and server.returncode==0:
 beforeOwned=owned_bytes();(root/'.fixture-write-inventory').unlink(missing_ok=True)
 coldLog=p/'cold-server.log';coldClients={};coldFiles={};coldSpawn={};coldStarted=time.monotonic();coldBoot=None;coldError=None;coldJoint=False
 with coldLog.open('wb') as l:
  server=subprocess.Popen(native_prefix()+[str(java),'-XX:ActiveProcessorCount=3','-Xms512m','-Xmx'+os.environ['PNX_HEAP']+'m','-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.fixture.computeWorkers='+os.environ['PNX_COMPUTE'],'-Dpnxterra.rle.base=true','-Dpnxterra.stable.memo=true','-Dpnxterra.fixture.journalFair='+journal_fair,'-Dpnxterra.fixture.combinedPersistPreflight='+persist_combined,'-Dpnxterra.fixture.combinedPersistPreflightTrace=true','-Dpnxterra.fixture.cowObjectStat='+cow_stat,'-Dpnxterra.fixture.cowObjectStatTrace=true','-Dpnxterra.fixture.selectedPageAscii='+selected_page,'-Dpnxterra.fixture.selectedPageAsciiTrace=true','-Dpnxterra.fixture.journalFairTrace=true','-Dpnxterra.stable.memo.shadow='+str(os.getenv('PNX_MEMO')=='shadow').lower(),'-Dpnxterra.shared.column=true','-Dpnxterra.explicit.view.cap='+os.environ['PNX_CAP'],'-Dpnxterra.explicit.near.reserve='+os.environ['PNX_RESERVE'],'-Dpnxterra.prefetch.near='+os.environ['PNX_PREFETCH_NEAR'],'-Dpnxterra.light.debt='+os.environ['PNX_LIGHT_DEBT'],'-Dpnxterra.fixture.portalTargetLocalTrace=true','-Dpnxterra.light.multiDebt='+os.environ['PNX_MULTI_DEBT'],'-Dpnxterra.light.initialCohort=true','-Dpnxterra.fixture.emptyTailReadmission='+os.getenv('PNX_EMPTY_TAIL_RETRY','false'),'-Dpnxterra.fixture.batchStableDelta=true','-Dpnxterra.fixture.rawTargetDigest='+str(os.environ['PNX_RAW_DIGEST']!='off').lower(),'-Dpnxterra.fixture.rawTargetDigestShadow='+str(os.environ['PNX_RAW_DIGEST']=='shadow').lower(),'-Dpnxterra.fixture.persistTiming=true','-Dpnxterra.fixture.rawFrameRoute='+os.environ['PNX_RAW_ROUTE'],'-Dpnxterra.fixture.rawFrameRouteShadow='+os.environ['PNX_RAW_ROUTE'],'-Dpnxterra.fixture.fastSparseTarget='+os.environ['PNX_SPARSE_FAST'],'-Dpnxterra.fixture.leafBoundaryFence=true','-Dpnxterra.fixture.erosionCertificate=true','-Dpnxterra.fixture.thinPlacementMemory='+os.environ['PNX_THIN_MEMORY'],'-Dpnxterra.fixture.fullTailMemory='+os.environ['PNX_FULL_TAIL_MEMORY'],'-Dpnxterra.fixture.aggregateIndexAdmission='+os.environ['PNX_AGG_ADMISSION'],'-Dpnxterra.fixture.fastSmallMemory='+os.environ['PNX_FAST_SMALL_MEM'],'-Dpnxterra.fixture.rollHeapPressureRelief='+os.environ.get('PNX_ROLL_RELIEF','true'),'-Dpnxterra.fixture.selectedLookupEnvelope='+os.environ['PNX_LOOKUP_ENVELOPE'],'-Dpnxterra.fixture.targetDigestEnvelope='+os.environ['PNX_TARGET_DIGEST'],'-Dpnxterra.fixture.selectedNativeVerify='+os.environ['PNX_SELECTED_VERIFY'],'-Dpnxterra.fixture.fastCanonicalAirType='+os.environ['PNX_FAST_AIR'],'-Dpnxterra.fixture.fastCanonicalAirTypeShadow='+os.environ['PNX_FAST_AIR'],'-Dpnxterra.explicit.fairZeroDemand='+os.environ['PNX_FAIR_ZERO'],'-Dpnxterra.fixture.expressionScalar='+str(os.environ['PNX_EXPR_SCALAR']!='off').lower(),'-Dpnxterra.fixture.seedContextUnused='+os.environ['PNX_SEED_UNUSED'],'-Dpnxterra.fixture.preciseGridSources='+os.environ['PNX_PRECISE_GRID'],'-Dpnxterra.fixture.exactNoiseMemo='+os.environ['PNX_SCOPED_MEMO'],'-Dpnxterra.fixture.exactNoiseMemoNativeMath='+os.environ['PNX_NATIVE_MATH'],'-Dpnxterra.fixture.exactNoiseMemoExtraGraph='+os.environ['PNX_EXTRA_GRAPH'],'-Dpnxterra.fixture.exactNoiseMemoLarger='+os.environ['PNX_MEMO_LARGER'],'-Dpnxterra.fixture.directExpressionMemoCandidate=true','-Dpnxterra.fixture.directExpressionMemo='+os.environ['PNX_DIRECT_EXPR_MEMO'],'-Dpnxterra.fixture.exactNoiseMemoShadow='+os.environ['PNX_SCOPED_MEMO'],'-Dpnxterra.fixture.refinedRootCompare=true','-Dpnxterra.fixture.seedContextUnusedShadow='+os.environ['PNX_SEED_UNUSED'],'-Dpnxterra.fixture.expressionScratch='+str(os.environ['PNX_EXPR_SCRATCH']!='off').lower(),'-Dpnxterra.fixture.expressionScratchShadow='+str(os.environ['PNX_EXPR_SCRATCH']=='shadow').lower(),'-Dpnxterra.fixture.asciiValidation='+os.environ['PNX_ASCII_CONTROL'],'-Dpnxterra.fixture.asciiValidationShadow='+os.environ['PNX_ASCII_CONTROL'],'-Dpnxterra.fixture.controlScratch='+os.environ['PNX_ASCII_CONTROL'],'-Dpnxterra.fixture.routingScratch=true','-Dpnxterra.fixture.anchorWeightSize=true','-Dpnxterra.fixture.anchorStagingWait='+os.environ['PNX_ANCHOR_STAGING_WAIT'],'-Dpnxterra.fixture.incrementalPreflightSize='+os.environ['PNX_PREFLIGHT_DELTA'],'-Dpnxterra.fixture.asciiSelectedRows='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.asciiSelectedRowsShadow='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.reuseSelectedPayload='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.reuseSelectedPayloadShadow='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.stablePlacementIdentity='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.stablePlacementIdentityShadow='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.compactLocator=true','-Dpnxterra.explicit.near.elastic='+os.environ['PNX_ELASTIC'],'-Dpnxterra.explicit.realForward='+os.environ['PNX_REAL_FORWARD'],'-Dpnxterra.explicit.ordinaryNearFirst=true','-Dpnxterra.explicit.ordinaryForwardCap='+os.environ['PNX_FORWARD_CAP'],'-Dpnxterra.fixture.compositeJournal=true','-Dpnxterra.fixture.retireDerived=true','-Dpnxterra.fixture.deferDerived=true','-Dpnxterra.fixture.rollBytes=8388608','-Dpnxterra.completion.lane='+os.environ['PNX_COMPLETION_LANE'],'-Dpnxterra.readback.singlePass='+str(os.getenv('PNX_READBACK')!='off').lower(),'-Dpnxterra.readback.singlePass.shadow='+str(os.getenv('PNX_READBACK')=='shadow').lower(),'-Dpnxterra.cellvalue.vertical.certificate='+os.environ['PNX_CERT'],'-Dpnxterra.shared.column.shadow='+str(os.getenv('PNX_MEMO')=='shadow').lower(),'-Dpnxterra.rle.base.shadow='+str(os.getenv('PNX_MEMO')=='shadow').lower(),'-jar',str(jar),'--disable-ansi'],cwd=root,env=env,stdin=subprocess.PIPE,stdout=l,stderr=subprocess.STDOUT,preexec_fn=lambda:os.sched_setaffinity(0,server_affinity))
  try:
   while time.monotonic()-coldStarted<180 and server.poll() is None:
    cl=coldLog.read_text(errors='replace')
    if 'Done (' in cl and 'Opening server on' in cl:coldBoot=round(time.monotonic()-coldStarted,3);break
    time.sleep(.5)
   if coldBoot is None:raise RuntimeError('cold start failed')
   coldBegin=time.monotonic()
   for name in names:
    coldFiles[name]=(p/('cold-'+name+'.log')).open('wb')
    coldClients[name]=subprocess.Popen([str(java),'-XX:ActiveProcessorCount=2','-Xmx512m','-Dpnx.fixture.coTravel='+os.environ['PNX_COTRAVEL'],'-cp',f'{p/"probe-classes"}:{jar}','NativeTerraOfflineSpawnProbe',str(root),str(port),name,'reconnect'],cwd=root,env=env,stdout=coldFiles[name],stderr=subprocess.STDOUT)
   jointAt=None
   while server.poll() is None and time.monotonic()-coldBegin<620:
    cl=coldLog.read_text(errors='replace')
    for name in names:
     if name not in coldSpawn and 'LOCAL_TERRA_SPAWN_PACKET_PASS' in (p/('cold-'+name+'.log')).read_text(errors='replace'):coldSpawn[name]=round(time.monotonic()-coldBegin,3)
    simultaneous=any(int(a)==len(names) and int(b)==len(names) and int(c)==len(names) for a,b,c in re.findall(r'P121_LOCAL_DUAL connected=(\d+) distinct=(\d+) online=(\d+)',cl))
    if len(coldSpawn)==len(names) and simultaneous:
     if jointAt is None:jointAt=time.monotonic()
     if time.monotonic()-jointAt>=3 and not coldJoint:
      (root/'.end-reconnect').write_text('both actual clients spawned and independent online IDs\n');coldJoint=True
    if any(c.poll() not in (None,0) for c in coldClients.values()) or all(c.poll() is not None for c in coldClients.values()):break
    time.sleep(.5)
  except Exception as e:coldError=type(e).__name__+': '+str(e)
  finally:
   for c in coldClients.values():
    if c.poll() is None:c.terminate()
   for c in coldClients.values():
    try:c.wait(timeout=15)
    except subprocess.TimeoutExpired:c.kill();c.wait(timeout=15)
   for f in coldFiles.values():f.close()
   if server.poll() is None:
    try:cmd('stop');server.wait(timeout=120)
    except Exception as e:
     coldError=coldError or type(e).__name__+': '+str(e);server.kill();server.wait(timeout=15)
 cl=coldLog.read_text(errors='replace');coldIds=dict(re.findall(r'P121_LOCAL_IDENTITY name=(\S+) uuid=([\w-]+)',cl));coldIndex=indexMap(cl)
 coldResult={'bootSeconds':coldBoot,'spawns':coldSpawn,'identityRows':coldIds,'nameIndex':coldIndex,'jointWitness':coldJoint,'serverExit':server.returncode,'error':coldError,'clients':{name:{'exit':c.returncode,'pass':'LOCAL_RECONNECT_PASS' in (p/('cold-'+name+'.log')).read_text(errors='replace')} for name,c in coldClients.items()}}
 coldResult['inventory']=inventoryMap(cl);coldResult['inventoryGate']=coldResult['inventory']==expectedInventory() and 'P121_LOCAL_INVENTORY_SEEDED' not in cl
 afterOwned=owned_bytes()
 coldResult['stoppedAudit']=stopped_audit(cl)
 coldResult['priorRawAndReceiptUnchanged']=prior_bytes_exact(beforeOwned,afterOwned,result['freshStoppedAudit'],coldResult['stoppedAudit'])
 coldResult['ownedByteMapIdentical']=beforeOwned==afterOwned
 coldResult['coldRolls']=[(int(a),int(b),int(c),float(d)) for a,b,c,d in re.findall(r'COMPOSITE_RUNTIME_ROLL epoch=(\d+) sealed=(\d+) tailBytes=(\d+) ms=([0-9.]+)',cl)]
 coldResult['sealedDerived']=coldResult['stoppedAudit']['sealedDerived']
 coldResult['coldOpens']=[(int(a),int(b),int(c),float(d)) for a,b,c,d in re.findall(r'COMPOSITE_RUNTIME_OPEN epoch=(\d+) sealed=(\d+) total=(\d+) mountMs=([0-9.]+)',cl)]
 result['coldMountableBytes']=re.findall(r'COMPOSITE_MOUNTABLE_BYTES metadata=(\d+) locator=(\d+) total=(\d+) compact=(\w+)',cl)
 coldResult['asyncFailure']='COMPOSITE_DERIVED_ASYNC_FAILURE' in (s+cl)
 coldResult['pass']=coldError is None and coldJoint and server.returncode==0 and coldIds==identities and all(coldIndex.get(n)==identities.get(n) for n in names) and len(coldResult['clients'])==len(names) and all(v['exit']==0 and v['pass'] for v in coldResult['clients'].values())
 result['coldReconnect']=coldResult
result['targetCgroup']={'memoryMax':int((cg/'memory.max').read_text()),'swapMax':int((cg/'memory.swap.max').read_text()),'cpuMax':(cg/'cpu.max').read_text().strip(),'heapMiB':int(os.environ['PNX_HEAP']),'freshAttached':'P121_HARD_TARGET_CGROUP_ATTACHED' in serverlog.read_text(errors='replace'),'coldAttached':(p/'cold-server.log').exists() and 'P121_HARD_TARGET_CGROUP_ATTACHED' in (p/'cold-server.log').read_text(errors='replace')}
result['offlineIdentityAcceptance']=result['identityGate'] and result['coldReconnect'] is not None and result['coldReconnect']['pass']
result['inventoryAcceptance']=result['offlineIdentityAcceptance'] and result['firstInventoryGate'] and result['coldReconnect']['inventoryGate']
result['combinedRecoveryAcceptance']=result['offlineIdentityAcceptance'] and result['coldReconnect']['priorRawAndReceiptUnchanged'] and bool(result['freshRolls']) and bool(result['coldReconnect']['coldOpens']) and not result['freshSealedDerived'] and not result['coldReconnect']['sealedDerived'] and not result['coldReconnect']['asyncFailure'] and result['retiredRoots']>0 and result['rawDirectSections']>0

result['cohortWitness']=max(map(int,re.findall(r'P121_INITIAL_COHORT n=(\d+)',s)),default=0)
result['realForwardWitness']=max(map(int,re.findall(r'P121_ELASTIC_FORWARD n=(\d+)',s)),default=0)
result['elasticMaxActive']=max(map(int,re.findall(r'P121_ELASTIC_NEAR n=\d+ base=\d+ extra=\d+ active=(\d+)',s)),default=0)
result['batchDeltaEpochs']=[(int(a),float(b)) for a,b in re.findall(r'COMPOSITE_BATCH_DELTA_TOTAL epoch=(\d+) ms=([0-9.]+)',s)]
result['freshCompactMode']=os.environ['PNX_COMPACT_FIRST']
result['freshMountableBytes']=re.findall(r'COMPOSITE_MOUNTABLE_BYTES metadata=(\d+) locator=(\d+) total=(\d+) compact=(\w+)',s)
result['rawDigestMode']=os.environ['PNX_RAW_DIGEST']
result['rawDigestCounts']=[dict(calls=int(a),blockOnly=int(b),complex=int(c),writes=int(d)) for a,b,c,d in re.findall(r'P121_RAW_TARGET_DIGEST calls=(\d+) blockOnly=(\d+) complex=(\d+) writes=(\d+)',s)]
result['rawDigestShadows']=len(re.findall(r'P121_RAW_TARGET_DIGEST_SHADOW n=\d+',s))
result['persistDigestTimings']=[dict(n=int(a),preMs=float(b),nativeMs=float(c),ackMs=float(d)) for a,b,c,d in re.findall(r'P121_PERSIST_DIGEST n=(\d+) preMs=([0-9.]+) nativeMs=([0-9.]+) ackMs=([0-9.]+)',s)]
result['fastSparseMode']=os.environ['PNX_SPARSE_FAST']
result['fastSparseWitness']=[dict(misses=int(a),hits=int(b),size=int(c)) for a,b,c in re.findall(r'P121_SPARSE_FAST n=(\d+) hits=(\d+) size=(\d+)',s)]
allLogs=s+('\n'+(p/'cold-server.log').read_text(errors='replace') if (p/'cold-server.log').exists() else '')
result['emptyTailRetry']=[line for line in allLogs.splitlines() if 'P121_EMPTY_TAIL_READMISSION ' in line]
def taskSubmitBudget(log):
 return [[int(a),int(b),int(c),int(d)] for a,b,c,d in re.findall(r'P121_TASK_SUBMIT_BUDGET configured=(-?\d+) low=(\d+) high=(\d+) workers=(\d+)',log)]
result['taskSubmit']={'budgetFresh':taskSubmitBudget(s),'budgetCold':taskSubmitBudget((p/'cold-server.log').read_text(errors='replace') if (p/'cold-server.log').exists() else ''),'traceMarkers':len(re.findall(r'P121_TASK_SUBMIT_(?:LATENCY|TRACE_)',allLogs)),'budgetFailures':allLogs.count('P121_TASK_SUBMIT_BUDGET_FAILED')}

# The native Level.getMeasuredTps() is actual doTick executions per wall-second,
# not the server's target-clamped global TPS. Keep independent raw samples.
def cadenceRows(log):
 pat=r'P121_ACTUAL_LEVEL_CADENCE auto=(true|false) threaded=(true|false) base=(\d+) limit=(\d+) serverTick=(-?\d+) schedulerTick=(-?\d+) rate=(\d+) counter=(-?\d+) lastMs=([0-9.]+) levelTps=([0-9.]+)'
 return [dict(auto=a=='true',threaded=t=='true',base=int(b),limit=int(l),serverTick=int(g),schedulerTick=int(h),rate=int(r),counter=int(c),lastMs=float(ms),levelTps=float(tps),schedulerLag=int(g)-int(h)) for a,t,b,l,g,h,r,c,ms,tps in re.findall(pat,log)]
def quant(v):
 v=sorted(v)
 return {'n':len(v),'p50':round(v[(len(v)-1)//2],3),'p95':round(v[min(len(v)-1,int(.95*len(v)))],3),'max':round(v[-1],3)} if v else {'n':0,'p50':None,'p95':None,'max':None}
def cadenceSummary(log):
 rows=cadenceRows(log);queue=[(float(a),float(b)) for a,b in re.findall(r'P121_LEVEL_EXECUTION [^\n]* queueMs=([0-9.]+) runMs=([0-9.]+)',log)]
 return {'count':len(rows),'settings':sorted({(x['auto'],x['threaded'],x['base'],x['limit']) for x in rows}), 'measuredTps':quant([x['levelTps'] for x in rows]),'maxRate':max((x['rate'] for x in rows),default=0),'minRate':min((x['rate'] for x in rows),default=0),'maxSchedulerLag':max((x['schedulerLag'] for x in rows),default=-1),'throttledSamples':sum(x['rate']>x['base'] for x in rows),'throttledAndSchedulerLagSamples':sum(x['rate']>x['base'] and x['schedulerLag']>1 for x in rows),'lastTickMs':quant([x['lastMs'] for x in rows]),'executorQueueMs':quant([a for a,b in queue]),'executorRunMs':quant([b for a,b in queue]),'throttleWitness':'positive' if any(x['rate']>x['base'] and x['schedulerLag']>1 for x in rows) else 'no-sampled-throttle-witness'}
coldText=(p/'cold-server.log').read_text(errors='replace') if (p/'cold-server.log').exists() else ''
result['levelCadence']={'configRequested':auto_tick_limit,'errors':allLogs.count('P121_ACTUAL_LEVEL_CADENCE_FAILED'),'fresh':cadenceSummary(s),'cold':cadenceSummary(coldText),'motion':cadenceSummary(window),'rawFresh':cadenceRows(s),'rawCold':cadenceRows(coldText)}

result['seed']=seed
result['leafFence']=True
def anchorFairWitness(log):
 rows=[];malformed=0
 sample=re.compile(r'P121_ANCHOR_FAIR_SAMPLE n=(\d+) fair=(true|false) rows=(\d+) positive=(\d+) queued=(\d+) over10=(\d+) over100=(\d+) waitNs=(\d+) holdNs=(\d+) maxWaitNs=(\d+) maxHoldNs=(\d+) tid=(\d+)(?=\s|$)')
 names=('n','rows','positive','queued','over10','over100','waitNs','holdNs','maxWaitNs','maxHoldNs')
 for line in log.splitlines():
  sm=list(sample.finditer(line))
  malformed+=line.count('P121_ANCHOR_FAIR_SAMPLE')-len(sm)
  for m in sm:
   n,fair,count,positive,queued,over10,over100,wait,hold,maxWait,maxHold,tid=m.groups()
   rows.append(dict(zip(names,map(int,(n,count,positive,queued,over10,over100,wait,hold,maxWait,maxHold))))|{'fair':fair=='true','tid':int(tid)})
 last={}
 for row in rows:
  prev=last.get(row['tid'])
  if prev and any(row[k]<prev[k] for k in names):malformed+=1
  last[row['tid']]=row
 totals={k:sum(r[k] for r in last.values()) for k in names if k not in ('maxWaitNs','maxHoldNs')}
 totals|={k:max((r[k] for r in last.values()),default=0) for k in ('maxWaitNs','maxHoldNs')}
 return {'samples':rows,'malformed':malformed,'last':last,'totals':totals}
result['anchorFair']={'requested':journal_fair=='true','fresh':anchorFairWitness(s),'cold':anchorFairWitness(coldText)}
def persistPreflightWitness(log):
 rows=[];malformed=0
 sample=re.compile(r'P121_PERSIST_PREFLIGHT_LOCK n=(\d+) enabled=(true|false) locks=(\d+) digests=(\d+) acks=(\d+) ready=(\d+) applied=(\d+) stale=(\d+) failed=(\d+) waitNs=(\d+) holdNs=(\d+) maxWaitNs=(\d+) over10=(\d+) over100=(\d+) tid=(\d+)(?=\s|$)')
 names=('n','locks','digests','acks','ready','applied','stale','failed','waitNs','holdNs','maxWaitNs','over10','over100')
 for line in log.splitlines():
  sm=list(sample.finditer(line))
  malformed+=line.count('P121_PERSIST_PREFLIGHT_LOCK')-len(sm)
  for m in sm:
   n,enabled,locks,digests,acks,ready,applied,stale,failed,wait,hold,maxWait,over10,over100,tid=m.groups()
   rows.append(dict(zip(names,map(int,(n,locks,digests,acks,ready,applied,stale,failed,wait,hold,maxWait,over10,over100))))|{'enabled':enabled=='true','tid':int(tid)})
 last={}
 for row in rows:
  prev=last.get(row['tid'])
  if prev and any(row[k]<prev[k] for k in names):malformed+=1
  last[row['tid']]=row
 totals={k:sum(r[k] for r in last.values()) for k in names if k!='maxWaitNs'}
 totals['maxWaitNs']=max((r['maxWaitNs'] for r in last.values()),default=0)
 return {'samples':rows,'malformed':malformed,'last':last,'totals':totals}
result['persistPreflight']={'requested':persist_combined=='true','fresh':persistPreflightWitness(s),'cold':persistPreflightWitness(coldText)}
def cowStatWitness(log):
 rows=[];malformed=0
 sample=re.compile(r'P121_COW_OBJECT_STAT n=(\d+) enabled=(true|false) direct=(\d+) packed=(\d+) explicitMeta=(\d+) directNs=(\d+) packedNs=(\d+) tid=(\d+)(?=\s|$)')
 names=('n','direct','packed','explicitMeta','directNs','packedNs')
 for line in log.splitlines():
  sm=list(sample.finditer(line))
  malformed+=line.count('P121_COW_OBJECT_STAT ')-len(sm)
  for m in sm:
   n,enabled,direct,packed,meta,dns,pns,tid=m.groups()
   rows.append(dict(zip(names,map(int,(n,direct,packed,meta,dns,pns))))|{'enabled':enabled=='true','tid':int(tid)})
 last={}
 for row in rows:
  prev=last.get(row['tid'])
  if prev and any(row[k]<prev[k] for k in names):malformed+=1
  last[row['tid']]=row
 return {'samples':rows,'malformed':malformed,'last':last,'totals':{k:sum(r[k] for r in last.values()) for k in names}}
result['cowObjectStat']={'requested':cow_stat=='true','fresh':cowStatWitness(s),'cold':cowStatWitness(coldText)}
def selectedPageWitness(log):
 rows=[];malformed=0
 sample=re.compile(r'P121_SELECTED_PAGE_ASCII n=(\d+) enabled=(true|false) rows=(\d+) fast=(\d+) legacy=(\d+) fallback=(\d+) shadow=(\d+) shadowSelected=(\d+) fastRows=(\d+) fastSelected=(\d+) avoided=(\d+) ns=(\d+) tid=(\d+)(?=\s|$)')
 names=('n','rows','fast','legacy','fallback','shadow','shadowSelected','fastRows','fastSelected','avoided','ns')
 for line in log.splitlines():
  sm=list(sample.finditer(line))
  malformed+=line.count('P121_SELECTED_PAGE_ASCII ')-len(sm)
  for m in sm:
   n,enabled,rowsCount,fast,legacy,fallback,shadow,shadowSelected,fastRows,fastSelected,avoided,ns,tid=m.groups()
   rows.append(dict(zip(names,map(int,(n,rowsCount,fast,legacy,fallback,shadow,shadowSelected,fastRows,fastSelected,avoided,ns))))|{'enabled':enabled=='true','tid':int(tid)})
 last={}
 for row in rows:
  prev=last.get(row['tid'])
  if prev and any(row[k]<prev[k] for k in names):malformed+=1
  last[row['tid']]=row
 return {'samples':rows,'malformed':malformed,'last':last,'totals':{k:sum(r[k] for r in last.values()) for k in names}}
result['selectedPageAscii']={'requested':selected_page=='true','fresh':selectedPageWitness(s),'cold':selectedPageWitness(coldText)}

result['leafBoundaryWitness']=[line for line in allLogs.splitlines() if 'P121_LEAF_BOUNDARY_DEFER' in line][:128]
result['asciiShadows']=[line for line in allLogs.splitlines() if 'P121_ASCII_SHADOW' in line]
result['coldGenerationErrors']=[line[:300] for line in allLogs.splitlines() if 'Durable prephysics projected-cell hash mismatch' in line or 'GENERATION_IDENTITY_REFUSED' in line or 'Terra population failed' in line or 'Durable target persistence failed' in line or 'Exception while unloading/saving level' in line or 'severity=ERROR' in line]
result['expressionMarkerClasses']=[line for line in allLogs.splitlines() if 'P121_EXPR_MARKER_' in line]
result['memDirectPut']=[line for line in allLogs.splitlines() if 'P121_MEM_DIRECT_PUT n=' in line]
result['memDirectPreflight']=[line for line in allLogs.splitlines() if 'P121_MEM_DIRECT_PREFLIGHT n=' in line]
result['aggregateIndexWitness']=[line for line in allLogs.splitlines() if 'P121_AGG_PREFLIGHT n=' in line]
result['lookupEnvelopeWitness']=[line for line in allLogs.splitlines() if 'P121_LOOKUP_ENVELOPE n=' in line]
result['controlScratchWitness']=[line for line in allLogs.splitlines() if 'P121_CONTROL_SCRATCH n=' in line]
result['routingScratchWitness']=[line for line in allLogs.splitlines() if 'P121_ROUTING_SCRATCH n=' in line]
result['coTravel']=os.environ['PNX_COTRAVEL']=='true'
result['anchorWeightSize']=[line for line in allLogs.splitlines() if 'P121_ANCHOR_WEIGHT_SIZE n=' in line]
def fixedProof(pattern,content):
 result={}
 for x,z,*payload in re.findall(pattern,content):
  k=f'{x},{z}';assert k not in result or result[k]==payload,('inconsistent fixed coordinate proof',k)
  result[k]=payload
 return result
result['fixedRawProof']=fixedProof(r'P121_REFINED_RAW_PROOF x=(-?\d+) z=(-?\d+) cells=(\d+) sha=([0-9a-f]{64})',s)
result['fixedAckProof']=fixedProof(r'P121_REFINED_ACK_PROOF x=(-?\d+) z=(-?\d+) sha=([0-9a-f]{64})',s)
result['scopedMemoHits']=[line for line in allLogs.splitlines() if 'P121_SCOPED_NOISE_MEMO thread=' in line]
result['scopedMemoShadow']=[line for line in allLogs.splitlines() if 'P121_SCOPED_NOISE_MEMO_SHADOW ' in line]
result['portalTargetLocal']=[line for line in allLogs.splitlines() if 'P121_PORTAL_TARGET_LOCAL ' in line]
result['preflightSizeDelta']=[line for line in allLogs.splitlines() if 'P121_PREFLIGHT_SIZE_DELTA ' in line]
result['preflightSizeShadow']=[line for line in allLogs.splitlines() if 'P121_PREFLIGHT_SIZE_SHADOW ' in line]
result['anchorStagingWait']=[line for line in allLogs.splitlines() if 'P121_ANCHOR_STAGING_WAIT n=' in line]
result['anchorStagingResumed']=[line for line in allLogs.splitlines() if 'P121_ANCHOR_STAGING_RESUMED n=' in line]
result['directExprMemo']=[line for line in allLogs.splitlines() if 'P121_DIRECT_EXPR_MEMO thread=' in line]
result['directExprShadow']=[line for line in allLogs.splitlines() if 'P121_DIRECT_EXPR_MEMO_SHADOW ' in line]
result['extraGraphAdmissions']=[line for line in allLogs.splitlines() if 'P121_MEMO_EXTRA_GRAPH ' in line]
result['nativeMathMarks']=[line for line in allLogs.splitlines() if 'P121_MEMO_NATIVE_MATH_MARK ' in line]
result['nativeMathGraph']=[line for line in allLogs.splitlines() if 'P121_MEMO_NATIVE_MATH_GRAPH ' in line]
result['preciseGridInventory']=[line for line in allLogs.splitlines() if 'P121_PRECISE_GRID_INVENTORY ' in line]
result['preciseGridShadow']=[line for line in allLogs.splitlines() if 'P121_PRECISE_GRID_SHADOW ' in line]
result['seedUnusedHits']=[line for line in allLogs.splitlines() if 'P121_SEED_UNUSED_HIT ' in line]
result['seedUnusedShadow']=[line for line in allLogs.splitlines() if 'P121_SEED_UNUSED_SHADOW ' in line]
result['asciiRows']=[line for line in allLogs.splitlines() if 'P121_ASCII_SELECTED_ROW n=' in line]
result['asciiRowsShadow']=[line for line in allLogs.splitlines() if 'P121_ASCII_SELECTED_ROW_SHADOW ' in line]
result['payloadReuse']=[line for line in allLogs.splitlines() if 'P121_SELECTED_PAYLOAD_REUSE n=' in line]
result['payloadReuseShadow']=[line for line in allLogs.splitlines() if 'P121_SELECTED_PAYLOAD_REUSE_SHADOW ' in line]
result['placementIdentity']=[line for line in allLogs.splitlines() if 'P121_PLACEMENT_IDENTITY n=' in line]
result['placementIdentityShadow']=[line for line in allLogs.splitlines() if 'P121_PLACEMENT_IDENTITY_SHADOW ' in line]
result['forwardCapWitness']=[(int(a),int(b),int(c)) for a,b,c in re.findall(r'P121_ORDINARY_FORWARD_CAP selected=(\d+) activeForward=(\d+) activeTotal=(\d+)',allLogs)]
result['ordinaryForwardWitness']=[line for line in allLogs.splitlines() if 'P121_ORDINARY_FORWARD_PICK n=' in line]
result['ordinaryNearWitness']=[line for line in allLogs.splitlines() if 'P121_ORDINARY_NEAR_PICK n=' in line]
result['scalarExpressionUsed']=allLogs.count('P121_EXPR_SCALAR_ACTUAL_USED')
result['targetDigestEnvelopeWitness']=[line for line in allLogs.splitlines() if 'P121_TARGET_DIGEST_ENVELOPE n=' in line]
result['airProof']=[line for line in allLogs.splitlines() if 'P121_AIR_TYPE_PROOF ' in line]
result['airShadow']=[line for line in allLogs.splitlines() if 'P121_AIR_TYPE_SHADOW ' in line]
result['airFastWitness']=[line for line in allLogs.splitlines() if 'P121_AIR_TYPE_FAST ' in line]
result['fairZeroWitness']=[line for line in allLogs.splitlines() if 'P121_FAIR_ZERO_PICK n=' in line]
result['selectedNativeWitness']=[line for line in allLogs.splitlines() if 'P121_SELECTED_NATIVE_VERIFY' in line]
result['closeRollDeferrals']=[line for line in allLogs.splitlines() if 'P121_CLOSE_ROLL_DEFER' in line]
result['rollPressureWitness']=[line for line in allLogs.splitlines() if 'P121_ROLL_HEAP_' in line]
result['fullTailAdmissions']=[line for line in allLogs.splitlines() if 'P121_FULL_TAIL_ADMITTED' in line]
result['fullTailSnapshots']=[line for line in allLogs.splitlines() if 'P121_FULL_TAIL_SNAPSHOT' in line]
result['fullTailSeals']=[line for line in allLogs.splitlines() if 'P121_FULL_TAIL_SEAL' in line]
result['thinMemoryAdmission']=[line for line in allLogs.splitlines() if 'P121_THIN_MEMORY_ADMITTED' in line]
result['thinMemoryPut']=[line for line in allLogs.splitlines() if 'P121_THIN_MEMORY_PUT' in line]
result['thinMemoryGet']=[line for line in allLogs.splitlines() if 'P121_THIN_MEMORY_GET' in line]
result['thinMemorySpill']=[line for line in allLogs.splitlines() if 'P121_THIN_MEMORY_SPILL' in line]
result['expressionScratchClasses']=[line for line in allLogs.splitlines() if 'P121_EXPR_SCRATCH_CLASS' in line]
result['expressionScratchShadows']=[line for line in allLogs.splitlines() if 'P121_EXPR_SCRATCH_SHADOW' in line]
result['rawRouteMode']=os.environ['PNX_RAW_ROUTE']
result['rawRouteCalls']=max(map(int,re.findall(r'P121_RAW_FRAME_ROUTE n=(\d+)',s)),default=0)
result['rawRouteShadows']=s.count('P121_RAW_FRAME_ROUTE_SHADOW')
# Keep original mountable-marker condition separately visible. No marker is fabricated.
result['coldMountableMarkerGate']=bool(result['freshCompactMode']=='true' and result['freshMountableBytes'] and result['coldMountableBytes'] and all(x[3]=='true' for x in result['freshMountableBytes']+result['coldMountableBytes']))
(p/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
