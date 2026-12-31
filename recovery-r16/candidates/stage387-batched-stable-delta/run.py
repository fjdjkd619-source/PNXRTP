import os,pathlib,time,subprocess,json,socket,re,resource
p=pathlib.Path(__file__).resolve().parent
root=p/'payload';java=p.parent/'jdk25/bin/java';jar=root/'engine/powernukkitx.jar';addon=root/'plugins/PNX-Terra-1.0.0.jar';env=os.environ.copy()
for k in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS'):env.pop(k,None)
with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as tcp:
 tcp.bind(('127.0.0.1',0));port=tcp.getsockname()[1]
with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as udp:
 udp.bind(('127.0.0.1',0));media=udp.getsockname()[1]
(root/'pnx.yml').write_text(f'settings:\n  ip: 127.0.0.1\n  port: {port}\n  defaultLevelName: world\n  language: eng\n  allowList: false\n  xboxAuth: false\n  maxPlayers: 2\nplayer-settings:\n  spawnRadius: 2\ngameplay-settings:\n  viewDistance: 6\n  forceResources: false\nlevel-settings:\n  levelThread: false\nchunk-settings:\n  tickRadius: 4\nnetwork-settings:\n  enableQuery: false\n  nethernet:\n    signalingMode: builtin\n    signalingPort: {port}\n    udpPort: {media}\n    stun-servers: []\n    advertise-addresses: ["127.0.0.1"]\n')
(root/'server.properties').write_text(f'server-ip=127.0.0.1\nserver-port={port}\nwhite-list=false\nxbox-auth=false\nlevel-name=world\nforce-resources=false\n')
config=root/'worlds/world/config.json'
world=json.loads(config.read_text())
assert set(world['generators'])=={'0','1','2'}
for gen in world['generators'].values():gen['seed']=999
config.write_text(json.dumps(world,indent=2)+'\n')
(root/'.pnxterra-local-protocol-fixture').write_text('pnxterra-local-protocol-fixture-v1\n'+str(root)+'\n')
subprocess.run([str(java),'-Xmx384m','-XX:ActiveProcessorCount=2','-cp',f'{jar}:{addon}','org.powernukkitx.terra.crosschunk.identity.PrepareNewImmutableWorld','new-world-immutable-base-v1',str(root),'999'],cwd=root,check=True)
affinity=sorted(os.sched_getaffinity(0));assert len(affinity)>=3, 'hosted runner lacks 3 CPUs'; server_affinity=set(affinity[:3]);print('P121_FIXTURE_CPU_AFFINITY',sorted(server_affinity),flush=True)
serverlog=p/'server.log';clientlog=p/'client.log';started=time.monotonic();state='STARTUP_TIMEOUT';client=None;server=None;clientStart=None;spawnElapsed=None;teleports=[];prewarm=None;startupElapsed=None;phaseSamples={};armed=False;profile_started=False
def await_stop(proc,label,timeout=90):
 stopStart=time.monotonic();dumped=set()
 while proc.poll() is None and time.monotonic()-stopStart<timeout:
  elapsed=time.monotonic()-stopStart
  for at in (15,45):
   if elapsed>=at and at not in dumped:
    dumped.add(at)
    try:
     j=subprocess.run([str(java.parent/'jcmd'),str(proc.pid),'Thread.print','-l'],capture_output=True,text=True,timeout=7)
     (p/f'{label}-threads-{at}.txt').write_text(j.stdout+'\n'+j.stderr)
    except (OSError,subprocess.TimeoutExpired) as e:
     (p/f'{label}-threads-{at}.txt').write_text(str(e))
  time.sleep(.5)
 return proc.poll() is not None,round(time.monotonic()-stopStart,3)
