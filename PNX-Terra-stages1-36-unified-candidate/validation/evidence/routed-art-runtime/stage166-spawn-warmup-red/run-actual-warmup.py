"""Actual operator command on an isolated fresh derivative of verified initial kit.
Only cloud heap admission is injected, no headless generation fixture flag.
An additional explicitly tested operator plugin, no modification to original ZIP."""
import argparse,hashlib,json,os,re,subprocess,time,zipfile
from pathlib import Path
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('output',type=Path);p.add_argument('jdk',type=Path);a=p.parse_args()
 archive,out,jdk=(x.resolve() for x in (a.archive,a.output,a.jdk));C=Path(__file__).resolve().parent
 assert not out.exists() and sha(archive)=='165dab074c4a9f2e40f38a201339981c131cb62bb0188a77e52f637b4bb039a6'
 out.mkdir();root=out/'payload';root.mkdir()
 with zipfile.ZipFile(archive) as z:
  assert z.testzip() is None and all('..' not in Path(i.filename).parts and not Path(i.filename).is_absolute() for i in z.infolist());z.extractall(root)
 original={n:h for h,n in (line.split('  ',1) for line in (root/'SHA256SUMS').read_text().splitlines())}
 assert all(sha(root/n)==h for n,h in original.items())
 plugin=root/'plugins/R16SpawnWarmup.jar';plugin.write_bytes((C/'R16SpawnWarmup.jar').read_bytes());(root/'plugins/R16SpawnWarmup').mkdir()
 assert all(sha(root/n)==h for n,h in original.items())
 with (root/'SHA256SUMS').open('a') as f:f.write(sha(plugin)+'  plugins/R16SpawnWarmup.jar\n')
 wrapper=out/'cloud-java-probe'
 wrapper.write_text('#!/usr/bin/env python3\nimport os,sys\njdk='+repr(str(jdk/'bin/java'))+'\nargs=sys.argv[1:]\nif "-jar" in args and args[args.index("-jar")+1]=="engine/powernukkitx.jar":args=["-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true"]+args\nos.execv(jdk,[jdk]+args)\n');wrapper.chmod(0o700)
 env=os.environ.copy();env['PNX_JAVA']=str(wrapper);env['PNX_TERRA_ACTIVE_PROCESSORS']='3'
 for k in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS'):env.pop(k,None)
 log=out/'server.log';start=time.monotonic();state='TIMEOUT';sent=False;completeTime=None;center=None
 with log.open('wb') as f:
  proc=subprocess.Popen(['bash',str(root/'start-immutable-new-world.sh'),'fresh'],cwd=root,env=env,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
  try:
   while proc.poll() is None and time.monotonic()-start<650:
    data=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'))
    if 'Runtime smoke requesting target neighborhood' in data:raise AssertionError('headless smoke contamination')
    if 'Done (' in data and not sent:
     proc.stdin.write(b'r16warmup status\nr16warmup start 1\nr16warmup start 1\n');proc.stdin.flush();sent=True
    g=re.search(r'R16_SPAWN_WARMUP_START targets=9 radius=1 center=(-?\d+),(-?\d+) maxPending=4 noPlayers=true',data)
    if g:center=tuple(map(int,g.groups()))
    if 'R16 warmup refused:' in data or 'R16_SPAWN_WARMUP_STOPPED' in data or 'Journal FileStore physical disk reservation denied' in data:
     state='REFUSED';break
    if 'R16_SPAWN_WARMUP_COMPLETE 9/9 allDurableAndLightingReady=true' in data and completeTime is None:completeTime=time.monotonic()
    if completeTime is not None and time.monotonic()-completeTime>=20:state='COMPLETE';break
    time.sleep(2)
   if proc.poll() is None:proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(timeout=45)
  finally:
   if proc.poll() is None:proc.kill();proc.wait(timeout=15)
 data=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'))
 result={'scope':'actual explicit operator warmup command in private derived quality20 ordinary fresh new-world fixture, no real player or host','state':state,'verdict':'PENDING_STRICT','center':center,'seconds':round(time.monotonic()-start,2),'childExit':proc.returncode,'completeProcessSeconds':round(completeTime-start,2) if completeTime else None,'pluginSHA256':sha(plugin),'duplicateStartRejected':'Already running:' in data}
 (out/'result.json').write_text(json.dumps(result,indent=2))
 try:
  assert state=='COMPLETE' and proc.returncode==0 and center is not None and result['duplicateStartRejected']
  assert data.count('R16_SPAWN_WARMUP_START targets=9') in (1,2) # logger and console echo
  assert 'R16_SPAWN_WARMUP_STOPPED' not in data and 'R16 warmup target failed' not in data
  wal,=list((root/'plugins/PNX-Terra/journal').glob('*.pnxterra.wal'))
  cp=os.pathsep.join(map(str,(C/'verify-classes',root/'powernukkitx.jar',root/'plugins/PNX-Terra-1.0.0.jar')))
  with (out/'strict-nine.txt').open('wb') as f:subprocess.run([str(jdk/'bin/java'),'-Xmx1800m','-XX:ActiveProcessorCount=2','-Dpnx.verify.spawnWarmupRadius1=true','-Dpnx.verify.physicalBlocks=true','-Dpnx.verify.verbosePhysicalFailures=true','-Dpnx.verify.legacyWithoutProjection=false','-cp',cp,'org.powernukkitx.terra.crosschunk.journal.VerifySmokePersistence',str(wal),'world|20261228|dimension=0',str(center[0]),str(center[1]),'256',str(root/'worlds/world/db')],stdout=f,stderr=subprocess.STDOUT,check=True)
  strict=(out/'strict-nine.txt').read_text();assert 'PASS 9/9 complete LevelDB targets and matching WAL projection acknowledgements' in strict and len(re.findall(r'^Physical WAL/LevelDB .* differences=0$',strict,re.M))==9
  result.update(verdict='PASS',walSHA256=sha(wal),strictRawNine=True)
 except BaseException as e:result.update(verdict='FAIL',error=str(e));(out/'result.json').write_text(json.dumps(result,indent=2));raise
 (out/'result.json').write_text(json.dumps(result,indent=2));print('ACTUAL_WARMUP_NINE_STRICT_PASS',json.dumps(result))
if __name__=='__main__':main()
