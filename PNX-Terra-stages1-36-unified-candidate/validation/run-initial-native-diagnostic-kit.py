#!/usr/bin/env python3
"""Actually execute the explicit isolated native starter on a disposable fresh
payload with all three resource packs. Verify strict stopped WAL+LevelDB, no
client/host or production acceptance. The payload is consumed; original ZIP is untouched."""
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
 p.add_argument('--expected-aliases',type=int,required=True)
 a=p.parse_args();source,jdk,out=(getattr(a,n).resolve() for n in ('payload','jdk','output'))
 assert not out.exists() and source.name=='payload' and not (source/'worlds/world/db').exists() and not (source/'engine').exists()
 m=json.loads((source/'MANIFEST.json').read_text());assert m['isolatedNativeDiagnosticAvailable'] is True and not m['productionAcceptance'] and not m['includesExistingWorlds']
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
 with log.open('wb') as f:
  proc=subprocess.Popen(['bash',str(source/'start-isolated-native-diagnostic.sh'),'fresh'],cwd=source,env=env,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
  try:
   while time.monotonic()-start<420 and proc.poll() is None:
    data=clean(log.read_text(errors='replace'));order=re.findall(r'Resource pack loaded successfully: "([^"]+)"',data)
    if 'Done (' in data and not sent:
     state='STARTED';sent=True
     for i in range(1,maxpages+1):proc.stdin.write(f'r16structures list fantasy_r16_author_ {i}\n'.encode())
     proc.stdin.flush()
    pages=len(set(re.findall(rf'R16 structures: {a.expected_aliases} matches; page (\d+)/{maxpages}\.',data)))
    targets={(int(x),int(z)) for x,z in re.findall(r'Cross-chunk target persisted chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]',data)}
    if 'Chunk generation task ' in data and "failed for chunk" in data or 'Cannot open durable Terra cross-chunk journal' in data:
     state='GENERATION_REFUSED';break
    if expected_targets<=targets and target_time is None:target_time=time.monotonic()
    if state=='STARTED' and target_time is not None and time.monotonic()-target_time>=20 and pages==maxpages and order==ports:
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
 ok=state=='FRESH_COMPLETE' and proc.returncode==0 and pages==maxpages and len(ids)==a.expected_aliases and order==ports and len(wals)==1
 result={'verdict':'PENDING_STRICT' if ok else 'FAIL','state':state,'seconds':round(time.monotonic()-start,2),'fiveTargetsSeconds':round(target_time-start,2) if target_time else None,'childExit':proc.returncode,'resourcePackServerOrder':order,'authorPages':pages,'authorAliasesListed':len(ids),'placementWalsCreated':len(wals),'scope':'explicit isolated native diagnostic full pack, server pack stack and five durable targets; no real client or host'}
 (out/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True);assert ok
 cl=out/'verify-classes';cl.mkdir()
 core=source/'engine/powernukkitx.jar';adapter=source/'plugins/PNX-Terra-1.0.0.jar'
 try:
  subprocess.run([str(jdk/'bin/javac'),'--release','21','-proc:none','-cp',str(core)+os.pathsep+str(adapter),'-d',str(cl),str(HERE/'VerifySmokePersistence.java')],check=True)
  with (out/'offline-persistence.txt').open('wb') as outlog,(out/'offline-persistence.err').open('wb') as errlog:
   proof=subprocess.run([str(jdk/'bin/java'),'-Xmx1800m','-XX:ActiveProcessorCount=1','-Dpnx.verify.physicalBlocks=true','-Dpnx.verify.verbosePhysicalFailures=true','-Dpnx.verify.legacyWithoutProjection=false','-cp',os.pathsep.join(map(str,(cl,core,adapter))),'org.powernukkitx.terra.crosschunk.journal.VerifySmokePersistence',str(wals[0]),'world|20261228|dimension=0','0','0','256',str(source/'worlds/world/db')],stdout=outlog,stderr=errlog,check=False)
  d=(out/'offline-persistence.txt').read_text(); result['offlineVerifierExit']=proof.returncode
  result['physicalMismatchRows']=sum(l.startswith('PHYSICAL_MISMATCH ') for l in d.splitlines());result['walSHA256']=sha(wals[0])
  require_strict_stopped(proof.returncode,d)
 except BaseException as e:
  result['verdict']='FAIL';result['offlineStrictPhysicalPass']=False;result['offlineError']=str(e);(out/'result.json').write_text(json.dumps(result,indent=2));raise
 result['verdict']='PASS';result['offlineStrictPhysicalPass']=True;(out/'result.json').write_text(json.dumps(result,indent=2));print('ACTUAL_NATIVE_INITIAL_KIT_STRICT_PASS',result['walSHA256'])
if __name__=='__main__':main()