freshStopOk=False;freshStopSeconds=None
with serverlog.open('wb') as l:
 serverArgs=[str(java),'-XX:ActiveProcessorCount=3','-Xms512m','-Xmx'+os.environ['PNX_HEAP']+'m','-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.fixture.computeWorkers='+os.environ['PNX_COMPUTE'],'-Dpnxterra.rle.base=true','-Dpnxterra.stable.memo=true','-Dpnxterra.stable.memo.shadow='+str(os.getenv('PNX_MEMO')=='shadow').lower(),'-Dpnxterra.shared.column=true','-Dpnxterra.explicit.view.cap='+os.environ['PNX_CAP'],'-Dpnxterra.explicit.near.reserve='+os.environ['PNX_RESERVE'],'-Dpnxterra.prefetch.near='+os.environ['PNX_PREFETCH_NEAR'],'-Dpnxterra.light.debt='+os.environ['PNX_LIGHT_DEBT'],'-Dpnxterra.light.multiDebt='+os.environ['PNX_MULTI_DEBT'],'-Dpnxterra.fixture.batchStableDelta='+str(os.getenv('PNX_BATCH_DELTA')!='off').lower(),'-Dpnxterra.fixture.batchStableDeltaShadow='+str(os.getenv('PNX_BATCH_DELTA')=='shadow').lower(),'-Dpnxterra.cellvalue.vertical.certificate='+os.environ['PNX_CERT'],'-Dpnxterra.shared.column.shadow='+str(os.getenv('PNX_MEMO')=='shadow').lower(),'-Dpnxterra.rle.base.shadow='+str(os.getenv('PNX_MEMO')=='shadow').lower(),'-Dpnxterra.fixture.compositeJournal=true','-Dpnxterra.fixture.retireDerived=true','-Dpnxterra.fixture.deferDerived=true','-Dpnxterra.completion.lane=true','-Dpnxterra.readback.singlePass=true','-Dpnxterra.readback.singlePass.shadow='+str(os.getenv('PNX_READBACK')=='shadow').lower(),'-Dpnxterra.fixture.rollBytes=8388608','-jar',str(jar),'--disable-ansi']
 server=subprocess.Popen(serverArgs,cwd=root,env=env,stdin=subprocess.PIPE,stdout=l,stderr=subprocess.STDOUT,preexec_fn=lambda:os.sched_setaffinity(0,server_affinity))
 try:
  while time.monotonic()-started<180 and server.poll() is None:
   data=serverlog.read_text(errors='replace')
   if 'Done (' in data and 'Opening server on' in data:state='STARTED';break
   time.sleep(.5)
  if state=='STARTED':
   startupElapsed=round(time.monotonic()-started,2)
   # Bounded optional spawn preparation: same official plugin as owner kit.
   # All generation remains native, no synthetic ready flags or gate changes.
   prewarmStart=time.monotonic()
   def cmd(*lines):
    for line in lines: server.stdin.write((line+'\n').encode())
    server.stdin.flush()
   cmd('rtpgen mode spawn','rtpgen radius 128','rtpgen speed 4','rtpgen start')
   last=0
   while server.poll() is None and time.monotonic()-prewarmStart<420:
    if time.monotonic()-last>=5:cmd('rtpgen status');last=time.monotonic()
    t=serverlog.read_text(errors='replace')
    observed=max(map(int,re.findall(r'COMPLETE\+lighting без hold: (\d+)',t)),default=0)
    if observed>=96:break
    if 'PNXRTP prefetch paused' in t or 'GENERATION_IDENTITY_REFUSED' in t:break
    time.sleep(.5)
   if server.poll() is not None:raise RuntimeError('server exited during prewarm')
   cmd('rtpgen stop','rtpgen status')
   drainStart=time.monotonic()
   while server.poll() is None and time.monotonic()-drainStart<30:
    t=serverlog.read_text(errors='replace')
    if 'Незавершённые собственные запросы: 0/2' in t.split('Новые запросы остановлены')[-1]:break
    time.sleep(2);cmd('rtpgen status')
   t=serverlog.read_text(errors='replace')
   prewarm={'seconds':round(time.monotonic()-prewarmStart,2),'nativeCompleteObservations':max(map(int,re.findall(r'COMPLETE\+lighting без hold: (\d+)',t)),default=0),'durableRowsAtJoin':t.count('Cross-chunk target persisted'),'requestCount':max(map(int,re.findall(r'Запросы ядру: (\d+)',t)),default=0),'statusTail':[line for line in t.splitlines() if 'Запросы ядру:' in line or 'записи DONE в LevelDB' in line or 'Незавершённые собственные запросы:' in line][-12:]}
   print('PREWARM_RESULT',json.dumps(prewarm,ensure_ascii=False),flush=True)
   def jfrcmd(*args):
    try:
     result=subprocess.run([str(java.parent/'jcmd'),str(server.pid),*args],capture_output=True,text=True,timeout=20)
     with (p/'jfr-control.txt').open('a') as out:out.write(str(args)+' exit='+str(result.returncode)+'\n'+result.stdout+result.stderr+'\n')
     return result.returncode==0
    except (OSError,subprocess.TimeoutExpired) as exc:
     with (p/'jfr-control.txt').open('a') as out:out.write(str(exc)+'\n')
     return False
   profile_started=jfrcmd('JFR.start','name=stream','settings=profile','maxsize=128m')
   with clientlog.open('wb') as f:
    clientStart=time.monotonic()
    client=subprocess.Popen([str(java),'-XX:ActiveProcessorCount=2','-Xmx512m','-cp',f'{p/"probe-classes"}:{jar}','NativeTerraOfflineSpawnProbe',str(root),str(port)],cwd=root,env=env,stdout=f,stderr=subprocess.STDOUT)
    while client.poll() is None and server.poll() is None and time.monotonic()-clientStart<480:
     data=clientlog.read_text(errors='replace')
     if spawnElapsed is None and 'LOCAL_TERRA_SPAWN_PACKET_PASS' in data:
      spawnElapsed=time.monotonic()-clientStart;print('ACTUAL_SPAWN_SECONDS',round(spawnElapsed,2),flush=True)
     if spawnElapsed is not None:
      after=time.monotonic()-clientStart-spawnElapsed
      if after>=1 and not teleports:
       cmd('gamemode creative R16Fixture','tp R16Fixture 0 130 0')
       teleports.append({'x':0,'y':130,'z':0,'secondsFromSpawn':round(after,2)})
      if after>=5 and not armed:
       if os.getenv('PNX_TRAVEL')=='1':
        cmd('rtpgen mode travel','rtpgen speed 4','rtpgen start')
       (root/'.begin-native-motion').write_text('disposable native movement fixture\n')
       armed=True
      starts=re.findall(r'LOCAL_MOTION_PHASE_START mode=(\S+)',data)
      ends=re.findall(r'LOCAL_MOTION_PHASE_END mode=(\S+)',data)
      if len(starts)>len(ends):
       mode=starts[-1]
       latest=re.findall(r'R16_MOTION_POS x=([-0-9.]+) y=([-0-9.]+) z=([-0-9.]+) flying=(true|false)',serverlog.read_text(errors='replace'))
       if latest:
        x,y,z,fly=latest[-1]
        coords={(int(xx),int(zz)) for xx,zz in re.findall(r'LOCAL_RECEIVED_COORD (-?\d+) (-?\d+) bytes=',data)}
        cx,cz=int(float(x)//16),int(float(z)//16)
        near={(cx+dx,cz+dz) for dx in range(-1,2) for dz in range(-1,2)}
        phaseSamples.setdefault(mode,[]).append({'x':float(x),'y':float(y),'z':float(z),'fly':fly=='true','near3x3':len(near&coords)})
     time.sleep(.5)
    if client.poll() is None:client.terminate();client.wait(timeout=15)
   state='CLIENT_PASS' if client.returncode==0 and 'LOCAL_CLIENT_DECODE_GATE_PASS' in clientlog.read_text(errors='replace') else 'CLIENT_REFUSED_OR_TIMEOUT'
  if server.poll() is None:
   if state=='CLIENT_PASS' and profile_started:jfrcmd('JFR.dump','name=stream','filename='+str(p/'stream.jfr'))
   server.stdin.write(b'stop\n');server.stdin.flush();freshStopOk,freshStopSeconds=await_stop(server,'fresh')
 finally:
  if client is not None and client.poll() is None:client.kill();client.wait(timeout=15)
  if server.poll() is None:server.kill();server.wait(timeout=15)
s=serverlog.read_text(errors='replace');c=clientlog.read_text(errors='replace') if clientlog.exists() else ''
phaseResults=[]
bounds={mode:int(t) for mode,t in re.findall(r'LOCAL_MOTION_PHASE_START mode=(\S+) [^\n]* startNanos=(\d+)',c)}
ends={mode:int(t) for mode,t in re.findall(r'LOCAL_MOTION_PHASE_END mode=(\S+) [^\n]* endNanos=(\d+)',c)}
arrivals=sorted(int(t) for t in re.findall(r'LOCAL_RECEIVED_COORD -?\d+ -?\d+ bytes=\d+ atNanos=(\d+)',c))
from bisect import bisect_left
def sustained(mode):
 a=bounds.get(mode);b=ends.get(mode)
 if a is None or b is None or b-a<6_000_000_000:return {'window6sMin':0,'window6sCount':0,'maxDeliveryGapSeconds':99999}
 step=1_000_000_000;size=6*step
 starts=list(range(a,b-size+1,step))
 if not starts or starts[-1]!=b-size:starts.append(b-size)
 counts=[bisect_left(arrivals,t+size)-bisect_left(arrivals,t) for t in starts]
 inphase=[a]+[t for t in arrivals if a<=t<b]+[b]
 return {'window6sMin':min(counts),'window6sCount':len(counts),'maxDeliveryGapSeconds':round(max((y-x) for x,y in zip(inphase,inphase[1:]))/1e9,3)}
for mode,before,after,seconds,x,z,corrections in re.findall(r'LOCAL_MOTION_PHASE_END mode=(\S+) before=(\d+) after=(\d+) seconds=([0-9.]+) x=([-0-9.]+) z=([-0-9.]+) corrections=(\d+)',c):
 samples=phaseSamples.get(mode,[]);distance=(samples[-1]['x']-samples[0]['x']) if len(samples)>1 else 0
 phaseResults.append({'mode':mode,'seconds':float(seconds),'newCoords':int(after)-int(before),'packetRate':round((int(after)-int(before))/float(seconds),3),'actualForwardBlocks':round(distance,3),'flyingSamples':sum(t['fly'] for t in samples),'totalSamples':len(samples),'minNear3x3':min((t['near3x3'] for t in samples),default=0),'corrections':int(corrections),**sustained(mode)})

motionStart=s.find('R16_MOTION_POS ')
tickSamples=[(float(ms),float(tps)) for ms,tps in re.findall(r'P121_TICK_SAMPLE intervalMs=([0-9.]+) tps=([0-9.]+)',s[motionStart:])] if motionStart>=0 else []
intervals=sorted(t[0] for t in tickSamples)
result={'lightDebtRequested':os.environ['PNX_LIGHT_DEBT'],'lightDebtWitness':'P121_LIGHTING_DEBT_ACTIVE' in s,'prefetchNearRequested':os.environ['PNX_PREFETCH_NEAR'],'travelStatusCount':s.count('P121_TRAVEL_STATUS'),'travelRequestCount':s.count('P121_TRAVEL_REQUEST'),'travelNearRequests':sum('P121_TRAVEL_REQUEST' in l and 'nearPlayer=true' in l for l in s.splitlines()),'nearSampleCount':s.count('P121_NEAR_SAMPLE center='),'travelStatusTail':[l for l in s.splitlines() if 'P121_TRAVEL_STATUS' in l][-12:],'nearSamples':[l for l in s.splitlines() if 'P121_NEAR_SAMPLE center=' in l],'maxChildRssMiB':round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss/1024,2),'heapMiB':int(os.environ['PNX_HEAP']),'nearReserveRequested':int(os.environ['PNX_RESERVE']),'explicitCapObserved':sorted(set(map(int,re.findall(r'P121_EXPLICIT_VIEW_DEMAND issued=\d+ cap=(\d+)',s)))),'certificateRequested':os.environ['PNX_CERT'],'certificateHitWitness':'P121_CELLVALUE_VERTICAL_CERTIFICATE hits=' in s,'memoMode':os.getenv('PNX_MEMO'),'memoEnabled':'P121_RLE_REPLAYS' in s,'memoHitWitness':'P121_RLE_HITS' in s,'shadowWitness':'P121_RLE_REPLAY_SHADOW_MATCH' in s,'sharedHits':'P121_SHARED_COLUMN_HITS' in s,'stableHits':'P121_STABLE_MEMO_HITS' in s,'stableShadow':'P121_STABLE_MEMO_SHADOW_MATCH' in s,'memoMismatch':('RLE native terrain mismatch' in s or 'RLE native heightmap mismatch' in s or 'Shared immutable column mismatch' in s or 'Shared immutable column race mismatch' in s or 'Exact stable layer/view mismatch' in s),'computeWorkers':int(os.environ['PNX_COMPUTE']),'cpuAffinity':sorted(server_affinity),'computeBudgetWitness':('selected='+os.environ['PNX_COMPUTE']+' processors=3') in s,'tickSamples':len(tickSamples),'minTickTps':min((t[1] for t in tickSamples),default=0),'motionP95TickIntervalMs':intervals[min(len(intervals)-1,int(.95*len(intervals)))] if intervals else 99999,'scope':'seed999 actual native PlayerAuthInput motion, creative flight at two speeds after one initial positioning teleport; actual server position and unique packet coverage; hosted self-signed local fixture, no real Xbox or Nexuz; startup+warmup measured separately without shifting hidden work', 'prewarm':prewarm,'startupElapsedSeconds':startupElapsed,'totalToSpawnSeconds':round(startupElapsed+prewarm['seconds']+spawnElapsed,2) if startupElapsed is not None and prewarm is not None and spawnElapsed is not None else None,'state':state,'functionalPass':state=='CLIENT_PASS' and server.returncode==0,'seconds':round(time.monotonic()-started,2),'spawnElapsedSeconds':round(spawnElapsed,2) if spawnElapsed is not None else None,'serverExit':server.returncode,'clientExit':None if client is None else client.returncode,'completedAnchors':s.count('Anchor population durably completed'),'durableRows':s.count('Cross-chunk target persisted'),'receivedCoords':c.count('LOCAL_RECEIVED_COORD'),'teleports':teleports,'phaseResults':phaseResults,'phaseSamples':phaseSamples,'travelEnabled':os.getenv('PNX_TRAVEL')=='1','actualMovementGate':len(phaseResults)==2 and all(t['flyingSamples']>0 and t['actualForwardBlocks']>= (85 if t['mode']=='slow-flight' else 170) for t in phaseResults), 'minimumPacketRateGate':len(phaseResults)==2 and all(t['packetRate']>=1 for t in phaseResults),'networkMetrics':[l for l in s.splitlines() if 'R16_NETWORK_READINESS center=' in l],'errors':[l[:300] for l in s.splitlines() if 'Chunk generation task ' in l and 'failed for chunk' in l]}
result['rollingRateGate']=len(phaseResults)==2 and all(t['window6sCount']>=1 and t['window6sMin']>=6 for t in phaseResults)
result['nearCoverageGate']=len(phaseResults)==2 and all(t['minNear3x3']==9 for t in phaseResults)
result['strictMotionGate']=result['functionalPass'] and result['actualMovementGate'] and result['minimumPacketRateGate'] and result['rollingRateGate'] and result['nearCoverageGate'] and result['minTickTps']>=18 and result['motionP95TickIntervalMs']<=1250

