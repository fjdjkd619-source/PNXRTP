from pathlib import Path
import os,subprocess,shutil,socket,time,json,sys
mode=sys.argv[1];assert mode in ('off','on')
p=Path.cwd().resolve();root=(p/'pnx.fix'/('nexuz-bench-stage684-'+mode)).resolve()
assert not root.exists();root.parent.mkdir(exist_ok=True)
shutil.copytree(p/'stage680-base',root)
assert (root/'.pnxterra-nexuz-bench').read_text()=='PNXRTP-NEXUZ-BENCH-v1\n'
assert not any((root/q).exists() for q in ('engine','worlds/world/db','plugins/PNX-Terra/journal','server.lock'))
(root/'engine').mkdir();jar=root/'engine/powernukkitx.jar';addon=root/'plugins/PNX-Terra-1.0.0.jar'
shutil.copyfile(p/('fixture-'+mode+'.jar'),jar)
shutil.copyfile(p/'ActorViewFixture.jar',root/'plugins/ActorViewFixture.jar')
(root/'plugins/ActorViewFixture').mkdir(exist_ok=True)
# Only fixture copies: native client is explicitly no-pack; generator packs/addons untouched.
shutil.rmtree(root/'resource_packs');(root/'resource_packs').mkdir()
with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as tcp:
 tcp.bind(('127.0.0.1',0));port=tcp.getsockname()[1]
with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as udp:
 udp.bind(('127.0.0.1',0));media=udp.getsockname()[1]
(root/'pnx.yml').write_text(f'''settings:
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
''')
(root/'server.properties').write_text(f'server-ip=127.0.0.1\nserver-port={port}\nwhite-list=false\nxbox-auth=false\nlevel-name=world\nforce-resources=false\n')
(root/'.pnxterra-local-protocol-fixture').write_text('pnxterra-local-protocol-fixture-v1\n'+str(root)+'\n')
java=Path(os.environ['JAVA_HOME'])/'bin/java';env=os.environ.copy()
for key in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS'):env.pop(key,None)
cg=Path(os.environ['PNX_CGROUP']);assert cg.parent==Path('/sys/fs/cgroup') and cg.name.startswith('pnx-r16-')
assert (cg/'memory.max').read_text().strip()=='6442450944' and (cg/'cpu.max').read_text().strip()=='300000 100000' and (cg/'memory.swap.max').read_text().strip()=='0'
aff=sorted(os.sched_getaffinity(0));assert len(aff)>=3;aff=aff[:3]
prefix=['bash','-ec','printf "%s\\n" "$$" | sudo tee "$1/cgroup.procs" >/dev/null; test "$(cat /proc/$$/cgroup)" = "0::/${1##*/}"; shift; exec "$@"','pnx-cgroup',str(cg)]
out=p/'pair-evidence'/mode;out.mkdir(parents=True,exist_ok=False)
status='prepare';server=None;client=None;error=None
try:
 subprocess.run([str(java),'-Xmx384m','-XX:ActiveProcessorCount=2','-cp',f'{jar}:{addon}','org.powernukkitx.terra.crosschunk.identity.PrepareNewImmutableWorld','new-world-immutable-base-v1',str(root),'config'],cwd=root,env=env,check=True)
 with (out/'server.log').open('wb') as sf,(out/'client.log').open('wb') as cf:
  server=subprocess.Popen(prefix+[str(java),'-Xms512m','-Xmx2560m','-XX:+UseG1GC','-XX:ActiveProcessorCount=3','-Djava.awt.headless=true','-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.stable.hotPair=true','-Dpnxterra.stable.hotPairTrace=false','-Dpnxterra.nearHoleFocus=true','-Dpnxterra.nexuz.fullInline=true','-Dpnxterra.nexuz.entityTrace=true','-Dpnxterra.nexuz.actorLifecycleTrace=true','-jar',str(jar),'--disable-ansi'],cwd=root,env=env,stdin=subprocess.PIPE,stdout=sf,stderr=subprocess.STDOUT,preexec_fn=lambda:os.sched_setaffinity(0,set(aff)))
  deadline=time.monotonic()+240
  while time.monotonic()<deadline and server.poll() is None:
   s=(out/'server.log').read_text(errors='replace')
   if 'Done (' in s and 'Opening server on' in s:break
   time.sleep(.5)
  else:raise RuntimeError('native server startup missing')
  status='joining'
  client=subprocess.Popen([str(java),'-XX:ActiveProcessorCount=2','-Xmx512m','-Dpnx.fixture.actorView684=true','-cp',f'{p/"probe-classes"}:{jar}','NativeTerraOfflineSpawnProbe',str(root),str(port),'R16FixtureA'],cwd=root,env=env,stdout=cf,stderr=subprocess.STDOUT)
  deadline=time.monotonic()+870
  while time.monotonic()<deadline and server.poll() is None and client.poll() is None:
   s=(out/'server.log').read_text(errors='replace')
   if 'P121_STAGE684_FIXTURE_FAILURE' in s or 'generation halted' in s.lower():raise RuntimeError('native server/fixture failure marker')
   time.sleep(.5)
  if client.poll()!=0:raise RuntimeError('actual native client failed or timeout')
  assert 'P121_STAGE684_FIXTURE_DONE' in (out/'server.log').read_text(errors='replace')
  assert 'LOCAL684_CLIENT_DONE' in (out/'client.log').read_text(errors='replace')
  status='complete'
except Exception as e:error=type(e).__name__+': '+str(e)
finally:
 if client is not None and client.poll() is None:
  client.terminate()
  try:client.wait(15)
  except subprocess.TimeoutExpired:client.kill();client.wait()
 if server is not None and server.poll() is None:
  try:server.stdin.write(b'stop\n');server.stdin.flush();server.wait(140)
  except (BrokenPipeError,subprocess.TimeoutExpired):
   server.terminate()
   try:server.wait(15)
   except subprocess.TimeoutExpired:server.kill();server.wait()
 r={'scope':'native loopback actor viewing diagnostic, not regular survival motion or rendering','mode':mode,'status':status,'error':error,'serverExit':None if server is None else server.poll(),'clientExit':None if client is None else client.poll(),'cpuAffinity':aff}
 (out/'driver.json').write_text(json.dumps(r,indent=2));print('P121_STAGE684_DRIVER',json.dumps(r))
assert status=='complete' and server.poll()==0 and client.poll()==0,error
