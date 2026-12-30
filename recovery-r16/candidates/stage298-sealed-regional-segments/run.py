import os,pathlib,time,subprocess,json,socket,re
p=pathlib.Path(__file__).resolve().parent
root=p/'payload';java=p.parent/'jdk25/bin/java';jar=root/'engine/powernukkitx.jar';addon=root/'plugins/PNX-Terra-1.0.0.jar';env=os.environ.copy()
for k in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS'):env.pop(k,None)
with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as tcp:
 tcp.bind(('127.0.0.1',0));port=tcp.getsockname()[1]
with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as udp:
 udp.bind(('127.0.0.1',0));media=udp.getsockname()[1]
(root/'pnx.yml').write_text(f'settings:\n  ip: 127.0.0.1\n  port: {port}\n  defaultLevelName: world\n  language: eng\n  allowList: false\n  xboxAuth: false\n  maxPlayers: 2\nplayer-settings:\n  spawnRadius: 2\ngameplay-settings:\n  viewDistance: 6\n  forceResources: false\nlevel-settings:\n  levelThread: false\nchunk-settings:\n  tickRadius: 4\nnetwork-settings:\n  enableQuery: false\n  nethernet:\n    signalingMode: builtin\n    signalingPort: {port}\n    udpPort: {media}\n    stun-servers: []\n    advertise-addresses: ["127.0.0.1"]\n')
(root/'server.properties').write_text(f'server-ip=127.0.0.1\nserver-port={port}\nwhite-list=false\nxbox-auth=false\nlevel-name=world\nforce-resources=false\n')
(root/'.pnxterra-local-protocol-fixture').write_text('pnxterra-local-protocol-fixture-v1\n'+str(root)+'\n')
subprocess.run([str(java),'-Xmx384m','-XX:ActiveProcessorCount=2','-cp',f'{jar}:{addon}','org.powernukkitx.terra.crosschunk.identity.PrepareNewImmutableWorld','new-world-immutable-base-v1',str(root),'20261228'],cwd=root,check=True)
serverlog=p/'server.log';clientlog=p/'client.log';started=time.monotonic();state='STARTUP_TIMEOUT';client=None;server=None;clientStart=None;spawnElapsed=None;teleports=[];prewarm=None;startupElapsed=None
with serverlog.open('wb') as l:
 server=subprocess.Popen([str(java),'-XX:ActiveProcessorCount=3','-Xms512m','-Xmx2560m','-Dpnx.terra.captureGenerationIdentity=true','-jar',str(jar),'--disable-ansi'],cwd=root,env=env,stdin=subprocess.PIPE,stdout=l,stderr=subprocess.STDOUT)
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
   with clientlog.open('wb') as f:
    clientStart=time.monotonic()
    client=subprocess.Popen([str(java),'-XX:ActiveProcessorCount=2','-Xmx512m','-cp',f'{p/"probe-classes"}:{jar}','NativeTerraOfflineSpawnProbe',str(root),str(port)],cwd=root,env=env,stdout=f,stderr=subprocess.STDOUT)
    while client.poll() is None and server.poll() is None and time.monotonic()-clientStart<480:
     data=clientlog.read_text(errors='replace')
     if spawnElapsed is None and 'LOCAL_TERRA_SPAWN_PACKET_PASS' in data:
      spawnElapsed=time.monotonic()-clientStart;print('ACTUAL_SPAWN_SECONDS',round(spawnElapsed,2),flush=True)
     if spawnElapsed is not None:
      after=time.monotonic()-clientStart-spawnElapsed
      if after>=5 and len(teleports)==0:
       for cmd in ('gamemode creative R16Fixture','tp R16Fixture 32 75 0'):
        server.stdin.write((cmd+'\n').encode())
       server.stdin.flush();teleports.append({'x':32,'z':0,'secondsFromSpawn':round(after,2),'coordsBefore':data.count('LOCAL_RECEIVED_COORD')})
      if after>=35 and len(teleports)==1:
       server.stdin.write(b'tp R16Fixture 96 75 0\n');server.stdin.flush();teleports.append({'x':96,'z':0,'secondsFromSpawn':round(after,2),'coordsBefore':data.count('LOCAL_RECEIVED_COORD')})
     time.sleep(.5)
    if client.poll() is None:client.terminate();client.wait(timeout=15)
   state='CLIENT_PASS' if client.returncode==0 and 'LOCAL_CLIENT_DECODE_GATE_PASS' in clientlog.read_text(errors='replace') else 'CLIENT_REFUSED_OR_TIMEOUT'
  if server.poll() is None:
   server.stdin.write(b'stop\n');server.stdin.flush();server.wait(timeout=90)
 finally:
  if client is not None and client.poll() is None:client.kill();client.wait(timeout=15)
  if server.poll() is None:server.kill();server.wait(timeout=15)
s=serverlog.read_text(errors='replace');c=clientlog.read_text(errors='replace') if clientlog.exists() else ''
result={'scope':'Stage291 source overlays corresponding to morning kit (no experimental ASM) plus exact PNXRTP1.2 optional 96 native spawn warmup; hosted self-signed local fixture, no real Xbox or Nexuz; startup+warmup measured separately without shifting hidden work', 'prewarm':prewarm,'startupElapsedSeconds':startupElapsed,'totalToSpawnSeconds':round(startupElapsed+prewarm['seconds']+spawnElapsed,2) if startupElapsed is not None and prewarm is not None and spawnElapsed is not None else None,'state':state,'functionalPass':state=='CLIENT_PASS' and server.returncode==0,'seconds':round(time.monotonic()-started,2),'spawnElapsedSeconds':round(spawnElapsed,2) if spawnElapsed is not None else None,'serverExit':server.returncode,'clientExit':None if client is None else client.returncode,'completedAnchors':s.count('Anchor population durably completed'),'durableRows':s.count('Cross-chunk target persisted'),'receivedCoords':c.count('LOCAL_RECEIVED_COORD'),'teleports':teleports,'networkMetrics':[l for l in s.splitlines() if 'R16_NETWORK_READINESS center=' in l],'errors':[l[:300] for l in s.splitlines() if 'Chunk generation task ' in l and 'failed for chunk' in l]}
(p/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
