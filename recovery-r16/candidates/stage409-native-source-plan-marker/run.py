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
  server=subprocess.Popen([str(java),'-XX:ActiveProcessorCount=3','-Xms512m','-Xmx2560m','-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.fixture.detachedAnchorTranscript=true','-Dpnxterra.fixture.planPhase='+mode,'-Dpnxterra.fixture.sourcePlanV1=true','-Dpnxterra.fixture.compositeJournal=true','-Dpnxterra.fixture.retireDerived=true','-Dpnxterra.fixture.deferDerived=true','-Dpnxterra.fixture.rollBytes=1048576','-Dpnxterra.fixture.compactLocator=true','-Dpnxterra.fixture.batchStableDelta=true','-Dpnxterra.fixture.boundedLookupShadow=true','-Dpnxterra.rle.base=true','-Dpnxterra.stable.memo=true','-Dpnxterra.shared.column=true','-Dpnxterra.cellvalue.vertical.certificate=true','-jar',str(jar),'--disable-ansi'],cwd=root,env=env,stdin=subprocess.PIPE,stdout=l,stderr=subprocess.STDOUT,preexec_fn=lambda:os.sched_setaffinity(0,server_affinity))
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
 for m in re.finditer(r'P121_ANCHOR_TRANSCRIPT mode=(\w+) x=(-?\d+) z=(-?\d+) ms=([0-9.]+) digest=(none|[0-9a-f]{64}) roots=(-?\d+) localSha=(none|[0-9a-f]{64}) markerSeq=(\d+) completed=true physical=(\d+) raw=([0-9a-f]{64})',data):
  b,x,z,ms,digest,roots,local,marker,physical,raw=m.groups();rows.append(dict(x=int(x),z=int(z),ms=float(ms),digest=digest,roots=int(roots),local=local,marker=int(marker),physical=int(physical),raw=raw))
 def markers(label):
  return [dict(x=int(x),z=int(z),ms=float(ms),digest=digest,roots=int(roots),local=local,marker=int(marker)) for x,z,ms,digest,roots,local,marker in re.findall(label+r' x=(-?\d+) z=(-?\d+) ms=([0-9.]+) digest=([0-9a-f]{64}) roots=(\d+) localSha=([0-9a-f]{64}) markerSeq=(\d+) completed=false physical=0',data)]
 plans=markers('P121_ANCHOR_PLAN');resumed=markers('P121_RESUMED_PLAN')
 replays=[dict(x=int(x),z=int(z),local=d) for x,z,d in re.findall(r'P121_NATIVE_LOCAL_REPLAY x=(-?\d+) z=(-?\d+) local=([0-9a-f]{64})',data)]
 receipts={str(f.relative_to(root)):hashlib.sha256(f.read_bytes()).hexdigest() for f in (root/'plugins/PNX-Terra/journal').glob('*.generation-policy')}
 opens=re.findall(r'COMPOSITE_RUNTIME_OPEN epoch=(\d+) sealed=(\d+) total=(\d+) mountMs=([0-9.]+)',data)
 rolls=re.findall(r'COMPOSITE_RUNTIME_ROLL epoch=(\d+) sealed=(\d+) tailBytes=(\d+) ms=([0-9.]+)',data)
 for line in data.splitlines():
  if 'P121_ANCHOR_TRANSCRIPT' in line or 'P121_ANCHOR_PLAN' in line or 'P121_NATIVE_LOCAL_REPLAY' in line or 'P121_RESUMED_PLAN' in line or 'P121_PLAN_PHASE_DONE' in line or 'Exception' in line or 'Caused by:' in line or 'P121_BOUNDED_COW' in line or 'COMPOSITE_RUNTIME_OPEN' in line or line.strip().startswith('at '):print(line[:1000],flush=True)
 for line in data.splitlines()[-12:]:print(line[:400],flush=True)
 return dict(mode=mode,boot=boot,wall=round(time.monotonic()-started,3),done=done,exit=server.returncode,rows=rows,plans=plans,resumed=resumed,replays=replays,receipts=receipts,opens=opens,rolls=rolls,error=error,boundedShadow=data.count('P121_BOUNDED_COW_SHADOW_PASS'))
