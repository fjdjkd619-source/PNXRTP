#!/usr/bin/env python3
"""Actual native offline client against a separate ordinary receipt-bound Terra world.
No production auth change, no private resource pack, no user world, no synthetic generation backend.
"""
import argparse,hashlib,json,os,pathlib,re,shutil,socket,stat,subprocess,time,zipfile
HERE=pathlib.Path(__file__).resolve().parent
DEPLOY=HERE.parent/'deployment'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('core','adapter','pack','jdk','output'):p.add_argument(n,type=pathlib.Path)
 a=p.parse_args()
 core,adapter,pack,jdk,out=(getattr(a,n).resolve() for n in ('core','adapter','pack','jdk','output'))
 assert not out.exists()
 assert sha(core)==os.environ['R16_EXACT_CANDIDATE_CORE_SHA']
 assert sha(adapter)=='322eddb35e4f4c9dc7db02284c2583f94be4b6f74c7a30257b7563db31f02290'
 assert sha(pack)=='e0f7eda665d5ca8fccbd83154e265c3a954c7522638b8ae940e117f0610a8a6e'
 out.mkdir();(out/'engine').mkdir();(out/'plugins/PNX-Terra/packs/OVERWORLD').mkdir(parents=True)
 jar=out/'engine/powernukkitx.jar';addon=out/'plugins/PNX-Terra-1.0.0.jar';shutil.copyfile(core,jar);shutil.copyfile(adapter,addon)
 dst=out/'plugins/PNX-Terra/packs/OVERWORLD'
 with zipfile.ZipFile(pack) as z:
  assert len(z.namelist())==len(set(z.namelist()))==1893 and z.testzip() is None
  assert sum(i.file_size for i in z.infolist())==392904367 and max(i.file_size for i in z.infolist())==12315717
  for i in z.infolist():
   n=pathlib.PurePosixPath(i.filename)
   assert not n.is_absolute() and '..' not in n.parts and not stat.S_ISLNK(i.external_attr>>16) and not i.is_dir()
   q=dst/n;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(z.read(i))
 subprocess.run(['python3',str(HERE/'prepare-bound-fixture-addons.py'),str(addon),str(out/'plugins/PNX-Terra')],check=True)
 subprocess.run(['bash',str(DEPLOY/'configure-terra-world.sh'),'--server-root',str(out),'--world','world','--seed','20261228'],check=True)
 wc=out/'worlds/world/config.json';m=json.loads(wc.read_text());m['generators']['0']['preset']['generation-policy']='immutable-base-v1';wc.write_text(json.dumps(m,indent=2)+'\n')
 with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as tcp:
  tcp.bind(('127.0.0.1',0));port=tcp.getsockname()[1]
 with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as udp:
  udp.bind(('127.0.0.1',0));media=udp.getsockname()[1]
 (out/'pnx.yml').write_text(f'settings:\n  ip: 127.0.0.1\n  port: {port}\n  defaultLevelName: world\n  language: eng\n  allowList: false\n  xboxAuth: false\n  maxPlayers: 2\nplayer-settings:\n  spawnRadius: 2\ngameplay-settings:\n  viewDistance: 6\n  forceResources: false\nlevel-settings:\n  levelThread: false\nchunk-settings:\n  tickRadius: 4\nnetwork-settings:\n  enableQuery: false\n  nethernet:\n    signalingMode: builtin\n    signalingPort: {port}\n    udpPort: {media}\n    stun-servers: []\n    advertise-addresses: ["127.0.0.1"]\n')
 (out/'.pnxterra-local-protocol-fixture').write_text('pnxterra-local-protocol-fixture-v1\n'+str(out)+'\n')
 java=str(jdk/'bin/java');javac=str(jdk/'bin/javac')
 metrics=out/'metrics-classes';metrics.mkdir()
 subprocess.run([javac,'-proc:none','-cp',str(jar),'-d',str(metrics),str(HERE/'R16NetworkReadinessProbe.java')],check=True)
 (metrics/'plugin.yml').write_text('name: R16NetworkReadinessProbe\nmain: org.powernukkitx.terra.probe.R16NetworkReadinessProbe\nversion: 0.1.0\napi: ["3.0.0"]\nload: POSTWORLD\n')
 subprocess.run([str(jdk/'bin/jar'),'cf',str(out/'plugins/R16NetworkReadinessProbe.jar'),'-C',str(metrics),'.'],check=True)
 (out/'plugins/R16NetworkReadinessProbe').mkdir()
 subprocess.run([java,'-Xmx384m','-XX:ActiveProcessorCount=2','-cp',f'{jar}:{addon}','org.powernukkitx.terra.crosschunk.identity.PrepareNewImmutableWorld','new-world-immutable-base-v1',str(out),'20261228'],check=True)
 cl=out/'probe-classes';cl.mkdir()
 subprocess.run([javac,'-proc:none','-cp',str(jar),'-d',str(cl),str(HERE/'NativeTerraOfflineSpawnProbe.java')],check=True)
 env=os.environ.copy()
 for key in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS'):env.pop(key,None)
 serverlog=out/'server.log';clientlog=out/'client.log';started=time.monotonic();state='STARTUP_TIMEOUT';client=None;server=None;clientStart=None;spawnElapsed=None;serverStopTimedOut=False
 with serverlog.open('wb') as l:
  server=subprocess.Popen([java,'-XX:ActiveProcessorCount=3','-Xms512m','-Xmx2560m','-Dpnx.terra.captureGenerationIdentity=true','-jar',str(jar),'--disable-ansi'],cwd=out,env=env,stdin=subprocess.PIPE,stdout=l,stderr=subprocess.STDOUT)
  try:
   while time.monotonic()-started<180 and server.poll() is None:
    data=serverlog.read_text(errors='replace')
    if 'Done (' in data and 'Opening server on' in data:
     state='STARTED';break
    time.sleep(.5)
   if state=='STARTED':
    with clientlog.open('wb') as f:
     clientStart=time.monotonic()
     client=subprocess.Popen([java,'-XX:ActiveProcessorCount=2','-Xmx512m','-cp',f'{cl}:{jar}','NativeTerraOfflineSpawnProbe',str(out),str(port)],cwd=out,env=env,stdout=f,stderr=subprocess.STDOUT)
     while client.poll() is None and server.poll() is None and time.monotonic()-clientStart<820:
      if spawnElapsed is None and 'LOCAL_TERRA_SPAWN_PACKET_PASS' in clientlog.read_text(errors='replace'):
       spawnElapsed=time.monotonic()-clientStart
      time.sleep(.5)
     if client.poll() is None:client.terminate();client.wait(timeout=15)
    state='CLIENT_PASS' if client.returncode==0 and 'LOCAL_CLIENT_DECODE_GATE_PASS' in clientlog.read_text(errors='replace') else 'CLIENT_REFUSED_OR_TIMEOUT'
   if server.poll() is None:
    server.stdin.write(b'stop\n');server.stdin.flush()
    try:server.wait(timeout=90)
    except subprocess.TimeoutExpired:serverStopTimedOut=True
  finally:
   if client is not None and client.poll() is None:client.kill();client.wait(timeout=15)
   if server.poll() is None:server.kill();server.wait(timeout=15)
 (out/'server.exit').write_text(str(server.returncode))
 if client is not None:(out/'client.exit').write_text(str(client.returncode))
 s=serverlog.read_text(errors='replace')
 c=clientlog.read_text(errors='replace') if clientlog.exists() else ''
 # If final response was emitted between last poll and process exit, elapsed is conservatively bounded by exit time.
 if spawnElapsed is None and 'LOCAL_TERRA_SPAWN_PACKET_PASS' in c and clientStart is not None:spawnElapsed=time.monotonic()-clientStart
 success=(state=='CLIENT_PASS' and server.returncode==0 and 'IMMUTABLE_BASE_V1_RUNTIME_OPEN' in s and 'joined the game' in s and 'left the game' in s and 'Error ticking player' not in s and 'Failed to save player data' not in s)
 result={'scope':'actual local self-signed offline native Bedrock client, ordinary bound immutable Terra (exact clean core + true source-anchor priority only), no real auth/visual/host/resource pack acceptance','state':state,'functionalPass':success,'seconds':round(time.monotonic()-started,2),'spawnElapsedSeconds':round(spawnElapsed,2) if spawnElapsed is not None else None,'strict420':spawnElapsed is not None and spawnElapsed<=420,'serverStopTimedOut':serverStopTimedOut,'serverExit':server.returncode,'clientExit':None if client is None else client.returncode,'completedAnchors':s.count('Anchor population durably completed'),'durableRows':s.count('DURABLE_PREPHYSICS_PROJECTION_PASS'),'nonemptyChunkMarkers':re.findall(r'LOCAL_LEVEL_CHUNK unique=(\d+)',c)}
 (out/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
 assert success, 'functional offline Terra spawn gate failed'
if __name__=='__main__':main()