# Cold process, same receipt-bound world; no prepare/seed change, no prewarm,
# and stop only after observing real spawn packet. Compare prior nonempty sealed
# WAL bytes and generation policy receipts across the entire second boot.
import hashlib
def owned_bytes():
 return {str(f.relative_to(root)):hashlib.sha256(f.read_bytes()).hexdigest()
         for f in root.rglob('*') if f.is_file() and
         (f.name.endswith('.generation-policy') or
          (f.name.endswith('.wal') and f.stat().st_size>0 and '.epochs' in str(f.parent)))}

def sealed_derived():
 return sorted(str(q.relative_to(root)) for f in root.rglob('*.wal') if '.epochs' in str(f.parent) and f.is_file() and f.stat().st_size>0
               for q in (pathlib.Path(str(f)+'.indexes'),pathlib.Path(str(f)+'.scratch')) if q.exists())

opens=[(int(a),int(b),int(c),float(d)) for a,b,c,d in re.findall(r'COMPOSITE_RUNTIME_OPEN epoch=(\d+) sealed=(\d+) total=(\d+) mountMs=([0-9.]+)',s)]
rolls=[(int(a),int(b),int(c),float(d)) for a,b,c,d in re.findall(r'COMPOSITE_RUNTIME_ROLL epoch=(\d+) sealed=(\d+) tailBytes=(\d+) ms=([0-9.]+)',s)]
result['compositeFreshOpens']=opens;result['rolls']=rolls
result['freshSealedDerived']=sealed_derived();result['coldSealedDerived']=[]
result['retiredRoots']=sum(map(int,re.findall(r'COMPOSITE_DERIVED_ASYNC_DONE epoch=\d+ dirs=(\d+)',s)))
result['deferredRetirementFailure']='COMPOSITE_DERIVED_ASYNC_FAILURE' in s
result['deferredRetireMs']=[float(x) for x in re.findall(r'COMPOSITE_DERIVED_ASYNC_DONE epoch=\d+ dirs=\d+ ms=([0-9.]+)',s)]
result['actualLaneMotionSamples']=len(re.findall(r'P121_COMPLETION_DISPATCH .*? near=true lane=true',s[motionStart:] if motionStart>=0 else ''))
result['freshStopOk']=freshStopOk;result['freshStopSeconds']=freshStopSeconds
result['verifiedDirectReads']=sum(map(int,re.findall(r'COMPOSITE_DIRECT_LOOKUP reads=(\d+)',s)))
result['segmentVerifications']=sum(map(int,re.findall(r'COMPOSITE_DIRECT_LOOKUP reads=\d+ segmentVerifications=(\d+)',s)))
# The final close itself may roll below threshold; demand a non-final full tail.
result['automaticRolls']=sum(q[2]>=8388608 for q in rolls)

