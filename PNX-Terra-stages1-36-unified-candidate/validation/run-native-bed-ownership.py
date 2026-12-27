#!/usr/bin/env python3
"""Build a test-only companion and start two local allow-listed PNX processes in a NEW marked flat world."""
from pathlib import Path
import argparse,runpy,hashlib,os,json,shutil,subprocess,re,time
HERE=Path(__file__).absolute().parent
lib=runpy.run_path(str(HERE/'run-native-registry-list.py'));sha,tree=lib['sha'],lib['tree']
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 for name in ('core','adapter','pack','out'):ap.add_argument(name,type=Path)
 ap.add_argument('--port',required=True,type=int);a=ap.parse_args();k,j,p,d=(getattr(a,n).resolve() for n in ('core','adapter','pack','out'))
 if not 1024<=a.port<=65534 or any(os.environ.get(e,'') for e in ('JDK_JAVA_OPTIONS','JAVA_TOOL_OPTIONS','_JAVA_OPTIONS')):raise ValueError('inherited flags or port')
 if sha(k)!='85b7aaaae54c35804ec39d04bd978e0f1eb95d8fefbfb6c61743aa2962bcf496' or tree(p) not in {'13300b3109d1e15ed8ba33c117bce113d0034705284800c1048175303e24cb0b','6c622a74684d409c5c74ab5bc905cc6f7ed1487fcc46d4e8641d90532b26c3b1'}:raise ValueError('wrong fixture')
 d.mkdir(mode=0o700);cl=d/'classes';cl.mkdir();w=d/'fresh';w.mkdir();ps=w/'plugins';ps.mkdir();shutil.copyfile(j,ps/'PNX-Terra.jar');shutil.copytree(p,ps/'PNX-Terra/packs/OVERWORLD')
 subprocess.run(['javac','--release','25','-proc:none','-Xlint:all,-classfile','-Werror','-cp',str(j)+os.pathsep+str(k),'-d',str(cl),str(HERE/'NativeBedOwnershipFixture.java')],check=True)
 (cl/'plugin.yml').write_text('name: NativeBedOwnershipFixture\nversion: "1.0"\nmain: org.powernukkitx.terra.validation.NativeBedOwnershipFixture\napi: 3.0.0\nload: POSTWORLD\ndepend: [PNX-Terra]\n')
 subprocess.run(['jar','cf',str(ps/'NativeBedOwnershipFixture.jar'),'-C',str(cl),'.'],check=True)
 (w/'.r16-private-bed-pack').write_text(tree(p)+'\n');(w/'.r16-private-bed-fixture').write_text(str(w)+'\n');(w/'pnx.yml').write_text(f'settings:\n  ip: 127.0.0.1\n  port: {a.port}\n  maxPlayers: 1\n  allowList: true\n  defaultLevelName: world\n  language: eng\nlevel-settings:\n  levelThread: false\n')
 world=w/'worlds/world';world.mkdir(parents=True);(world/'config.json').write_text(json.dumps({'format':'leveldb','enable':True,'generators':{'0':{'name':'flat','seed':20261227,'enableAntiXray':False,'antiXrayMode':'LOW','preDeobfuscate':True,'dimensionData':{'dimensionName':'minecraft:overworld','dimensionId':0,'minHeight':-64,'maxHeight':319,'height':384,'chunkSectionCount':24},'preset':{}}}}))
 (w/'server.properties').write_text(f'server-ip=127.0.0.1\nserver-port={a.port}\nwhite-list=true\nxbox-auth=true\nlevel-name=world\n')
 res={'core':sha(k),'adapter':sha(j),'packTree':tree(p),'scope':'new flat disposable world, no client, one selected structure, not collision/host acceptance','phases':[]};wal=w/'isolated-placement/bandit.wal'
 for phase in ('write','verify'):
  (w/'.r16-private-bed-phase').write_text(phase+'\n');log=d/(phase+'.log');start=time.monotonic();stopped=False
  with log.open('wb') as f:
   proc=subprocess.Popen(['java','-Xms256m','-Xmx2500m','-XX:ActiveProcessorCount=3','-Djava.awt.headless=true','-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true','-jar',str(k)],cwd=w,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
   try:
    while proc.poll() is None and time.monotonic()-start<180:
     time.sleep(.5);raw=log.read_text(errors='replace')
     if 'NATIVE_BED_FIXTURE_PASS' in raw or 'NATIVE_BED_FIXTURE_FAIL' in raw:break
   finally:
    if proc.poll() is None:
     try:proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(35);stopped=True
     except (BrokenPipeError,subprocess.TimeoutExpired):
      proc.terminate()
      try:proc.wait(10)
      except subprocess.TimeoutExpired:proc.kill();proc.wait()
  raw=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'));lines=re.findall(r'NATIVE_BED_FIXTURE_PASS [^\r\n]+',raw)
  ok=lines==[f'NATIVE_BED_FIXTURE_PASS phase={phase} writes=3808 acks=6 redTiles=20 pairs=10 crossChunkPairs=2 color=14 liveClients=0'] and not 'NATIVE_BED_FIXTURE_FAIL' in raw and stopped and proc.returncode==0 and re.findall(r'Opening server on ([^\s]+)',raw)==[f'127.0.0.1:{a.port}'] and wal.is_file()
  if phase=='write':ok=ok and 'REAL_STAGED_TILE_LIFECYCLE_PASS' in raw and 'NATIVE_EXISTING_TILE_REFUSALS_PASS count=3 auxCompatible=true rollback=true untouchedWhite=true' in raw
  walhash=sha(wal) if wal.is_file() else None
  if phase=='verify':ok=ok and walhash==res['phases'][0]['walSHA256']
  res['phases'].append(dict(phase=phase,pass_=ok,receipt=lines,walSHA256=walhash,stopped=stopped,exit=proc.returncode));(d/'result.json').write_text(json.dumps(res,indent=2)+'\n')
  if not ok:raise SystemExit(f'{phase} FAILED: '+str(log))
 print(json.dumps(res,indent=2))
if __name__=='__main__':main()
