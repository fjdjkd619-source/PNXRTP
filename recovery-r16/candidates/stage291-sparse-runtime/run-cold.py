#!/usr/bin/env python3
"""Actually restart a disposable tested immutable-base-v1 initial kit using its
own resume starter; no new generation requests or fixture backend flags.
Read-only ResumeProbe installed only in the disposable test copy, not shipped."""
import argparse,hashlib,json,os,pathlib,re,shutil,subprocess,time
HERE=pathlib.Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('payload','fresh_run','probe','jdk','output'):p.add_argument(name,type=pathlib.Path)
 a=p.parse_args();root,fresh,probe,jdk,out=(getattr(a,n).resolve() for n in ('payload','fresh_run','probe','jdk','output'))
 assert not out.exists() and root.name=='payload' and root.is_dir()
 prior=json.loads((fresh/'result.json').read_text());m=json.loads((root/'MANIFEST.json').read_text())
 assert m.get('immutableNewWorldProfile') is True and not m['productionAcceptance'] and not m['includesExistingWorlds'] and not m['testOnlyEngineFlagsEnabled']
 assert prior['state']=='FRESH_COMPLETE' and prior['physicalMismatchRows']==20 and prior['childExit']==0 and prior['phaseToFiveTargetsSeconds']<=420
 assert (root/'worlds/world/db').is_dir() and 'ip: 127.0.0.1' in (root/'pnx.yml').read_text()
 core=root/'powernukkitx.jar';engine=root/'engine/powernukkitx.jar';adapter=root/'plugins/PNX-Terra-1.0.0.jar'
 assert sha(core)==sha(engine)==m['core'] and sha(adapter)==m['adapter']
 wal,=list((root/'plugins/PNX-Terra/journal').glob('*.wal'));receipt=pathlib.Path(str(wal)+'.generation-policy');assert receipt.is_file() and not receipt.is_symlink()
 wal_hash,receipt_hash=sha(wal),sha(receipt);assert wal_hash==prior['walSHA256']
 out.mkdir();shutil.copytree(root/'worlds/world/db',out/'before-db')
 target=root/'plugins/ResumeProbe.jar';assert not target.exists() and not target.is_symlink();shutil.copyfile(probe,target);(root/'plugins/ResumeProbe').mkdir()
 env=os.environ.copy()
 for key in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS'):env.pop(key,None)
 wrapper=out/'cloud-java-probe';wrapper.write_text('#!/usr/bin/env python3\nimport os,sys\njdk='+repr(str(jdk/'bin/java'))+'\nargs=sys.argv[1:]\nif "-jar" in args and args[args.index("-jar")+1]=="engine/powernukkitx.jar":args=["-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true","-Dpnxterra.testOnly.verifyDurableProjection=true"]+args\nos.execv(jdk,[jdk]+args)\n');wrapper.chmod(0o700);env['PNX_JAVA']=str(wrapper)
 log=out/'server.log';start=time.monotonic();state='TIMEOUT'
 with log.open('wb') as f:
  proc=subprocess.Popen(['bash',str(root/'start-immutable-new-world.sh'),'resume'],cwd=root,env=env,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
  try:
   while proc.poll() is None and time.monotonic()-start<420:
    text=log.read_text(errors='replace')
    if 'RESTART FAILED' in text or 'Cannot open durable Terra cross-chunk journal' in text:state='FAIL';break
    if all(t in text for t in ('RESTART COMPLETE 5/5','Placement journal recovered world=','IMMUTABLE_BASE_V1_RUNTIME_OPEN world=')):state='COMPLETE';break
    time.sleep(1)
   if proc.poll() is None:proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(timeout=45)
  finally:
   if proc.poll() is None:proc.kill();proc.wait(timeout=15)
 text=log.read_text(errors='replace');packs=re.findall(r'Resource pack loaded successfully: "([^"]+)"',text)
 result={'scope':'actual packaged ordinary resume, isolated cloud heap-only, read-only clientless probe','verdict':'PENDING_STRICT','state':state,'seconds':round(time.monotonic()-start,2),'childExit':proc.returncode,'resourcePackServerOrder':packs}
 (out/'result.json').write_text(json.dumps(result,indent=2))
 try:
  assert state=='COMPLETE' and proc.returncode==0 and sha(wal)==wal_hash and sha(receipt)==receipt_hash
  assert 'Anchor population durably completed' not in text and 'Runtime smoke requesting target neighborhood' not in text
  assert packs==prior['resourcePackServerOrder']
  # Separate cold persistence gate. Fresh postphysics raw WAL winner comparison
  # was RED20; do not treat it as PASS. Compare every actual stopped cell instead.
  cl=out/'classes';cl.mkdir()
  subprocess.run([str(jdk/'bin/javac'),'--release','21','-proc:none','-cp',os.pathsep.join(map(str,(core,adapter,fresh/'verify-classes'))),'-d',str(cl),str(HERE/'CompareStoppedTerrainCells.java')],check=True)
  with (out/'cold-cells.txt').open('wb') as f:
   subprocess.run([str(jdk/'bin/java'),'-Xmx1800m','-XX:ActiveProcessorCount=1','-cp',os.pathsep.join(map(str,(cl,core,adapter,fresh/'verify-classes'))),'org.powernukkitx.terra.crosschunk.journal.CompareStoppedTerrainCells',str(out/'before-db'),str(root/'worlds/world/db'),'five'],stdout=f,check=True)
  compared=(out/'cold-cells.txt').read_text()
  assert 'TOTAL chunks=5 checked=983040 changed=0' in compared and len(re.findall(r'^META .* equal=true$',compared,re.M))==20
  result.update(verdict='COLD_ACTUAL_CELLS_PASS_FRESH_RAW_RED',walSHA256=wal_hash,receiptSHA256=receipt_hash,actualCells=983040,metadataExact=20,strictBeforeAfter=False)
 except BaseException as e:result.update(verdict='FAIL',error=str(e));(out/'result.json').write_text(json.dumps(result,indent=2));raise
 (out/'result.json').write_text(json.dumps(result,indent=2));print('ACTUAL_COLD_CELL_PERSISTENCE_WITNESS',json.dumps(result))
if __name__=='__main__':main()
