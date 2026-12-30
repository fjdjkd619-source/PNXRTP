#!/usr/bin/env python3
"""Strict ordinary unmarked cold check on isolated stopped passing smoke copy.
No native diagnostic policy, no live-world intervention. Optional explicit
new-world immutable policy copies its existing receipt without rewriting it.
Only cloud heap-only test admission, ordinary COMPLETE read-only target probe.
Optional forensic scope requires every source strict mismatch explained by
same-run native gravel events; it can never return strict persistence PASS.
Copy raw DB, inputs and authoritative WAL; do not copy rebuildable indexes."""
import argparse,pathlib,json,hashlib,shutil,subprocess,time,os,re
HERE=pathlib.Path(__file__).resolve().parent

def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('core','adapter','jdk','source_run','probe','output'):p.add_argument(n,type=pathlib.Path)
 p.add_argument('--port',type=int,default=19290);p.add_argument('--new-world-immutable',action='store_true');p.add_argument('--forensic-explained-gravel',action='store_true');a=p.parse_args();core,adapter,jdk,run,probe,out=(getattr(a,n).resolve() for n in ('core','adapter','jdk','source_run','probe','output'));assert not out.exists() and 1024<=a.port<=65534
 trace_explanation=None
 if a.forensic_explained_gravel:
  assert a.new_world_immutable and not (run/'runtime-smoke.json').exists()
  from importlib.util import spec_from_file_location,module_from_spec
  spec=spec_from_file_location('gravel_trace_explainer',HERE/'explain-native-gravel-trace.py');mod=module_from_spec(spec);spec.loader.exec_module(mod)
  original_log=(run/'server.log').read_text(errors='replace');strict=(run/'offline-persistence.txt').read_text()
  assert 'phase=independent_stopped_storage_verification' in (run/'runner-status.txt').read_text()
  assert 'IMMUTABLE_BASE_V1_RUNTIME_OPEN world=' in original_log and original_log.count('DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos')==5
  assert len(re.findall(r'^Physical WAL/LevelDB .* differences=\d+$',strict,re.M))==5 and len(re.findall(r'^target ChunkPos.* acknowledged=true$',strict,re.M))==5
  pairs,net=mod.explain(original_log,strict,'world')
  assert net>0 and net==sum(map(int,re.findall(r'^Physical WAL/LevelDB .* differences=(\d+)$',strict,re.M)))
  trace_explanation={'nativeMoves':len(pairs),'strictDifferences':net}
 else:
  report=json.loads((run/'runtime-smoke.json').read_text());assert report['result']=='FUNCTIONAL_ONLY_PASS' and report['test_scope']==('test-only-cloud-new-world-immutable-policy' if a.new_world_immutable else 'heap-only-functional-diagnostic') and report['cross_chunk_targets_durably_persisted']==5 and not report['persistence_deadline_missed'] and report['actual_wal_winner_block_states_checked']
 assert 'child_exit=0' in (run/'runner-status.txt').read_text();src=pathlib.Path((run/'runtime-workdir.txt').read_text().strip()).resolve();assert re.search(r'^  ip: 127\.0\.0\.1$',(src/'pnx.yml').read_text(),re.M) and 'motd=PNXRTP Terra runtime smoke' in (src/'server.properties').read_text()
 assert not any(src.glob('.pnxterra-*diagnostic')) and not (src/'.pnxterra-grouped-native-derived-fixture').exists();wal,=list((src/'plugins/PNX-Terra/journal').glob('*.wal'));receipt=pathlib.Path(str(wal)+'.generation-policy');assert receipt.exists()==a.new_world_immutable and not pathlib.Path(str(wal)+'.checkpoint').exists() and not pathlib.Path(str(wal)+'.compact').exists();h=sha(wal);assert sha(src/'plugins/PNX-Terra-1.0.0.jar')==sha(adapter)
 out.mkdir();work=out/'world-copy';work.mkdir();shutil.copytree(src/'worlds',work/'worlds');shutil.copytree(src/'worlds/world/db',out/'before-db');dest=work/'plugins/PNX-Terra';dest.mkdir(parents=True);shutil.copytree(src/'plugins/PNX-Terra/packs',dest/'packs');shutil.copytree(src/'plugins/PNX-Terra/addons',dest/'addons');shutil.copyfile(src/'plugins/PNX-Terra/config.yml',dest/'config.yml');(dest/'journal').mkdir();copy=dest/'journal'/wal.name;shutil.copyfile(wal,copy);assert sha(copy)==h
 realcore=core;receipt_copy=None;receipt_hash=None
 if a.new_world_immutable:
  assert sha(src/'engine/powernukkitx.jar')==sha(core)
  (work/'engine').mkdir();realcore=work/'engine/powernukkitx.jar';shutil.copyfile(core,realcore)
  receipt_copy=dest/'journal'/receipt.name;shutil.copyfile(receipt,receipt_copy);receipt_hash=sha(receipt);assert sha(receipt_copy)==receipt_hash
 shutil.copyfile(adapter,work/'plugins/PNX-Terra-1.0.0.jar');shutil.copyfile(probe,work/'plugins/ResumeProbe.jar');(work/'plugins/ResumeProbe').mkdir();props=re.sub(r'^server-port=.*$',f'server-port={a.port}',(src/'server.properties').read_text(),flags=re.M);props=re.sub(r'^server-portv6=.*$',f'server-portv6={a.port+1}',props,flags=re.M);(work/'server.properties').write_text(props);(work/'pnx.yml').write_text(re.sub(r'^  port: .*$',f'  port: {a.port}',(src/'pnx.yml').read_text(),flags=re.M))
 env=os.environ.copy()
 for n in ('JDK_JAVA_OPTIONS','JAVA_TOOL_OPTIONS','_JAVA_OPTIONS'):env.pop(n,None)
 start=time.monotonic();state='TIMEOUT';log=out/'server.log'
 with log.open('wb') as f:
  proc=subprocess.Popen([str(jdk/'bin/java'),'-Xms512m','-Xmx2560m','-XX:+UseG1GC','-XX:ActiveProcessorCount=3','-Djava.awt.headless=true','-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true','-Dpnxterra.testOnly.verifyDurableProjection=true']+(['-Dpnx.terra.captureGenerationIdentity=true'] if a.new_world_immutable else [])+['-jar',str(realcore)],cwd=work,env=env,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
  try:
   while time.monotonic()-start<420 and proc.poll() is None:
    data=log.read_text(errors='replace')
    if 'RESTART FAILED' in data or 'Cannot open durable Terra cross-chunk journal' in data:state='FAIL';break
    if 'RESTART COMPLETE 5/5' in data and 'Placement journal recovered world=' in data and (not a.new_world_immutable or 'IMMUTABLE_BASE_V1_RUNTIME_OPEN' in data):state='COMPLETE';break
    time.sleep(1)
   if proc.poll() is None:proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(timeout=45)
  finally:
   if proc.poll() is None:proc.kill();proc.wait(timeout=15)
 result={'verdict':'PENDING_STRICT' if state=='COMPLETE' and proc.returncode==0 else 'FAIL','state':state,'seconds':round(time.monotonic()-start,2),'childExit':proc.returncode,'scope':('explicit version-bound new-world immutable' if a.new_world_immutable else 'unmarked ordinary')+' cloud heap-only isolated cold copy, no target host/clients'};(out/'result.json').write_text(json.dumps(result,indent=2));assert result['verdict']=='PENDING_STRICT'
 try:
  assert sha(wal)==sha(copy)==h and 'Anchor population durably completed' not in log.read_text(errors='replace')
  if a.new_world_immutable:assert sha(receipt)==sha(receipt_copy)==receipt_hash
  cl=out/'verify-classes';cl.mkdir();subprocess.run([str(jdk/'bin/javac'),'--release','21','-proc:none','-cp',str(core)+os.pathsep+str(adapter),'-d',str(cl),str(HERE/'VerifySmokePersistence.java')],check=True)
  cp=os.pathsep.join(map(str,(cl,core,adapter)));base=[str(jdk/'bin/java'),'-Xmx1800m','-XX:ActiveProcessorCount=1',('-Dpnx.verify.physicalBlocks=false' if trace_explanation else '-Dpnx.verify.physicalBlocks=true'),'-Dpnx.verify.verbosePhysicalFailures=true','-Dpnx.verify.legacyWithoutProjection=false','-cp',cp,'org.powernukkitx.terra.crosschunk.journal.VerifySmokePersistence',str(copy),'world|20261228|dimension=0','0','0','256']
  for name,db in [('before',out/'before-db'),('after',work/'worlds/world/db')]:
   with (out/f'{name}-strict.txt').open('wb') as f:subprocess.run(base+[str(db)],stdout=f,check=True)
   d=(out/f'{name}-strict.txt').read_text();assert (trace_explanation or len(re.findall(r'^Physical WAL/LevelDB .* differences=0$',d,re.M))==5) and 'PASS 5/5 complete LevelDB targets and matching WAL projection acknowledgements' in d
  with (out/'fingerprints.txt').open('wb') as f:subprocess.run([x.replace('-Dpnx.verify.physicalBlocks=true','-Dpnx.verify.physicalBlocks=false') for x in base]+[str(out/'before-db'),str(work/'worlds/world/db')],stdout=f,check=True)
  assert 'PASS 5/5 matching before/after LevelDB terrain fingerprints' in (out/'fingerprints.txt').read_text();result.update(verdict='FORENSIC_POSTPHYSICS_STABLE' if trace_explanation else 'PASS',walSHA256=h,strictBeforeAfter=not bool(trace_explanation),matchingTerrainFingerprints=True,receiptSHA256=receipt_hash,sameRunSourceTrace=trace_explanation)
 except BaseException as e:result.update(verdict='FAIL',error=str(e));(out/'result.json').write_text(json.dumps(result,indent=2));raise
 (out/'result.json').write_text(json.dumps(result,indent=2));print('NATIVE_COLD_FORENSIC_STABLE_STRICT_RED' if trace_explanation else 'UNMARKED_NATIVE_COLD_STRICT_PASS',json.dumps(result))
if __name__=='__main__':main()
