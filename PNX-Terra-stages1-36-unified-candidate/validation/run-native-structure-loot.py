#!/usr/bin/env python3
"""Real PNX root staging + two processes on a new loopback flat world, never live."""
from pathlib import Path
import argparse,runpy,hashlib,os,json,shutil,subprocess,re,time
HERE=Path(__file__).absolute().parent
lib=runpy.run_path(str(HERE/'run-native-registry-list.py'));sha,tree=lib['sha'],lib['tree']
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 for name in ('core','adapter','pack','out'):ap.add_argument(name,type=Path)
 ap.add_argument('--port',required=True,type=int);ap.add_argument('--core-sha',required=True);ap.add_argument('--adapter-sha',required=True);ap.add_argument('--pack-tree',required=True)
 a=ap.parse_args();k,j,p,d=(getattr(a,n).resolve() for n in ('core','adapter','pack','out'))
 if not 1024<=a.port<=65534 or any(os.environ.get(e,'') for e in ('JDK_JAVA_OPTIONS','JAVA_TOOL_OPTIONS','_JAVA_OPTIONS')):raise ValueError('inherited flags or port')
 if sha(k)!=a.core_sha or sha(j)!=a.adapter_sha or tree(p)!=a.pack_tree:raise ValueError('wrong explicit fixture input')
 d.mkdir(mode=0o700);cl=d/'classes';cl.mkdir();w=d/'fresh';w.mkdir();ps=w/'plugins';ps.mkdir();shutil.copyfile(j,ps/'PNX-Terra.jar');shutil.copytree(p,ps/'PNX-Terra/packs/OVERWORLD')
 subprocess.run(['javac','--release','21','-proc:none','-cp',str(j)+os.pathsep+str(k),'-d',str(cl),str(HERE/'NativeStructureLootFixture.java')],check=True)
 (cl/'plugin.yml').write_text('name: NativeStructureLootFixture\nversion: "1.0"\nmain: org.powernukkitx.terra.validation.NativeStructureLootFixture\napi: 3.0.0\nload: POSTWORLD\ndepend: [PNX-Terra]\n')
 subprocess.run(['jar','cf',str(ps/'NativeStructureLootFixture.jar'),'-C',str(cl),'.'],check=True)
 (w/'.r16-private-loot-fixture').write_text(str(w)+'\n');(w/'pnx.yml').write_text(f'settings:\n  ip: 127.0.0.1\n  port: {a.port}\n  maxPlayers: 1\n  allowList: true\n  defaultLevelName: world\n  language: eng\nlevel-settings:\n  levelThread: false\n')
 world=w/'worlds/world';world.mkdir(parents=True);(world/'config.json').write_text(json.dumps({'format':'leveldb','enable':True,'generators':{'0':{'name':'flat','seed':20261227,'enableAntiXray':False,'antiXrayMode':'LOW','preDeobfuscate':True,'dimensionData':{'dimensionName':'minecraft:overworld','dimensionId':0,'minHeight':-64,'maxHeight':319,'height':384,'chunkSectionCount':24},'preset':{}}}}))
 (w/'server.properties').write_text(f'server-ip=127.0.0.1\nserver-port={a.port}\nwhite-list=true\nxbox-auth=true\nlevel-name=world\n')
 res={'core':sha(k),'adapter':sha(j),'packTree':tree(p),'scope':'new flat disposable world, no client, actual root journal and native actor projection, not natural scheduling/host acceptance','phases':[]};wal=w/'isolated-loot/loot.wal'
 for phase in ('write','verify'):
  (w/'.r16-private-loot-phase').write_text(phase+'\n');log=d/(phase+'.log');start=time.monotonic();stopped=False
  with log.open('wb') as f:
   proc=subprocess.Popen(['java','-Xms256m','-Xmx2500m','-XX:ActiveProcessorCount=3','-Djava.awt.headless=true','-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true','-jar',str(k)],cwd=w,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
   try:
    while proc.poll() is None and time.monotonic()-start<180:
     time.sleep(.5);raw=log.read_text(errors='replace')
     if 'NATIVE_LOOT_FIXTURE_PASS' in raw or 'NATIVE_LOOT_FIXTURE_FAIL' in raw:break
   finally:
    if proc.poll() is None:
     try:proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(35);stopped=True
     except (BrokenPipeError,subprocess.TimeoutExpired):
      proc.terminate()
      try:proc.wait(10)
      except subprocess.TimeoutExpired:proc.kill();proc.wait()
  raw=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'));lines=re.findall(r'NATIVE_LOOT_FIXTURE_PASS [^\r\n]+',raw)
  ok=len(lines)==1 and f'phase={phase} chests=64' in lines[0] and 'ACK=4 liveClients=0' in lines[0] and 'NATIVE_LOOT_FIXTURE_FAIL' not in raw and stopped and proc.returncode==0 and re.findall(r'Opening server on ([^\s]+)',raw)==[f'127.0.0.1:{a.port}'] and wal.is_file()
  walhash=sha(wal) if wal.is_file() else None
  if phase=='verify':ok=ok and walhash==res['phases'][0]['walSHA256'] and lines[0].replace('phase=verify','phase=write')==res['phases'][0]['receipt'][0]
  res['phases'].append(dict(phase=phase,pass_=ok,receipt=lines,walSHA256=walhash,stopped=stopped,exit=proc.returncode,elapsed=round(time.monotonic()-start,3)));(d/'result.json').write_text(json.dumps(res,indent=2)+'\n')
  if not ok:raise SystemExit(f'{phase} FAILED: '+str(log))
 print(json.dumps(res,indent=2))
if __name__=='__main__':main()
