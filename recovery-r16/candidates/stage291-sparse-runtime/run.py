#!/usr/bin/env python3
"""Actually execute the ordinary packaged start.sh on a disposable fresh payload
with all three resource packs. Only the harness injects explicit heap-only cloud
admission and smoke target requests; no bound/stable/native-fixture backend flags.
Strict stopped WAL+LevelDB, no target host or client acceptance."""
import argparse,hashlib,json,os,pathlib,re,subprocess,time
HERE=pathlib.Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def clean(s):return re.sub(r'\x1b\[[0-9;]*m','',s)
def require_strict_stopped(exit_code,output):
 if exit_code!=0 or 'PASS 5/5 complete LevelDB targets and matching WAL projection acknowledgements' not in output or len(re.findall(r'^Physical WAL/LevelDB .* differences=0$',output,re.M))!=5 or re.search(r'^PHYSICAL_MISMATCH ',output,re.M):
  raise AssertionError('Strict stopped WAL/LevelDB physical verification did not pass; no complete kit acceptance')
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('payload','jdk','output'):p.add_argument(n,type=pathlib.Path)
 p.add_argument('--expected-aliases',type=int,required=True);p.add_argument('--immutable-new-world',action='store_true')
 a=p.parse_args();source,jdk,out=(getattr(a,n).resolve() for n in ('payload','jdk','output'))
 assert not out.exists() and source.name=='payload' and not (source/'worlds/world/db').exists() and not (source/'engine').exists()
 m=json.loads((source/'MANIFEST.json').read_text());assert bool(m.get('immutableNewWorldProfile',False))==a.immutable_new_world and not m.get('isolatedNativeDiagnosticAvailable',False) and not m['productionAcceptance'] and not m['includesExistingWorlds'] and not m['testOnlyEngineFlagsEnabled'] and m['networkBinding']=='127.0.0.1:19132'
 checks={}
 for l in (source/'SHA256SUMS').read_text().splitlines():
  digest,name=l.split('  ',1);f=(source/name).resolve();assert f.is_relative_to(source) and f.is_file() and not (source/name).is_symlink() and name not in checks and sha(f)==digest;checks[name]=digest
 assert {f.relative_to(source).as_posix() for f in source.rglob('*') if f.is_file()}==set(checks)|{'SHA256SUMS'}
 out.mkdir();log=out/'server.log';start=time.monotonic();state='STARTUP_TIMEOUT';pages=0;order=[];proc=None;sent=False;target_time=None
 ports=['00-PastelCuteWorld.mcpack','10-PNXRTP-Luminara-Atelier.mcpack','20-PNXRTP-Hearthglass.mcpack']
 expected_targets={(0,0),(-1,0),(1,0),(0,-1),(0,1)}
 maxpages=(a.expected_aliases+7)//8
 env=os.environ.copy();env['PNX_JAVA']=str(jdk/'bin/java')
 for name in ('JDK_JAVA_OPTIONS','JAVA_TOOL_OPTIONS','_JAVA_OPTIONS'):env.pop(name,None)
 harness_flags=['-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true','-Dpnx.terra.smoke.generate-neighbors=true','-Dpnx.terra.smoke.target-chunk-x=0','-Dpnx.terra.smoke.target-chunk-z=0','-Dpnxterra.testOnly.verifyDurableProjection=true']
 command=['bash',str(source/'start.sh')]
 if a.immutable_new_world:
  # Private test harness outside the immutable archive. Inject only when
  # running the actual server JAR, never prepare or version subprocesses.
  wrapper=out/'cloud-java-probe'
  wrapper.write_text('#!/usr/bin/env python3\nimport os,sys\njdk='+repr(str(jdk/'bin/java'))+'\nflags='+repr(harness_flags+['-Dpnxterra.testOnly.verifyImmutableBaseNative=true'])+'\nargs=sys.argv[1:]\nif "-jar" in args and args[args.index("-jar")+1]=="engine/powernukkitx.jar":args=flags+args\nos.execv(jdk,[jdk]+args)\n')
  wrapper.chmod(0o700);env['PNX_JAVA']=str(wrapper)
  command=['bash',str(source/'start-immutable-new-world.sh'),'fresh']
 else:env['JAVA_TOOL_OPTIONS']=' '.join(harness_flags)
 env['PNX_TERRA_ACTIVE_PROCESSORS']='3'
 with log.open('wb') as f:
  proc=subprocess.Popen(command,cwd=source,env=env,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
  try:
   phase_time=None
   while time.monotonic()-start<470 and proc.poll() is None:
    data=clean(log.read_text(errors='replace'))
    if phase_time is None and 'Runtime smoke requesting target neighborhood center=(0, 0)' in data:phase_time=time.monotonic()
    if phase_time is not None and time.monotonic()-phase_time>420 and target_time is None:state='PERSISTENCE_DEADLINE_MISSED';break
    order=re.findall(r'Resource pack loaded successfully: "([^"]+)"',data)
    if 'Done (' in data and not sent:
     state='STARTED';sent=True
     for i in range(1,maxpages+1):proc.stdin.write(f'r16structures list fantasy_r16_author_ {i}\n'.encode())
     proc.stdin.flush()
    pages=len(set(re.findall(rf'R16 structures: {a.expected_aliases} matches; page (\d+)/{maxpages}\.',data)))
    targets={(int(x),int(z)) for x,z in re.findall(r'Cross-chunk target persisted chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]',data)}
    if 'Chunk generation task ' in data and "failed for chunk" in data or 'Cannot open durable Terra cross-chunk journal' in data:
     state='GENERATION_REFUSED';break
    if expected_targets<=targets and target_time is None:target_time=time.monotonic()
    if state=='STARTED' and target_time is not None and time.monotonic()-target_time>=20 and phase_time is not None and target_time-phase_time<=420 and pages==maxpages and order==ports:
     state='FRESH_COMPLETE';break
    time.sleep(2)
   if proc.poll() is None:
    try:
     path=pathlib.Path(f'/proc/{proc.pid}/status')
     (out/'process-memory.txt').write_text('\n'.join(l for l in path.read_text().splitlines() if l.startswith(('VmHWM:','VmRSS:','Threads:')))+'\n')
    except OSError:pass
    proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(timeout=45)
  finally:
   if proc.poll() is None:proc.kill();proc.wait(timeout=15)
 data=clean(log.read_text(errors='replace'));ids={x.split(':')[-1] for x in re.findall(r'(?:[\w.-]+:)?fantasy_r16_author_[a-z0-9_]+',data)}
 wals=list((source/'plugins/PNX-Terra/journal').glob('*.wal'))
 ok=state=='FRESH_COMPLETE' and proc.returncode==0 and pages==maxpages and len(ids)==a.expected_aliases and order==ports and len(wals)==1 and (not a.immutable_new_world or ('IMMUTABLE_BASE_V1_RUNTIME_OPEN world=' in data and all(f'Fresh detached base matches native chunk=({x}, {z}) cellsAndLayers=196608' in data for x,z in [(0,0),(-1,0),(0,-1)])))
 result={'verdict':'PENDING_STRICT' if ok else 'FAIL','state':state,'seconds':round(time.monotonic()-start,2),'fiveTargetsSeconds':round(target_time-start,2) if target_time else None,'childExit':proc.returncode,'resourcePackServerOrder':order,'authorPages':pages,'authorAliasesListed':len(ids),'placementWalsCreated':len(wals),'phaseToFiveTargetsSeconds':round(target_time-phase_time,2) if target_time and phase_time else None,'scope':('actual immutable-new-world starter, explicit bound policy' if a.immutable_new_world else 'ordinary start.sh')+' with explicit cloud heap-only and five-target smoke harness only; no diagnostic backend, no real client or host'}
 (out/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True);assert ok
 cl=out/'verify-classes';cl.mkdir()
 core=source/'powernukkitx.jar';adapter=source/'plugins/PNX-Terra-1.0.0.jar'
 try:
  subprocess.run([str(jdk/'bin/javac'),'--release','21','-proc:none','-cp',str(core)+os.pathsep+str(adapter),'-d',str(cl),str(HERE/'VerifySmokePersistence.java')],check=True)
  with (out/'offline-persistence.txt').open('wb') as outlog,(out/'offline-persistence.err').open('wb') as errlog:
   proof=subprocess.run([str(jdk/'bin/java'),'-Xmx1800m','-XX:ActiveProcessorCount=1','-Dpnx.verify.sparseSourceFile='+str(HERE/'expected-sources.tsv'),'-Dpnx.verify.physicalBlocks=true','-Dpnx.verify.verbosePhysicalFailures=true','-Dpnx.verify.legacyWithoutProjection=false','-cp',os.pathsep.join(map(str,(cl,core,adapter))),'org.powernukkitx.terra.crosschunk.journal.VerifySmokePersistence',str(wals[0]),'world|20261228|dimension=0','0','0','128',str(source/'worlds/world/db')],stdout=outlog,stderr=errlog,check=False)
  d=(out/'offline-persistence.txt').read_text(); result['offlineVerifierExit']=proof.returncode
  result['physicalMismatchRows']=sum(l.startswith('PHYSICAL_MISMATCH ') for l in d.splitlines());result['walSHA256']=sha(wals[0])
  require_strict_stopped(proof.returncode,d)
 except BaseException as e:
  result['verdict']='FAIL';result['offlineStrictPhysicalPass']=False;result['offlineError']=str(e);(out/'result.json').write_text(json.dumps(result,indent=2));raise
 result['verdict']='PASS';result['offlineStrictPhysicalPass']=True;(out/'result.json').write_text(json.dumps(result,indent=2));print('ACTUAL_UNMARKED_INITIAL_KIT_STRICT_PASS',result['walSHA256'])
if __name__=='__main__':main()
