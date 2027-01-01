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
auto_tick_limit=os.environ['PNX_AUTO_TICK_LIMIT'];assert auto_tick_limit in ('default','4')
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
serverlog=p/'server.log';started=time.monotonic();server=None;clients={};files={};spawn={};samples={};teleports={};startup=None;state='STARTUP_TIMEOUT';armed=False;error=None;motionLogStart=None;motionLogEnd=None
names=['R16FixtureA','R16FixtureB'] if os.environ['PNX_DUAL']=='true' else ['R16FixtureA']
def cmd(*lines):
 for line in lines:server.stdin.write((line+'\n').encode())
 server.stdin.flush()
def read(name):return (p/(name+'.log')).read_text(errors='replace')
with serverlog.open('wb') as l:
 server=subprocess.Popen(native_prefix()+[str(java),'-XX:ActiveProcessorCount=3','-Xms512m','-Xmx'+os.environ['PNX_HEAP']+'m','-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.fixture.computeWorkers='+os.environ['PNX_COMPUTE'],'-Dpnxterra.rle.base=true','-Dpnxterra.stable.memo=true','-Dpnxterra.stable.memo.shadow='+str(os.getenv('PNX_MEMO')=='shadow').lower(),'-Dpnxterra.shared.column=true','-Dpnxterra.explicit.view.cap='+os.environ['PNX_CAP'],'-Dpnxterra.explicit.near.reserve='+os.environ['PNX_RESERVE'],'-Dpnxterra.prefetch.near='+os.environ['PNX_PREFETCH_NEAR'],'-Dpnxterra.light.debt='+os.environ['PNX_LIGHT_DEBT'],'-Dpnxterra.fixture.portalTargetLocalTrace=true','-Dpnxterra.light.multiDebt='+os.environ['PNX_MULTI_DEBT'],'-Dpnxterra.light.initialCohort=true','-Dpnxterra.fixture.emptyTailReadmission='+os.getenv('PNX_EMPTY_TAIL_RETRY','false'),'-Dpnxterra.fixture.batchStableDelta=true','-Dpnxterra.fixture.rawTargetDigest='+str(os.environ['PNX_RAW_DIGEST']!='off').lower(),'-Dpnxterra.fixture.rawTargetDigestShadow='+str(os.environ['PNX_RAW_DIGEST']=='shadow').lower(),'-Dpnxterra.fixture.persistTiming=true','-Dpnxterra.fixture.rawFrameRoute='+os.environ['PNX_RAW_ROUTE'],'-Dpnxterra.fixture.rawFrameRouteShadow='+os.environ['PNX_RAW_ROUTE'],'-Dpnxterra.fixture.fastSparseTarget='+os.environ['PNX_SPARSE_FAST'],'-Dpnxterra.fixture.leafBoundaryFence=true','-Dpnxterra.fixture.erosionCertificate=true','-Dpnxterra.fixture.thinPlacementMemory='+os.environ['PNX_THIN_MEMORY'],'-Dpnxterra.fixture.fullTailMemory='+os.environ['PNX_FULL_TAIL_MEMORY'],'-Dpnxterra.fixture.aggregateIndexAdmission='+os.environ['PNX_AGG_ADMISSION'],'-Dpnxterra.fixture.fastSmallMemory='+os.environ['PNX_FAST_SMALL_MEM'],'-Dpnxterra.fixture.rollHeapPressureRelief='+os.environ.get('PNX_ROLL_RELIEF','true'),'-Dpnxterra.fixture.selectedLookupEnvelope='+os.environ['PNX_LOOKUP_ENVELOPE'],'-Dpnxterra.fixture.targetDigestEnvelope='+os.environ['PNX_TARGET_DIGEST'],'-Dpnxterra.fixture.selectedNativeVerify='+os.environ['PNX_SELECTED_VERIFY'],'-Dpnxterra.fixture.fastCanonicalAirType='+os.environ['PNX_FAST_AIR'],'-Dpnxterra.fixture.fastCanonicalAirTypeShadow='+os.environ['PNX_FAST_AIR'],'-Dpnxterra.explicit.fairZeroDemand='+os.environ['PNX_FAIR_ZERO'],'-Dpnxterra.fixture.expressionScalar='+str(os.environ['PNX_EXPR_SCALAR']!='off').lower(),'-Dpnxterra.fixture.seedContextUnused='+os.environ['PNX_SEED_UNUSED'],'-Dpnxterra.fixture.preciseGridSources='+os.environ['PNX_PRECISE_GRID'],'-Dpnxterra.fixture.exactNoiseMemo='+os.environ['PNX_SCOPED_MEMO'],'-Dpnxterra.fixture.exactNoiseMemoNativeMath='+os.environ['PNX_NATIVE_MATH'],'-Dpnxterra.fixture.exactNoiseMemoExtraGraph='+os.environ['PNX_EXTRA_GRAPH'],'-Dpnxterra.fixture.exactNoiseMemoLarger='+os.environ['PNX_MEMO_LARGER'],'-Dpnxterra.fixture.directExpressionMemoCandidate=true','-Dpnxterra.fixture.directExpressionMemo='+os.environ['PNX_DIRECT_EXPR_MEMO'],'-Dpnxterra.fixture.exactNoiseMemoShadow='+os.environ['PNX_SCOPED_MEMO'],'-Dpnxterra.fixture.refinedRootCompare=true','-Dpnxterra.fixture.seedContextUnusedShadow='+os.environ['PNX_SEED_UNUSED'],'-Dpnxterra.fixture.expressionScratch='+str(os.environ['PNX_EXPR_SCRATCH']!='off').lower(),'-Dpnxterra.fixture.expressionScratchShadow='+str(os.environ['PNX_EXPR_SCRATCH']=='shadow').lower(),'-Dpnxterra.fixture.asciiValidation='+os.environ['PNX_ASCII_CONTROL'],'-Dpnxterra.fixture.asciiValidationShadow='+os.environ['PNX_ASCII_CONTROL'],'-Dpnxterra.fixture.controlScratch='+os.environ['PNX_ASCII_CONTROL'],'-Dpnxterra.fixture.routingScratch=true','-Dpnxterra.fixture.anchorWeightSize=true','-Dpnxterra.fixture.anchorStagingWait='+os.environ['PNX_ANCHOR_STAGING_WAIT'],'-Dpnxterra.fixture.incrementalPreflightSize='+os.environ['PNX_PREFLIGHT_DELTA'],'-Dpnxterra.fixture.asciiSelectedRows='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.asciiSelectedRowsShadow='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.reuseSelectedPayload='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.reuseSelectedPayloadShadow='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.stablePlacementIdentity='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.stablePlacementIdentityShadow='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.compactLocator='+os.environ['PNX_COMPACT_FIRST'],'-Dpnxterra.explicit.near.elastic='+os.environ['PNX_ELASTIC'],'-Dpnxterra.explicit.realForward='+os.environ['PNX_REAL_FORWARD'],'-Dpnxterra.explicit.ordinaryNearFirst=true','-Dpnxterra.explicit.ordinaryForwardCap='+os.environ['PNX_FORWARD_CAP'],'-Dpnxterra.fixture.startupInventoryTrace=true','-Dpnxterra.fixture.savedStoragePriorityTrace=true','-Dpnxterra.fixture.savedStoragePriority='+os.environ['PNX_SAVED_STORAGE_PRIORITY'],'-Dpnxterra.fixture.compositeJournal=true','-Dpnxterra.fixture.retireDerived=true','-Dpnxterra.fixture.deferDerived=true','-Dpnxterra.fixture.rollBytes=8388608','-Dpnxterra.completion.lane='+os.environ['PNX_COMPLETION_LANE'],'-Dpnxterra.readback.singlePass='+str(os.getenv('PNX_READBACK')!='off').lower(),'-Dpnxterra.readback.singlePass.shadow='+str(os.getenv('PNX_READBACK')=='shadow').lower(),'-Dpnxterra.cellvalue.vertical.certificate='+os.environ['PNX_CERT'],'-Dpnxterra.shared.column.shadow='+str(os.getenv('PNX_MEMO')=='shadow').lower(),'-Dpnxterra.rle.base.shadow='+str(os.getenv('PNX_MEMO')=='shadow').lower(),'-jar',str(jar),'--disable-ansi'],cwd=root,env=env,stdin=subprocess.PIPE,stdout=l,stderr=subprocess.STDOUT,preexec_fn=lambda:os.sched_setaffinity(0,server_affinity))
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
   while server.poll() is None and time.monotonic()-begin<620:
    t=time.monotonic()
    logs={name:read(name) for name in names}
    current=serverlog.read_text(errors='replace')
    for name in names:
     if name not in spawn and 'LOCAL_TERRA_SPAWN_PACKET_PASS' in logs[name]:
      spawn[name]=round(t-begin,3);print('DIRECT_SPAWN_SECONDS',name,spawn[name],flush=True)
    if len(spawn)==len(names) and joint is None:
     joint=t
     (root/'.fixture-write-inventory').write_text('isolated native player inventory witness\n')
     for i,name in enumerate(names):
      z=0 if i==0 else 3
      cmd('gamemode creative '+name,f'tp {name} 0 130 {z}')
      teleports[name]={'x':0,'y':130,'z':z,'secondsFromSpawn':round(t-begin-spawn[name],3)}
    if joint is not None and t-joint>=5 and not armed:
     (root/'.begin-native-motion').write_text('disposable joint real native motion\n');armed=True;motionLogStart=len(current)
    for name in names:
     data=logs[name];starts=re.findall(r'LOCAL_MOTION_PHASE_START mode=(\S+)',data);ends=re.findall(r'LOCAL_MOTION_PHASE_END mode=(\S+)',data)
     if len(starts)>len(ends):
      mode=starts[-1]
      latest=re.findall(r'R16_MOTION_POS name='+name+r' x=([-0-9.]+) y=([-0-9.]+) z=([-0-9.]+) flying=(true|false)',current)
      if latest:
       x,y,z,fly=latest[-1];coords={(int(xx),int(zz)) for xx,zz in re.findall(r'LOCAL_RECEIVED_COORD (-?\d+) (-?\d+) bytes=',data)}
       cx,cz=int(float(x)//16),int(float(z)//16)
       near={(cx+dx,cz+dz) for dx in range(-1,2) for dz in range(-1,2)}
       samples.setdefault(name,{}).setdefault(mode,[]).append({'x':float(x),'z':float(z),'fly':fly=='true','near3x3':len(near&coords)})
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
  phases.append({'mode':mode,'packetRate':round((int(after)-int(before))/float(seconds),3),'actualForwardBlocks':round(distance,3),'flyingSamples':sum(t['fly'] for t in rows),'sampleCount':len(rows),'minNear3x3':min((t['near3x3'] for t in rows),default=0),'window6sMin':w,'window6sCount':n,'window6sBelowSix':below,'window6sZero':zero,'corrections':int(corrections)})
 return {'spawnSeconds':spawn.get(name),'clientExit':clients[name].returncode,'receivedCoords':c.count('LOCAL_RECEIVED_COORD'),'decodePass':'LOCAL_CLIENT_DECODE_GATE_PASS' in c,'phases':phases,'clientTail':c.splitlines()[-8:]}
identityRows=re.findall(r'P121_LOCAL_IDENTITY name=(\S+) uuid=([\w-]+)',s)
identities=dict(identityRows)
onlineSamples=[tuple(map(int,m)) for m in re.findall(r'P121_LOCAL_DUAL connected=(\d+) distinct=(\d+) online=(\d+)',s)]
window=s[motionLogStart:motionLogEnd] if motionLogStart is not None else ''
ticks=[(float(ms),float(tps)) for ms,tps in re.findall(r'P121_TICK_SAMPLE intervalMs=([0-9.]+) tps=([0-9.]+)',window)]
jointSamples=[tuple(map(int,m)) for m in re.findall(r'P121_LOCAL_DUAL connected=(\d+) distinct=(\d+) online=(\d+)',window)]
intervals=sorted(t[0] for t in ticks)
result={'scope':'actual fresh no-prewarm isolated Bedrock protocol clients, ordinary native self-signed token with blank XUID, no auth changes beyond frozen diagnostic fixture; no Nexuz or phone','dual':len(names)==2,'startupSeconds':startup,'firstJoinNoPrewarm':True,'state':state,'error':error,'serverExit':server.returncode,'identityRows':identityRows,'distinctIdentityCount':len(set(identities.values())),'maxSimultaneousOnline':max((c for a,b,c in onlineSamples),default=0),'simultaneousDistinctWitness':any(a>=len(names) and b>=len(names) and c>=len(names) for a,b,c in jointSamples),'players':{name:motionEvidence(name) for name in clients},'teleports':teleports,'cpuAffinity':sorted(server_affinity),'minTickTps':min((x[1] for x in ticks),default=0),'p95TickIntervalMs':intervals[min(len(intervals)-1,int(.95*len(intervals)))] if intervals else 99999,'generationErrors':[line[:300] for line in s.splitlines() if ('Chunk generation task ' in line and 'failed for chunk' in line) or 'GENERATION_IDENTITY_REFUSED' in line or 'Durable prephysics projected-cell hash mismatch' in line or 'Detached source plan failed' in line or 'Terra population failed' in line or 'Durable target persistence failed' in line or 'Exception while unloading/saving level' in line or 'severity=ERROR' in line]}
result['functionalPass']=state=='CLIENT_PASS' and result['serverExit']==0 and result['simultaneousDistinctWitness'] and not result['generationErrors']
result['strictMotionGate']=result['functionalPass'] and all(len(v['phases'])==2 and all(t['packetRate']>=1 and t['window6sMin']>=6 and t['minNear3x3']==9 and t['flyingSamples']>0 and t['actualForwardBlocks']>=(85 if t['mode']=='slow-flight' else 170) for t in v['phases']) for v in result['players'].values()) and result['minTickTps']>=18 and result['p95TickIntervalMs']<=1250
# Reopen same saved test world without changing seed, generator, identity files, or resource state.
# The second pair sends fresh real local login tokens for the same names; both
# must be alive simultaneously and their native name index and UUIDs agree.
def indexMap(log):
 return {name:uuid for name,uuid,ok in re.findall(r'P121_LOCAL_NAME_INDEX name=(\S+) uuid=([\w-]+) matched=(true|false)',log) if ok=='true'}
def inventoryMap(log):
 return {n:[item,int(count)] for n,item,count in re.findall(r'P121_LOCAL_INVENTORY name=(\S+) id=(\S+) count=(\d+)',log)}
def expectedInventory():
 return {'R16FixtureA':['minecraft:apple',3],'R16FixtureB':['minecraft:bread',5]}
def owned_bytes():
 import hashlib
 return {str(f.relative_to(root)):hashlib.sha256(f.read_bytes()).hexdigest()
         for f in root.rglob('*') if f.is_file() and (f.name.endswith('.generation-policy') or (f.name.endswith('.wal') and f.stat().st_size>0 and '.epochs' in str(f.parent)))}
def stopped_audit(log):
 cp=f'{p/"probe-classes"}:{root/"plugins"/"PNX-Terra-1.0.0.jar"}:{jar}'
 proc=subprocess.run([str(java),'-XX:ActiveProcessorCount=3','-Xmx512m','-cp',cp,'org.powernukkitx.terra.crosschunk.journal.StoppedEpochAudit',str(root)],capture_output=True,text=True,timeout=180,preexec_fn=lambda:os.sched_setaffinity(0,server_affinity))
 print(proc.stdout,flush=True)
 if proc.returncode!=0:raise RuntimeError('stopped epoch authority audit: '+proc.stderr[-3000:])
 audit={'wal':{},'active':{},'sealedDerived':[],'acks':{}}
 for line in proc.stdout.splitlines():
  f=line.split('\t')
  if f[0] in ('ACTIVE','SEALED'):
   assert len(f)==6 and f[1] not in audit['wal']
   row={'kind':f[0],'first':int(f[2]),'last':int(f[3]),'bytes':int(f[4]),'sha':f[5]}
   audit['wal'][f[1]]=row
   if f[0]=='ACTIVE':audit['active'][f[1]]=row
  elif f[0]=='ACK_TARGET':
   assert len(f)==6 and re.fullmatch(r'[0-9a-f]{64}',f[5]), f
   k=f'{f[2]},{f[3]}'
   row=[f[1],int(f[4]),f[5]]
   assert all(old[1]!=row[1] for old in audit['acks'].get(k,[])), ('duplicate exact ACK sequence',k,row)
   audit['acks'].setdefault(k,[]).append(row)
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
 (root/'.stage610-prior-acks').write_text('\n'.join(sorted(result['freshStoppedAudit']['acks']))+'\n')
 coldLog=p/'cold-server.log';coldClients={};coldFiles={};coldSpawn={};coldStarted=time.monotonic();coldBoot=None;coldError=None;coldJoint=False;frontierHold=None
 with coldLog.open('wb') as l:
  server=subprocess.Popen(native_prefix()+[str(java),'-XX:ActiveProcessorCount=3','-Xms512m','-Xmx'+os.environ['PNX_HEAP']+'m','-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.fixture.computeWorkers='+os.environ['PNX_COMPUTE'],'-Dpnxterra.rle.base=true','-Dpnxterra.stable.memo=true','-Dpnxterra.stable.memo.shadow='+str(os.getenv('PNX_MEMO')=='shadow').lower(),'-Dpnxterra.shared.column=true','-Dpnxterra.explicit.view.cap='+os.environ['PNX_CAP'],'-Dpnxterra.explicit.near.reserve='+os.environ['PNX_RESERVE'],'-Dpnxterra.prefetch.near='+os.environ['PNX_PREFETCH_NEAR'],'-Dpnxterra.light.debt='+os.environ['PNX_LIGHT_DEBT'],'-Dpnxterra.fixture.portalTargetLocalTrace=true','-Dpnxterra.light.multiDebt='+os.environ['PNX_MULTI_DEBT'],'-Dpnxterra.light.initialCohort=true','-Dpnxterra.fixture.emptyTailReadmission='+os.getenv('PNX_EMPTY_TAIL_RETRY','false'),'-Dpnxterra.fixture.batchStableDelta=true','-Dpnxterra.fixture.rawTargetDigest='+str(os.environ['PNX_RAW_DIGEST']!='off').lower(),'-Dpnxterra.fixture.rawTargetDigestShadow='+str(os.environ['PNX_RAW_DIGEST']=='shadow').lower(),'-Dpnxterra.fixture.persistTiming=true','-Dpnxterra.fixture.rawFrameRoute='+os.environ['PNX_RAW_ROUTE'],'-Dpnxterra.fixture.rawFrameRouteShadow='+os.environ['PNX_RAW_ROUTE'],'-Dpnxterra.fixture.fastSparseTarget='+os.environ['PNX_SPARSE_FAST'],'-Dpnxterra.fixture.leafBoundaryFence=true','-Dpnxterra.fixture.erosionCertificate=true','-Dpnxterra.fixture.thinPlacementMemory='+os.environ['PNX_THIN_MEMORY'],'-Dpnxterra.fixture.fullTailMemory='+os.environ['PNX_FULL_TAIL_MEMORY'],'-Dpnxterra.fixture.aggregateIndexAdmission='+os.environ['PNX_AGG_ADMISSION'],'-Dpnxterra.fixture.fastSmallMemory='+os.environ['PNX_FAST_SMALL_MEM'],'-Dpnxterra.fixture.rollHeapPressureRelief='+os.environ.get('PNX_ROLL_RELIEF','true'),'-Dpnxterra.fixture.selectedLookupEnvelope='+os.environ['PNX_LOOKUP_ENVELOPE'],'-Dpnxterra.fixture.targetDigestEnvelope='+os.environ['PNX_TARGET_DIGEST'],'-Dpnxterra.fixture.selectedNativeVerify='+os.environ['PNX_SELECTED_VERIFY'],'-Dpnxterra.fixture.fastCanonicalAirType='+os.environ['PNX_FAST_AIR'],'-Dpnxterra.fixture.fastCanonicalAirTypeShadow='+os.environ['PNX_FAST_AIR'],'-Dpnxterra.explicit.fairZeroDemand='+os.environ['PNX_FAIR_ZERO'],'-Dpnxterra.fixture.expressionScalar='+str(os.environ['PNX_EXPR_SCALAR']!='off').lower(),'-Dpnxterra.fixture.seedContextUnused='+os.environ['PNX_SEED_UNUSED'],'-Dpnxterra.fixture.preciseGridSources='+os.environ['PNX_PRECISE_GRID'],'-Dpnxterra.fixture.exactNoiseMemo='+os.environ['PNX_SCOPED_MEMO'],'-Dpnxterra.fixture.exactNoiseMemoNativeMath='+os.environ['PNX_NATIVE_MATH'],'-Dpnxterra.fixture.exactNoiseMemoExtraGraph='+os.environ['PNX_EXTRA_GRAPH'],'-Dpnxterra.fixture.exactNoiseMemoLarger='+os.environ['PNX_MEMO_LARGER'],'-Dpnxterra.fixture.directExpressionMemoCandidate=true','-Dpnxterra.fixture.directExpressionMemo='+os.environ['PNX_DIRECT_EXPR_MEMO'],'-Dpnxterra.fixture.exactNoiseMemoShadow='+os.environ['PNX_SCOPED_MEMO'],'-Dpnxterra.fixture.refinedRootCompare=true','-Dpnxterra.fixture.seedContextUnusedShadow='+os.environ['PNX_SEED_UNUSED'],'-Dpnxterra.fixture.expressionScratch='+str(os.environ['PNX_EXPR_SCRATCH']!='off').lower(),'-Dpnxterra.fixture.expressionScratchShadow='+str(os.environ['PNX_EXPR_SCRATCH']=='shadow').lower(),'-Dpnxterra.fixture.asciiValidation='+os.environ['PNX_ASCII_CONTROL'],'-Dpnxterra.fixture.asciiValidationShadow='+os.environ['PNX_ASCII_CONTROL'],'-Dpnxterra.fixture.controlScratch='+os.environ['PNX_ASCII_CONTROL'],'-Dpnxterra.fixture.routingScratch=true','-Dpnxterra.fixture.anchorWeightSize=true','-Dpnxterra.fixture.anchorStagingWait='+os.environ['PNX_ANCHOR_STAGING_WAIT'],'-Dpnxterra.fixture.incrementalPreflightSize='+os.environ['PNX_PREFLIGHT_DELTA'],'-Dpnxterra.fixture.asciiSelectedRows='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.asciiSelectedRowsShadow='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.reuseSelectedPayload='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.reuseSelectedPayloadShadow='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.stablePlacementIdentity='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.stablePlacementIdentityShadow='+os.environ['PNX_SELECTED_ALLOC'],'-Dpnxterra.fixture.compactLocator=true','-Dpnxterra.explicit.near.elastic='+os.environ['PNX_ELASTIC'],'-Dpnxterra.explicit.realForward='+os.environ['PNX_REAL_FORWARD'],'-Dpnxterra.explicit.ordinaryNearFirst=true','-Dpnxterra.explicit.ordinaryForwardCap='+os.environ['PNX_FORWARD_CAP'],'-Dpnxterra.fixture.startupInventoryTrace=true','-Dpnxterra.fixture.savedStoragePriorityTrace=true','-Dpnxterra.fixture.savedStoragePriority='+os.environ['PNX_SAVED_STORAGE_PRIORITY'],'-Dpnxterra.fixture.compositeJournal=true','-Dpnxterra.fixture.retireDerived=true','-Dpnxterra.fixture.deferDerived=true','-Dpnxterra.fixture.rollBytes=8388608','-Dpnxterra.completion.lane='+os.environ['PNX_COMPLETION_LANE'],'-Dpnxterra.readback.singlePass='+str(os.getenv('PNX_READBACK')!='off').lower(),'-Dpnxterra.readback.singlePass.shadow='+str(os.getenv('PNX_READBACK')=='shadow').lower(),'-Dpnxterra.cellvalue.vertical.certificate='+os.environ['PNX_CERT'],'-Dpnxterra.shared.column.shadow='+str(os.getenv('PNX_MEMO')=='shadow').lower(),'-Dpnxterra.rle.base.shadow='+str(os.getenv('PNX_MEMO')=='shadow').lower(),'-jar',str(jar),'--disable-ansi'],cwd=root,env=env,stdin=subprocess.PIPE,stdout=l,stderr=subprocess.STDOUT,preexec_fn=lambda:os.sched_setaffinity(0,server_affinity))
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
     holdSeconds=time.monotonic()-jointAt
     counts={n:(p/('cold-'+n+'.log')).read_text(errors='replace').count('LOCAL_RECEIVED_COORD ') for n in names}
     if holdSeconds>=3 and (min(counts.values())>=100 or holdSeconds>=90) and not coldJoint:
      frontierHold={'seconds':round(holdSeconds,3),'packetCounts':counts,'stationaryCorpusTargetMet':min(counts.values())>=100}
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
 coldResult={'bootSeconds':coldBoot,'spawns':coldSpawn,'stationaryHoldAfterSpawn':frontierHold,'identityRows':coldIds,'nameIndex':coldIndex,'jointWitness':coldJoint,'serverExit':server.returncode,'error':coldError,'clients':{name:{'exit':c.returncode,'pass':'LOCAL_RECONNECT_PASS' in (p/('cold-'+name+'.log')).read_text(errors='replace')} for name,c in coldClients.items()}}
 coldResult['inventory']=inventoryMap(cl);coldResult['inventoryGate']=coldResult['inventory']==expectedInventory() and 'P121_LOCAL_INVENTORY_SEEDED' not in cl
 afterOwned=owned_bytes()
 coldResult['stoppedAudit']=stopped_audit(cl)
 coldResult['priorRawAndReceiptUnchanged']=prior_bytes_exact(beforeOwned,afterOwned,result['freshStoppedAudit'],coldResult['stoppedAudit'])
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


# Stage609: exact read-only startup attribution. Times are monotonic within each JVM;
# only link same-thread inventory records whose brackets fit an observed open.
def startupScan(log):
 invFields=('id','thread','begin','end','dirs','files','committed','scratch','bytes','stores')
 openFields=('thread','begin','inventoryBegin','inventoryEnd','sessionBegin','sessionEnd','mountBegin','end','epoch','sealed','total')
 def rows(tag,fields):
  return [dict(zip(fields,map(int,m))) for m in re.findall(tag+' '+r' '.join(x+r'=(-?\d+)' for x in fields),log)]
 scans=rows('P121_STARTUP_INVENTORY',invFields)
 opens=rows('P121_STARTUP_OPEN',openFields)
 native=[(int(a),int(b),int(c)) for a,b,c in re.findall(r'COMPOSITE_RUNTIME_OPEN epoch=(\d+) sealed=(\d+) total=(\d+) mountMs=[0-9.]+',log)]
 errors=[]
 if log.count('P121_STARTUP_INVENTORY ')!=len(scans) or 'P121_STARTUP_INVENTORY_CAP' in log:errors.append('invalid/capped inventory')
 if log.count('P121_STARTUP_OPEN ')!=len(opens) or not opens or [tuple(o[k] for k in ('epoch','sealed','total')) for o in opens]!=native:errors.append('invalid/missing exact native open')
 if [s['id'] for s in scans]!=list(range(1,len(scans)+1)):errors.append('inventory sequence gap')
 if any(s['begin']>s['end'] or min(s[k] for k in ('dirs','files','committed','scratch','bytes','stores'))<0 or s['dirs']<1 or s['files']!=s['committed']+s['scratch'] for s in scans):errors.append('inventory count invalid')
 def millis(a,b):return round((b-a)/1e6,3)
 for o in opens:
  bounds=[o[k] for k in ('begin','inventoryBegin','inventoryEnd','sessionBegin','sessionEnd','mountBegin','end')]
  if bounds!=sorted(bounds) or not 0<=o['sealed']<=o['total']:errors.append('invalid open timing')
  matching=[s for s in scans if s['thread']==o['thread'] and o['begin']<=s['begin']<=s['end']<=o['end']]
  pre=[s for s in matching if o['inventoryBegin']<=s['begin']<=s['end']<=o['inventoryEnd']]
  if len(pre)!=1:errors.append('missing exact pre-mount root inventory')
  if any(a['end']>b['begin'] for a,b in zip(matching,matching[1:])):errors.append('overlapping same-thread inventory')
  o['totalMs']=millis(o['begin'],o['end'])
  o['preInventoryMs']=millis(o['inventoryBegin'],o['inventoryEnd'])
  o['sessionMs']=millis(o['sessionBegin'],o['sessionEnd'])
  o['mountMs']=millis(o['mountBegin'],o['end'])
  o['sameThreadInventoryMs']=round(sum(millis(s['begin'],s['end']) for s in matching),3)
  o['preInventory']=pre
  o['allLinkedInventory']=matching
  o['activeReplayFrames']=o['total']-o['sealed']
 return {'errors':errors,'opens':opens,'scans':scans}
result['startupInventory']={'freshBootSeconds':startup,'coldBootSeconds':result['coldReconnect']['bootSeconds'],'fresh':startupScan(s),'cold':startupScan(coldText)}

result['seed']=seed
result['leafFence']=True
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

# Stage610 measurement only. Leave original first-join/motion/frontier-cold raw
# and recovery proof untouched, then boot exactly the same saved world a second
# time, without repositioning. A later same-process reconnect is timed separately.
def persistedCoords(log):
 return {f'{x},{z}' for x,z in re.findall(r'Cross-chunk target persisted chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]',log)}
def plain(log):
 return re.sub(r'\x1b\[[0-9;]*m','',log)
def bootPhases(log):
 t=plain(log)
 vals=[float(x) for x in re.findall(r'Loaded config pack "[^"]+" [^\n]+ in ([0-9.]+)ms\.',t)]
 done=[float(x) for x in re.findall(r'Done \(([0-9.]+)s\)!',t)]
 # These are actual native logged intervals, not a reconstruction from sampling.
 assert len(vals)==1 and len(done)==1 and vals[0]>0 and done[0]>0,(vals,done)
 return {'packLoadMs':vals[0],'serverDoneSeconds':done[0]}
def packetEvidence(client,oldAcks,newAcks):
 marker=list(re.finditer(r'LOCAL_TERRA_SPAWN_PACKET_PASS distinctChunks=(\d+) atNanos=(\d+)',client))
 start=list(re.finditer(r'LOCAL_START_GAME pos=\(([-0-9.]+), ([-0-9.]+), ([-0-9.]+)\) atNanos=(\d+)',client))
 assert len(marker)==len(start)==1, ('missing real client time/position',len(marker),len(start))
 m=marker[0];b=start[0]
 at=int(m[2]);started=int(b[4])
 allRows=[(f'{x},{z}',int(ns)) for x,z,ns in re.findall(r'LOCAL_RECEIVED_COORD (-?\d+) (-?\d+) bytes=\d+ atNanos=(\d+)',client)]
 rows=[(k,t) for k,t in allRows if t<=at]
 coords={k for k,t in rows}; assert len(coords)==len(rows) and len(rows)>=int(m[1]) and rows
 ordered=sorted(t for k,t in rows)
 # Java threads can interleave marker/packet stdout; classify by same JVM monotonic time.
 assert started<=ordered[0]<=ordered[-1]<=at
 old=set(oldAcks);new=set(newAcks)-old
 unknown=coords-old-new
 assert not unknown, ('nonempty native packet without selected durable ACK at stopped audit',unknown)
 # Native ACKs that were already present before this phase remain identical.
 repeat=sorted(k for k in coords&old if newAcks.get(k)!=oldAcks[k])
 return {'position':[float(b[1]),float(b[2]),float(b[3])],'spawnPacketCount':int(m[1]),'preMarkerPackets':len(coords),'oldAckPackets':len(coords&old),'newAckPackets':len(coords&new),'unknownPackets':len(unknown),'repeatAckCoords':repeat,'allOld':coords<=old and not repeat,'packetCoords':sorted(coords),'startGameToSpawnPacketMs':round((at-started)/1e6,3),'firstPacketToSpawnPacketMs':round((at-ordered[0])/1e6,3),'firstToLastPreMarkerMs':round((ordered[-1]-ordered[0])/1e6,3),'packetAfterMarkerTimestamp':sum(t>at for k,t in allRows)}
def serverJoinEvidence(log,name):
 log=plain(log)
 rows=[line for line in log.splitlines() if name in line and ('logged in with entity' in line or 'joined the game' in line)]
 assert len(rows)==2 and 'logged in with entity' in rows[0] and 'joined the game' in rows[1], (name,rows)
 import datetime
 stamps=[datetime.datetime.strptime(row[:8],'%H:%M:%S') for row in rows]
 return {'serverLoginToJoinSecondsCoarse':int((stamps[1]-stamps[0]).total_seconds())%86400,'loginLog':rows[0],'joinLog':rows[1]}
def exactPositionSame(a,b):
 # StartGame uses eye-height offset consistently; x/z stable and y within one block.
 return abs(a[0]-b[0])<0.125 and abs(a[1]-b[1])<1.01 and abs(a[2]-b[2])<0.125
def rawAcksUnchanged(prior,after):
 return all(after.get(k,[])[:len(v)]==v for k,v in prior.items())

# Stage619: exact actual worker entry/finish and synchronous native calls.
# Only stopped-audit prior ACK coordinates are selected. Timing is local JVM
# monotonic time; no wall-clock or client-clock subtraction.
def savedStorageEvidence(log,rows=(),oldPacket=()):
 probePattern=r'P121_SAVED_STORAGE_PROBE n=(\d+) enabled=(true|false) attempts=(\d+) positive=(\d+) errors=(\d+) ns=([0-9,]+)'
 submitPattern=r'P121_SAVED_STORAGE_SUBMIT n=(\d+) enabled=(true|false) x=(-?\d+) z=(-?\d+) id=(-?\d+) tier=(\d+) score=(\d+) lane=(preferred|oldest|overflow|ordinary) slot=(-?\d+) ns=(-?\d+) ageNs=(\d+) probeNs=(\d+)'
 probes=[(int(n),flag,int(attempts),int(pos),int(err),list(map(int,ns.split(',')))) for n,flag,attempts,pos,err,ns in re.findall(probePattern,log)]
 fields=('n','enabled','x','z','id','tier','score','lane','slot','ns','ageNs','probeNs')
 submits=[dict(zip(fields,[int(q[0]),q[1],*map(int,q[2:7]),q[7],*map(int,q[8:])])) for q in re.findall(submitPattern,log)]
 errors=[]
 admissionPattern=r'P121_SAVED_STORAGE_ADMISSION n=(\d+) roots=(\d+) ordered=(\d+) scanned=(\d+) missing=(\d+) discarded=(\d+) resolved=(\d+) state=(\d+) unretained=(\d+) provider=(\d+) attempted=(\d+) budget=(true|false)'
 scorePattern=r'P121_SAVED_STORAGE_SCORE0 n=(\d+) roots=(\d+) root=(true|false) closure=(true|false) login=(true|false) hint=(true|false)'
 admissions=[dict(zip(('n','roots','ordered','scanned','missing','discarded','resolved','state','unretained','provider','attempted','budget'),[*map(int,q[:-1]),q[-1]=='true'])) for q in re.findall(admissionPattern,log)]
 scores0=[dict(zip(('n','roots','root','closure','login','hint'),[*map(int,q[:2]),*(v=='true' for v in q[2:])])) for q in re.findall(scorePattern,log)]
 if log.count('P121_SAVED_STORAGE_ADMISSION n=')!=len(admissions) or log.count('P121_SAVED_STORAGE_SCORE0 n=')!=len(scores0):errors.append('malformed storage eligibility record')
 for q in admissions:
  if q['ordered']>q['roots'] or q['scanned']>q['ordered'] or q['scanned']!=sum(q[k] for k in ('missing','discarded','resolved','state','unretained','provider','attempted')) or q['attempted']>16:errors.append('invalid storage eligibility partition')
 enabled=os.environ['PNX_SAVED_STORAGE_PRIORITY']
 if log.count('P121_SAVED_STORAGE_PROBE n=')!=len(probes) or log.count('P121_SAVED_STORAGE_SUBMIT n=')!=len(submits):errors.append('malformed storage priority record')
 if 'P121_SAVED_STORAGE_PROBE_CAPPED' in log or 'P121_SAVED_STORAGE_SUBMIT_CAPPED' in log or 'P121_SAVED_STORAGE_PLAN_CAPPED' in log:errors.append('bounded proof capped')
 if any(flag!=enabled or not 1<=attempts<=16 or len(ns)!=attempts or not 0<=pos<=attempts or not 0<=err<=attempts or any(v<0 for v in ns) for _,flag,attempts,pos,err,ns in probes):errors.append('invalid actual native probe')
 for q in submits:
  q['coord']=f"{q['x']},{q['z']}"
  if q['enabled']!=enabled or q['tier'] not in (3,4) or q['ageNs']>200000000 or q['probeNs']<0 or (enabled=='true' and q['score']!=q['tier']) or (enabled=='false' and q['score']<20):
   errors.append('invalid actual native submit score')
  if q['lane'] in ('preferred','oldest') and not 0<=q['slot']<64:errors.append('invalid actual dispatch lane')
 times=sorted(v for p in probes for v in p[-1])
 real=[r for r in rows if r['event']=='storage' and r['value']==1 and r['coord'] in oldPacket]
 entries=[r for r in rows if r['event']=='entry' and r['stage']==0 and r['coord'] in oldPacket]
 linked=[q for q in submits if any(r['coord']==q['coord'] and r['id']==q['id'] and r['created']>=q['ns'] and any(e['coord']==q['coord'] and e['id']==q['id'] and q['ns']<=e['ns']<=r['created'] for e in entries) for r in real)]
 return {'errors':errors,'effectiveRows':re.findall(r'P121_SAVED_STORAGE_EFFECTIVE enabled=(true|false)',log),'admissionSamples':admissions,'state0Samples':scores0,'probeRows':len(probes),'attempts':sum(p[2] for p in probes),'positive':sum(p[3] for p in probes),'probeErrors':sum(p[4] for p in probes),'probeP50Us':round(times[len(times)//2]/1000,3) if times else None,'probeP95Us':round(times[min(len(times)-1,int(len(times)*.95))]/1000,3) if times else None,'probeMaxUs':round(times[-1]/1000,3) if times else None,'submits':len(submits),'preferred':sum(q['lane']=='preferred' for q in submits),'matchedActualDeliveredNativeReads':len(linked),'matchedPreferred':sum(q['lane']=='preferred' for q in linked),'matchedNear':sum(q['tier']==3 for q in linked),'examples':linked[:8]}

def savedNativeTrace(log,prior,players):
 fields=('event','x','z','id','stage','created','ns','elapsed','value','flags')
 pattern=r'P121_SAVED_NATIVE_TRACE event=(entry|finish|storage|lighting) x=(-?\d+) z=(-?\d+) id=(-?\d+) stage=(\d+) created=(-?\d+) ns=(-?\d+) elapsed=(-?\d+) value=(-?\d+) flags=(\d+)'
 rows=[dict(zip(fields,[m[0]]+list(map(int,m[1:])))) for m in re.findall(pattern,log)]
 errors=[]
 if log.count('P121_SAVED_NATIVE_TRACE event=')!=len(rows) or 'P121_SAVED_NATIVE_TRACE_ERROR' in log:errors.append('invalid/capped native trace')
 oldPacket={k for player in players.values() for k in player['packetCoords']} & set(prior)
 for row in rows:
  row['coord']=f"{row['x']},{row['z']}"
  if row['coord'] not in prior or row['elapsed']<0 or row['ns']-row['created']!=row['elapsed'] or row['flags'] not in range(64):
   errors.append('invalid native row coordinate/timing/flags')
  if row['event'] in ('storage','lighting') and row['value'] not in (0,1):errors.append('invalid native call outcome')
  if row['event']=='storage' and (row['stage']!=0 or not row['flags']&1):errors.append('persistent call did not resolve storage')
  if row['event']=='lighting' and row['stage']!=8:errors.append('lighting stage mismatch')
 def stats(values):
  v=sorted(values)
  return {'n':len(v),'p50Ms':round(v[len(v)//2]/1e6,3),'p95Ms':round(v[min(len(v)-1,int(len(v)*.95))]/1e6,3),'maxMs':round(v[-1]/1e6,3)} if v else {'n':0}
 target=[r for r in rows if r['coord'] in oldPacket]
 # Match each callback entry to the latest earlier native worker entry with
 # identical coordinate, request creation, stage and object token. Counters
 # retain unmatched callbacks/entries, never fabricate durations.
 entries={}; paired=[]; unmatchedFinish=0
 for row in sorted(target,key=lambda r:r['ns']):
  key=tuple(row[k] for k in ('coord','id','stage','created'))
  if row['event']=='entry':entries.setdefault(key,[]).append(row)
  elif row['event']=='finish':
   pending=entries.get(key,[])
   if not pending:unmatchedFinish+=1;continue
   entry=pending.pop()
   paired.append({'stage':row['stage'],'duration':row['ns']-entry['ns'],'value':row['value'],'suspended':bool(row['flags']&32)})
 perStage={}
 for stage in sorted({r['stage'] for r in target if r['event']=='entry'}):
  p=[r for r in paired if r['stage']==stage]
  perStage[str(stage)]={'requestAgeAtEntry':stats([r['elapsed'] for r in target if r['event']=='entry' and r['stage']==stage]),'workerToCallbackEntry':stats([r['duration'] for r in p]),'callbackResults':{str(v):sum(r['value']==v for r in p) for v in sorted({r['value'] for r in p})},'suspendedCallbacks':sum(r['suspended'] for r in p)}
 calls={}
 for event in ('storage','lighting'):
  q=[r for r in target if r['event']==event]
  calls[event]={'successCoords':len({r['coord'] for r in q if r['value']==1}),'falseCoords':len({r['coord'] for r in q if r['value']==0}),'actualCallTime':stats([r['elapsed'] for r in q]),'successfulCallTime':stats([r['elapsed'] for r in q if r['value']==1])}
 assert not errors,errors[:8]
 return {'errors':errors,'allTraceRows':len(rows),'oldPacketCoords':len(oldPacket),'matchedPacketCoords':len({r['coord'] for r in target}),'stages':perStage,'calls':calls,'unmatchedFinish':unmatchedFinish,'unmatchedEntry':sum(map(len,entries.values())),'sampledPacketCoordExamples':[r for r in target[:12]],'savedPriority':savedStorageEvidence(log,rows,oldPacket)}

def runStationary():
 global server
 c0=result['coldReconnect']['stoppedAudit'];f0=result['freshStoppedAudit']
 before=owned_bytes();prior=c0['acks']
 assert prior and rawAcksUnchanged(f0['acks'],prior),'stopped original ACK authority changed'
 # We intentionally keep the prior frontier result separate and never rewrite
 # the player position or world. Only the ordinary prior saved player record
 # and its real native durable ACKs qualify coordinates.
 frontier={}
 for name in names:
  clt=(p/('cold-'+name+'.log')).read_text(errors='replace')
  frontier[name]=packetEvidence(clt,f0['acks'],prior)|serverJoinEvidence(coldText,name)
 for name in names:
  assert not frontier[name]['repeatAckCoords']
 (root/'.stage610-prior-acks').write_text('\n'.join(sorted(prior))+'\n')
 serverArgs=server.args
 stationLog=p/'stationary-server.log';stationStarted=time.monotonic();boot=None
 def phase(label):
  (root/'.end-reconnect').unlink(missing_ok=True)
  priorLen=len(stationLog.read_bytes());begin=time.monotonic();local={};localFiles={};seen={};jointAt=None;released=False
  try:
   for name in names:
    localFiles[name]=(p/(label+'-'+name+'.log')).open('wb')
    local[name]=subprocess.Popen([str(java),'-XX:ActiveProcessorCount=2','-Xmx512m','-Dpnx.fixture.coTravel='+os.environ['PNX_COTRAVEL'],'-cp',f'{p/"probe-classes"}:{jar}','NativeTerraOfflineSpawnProbe',str(root),str(port),name,'reconnect'],cwd=root,env=env,stdout=localFiles[name],stderr=subprocess.STDOUT)
   while server.poll() is None and time.monotonic()-begin<240:
    t=time.monotonic()
    tail=stationLog.read_bytes()[priorLen:].decode(errors='replace')
    for name in names:
     if name not in seen and 'LOCAL_TERRA_SPAWN_PACKET_PASS' in (p/(label+'-'+name+'.log')).read_text(errors='replace'):
      seen[name]=round(t-begin,3)
    joint=any(tuple(map(int,a))==(len(names),)*3 for a in re.findall(r'P121_LOCAL_DUAL connected=(\d+) distinct=(\d+) online=(\d+)',tail))
    if len(seen)==len(names) and joint:
     if jointAt is None:jointAt=t
     if t-jointAt>=3 and not released:
      (root/'.end-reconnect').write_text('both actual clients spawned and independent online IDs\n');released=True
    if all(c.poll() is not None for c in local.values()) or any(c.poll() not in (0,None) for c in local.values()):break
    time.sleep(.5)
   assert released and len(seen)==len(names) and all(c.poll()==0 for c in local.values()),('stationary real reconnect failed',label,seen)
  finally:
   for c in local.values():
    if c.poll() is None:c.terminate()
   for c in local.values():
    try:c.wait(timeout=15)
    except subprocess.TimeoutExpired:c.kill();c.wait(timeout=15)
   for f in localFiles.values():f.close()
  # Ensure logout and actual fresh login identity; never fake a client or skip login.
  # Wait for the ordinary probe to observe zero connected+online.
  limit=time.monotonic()+15
  while time.monotonic()<limit:
   tail=stationLog.read_bytes()[priorLen:].decode(errors='replace')
   lastLeft=max((tail.rfind(n+' left the game') for n in names),default=-1)
   if all(n+' left the game' in tail for n in names) and 'P121_LOCAL_DUAL connected=0 distinct=0 online=0' in tail[lastLeft:]:break
   time.sleep(.25)
  else:raise RuntimeError('stationary disconnect not witnessed')
  tail=stationLog.read_bytes()[priorLen:].decode(errors='replace')
  assert dict(re.findall(r'P121_LOCAL_IDENTITY name=(\S+) uuid=([\w-]+)',tail))==identities
  assert indexMap(tail)==identities and inventoryMap(tail)==expectedInventory() and 'P121_LOCAL_INVENTORY_SEEDED' not in tail
  assert all('LOCAL_RECONNECT_PASS' in (p/(label+'-'+n+'.log')).read_text(errors='replace') for n in names)
  return {'launchToSpawnSeconds':seen,'serverLog':tail}
 with stationLog.open('wb') as l:
  server=subprocess.Popen(serverArgs,cwd=root,env=env,stdin=subprocess.PIPE,stdout=l,stderr=subprocess.STDOUT,preexec_fn=lambda:os.sched_setaffinity(0,server_affinity))
  try:
   while server.poll() is None and time.monotonic()-stationStarted<180:
    x=stationLog.read_text(errors='replace')
    if 'Done (' in x and 'Opening server on' in x:boot=round(time.monotonic()-stationStarted,3);break
    time.sleep(.5)
   assert boot is not None,'stationary cold boot failed'
   stationary=phase('stationary')
   warm=phase('warm')
  finally:
   if server.poll() is None:
    try:cmd('stop');server.wait(timeout=120)
    except Exception:server.kill();server.wait(timeout=15);raise
 final=stationLog.read_text(errors='replace');after=owned_bytes();audit=stopped_audit(final)
 assert server.returncode==0 and 'P121_HARD_TARGET_CGROUP_ATTACHED' in final
 assert f'P121_PRIOR_ACK_OBSERVATION count={len(prior)}' in final and f'P121_PRIOR_ACK_OBSERVATION count={len(f0["acks"])}' in coldText
 assert not audit['sealedDerived'] and prior_bytes_exact(before,after,c0,audit) and rawAcksUnchanged(prior,audit['acks'])
 assert not any(w in final for w in ('COMPOSITE_DERIVED_ASYNC_FAILURE','GENERATION_IDENTITY_REFUSED','Durable prephysics projected-cell hash mismatch','Terra population failed','Durable target persistence failed','Exception while unloading/saving level','severity=ERROR'))
 assert not re.search(r'Chunk generation task [^\n]*failed for chunk',final)
 for label,info in [('stationary',stationary),('warm',warm)]:
  log=info.pop('serverLog')
  info['actualNewPersistedTargets']=sorted(persistedCoords(log))
  info['priorAckReadiness']=[line for line in log.splitlines() if 'P121_PRIOR_ACK_READINESS ' in line]
  info['players']={}
  for n in names:
   row=packetEvidence((p/(label+'-'+n+'.log')).read_text(errors='replace'),prior,audit['acks'])|serverJoinEvidence(log,n)
   assert exactPositionSame(frontier[n]['position'],row['position']), ('player position changed',label,n,frontier[n]['position'],row['position'])
   assert not row['repeatAckCoords'],('delivered previously acknowledged target regenerated',label,n,row)
   info['players'][n]=row
  info['nativeTrace']=savedNativeTrace(log,prior,info['players'])
  info['allPriorDurable']=all(row['allOld'] for row in info['players'].values())
  # This is deliberately labelled frontier/mixed rather than "warm" if any
  # required packets were not ACKed before the second cold boot.
  info['classification']='saved-region' if info['allPriorDurable'] else 'mixed-or-frontier'
 return {'pass':True,'bootSeconds':boot,'nativeBootFresh':bootPhases(s),'nativeBootFrontier':bootPhases(coldText),'nativeBootStationary':bootPhases(final),'frontier':frontier,'frontierHoldAfterMeasuredSpawn':result['coldReconnect']['stationaryHoldAfterSpawn'],'frontierPriorAckReadiness':[line for line in coldText.splitlines() if 'P121_PRIOR_ACK_READINESS ' in line],'frontierNativeTrace':savedNativeTrace(coldText,f0['acks'],frontier),'stationaryProcessNativeTrace':savedNativeTrace(final,prior,stationary['players']),'stationary':stationary,'warm':warm,'priorAckCoords':len(prior),'finalAckCoords':len(audit['acks']),'finalAckPrefixUnchanged':True,'finalStoppedAudit':audit}
result['stationaryReconnect']=runStationary() if result['combinedRecoveryAcceptance'] and result['inventoryAcceptance'] else {'pass':False}
assert 'P121_SAVED_NATIVE_TRACE event=' not in s and 'P121_SAVED_NATIVE_TRACE_ERROR' not in s, 'fresh unassisted trace must be silent'

result['freshSavedPriority']=savedStorageEvidence(s)
(p/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
