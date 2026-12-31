import shutil
import os,pathlib,time,subprocess,json,socket,re,resource,hashlib
seed=int(os.environ['PNX_TRANSCRIPT_SEED'])
p=pathlib.Path(__file__).resolve().parent
def execute(mode):
 p=pathlib.Path(__file__).resolve().parent
 root=p/('anchor-'+('native' if mode=='native' else 'detached'));java=p.parent/'jdk25/bin/java';jar=root/'engine/powernukkitx.jar';addon=root/'plugins/PNX-Terra-1.0.0.jar';env=os.environ.copy()
 for k in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS'):env.pop(k,None)
 if mode!='replay':
  shutil.copytree(p/'payload',root)
  (root/'.stage405-plans').mkdir()
  with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as tcp:
   tcp.bind(('127.0.0.1',0));port=tcp.getsockname()[1]
  with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as udp:
   udp.bind(('127.0.0.1',0));media=udp.getsockname()[1]
  (root/'pnx.yml').write_text(f'settings:\n  ip: 127.0.0.1\n  port: {port}\n  defaultLevelName: world\n  language: eng\n  allowList: false\n  xboxAuth: false\n  maxPlayers: 2\nplayer-settings:\n  spawnRadius: 2\ngameplay-settings:\n  viewDistance: 6\n  forceResources: false\nlevel-settings:\n  levelThread: false\nchunk-settings:\n  tickRadius: 4\nnetwork-settings:\n  enableQuery: false\n  nethernet:\n    signalingMode: builtin\n    signalingPort: {port}\n    udpPort: {media}\n    stun-servers: []\n    advertise-addresses: ["127.0.0.1"]\n')
  (root/'server.properties').write_text(f'server-ip=127.0.0.1\nserver-port={port}\nwhite-list=false\nxbox-auth=false\nlevel-name=world\nforce-resources=false\n')
  config=root/'worlds/world/config.json'
  world=json.loads(config.read_text())
  assert set(world['generators'])=={'0','1','2'}
  for gen in world['generators'].values():gen['seed']=seed
  config.write_text(json.dumps(world,indent=2)+'\n')
  (root/'.pnxterra-local-protocol-fixture').write_text('pnxterra-local-protocol-fixture-v1\n'+str(root)+'\n')
  subprocess.run([str(java),'-Xmx384m','-XX:ActiveProcessorCount=2','-cp',f'{jar}:{addon}','org.powernukkitx.terra.crosschunk.identity.PrepareNewImmutableWorld','new-world-immutable-base-v1',str(root),str(seed)],cwd=root,check=True)
 affinity=sorted(os.sched_getaffinity(0));assert len(affinity)>=3, 'hosted runner lacks 3 CPUs'; server_affinity=set(affinity[:3]);print('P121_FIXTURE_CPU_AFFINITY',sorted(server_affinity),flush=True)

 serverlog=p/('anchor-'+mode+'.log');started=time.monotonic();error=None;done=False;boot=None
 with serverlog.open('wb') as l:
  server=subprocess.Popen([str(java),'-XX:ActiveProcessorCount=3','-Xms512m','-Xmx2560m','-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.fixture.detachedAnchorTranscript=true','-Dpnxterra.fixture.planPhase='+mode,'-Dpnxterra.rle.base=true','-Dpnxterra.stable.memo=true','-Dpnxterra.shared.column=true','-Dpnxterra.cellvalue.vertical.certificate=true','-jar',str(jar),'--disable-ansi'],cwd=root,env=env,stdin=subprocess.PIPE,stdout=l,stderr=subprocess.STDOUT,preexec_fn=lambda:os.sched_setaffinity(0,server_affinity))
  try:
   while time.monotonic()-started<650 and server.poll() is None:
    data=serverlog.read_text(errors='replace')
    if boot is None and 'Done (' in data:boot=round(time.monotonic()-started,3)
    if 'P121_ANCHOR_TRANSCRIPT_FAILURE' in data:error='native witness failed';break
    if ('P121_PLAN_PHASE_DONE' if mode=='plan' else 'P121_ANCHOR_TRANSCRIPT_DONE') in data:done=True;break
    time.sleep(.5)
  finally:
   if server.poll() is None:
    try:
     if mode=='plan':server.kill();server.wait(timeout=15)
     else:server.stdin.write(b'stop\n');server.stdin.flush();server.wait(timeout=120)
    except Exception as e:error=str(e);server.kill();server.wait(timeout=15)
 data=serverlog.read_text(errors='replace')
 rows=[]
 for m in re.finditer(r'P121_ANCHOR_TRANSCRIPT mode=(\w+) x=(-?\d+) z=(-?\d+) ms=([0-9.]+) digest=([0-9a-f]{64}) roots=(\d+) writes=(\d+) local=(\d+) tiles=(\d+) physics=(\d+) entities=(\d+) targets=(\d+) completed=(\w+) physical=(\d+) stages=(\d+) staged=(-?\d+) raw=([0-9a-f]{64})',data):
  b,x,z,ms,digest,roots,writes,local,tiles,physics,entities,targets,completed,physical,stages,staged,raw=m.groups();rows.append(dict(x=int(x),z=int(z),ms=float(ms),digest=digest,roots=int(roots),writes=int(writes),local=int(local),tiles=int(tiles),physics=int(physics),entities=int(entities),targets=int(targets),completed=completed,physical=int(physical),stages=int(stages),staged=int(staged),raw=raw))
 plans=[dict(x=int(x),z=int(z),ms=float(ms),digest=digest) for x,z,ms,digest in re.findall(r'P121_ANCHOR_PLAN x=(-?\d+) z=(-?\d+) ms=([0-9.]+) digest=([0-9a-f]{64}) [^\n]*completed=false physical=0 stages=13 staged=\d+',data)]
 resumed=[dict(x=int(x),z=int(z),ms=float(ms),digest=digest) for x,z,ms,digest in re.findall(r'P121_RESUMED_PLAN x=(-?\d+) z=(-?\d+) ms=([0-9.]+) digest=([0-9a-f]{64}) [^\n]*completed=false physical=0',data)]
 files={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted((root/'.stage405-plans').glob('*.plan'))}
 replays=[(int(x),int(z)) for x,z in re.findall(r'P121_NATIVE_LOCAL_REPLAY x=(-?\d+) z=(-?\d+) local=[0-9a-f]{64}',data)]
 for line in data.splitlines():
  if 'P121_ANCHOR_TRANSCRIPT' in line or 'P121_ANCHOR_PLAN' in line or 'P121_NATIVE_LOCAL_REPLAY' in line or 'P121_RESUMED_PLAN' in line or 'P121_PLAN_PHASE_DONE' in line or 'Exception' in line or 'Caused by:' in line:print(line[:1000],flush=True)
 for line in data.splitlines()[-12:]:print(line[:400],flush=True)
 return dict(mode=mode,boot=boot,wall=round(time.monotonic()-started,3),done=done,exit=server.returncode,rows=rows,plans=plans,resumed=resumed,replays=replays,files=files,error=error)
