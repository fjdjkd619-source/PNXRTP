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
serverlog=p/'server.log';started=time.monotonic();server=None;clients={};files={};spawn={};samples={};teleports={};startup=None;state='STARTUP_TIMEOUT';armed=False;error=None;motionLogStart=None;motionLogEnd=None
names=['R16FixtureA','R16FixtureB'] if os.environ['PNX_DUAL']=='true' else ['R16FixtureA']
def cmd(*lines):
 for line in lines:server.stdin.write((line+'\n').encode())
 server.stdin.flush()
def read(name):return (p/(name+'.log')).read_text(errors='replace')
with serverlog.open('wb') as l:
 server=subprocess.Popen([str(java),'-XX:ActiveProcessorCount=3','-Xms512m','-Xmx'+os.environ['PNX_HEAP']+'m','-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.fixture.computeWorkers='+os.environ['PNX_COMPUTE'],'-Dpnxterra.rle.base=true','-Dpnxterra.rle.cursor='+os.environ['PNX_HOT_EXACT'],'-Dpnxterra.rle.cursor.shadow='+str(os.getenv('PNX_MEMO')=='shadow').lower(),'-Dpnxterra.stable.memo.fastPair='+os.environ['PNX_HOT_EXACT'],'-Dpnxterra.stable.memo=true','-Dpnxterra.stable.memo.shadow='+str(os.getenv('PNX_MEMO')=='shadow').lower(),'-Dpnxterra.shared.column=true','-Dpnxterra.explicit.view.cap='+os.environ['PNX_CAP'],'-Dpnxterra.explicit.near.reserve='+os.environ['PNX_RESERVE'],'-Dpnxterra.prefetch.near='+os.environ['PNX_PREFETCH_NEAR'],'-Dpnxterra.light.debt='+os.environ['PNX_LIGHT_DEBT'],'-Dpnxterra.light.multiDebt='+os.environ['PNX_MULTI_DEBT'],'-Dpnxterra.light.initialCohort='+os.environ['PNX_INITIAL_COHORT'],'-Dpnxterra.completion.lane='+os.environ['PNX_COMPLETION_LANE'],'-Dpnxterra.readback.singlePass='+str(os.getenv('PNX_READBACK')!='off').lower(),'-Dpnxterra.readback.singlePass.shadow='+str(os.getenv('PNX_READBACK')=='shadow').lower(),'-Dpnxterra.cellvalue.vertical.certificate='+os.environ['PNX_CERT'],'-Dpnxterra.shared.column.shadow='+str(os.getenv('PNX_MEMO')=='shadow').lower(),'-Dpnxterra.rle.base.shadow='+str(os.getenv('PNX_MEMO')=='shadow').lower(),'-jar',str(jar),'--disable-ansi'],cwd=root,env=env,stdin=subprocess.PIPE,stdout=l,stderr=subprocess.STDOUT,preexec_fn=lambda:os.sched_setaffinity(0,server_affinity))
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
    clients[name]=subprocess.Popen([str(java),'-XX:ActiveProcessorCount=2','-Xmx512m','-cp',f'{p/"probe-classes"}:{jar}','NativeTerraOfflineSpawnProbe',str(root),str(port),name],cwd=root,env=env,stdout=files[name],stderr=subprocess.STDOUT)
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
  if a is None or b is None or b-a<6_000_000_000:return 0,0
  step=1_000_000_000;size=6*step
  starts=list(range(a,b-size+1,step))
  if not starts or starts[-1]!=b-size:starts.append(b-size)
  return min(bisect_left(arrivals,t+size)-bisect_left(arrivals,t) for t in starts),len(starts)
 phases=[]
 for mode,before,after,seconds,x,z,corrections in re.findall(r'LOCAL_MOTION_PHASE_END mode=(\S+) before=(\d+) after=(\d+) seconds=([0-9.]+) x=([-0-9.]+) z=([-0-9.]+) corrections=(\d+)',c):
  rows=samples.get(name,{}).get(mode,[]);distance=(rows[-1]['x']-rows[0]['x'])*(1 if name.endswith('A') else -1) if len(rows)>1 else 0
  w,n=rolling(mode)
  phases.append({'mode':mode,'packetRate':round((int(after)-int(before))/float(seconds),3),'actualForwardBlocks':round(distance,3),'flyingSamples':sum(t['fly'] for t in rows),'sampleCount':len(rows),'minNear3x3':min((t['near3x3'] for t in rows),default=0),'window6sMin':w,'window6sCount':n,'corrections':int(corrections)})
 return {'spawnSeconds':spawn.get(name),'clientExit':clients[name].returncode,'receivedCoords':c.count('LOCAL_RECEIVED_COORD'),'decodePass':'LOCAL_CLIENT_DECODE_GATE_PASS' in c,'phases':phases,'clientTail':c.splitlines()[-8:]}