result['readbackMode']=os.getenv('PNX_READBACK')
result['rawDirectSections']=max(map(int,re.findall(r'P121_RAW_READBACK n=\d+ directSections=(\d+)',s)),default=0)
result['rawShadowMatches']=max(map(int,re.findall(r'P121_RAW_READBACK n=\d+ directSections=\d+ shadowMatches=(\d+)',s)),default=0)
result['rawReadbackMismatch']='Direct raw readback native block identity mismatch' in s or 'Durable prephysics projected-cell hash mismatch' in s

result['multiDebtWitness']=max(map(int,re.findall(r'P121_MULTI_DEBT n=(\d+)',s)),default=0)
result['multiBlockers']=max(map(int,re.findall(r'P121_MULTI_DEBT n=\d+ blockers=(\d+)',s)),default=0)
result['batchDeltaTiming']=[(int(a),float(b)) for a,b in re.findall(r'COMPOSITE_BATCH_DELTA_TOTAL epoch=(\d+) ms=([0-9.]+)',s)]
result['batchDeltaOriginal']=[(int(a),float(b)) for a,b in re.findall(r'COMPOSITE_ORIGINAL_DELTA epoch=(\d+) ms=([0-9.]+)',s)]
result['batchDeltaReconciles']=[(int(a),int(b),int(c),int(d),float(e)) for a,b,c,d,e in re.findall(r'COMPOSITE_BATCH_DELTA candidates=(\d+) pages=(\d+) shards=(\d+) duplicates=(\d+) ms=([0-9.]+)',s)]
result['batchDeltaShadow']=[(int(a),int(b),float(c),float(d)) for a,b,c,d in re.findall(r'COMPOSITE_BATCH_DELTA_SHADOW epoch=(\d+) exactRows=(\d+) batchMs=([0-9.]+) originalMs=([0-9.]+)',s)]
result['batchDeltaMismatch']='batched stable delta' in s.lower() and 'mismatch' in s.lower() and any('batched stable delta' in line.lower() and 'mismatch' in line.lower() for line in s.splitlines())
result['coldCompositeGate']=False
(p/'result.json').write_text(json.dumps(result,indent=2)) # retain fresh evidence even if cold process hangs
if result['functionalPass'] and opens and rolls:
 before=owned_bytes();coldLog=p/'cold-server.log';coldClient=p/'cold-client.log'
 (root/'.begin-native-motion').unlink(missing_ok=True)
 coldStarted=time.monotonic();cs=None;cc=None;coldBoot=None;coldSpawn=None;coldStopOk=False;coldStopSeconds=None;coldClientGraceful=False
 with coldLog.open('wb') as sl,coldClient.open('wb') as cl:
  try:
   cs=subprocess.Popen(serverArgs,cwd=root,env=env,stdin=subprocess.PIPE,stdout=sl,stderr=subprocess.STDOUT,preexec_fn=lambda:os.sched_setaffinity(0,server_affinity))
   while time.monotonic()-coldStarted<180 and cs.poll() is None:
    t=coldLog.read_text(errors='replace')
    if 'Done (' in t and 'Opening server on' in t:
     coldBoot=round(time.monotonic()-coldStarted,3);break
    time.sleep(.5)
   if coldBoot is not None:
    join=time.monotonic()
    cc=subprocess.Popen([str(java),'-XX:ActiveProcessorCount=2','-Xmx512m','-Dpnxterra.fixture.coldOnly=true','-cp',f'{p/"probe-classes"}:{jar}','NativeTerraOfflineSpawnProbe',str(root),str(port)],cwd=root,env=env,stdout=cl,stderr=subprocess.STDOUT)
    while time.monotonic()-join<180 and cc.poll() is None and cs.poll() is None:
     if 'LOCAL_TERRA_SPAWN_PACKET_PASS' in coldClient.read_text(errors='replace'):
      coldSpawn=round(time.monotonic()-join,3);break
     time.sleep(.5)
   if cc is not None:
    if coldSpawn is None and 'LOCAL_TERRA_SPAWN_PACKET_PASS' in coldClient.read_text(errors='replace'):coldSpawn=round(time.monotonic()-join,3)
    try:cc.wait(timeout=20)
    except subprocess.TimeoutExpired:
     cc.terminate()
     try:cc.wait(timeout=10)
     except subprocess.TimeoutExpired:cc.kill();cc.wait(timeout=10)
    coldClientGraceful=cc.returncode==0 and 'LOCAL_COLD_SPAWN_DISCONNECT_PASS' in coldClient.read_text(errors='replace')
   if cs.poll() is None:
    cs.stdin.write(b'stop\n');cs.stdin.flush();coldStopOk,coldStopSeconds=await_stop(cs,'cold')
  finally:
   if cc is not None and cc.poll() is None:cc.kill();cc.wait(timeout=15)
   if cs is not None and cs.poll() is None:cs.kill();cs.wait(timeout=15)
 after=owned_bytes();coldText=coldLog.read_text(errors='replace')
 result['coldSealedDerived']=sealed_derived()
 result['deferredRetirementFailure']=result['deferredRetirementFailure'] or 'COMPOSITE_DERIVED_ASYNC_FAILURE' in coldText
 coldOpens=[(int(a),int(b),int(c),float(d)) for a,b,c,d in re.findall(r'COMPOSITE_RUNTIME_OPEN epoch=(\d+) sealed=(\d+) total=(\d+) mountMs=([0-9.]+)',coldText)]
 unchanged=bool(before) and all(after.get(k)==v for k,v in before.items())
 result['coldServerBootSeconds']=coldBoot;result['coldSpawnSeconds']=coldSpawn;result['coldOpens']=coldOpens;result['coldPreviousWalAndReceiptUnchanged']=unchanged;result['coldServerExit']=cs.returncode;result['coldStopOk']=coldStopOk;result['coldStopSeconds']=coldStopSeconds;result['coldClientGraceful']=coldClientGraceful
 result['verifiedDirectReads']+=sum(map(int,re.findall(r'COMPOSITE_DIRECT_LOOKUP reads=(\d+)',coldText)))
 result['coldCompositeGate']=bool(coldBoot is not None and coldSpawn is not None and coldStopOk and coldClientGraceful and cs.returncode==0 and unchanged and any(o[0]>0 and o[1]>0 for o in coldOpens) and not any(q in coldText for q in ('Missing prepared cross-chunk finalization','Durable target persistence failed','GENERATION_IDENTITY_REFUSED','failed for chunk')))

(p/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