order=['native','plan','replay'] if seed==999 else ['plan','replay','native']
arms={mode:execute(mode) for mode in order}
a,b,c=arms['native'],arms['plan'],arms['replay'];keys=['x','z','digest','roots','writes','local','tiles','physics','entities','targets','stages','raw']
pairs=[dict(nativeMs=n['ms'],coldMaterializeMs=d['ms'],same=all(n[k]==d[k] for k in keys),x=n['x'],z=n['z']) for n,d in zip(a['rows'],c['rows'])]
ok=all(v['done'] and v['error'] is None for v in arms.values()) and a['exit']==c['exit']==0 and b['exit']==-9 and len(a['rows'])==len(c['rows'])==len(b['plans'])==len(c['resumed'])==len(c['replays'])==len(b['files'])==6 and not b['rows'] and not b['replays'] and not a['files'] and b['files']==c['files'] and all(n['completed']=='true' and n['physical']==9 for n in a['rows']+c['rows']) and all((p['x'],p['z'])==(q['x'],q['z'])==tuple(r)==(d['x'],d['z']) and p['digest']==q['digest']==d['digest'] for p,q,r,d in zip(b['plans'],c['resumed'],c['replays'],c['rows'])) and all(p['same'] for p in pairs) and sum(n['writes'] for n in a['rows'])>0
result={'scope':'actual native local materialization after abrupt process kill and cold replay of durable fixture plan, full layers/height/biome','seed':seed,'arms':arms,'pairs':pairs,'pass':ok}
(p/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
assert ok, 'paired cold replay exactness gate failed'