identityRows=re.findall(r'P121_LOCAL_IDENTITY name=(\S+) uuid=([\w-]+)',s)
identities=dict(identityRows)
onlineSamples=[tuple(map(int,m)) for m in re.findall(r'P121_LOCAL_DUAL connected=(\d+) distinct=(\d+) online=(\d+)',s)]
window=s[motionLogStart:motionLogEnd] if motionLogStart is not None else ''
ticks=[(float(ms),float(tps)) for ms,tps in re.findall(r'P121_TICK_SAMPLE intervalMs=([0-9.]+) tps=([0-9.]+)',window)]
jointSamples=[tuple(map(int,m)) for m in re.findall(r'P121_LOCAL_DUAL connected=(\d+) distinct=(\d+) online=(\d+)',window)]
intervals=sorted(t[0] for t in ticks)
result={'scope':'actual fresh no-prewarm isolated Bedrock protocol clients, ordinary native self-signed token with blank XUID, no auth changes beyond frozen diagnostic fixture; no Nexuz or phone','dual':len(names)==2,'startupSeconds':startup,'firstJoinNoPrewarm':True,'state':state,'error':error,'serverExit':server.returncode,'identityRows':identityRows,'distinctIdentityCount':len(set(identities.values())),'maxSimultaneousOnline':max((c for a,b,c in onlineSamples),default=0),'simultaneousDistinctWitness':any(a>=len(names) and b>=len(names) and c>=len(names) for a,b,c in jointSamples),'players':{name:motionEvidence(name) for name in clients},'teleports':teleports,'cpuAffinity':sorted(server_affinity),'minTickTps':min((x[1] for x in ticks),default=0),'p95TickIntervalMs':intervals[min(len(intervals)-1,int(.95*len(intervals)))] if intervals else 99999,'generationErrors':[line[:300] for line in s.splitlines() if ('Chunk generation task ' in line and 'failed for chunk' in line) or 'GENERATION_IDENTITY_REFUSED' in line or 'Durable prephysics projected-cell hash mismatch' in line]}
result['functionalPass']=state=='CLIENT_PASS' and result['serverExit']==0 and result['simultaneousDistinctWitness'] and not result['generationErrors']
result['strictMotionGate']=result['functionalPass'] and all(len(v['phases'])==2 and all(t['packetRate']>=1 and t['window6sMin']>=6 and t['minNear3x3']==9 and t['flyingSamples']>0 and t['actualForwardBlocks']>=(85 if t['mode']=='slow-flight' else 170) for t in v['phases']) for v in result['players'].values()) and result['minTickTps']>=18 and result['p95TickIntervalMs']<=1250
result['cohortMode']=os.getenv('PNX_INITIAL_COHORT')
result['cohortWitness']=max(map(int,re.findall(r'P121_INITIAL_COHORT n=(\d+)',s)),default=0)
result['cohortMaxRoots']=max(map(int,re.findall(r'P121_INITIAL_COHORT n=\d+ roots=(\d+)',s)),default=0)
result['directJoin20s']=len(spawn)==len(names) and all(v<=20 for v in spawn.values())
result['hotExactMode']=os.environ['PNX_HOT_EXACT']
result['rleCursorSamples']=[(int(a),int(b),c) for a,b,c in re.findall(r'P121_RLE_CURSOR replays=(\d+) exactCells=(\d+) shadow=(\w+)',s)]
result['stablePairHits']=max(map(int,re.findall(r'P121_STABLE_DIRECT_PAIR_HITS (\d+)',s)),default=0)
result['stableShadowMatches']=max(map(int,re.findall(r'P121_STABLE_MEMO_SHADOW_MATCH (\d+)',s)),default=0)
result['stableMemoHits']=max(map(int,re.findall(r'P121_STABLE_MEMO_HITS (\d+)',s)),default=0)
(p/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
