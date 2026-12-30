#!/usr/bin/env python3
"""Exercise the exact actual explicit diagnostic kit *resume* starter after a
strict passing fresh run. The same marked disposable kit directory only, with
separate exact before snapshot and read-only five-target ResumeProbe fixture.
No live-server, normal production or client acceptance."""
import argparse,pathlib,json,hashlib,shutil,subprocess,time,os,re,zipfile
HERE=pathlib.Path(__file__).resolve().parent

def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('payload','jdk','fresh_result','resume_probe','output'):p.add_argument(n,type=pathlib.Path)
 a=p.parse_args();source,jdk,fresh,probe,out=(getattr(a,n).resolve() for n in ('payload','jdk','fresh_result','resume_probe','output'));assert source.name=='payload' and not out.exists() and not (source/'plugins/ResumeProbe.jar').exists()
 root=str(source);assert all((source/m).read_text()==v+'\n'+root+'\n' for m,v in [(' .pnxterra-fresh-world-diagnostic'.strip(),'pnxterra-fresh-test-v1'),('.pnxterra-bound-resume-diagnostic','pnxterra-bound-resume-v1'),('.pnxterra-grouped-native-derived-fixture','pnxterra-grouped-native-derived-v1')]);j=json.loads(fresh.read_text());assert j['verdict']=='PASS' and j['offlineStrictPhysicalPass'] and j['offlineVerifierExit']==0
 wal,=list((source/'plugins/PNX-Terra/journal').glob('*.wal'));receipt=pathlib.Path(str(wal)+'.generation-policy');assert sha(wal)==j['walSHA256'] and receipt.is_file();original_receipt=sha(receipt)
 out.mkdir();shutil.copytree(source/'worlds/world/db',out/'before-db');
 # Preserve the exact prior authoritative bytes before same-directory restart.
 backup=out/'before-native.zip'
 with zipfile.ZipFile(backup,'x',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
  z.write(wal,'journal/'+wal.name);z.write(receipt,'journal/'+receipt.name)
  for f in (out/'before-db').rglob('*'):
   if f.is_file():z.write(f,'db/'+f.relative_to(out/'before-db').as_posix())
 with zipfile.ZipFile(backup) as z:
  assert z.testzip() is None
  with z.open('journal/'+wal.name) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==j['walSHA256']
 shutil.copyfile(probe,source/'plugins/ResumeProbe.jar');core=source/'engine/powernukkitx.jar';adapter=source/'plugins/PNX-Terra-1.0.0.jar';assert sha(core)==sha(source/'powernukkitx.jar')
 env=os.environ.copy();env['PNX_JAVA']=str(jdk/'bin/java')
 for n in ('JDK_JAVA_OPTIONS','JAVA_TOOL_OPTIONS','_JAVA_OPTIONS'):env.pop(n,None)
 start=time.monotonic();state='TIMEOUT';log=out/'server.log'
 with log.open('wb') as f:
  proc=subprocess.Popen(['bash',str(source/'start-isolated-native-diagnostic.sh'),'resume'],cwd=source,env=env,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
  try:
   while time.monotonic()-start<420 and proc.poll() is None:
    data=log.read_text(errors='replace')
    if 'RESTART FAILED' in data or 'Cannot open durable Terra cross-chunk journal' in data:state='FAIL';break
    if 'RESTART COMPLETE 5/5' in data and 'BOUND_IMMUTABLE_RESUME_RUNTIME_OPEN' in data and 'GROUPED_NATIVE_COLD_RECOVERY_COMPLETE' in data:state='COMPLETE';break
    time.sleep(1)
   if proc.poll() is None:proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(timeout=45)
  finally:
   if proc.poll() is None:proc.kill();proc.wait(timeout=15)
 result={'verdict':'PENDING_STRICT' if state=='COMPLETE' and proc.returncode==0 else 'FAIL','state':state,'seconds':round(time.monotonic()-start,2),'childExit':proc.returncode,'scope':'explicit same-directory isolated native resume plus read-only target probe, no real host/client'};(out/'result.json').write_text(json.dumps(result,indent=2));assert result['verdict']=='PENDING_STRICT'
 try:
  assert 'Anchor population durably completed' not in log.read_text(errors='replace') and sha(wal)==j['walSHA256'] and sha(receipt)==original_receipt
  cl=out/'verify-classes';cl.mkdir();subprocess.run([str(jdk/'bin/javac'),'--release','21','-proc:none','-cp',str(core)+os.pathsep+str(adapter),'-d',str(cl),str(HERE/'VerifySmokePersistence.java')],check=True)
  cp=os.pathsep.join(map(str,(cl,core,adapter)));base=[str(jdk/'bin/java'),'-Xmx1800m','-XX:ActiveProcessorCount=1','-Dpnx.verify.physicalBlocks=true','-Dpnx.verify.verbosePhysicalFailures=true','-Dpnx.verify.legacyWithoutProjection=false','-cp',cp,'org.powernukkitx.terra.crosschunk.journal.VerifySmokePersistence',str(wal),'world|20261228|dimension=0','0','0','256']
  for name,db in [('before',out/'before-db'),('after',source/'worlds/world/db')]:
   with (out/f'{name}-strict.txt').open('wb') as f:subprocess.run(base+[str(db)],stdout=f,check=True)
   d=(out/f'{name}-strict.txt').read_text();assert len(re.findall(r'^Physical WAL/LevelDB .* differences=0$',d,re.M))==5 and 'PASS 5/5 complete LevelDB targets and matching WAL projection acknowledgements' in d
  with (out/'fingerprints.txt').open('wb') as f:subprocess.run([x.replace('-Dpnx.verify.physicalBlocks=true','-Dpnx.verify.physicalBlocks=false') for x in base]+[str(out/'before-db'),str(source/'worlds/world/db')],stdout=f,check=True)
  assert 'PASS 5/5 matching before/after LevelDB terrain fingerprints' in (out/'fingerprints.txt').read_text();result.update(verdict='PASS',walSHA256=j['walSHA256'],receiptSHA256=original_receipt,strictBeforeAfter=True,matchingTerrainFingerprints=True)
 except BaseException as e:result.update(verdict='FAIL',error=str(e));(out/'result.json').write_text(json.dumps(result,indent=2));raise
 (out/'result.json').write_text(json.dumps(result,indent=2));print('ACTUAL_NATIVE_INITIAL_KIT_RESUME_STRICT_PASS',json.dumps(result))
if __name__=='__main__':main()