order=['native','plan','replay'] if seed==999 else ['plan','replay','native']
arms={mode:execute(mode) for mode in order}
a,b,c=arms['native'],arms['plan'],arms['replay']
expected={"999":[{"x":64,"z":-64,"digest":"b09fbf8362fea327469f926326ee76d585dc659fc0a05a64fa25a9002ca15196","roots":760,"raw":"60cd10789a8fc95ab3fe56566891c65044f1efd40d20a2da44b10bbc840d6955"},{"x":-63,"z":64,"digest":"df657ee6970bfa4dac1d030b2dffce9687d969ad740a759ad23a35bca10f63dc","roots":132,"raw":"8e5da5364e2e102748c45f8d1270fe8ec6b74fcb475600f44dc3128a2c08e977"},{"x":127,"z":127,"digest":"ad9a86567cdcf7a1d5ccc6557355d581a666fd47fa238dc4ada194249ade048e","roots":166,"raw":"efadbb2b102bb0ec9e79b9c9bce88452200fefdcac1bfcd2d34ea70eadab56e3"},{"x":-128,"z":-128,"digest":"475463e5e393201661f5962a4e83fa4d19d7c29672f4fa6a4f59ec700ca2d802","roots":15,"raw":"219b3207cc507100ca3860ef10cd8da9e048d24309f893f8400015a714b6a273"},{"x":192,"z":-177,"digest":"902d9d6c3acce9b0c7b28a49cfdb6839da722fb9a99d09d6fbdffd0c2bdb3a61","roots":109,"raw":"582cee5ce3b5e3d9878ca0c19365c475164c71508b5decdf09e74dabc5b20e24"},{"x":-201,"z":183,"digest":"92a123fa7b6e2c0823f25bbd37e33a5e4cb39f2c4022d6ba307868fec3c4d8e1","roots":338,"raw":"a32a85cd1c099a2d7abd9af68e7d76c303d50b2dbee34cfcef62661bf7509a6c"}],"20261228":[{"x":64,"z":-64,"digest":"997759fe14991469e37d553331dd557faf15fc04e2b66c455ffc735f4d21f0f7","roots":601,"raw":"6cb99c69244b7cf5df8475159a70966312ad1c2874df8ece1f10d551dbc1c849"},{"x":-63,"z":64,"digest":"393d9b39537f09ece1c4ace0b62a0c7ed98c008ca6574e4a521a5020368433c9","roots":77,"raw":"4d194fb53d1c5827a0da3bb2020a0dc41b165c9caffdd9ff5b35d225158ab4ee"},{"x":127,"z":127,"digest":"b47003b69c7b230d8d5fcddd8ab8a58999352d8b468fd253b27028f4ffe7a8ea","roots":93,"raw":"26f60862e26edf87da1fe0d782c64617150d2212302055bba3bcecede8b59db0"},{"x":-128,"z":-128,"digest":"dff6927778247b51f1fa03004bd64c24a70c8d7880aef638ceffe67f60c96b38","roots":525,"raw":"4ef8dd20171c77b215046c634e47df94eace26e8d5b034fb5611f3f37d8a5daa"},{"x":192,"z":-177,"digest":"347ee9fd628d9758605bd81a5419738915608bb410f1fc1d3951930f514de9a6","roots":260,"raw":"5dc3dd351eb7a17cd02c6315148f33be2266a62072cf953cf7133edf18f2a4df"},{"x":-201,"z":183,"digest":"992508b342ccc29826e1af0bc55bdc7239469cdfa68c04a457c08bac0124d213","roots":125,"raw":"8ec71360507560367694a6c214df19385c6e25359a2c6442b9e49fa1b158f629"}]}[str(seed)]
pairs=[]
for e,n,planRow,q,r,d in zip(expected,a['rows'],b['plans'],c['resumed'],c['replays'],c['rows']):
 markerKeys=['x','z','digest','roots','local','marker']
 same=all(planRow[k]==q[k]==d[k] for k in markerKeys) and all(e[k]==d[k] for k in ['x','z','digest','roots','raw']) and all(n[k]==d[k] for k in ['x','z','raw']) and all(r[k]==d[k] for k in ['x','z','local']) and n['digest']=='none' and n['physical']==d['physical']==9
 pairs.append(dict(x=e['x'],z=e['z'],same=same,nativeMs=n['ms'],planMs=planRow['ms'],coldMaterializeMs=d['ms']))
ok=all(v['done'] and v['error'] is None for v in arms.values()) and a['exit']==c['exit']==0 and b['exit']==-9 and len(a['rows'])==len(b['plans'])==len(c['resumed'])==len(c['replays'])==len(c['rows'])==len(pairs)==6 and not b['rows'] and not b['replays'] and all(p['same'] for p in pairs) and bool(b['receipts']) and b['receipts']==c['receipts'] and any(int(o[1])>0 for o in c['opens'])
result={'scope':'actual Terra source proof marker in native segmented WAL, abrupt stop and target-index-only native cold local replay; no source barrier change','seed':seed,'arms':arms,'pairs':pairs,'pass':ok}
(p/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
assert ok, 'exact indexed cold source plan gate failed'
