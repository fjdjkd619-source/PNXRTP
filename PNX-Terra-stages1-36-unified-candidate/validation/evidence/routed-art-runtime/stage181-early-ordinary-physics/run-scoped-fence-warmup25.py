"""Actual operator command on an isolated fresh derivative of verified initial kit.
Only cloud heap admission is injected, no headless generation fixture flag.
An additional explicitly tested operator plugin, no modification to original ZIP."""
import argparse,hashlib,json,os,re,subprocess,time,zipfile
from pathlib import Path
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('output',type=Path);p.add_argument('jdk',type=Path);a=p.parse_args()
 archive,out,jdk=(x.resolve() for x in (a.archive,a.output,a.jdk));S=Path(__file__).resolve().parent; C=S.parent/"stage176-warmup-verified-receipt"
 assert not out.exists()
 out.mkdir();root=out/'payload';root.mkdir()
 with zipfile.ZipFile(archive) as z:
  assert z.testzip() is None and all('..' not in Path(i.filename).parts and not Path(i.filename).is_absolute() for i in z.infolist());z.extractall(root)
 manifest=json.loads((root/'MANIFEST.json').read_text())
 assert manifest['status']=='initial-test-only' and manifest['packTree']=='137642f6c24a8a4c551092b05d15e4f1d5012b829f267b398d0dbcff5f01345b' and manifest['core']=='f3e5bb2aaa5bbd5564c6d82c7f76dfac24e5291b0695edfabe8729910ab30b1f' and not manifest['includesExistingWorlds'] and not manifest['productionAcceptance']
 original={n:h for h,n in (line.split('  ',1) for line in (root/'SHA256SUMS').read_text().splitlines())}
 assert all(sha(root/n)==h for n,h in original.items())
 plugin=root/'plugins/R16SpawnWarmup.jar';plugin.write_bytes((C/'R16SpawnWarmup.jar').read_bytes());(root/'plugins/R16SpawnWarmup').mkdir();assert sha(plugin)=='0228ef71ca2fc363041d97359dd9dd5928e08192d2b3a42fd16c04f765de832b'
 assert all(sha(root/n)==h for n,h in original.items())
 # Explicit test derivative, never an updated release or the original owner archive.
 new=S/'powernukkitx-scoped-fence.jar'; assert sha(new)=='e5179a78fdc446286cff1fe2b614d1c096045cecbdf729ddd592aca44a78ab97'
 with zipfile.ZipFile(root/'powernukkitx.jar') as before,zipfile.ZipFile(new) as after:
  assert before.namelist()==after.namelist()
  assert [n for n in before.namelist() if hashlib.sha256(before.read(n)).digest()!=hashlib.sha256(after.read(n)).digest()]==['org/powernukkitx/level/Level.class']
 (root/'powernukkitx.jar').write_bytes(new.read_bytes())
 manifest.update(core=sha(new),status='isolated-fence-candidate-test-only',productionAcceptance=False)
 (root/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
 original.update({'powernukkitx.jar':sha(root/'powernukkitx.jar'),'MANIFEST.json':sha(root/'MANIFEST.json')})
 (root/'SHA256SUMS').write_text(''.join(f'{h}  {n}\n' for n,h in sorted(original.items())))
 assert all(sha(root/n)==h for n,h in original.items())
 # Hardlink only exact immutable pack JAR/source copies to reduce cloud disk
 # admission pressure; user package bytes remain unchanged.
 ref=C.parent/'stage173-next-art-frozen/alias/pack';pack=root/'plugins/PNX-Terra/packs/OVERWORLD'
 for f in pack.rglob('*'):
  if not f.is_file():continue
  q=ref/f.relative_to(pack);assert sha(f)==sha(q);tmp=f.with_name(f.name+'.duplicate-source');os.link(q,tmp);os.replace(tmp,f)
 with (root/'SHA256SUMS').open('a') as f:f.write(sha(plugin)+'  plugins/R16SpawnWarmup.jar\n')
 wrapper=out/'cloud-java-probe'
 wrapper.write_text('#!/usr/bin/env python3\nimport os,sys\njdk='+repr(str(jdk/'bin/java'))+'\nargs=sys.argv[1:]\nif "-jar" in args and args[args.index("-jar")+1]=="engine/powernukkitx.jar":args=["-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true","-Dpnxterra.testOnly.verifyDurableProjection=true"]+args\nos.execv(jdk,[jdk]+args)\n');wrapper.chmod(0o700)
 env=os.environ.copy();env['PNX_JAVA']=str(wrapper);env['PNX_TERRA_ACTIVE_PROCESSORS']='3'
 for k in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS'):env.pop(k,None)
 log=out/'server.log';start=time.monotonic();state='TIMEOUT';sent=False;completeTime=None;center=None;sentTime=None
 with log.open('wb') as f:
  proc=subprocess.Popen(['bash',str(root/'start-immutable-new-world.sh'),'fresh'],cwd=root,env=env,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
  try:
   while proc.poll() is None and time.monotonic()-start<650:
    data=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'))
    if 'Runtime smoke requesting target neighborhood' in data:raise AssertionError('headless smoke contamination')
    if 'Done (' in data and not sent:
     proc.stdin.write(b'r16warmup status\nr16warmup start 2\nr16warmup start 2\n');proc.stdin.flush();sent=True;sentTime=time.monotonic()
    g=re.search(r'R16_SPAWN_WARMUP_START targets=25 radius=2 center=(-?\d+),(-?\d+) maxPending=4 noPlayers=true',data)
    if g:center=tuple(map(int,g.groups()))
    if 'R16 warmup refused:' in data or 'R16_SPAWN_WARMUP_STOPPED' in data or 'Journal FileStore physical disk reservation denied' in data:
     state='REFUSED';break
    if 'R16_SPAWN_WARMUP_COMPLETE 25/25 allDurableAndLightingReady=true' in data and completeTime is None:completeTime=time.monotonic()
    if completeTime is not None and time.monotonic()-completeTime>=20:state='COMPLETE';break
    time.sleep(2)
   if proc.poll() is None:proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(timeout=45)
  finally:
   if proc.poll() is None:proc.kill();proc.wait(timeout=15)
 data=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'))
 result={'scope':'actual explicit operator warmup command in private derived Quality32 early-fence candidate5B exact scoped ordinary fresh new-world fixture, no real player or host','state':state,'verdict':'PENDING_STRICT','center':center,'seconds':round(time.monotonic()-start,2),'childExit':proc.returncode,'completeProcessSeconds':round(completeTime-start,2) if completeTime else None,'pluginSHA256':sha(plugin),'coreSHA256':sha(new),'duplicateStartRejected':'Already running:' in data,'commandElapsedSeconds':round(completeTime-sentTime,2) if completeTime else None}
 (out/'result.json').write_text(json.dumps(result,indent=2))
 try:
  assert state=='COMPLETE' and proc.returncode==0 and center is not None and result['duplicateStartRejected']
  assert data.count('R16_SPAWN_WARMUP_START targets=25') in (1,2)
  assert 'R16_SPAWN_WARMUP_STOPPED' not in data and 'R16 warmup target failed' not in data
  actual=set((int(x),int(z)) for x,z in re.findall(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\]',data))
  target={(center[0]+x,center[1]+z) for x in range(-2,3) for z in range(-2,3)}
  assert target<=actual
  wal,=list((root/'plugins/PNX-Terra/journal').glob('*.pnxterra.wal'))
  cp=os.pathsep.join(map(str,(C/'verify-classes',root/'powernukkitx.jar',root/'plugins/PNX-Terra-1.0.0.jar')))
  base=[str(jdk/'bin/java'),'-Xmx1800m','-XX:ActiveProcessorCount=2','-Dpnx.verify.spawnWarmupRadius2=true','-Dpnx.verify.physicalBlocks=true','-Dpnx.verify.verbosePhysicalFailures=true','-Dpnx.verify.collectAllPhysicalDifferences=true','-Dpnx.verify.legacyWithoutProjection=false','-cp',cp,'org.powernukkitx.terra.crosschunk.journal.VerifySmokePersistence',str(wal),'world|20261228|dimension=0',str(center[0]),str(center[1]),'256',str(root/'worlds/world/db')]
  with (out/'strict-25.txt').open('wb') as f:strict=subprocess.run(base,stdout=f,stderr=subprocess.STDOUT)
  text=(out/'strict-25.txt').read_text();assert len(re.findall(r'^Physical WAL/LevelDB ',text,re.M))==25
  physicalRows=len(re.findall(r'^PHYSICAL_MISMATCH ',text,re.M))
  with (out/'metadata-25.txt').open('wb') as f:subprocess.run([x.replace('-Dpnx.verify.physicalBlocks=true','-Dpnx.verify.physicalBlocks=false') for x in base],stdout=f,stderr=subprocess.STDOUT,check=True)
  assert 'PASS 25/25 complete LevelDB targets and matching WAL projection acknowledgements' in (out/'metadata-25.txt').read_text()
  assert (strict.returncode==0 and physicalRows==0) or (strict.returncode==1 and physicalRows>0 and 'all-target strict physical WAL winner mismatch' in text)
  result.update(verdict='STRICT_PASS' if strict.returncode==0 else 'PREPHYSICS_25_PASS_RAW_RED',strictRaw25=strict.returncode==0,physicalMismatchRows=physicalRows,prephysics25=True,walSHA256=sha(wal),strict420Command=result['commandElapsedSeconds']<=420)
 except BaseException as e:result.update(verdict='FAIL',error=str(e));(out/'result.json').write_text(json.dumps(result,indent=2));raise
 (out/'result.json').write_text(json.dumps(result,indent=2));print('ACTUAL_WARMUP_25_NATIVE_RESULT',json.dumps(result))
if __name__=='__main__':main()
