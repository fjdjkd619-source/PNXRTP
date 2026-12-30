import os,re,json,time,subprocess,hashlib,shutil
from pathlib import Path
s=Path(__file__).resolve().parent;p=s.parent;root=s/'payload'
env=os.environ.copy();env['PNX_JAVA']=str(s/'cloud-java-probe');env['PNX_TERRA_ACTIVE_PROCESSORS']='3'
for k in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS'):env.pop(k,None)
def sha(f):
 with f.open('rb') as r:return hashlib.file_digest(r,'sha256').hexdigest()
def text(f):return re.sub(r'\x1b\[[0-9;]*m','',f.read_text(errors='replace'))
m=json.loads((root/'MANIFEST.json').read_text());assert m['status']=='diagnostic-not-ready';assert 'verifyDurableProjection' not in (s/'cloud-java-probe').read_text()
log=s/'fresh.log';start=time.monotonic();state='TIMEOUT';sent=None;complete=None
with log.open('wb') as f:
 proc=subprocess.Popen(['bash',str(root/'start-immutable-new-world.sh'),'fresh'],cwd=root,env=env,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
 try:
  while proc.poll() is None and time.monotonic()-start<650:
   data=text(log)
   if 'Done (' in data and sent is None:
    proc.stdin.write(b'r16warmup start 2\nr16warmup start 2\n');proc.stdin.flush();sent=time.monotonic()
   if 'R16 warmup refused:' in data or 'R16_SPAWN_WARMUP_STOPPED' in data or 'Journal FileStore physical disk reservation denied' in data or 'Chunk generation task ' in data and 'failed for chunk' in data:state='REFUSED';break
   if 'R16_SPAWN_WARMUP_COMPLETE 25/25 allDurableAndLightingReady=true' in data and complete is None:complete=time.monotonic()
   if complete and time.monotonic()-complete>=20:state='COMPLETE';break
   time.sleep(2)
  if proc.poll() is None:proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(timeout=45)
 finally:
  if proc.poll() is None:proc.kill();proc.wait(timeout=15)
data=text(log)
result={'scope':'actual clean CI core+isolated Stage214 engine + frozen Pass30 content default bound prephysics gate, explicit console 25 target no diagnostic flag, isolated cloud only','core':m['core'],'adapter':m['adapter'],'packTree':m['packTree'],'state':state,'childExit':proc.returncode,'seconds':round(time.monotonic()-start,2),'commandElapsedSeconds':round(complete-sent,2) if complete and sent else None,'duplicateStartRejected':'Already running:' in data}
(s/'fresh-result.json').write_text(json.dumps(result,indent=2))
assert state=='COMPLETE' and proc.returncode==0 and result['duplicateStartRejected']
r=re.findall(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([0-9a-f]{64})',data);assert len(r)==25 and {(int(x),int(z)) for x,z,_,_ in r}=={(x,z) for x in range(-2,3) for z in range(-2,3)}
result['prephysics25']=True;result['cells']=sum(int(row[2]) for row in r);result['strict420']=result['commandElapsedSeconds']<=420
(s/'prephysics.tsv').write_text('x\tz\tcells\tsha256\n'+''.join('\t'.join(row)+'\n' for row in sorted(r)))
wal,=list((root/'plugins/PNX-Terra/journal').glob('*.pnxterra.wal'));receipt=Path(str(wal)+'.generation-policy');wsha,rsha=sha(wal),sha(receipt)
cp=os.pathsep.join(map(str,(s/'verify-classes',root/'powernukkitx.jar',root/'plugins/PNX-Terra-1.0.0.jar')))
base=[str(p/'jdk25/bin/java'),'-Xmx1800m','-XX:ActiveProcessorCount=2','-Dpnx.verify.spawnWarmupRadius2=true','-Dpnx.verify.physicalBlocks=true','-Dpnx.verify.verbosePhysicalFailures=true','-Dpnx.verify.collectAllPhysicalDifferences=true','-Dpnx.verify.legacyWithoutProjection=false','-cp',cp,'org.powernukkitx.terra.crosschunk.journal.VerifySmokePersistence',str(wal),'world|20261228|dimension=0','0','0','256']
with (s/'fresh-strict.txt').open('wb') as f:raw=subprocess.run(base+[str(root/'worlds/world/db')],stdout=f,stderr=subprocess.STDOUT)
strict=(s/'fresh-strict.txt').read_text();assert len(re.findall(r'^Physical WAL/LevelDB ',strict,re.M))==25
sig=lambda t:sorted(re.findall(r'^PHYSICAL_MISMATCH x=(-?\d+) y=(-?\d+) z=(-?\d+) layer=(\d+) expected=(minecraft:[\w_]+) actual=(minecraft:[\w_]+)',t,re.M))
diffs=sig(strict);assert (raw.returncode==0 and not diffs) or (raw.returncode==1 and diffs and 'all-target strict physical WAL winner mismatch' in strict)
meta=[x.replace('-Dpnx.verify.physicalBlocks=true','-Dpnx.verify.physicalBlocks=false') for x in base]
with (s/'fresh-meta.txt').open('wb') as f:subprocess.run(meta+[str(root/'worlds/world/db')],stdout=f,stderr=subprocess.STDOUT,check=True)
result.update(verdict='STRICT_PASS' if not diffs else 'PREPHYSICS_25_PASS_RAW_RED',strictRaw=not diffs,physicalMismatchRows=len(diffs),walSHA256=wsha,receiptSHA256=rsha)
(s/'fresh-result.json').write_text(json.dumps(result,indent=2));print('FRESH_RESULT',json.dumps(result),flush=True)
# same directory cold, independent terrain snapshot; probe is private diagnostic only.
db=root/'worlds/world/db';before=s/'db-before-cold';shutil.copytree(db,before)
probe=root/'plugins/ReadOnlyWarmupResumeProbe.jar';shutil.copyfile(s/'ReadOnlyWarmupResumeProbe.jar',probe);(root/'plugins/ReadOnlyWarmupResumeProbe').mkdir()
start=time.monotonic();state='TIMEOUT';log=s/'cold.log'
with log.open('wb') as f:
 proc=subprocess.Popen(['bash',str(root/'start-immutable-new-world.sh'),'resume'],cwd=root,env=env,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
 try:
  while proc.poll() is None and time.monotonic()-start<420:
   data=text(log)
   if 'WARMUP_RESUME_FAILED' in data or 'Cannot open durable Terra cross-chunk journal' in data:state='FAIL';break
   if 'WARMUP_RESUME_COMPLETE 25/25' in data and 'Placement journal recovered world=' in data:state='COMPLETE';break
   time.sleep(1)
  if proc.poll() is None:proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(timeout=45)
 finally:
  if proc.poll() is None:proc.kill();proc.wait(timeout=15)
data=text(log);cr={'scope':'same-directory actual storage candidate bound cold read-only25','state':state,'seconds':round(time.monotonic()-start,2),'childExit':proc.returncode,'resumedTargets':len(set(re.findall(r'WARMUP_RESUMED (-?\d+) (-?\d+) ([0-9a-f]{64})',data))),'walBefore':wsha,'walAfter':sha(wal),'receiptBefore':rsha,'receiptAfter':sha(receipt)}
(s/'cold-result.json').write_text(json.dumps(cr,indent=2))
assert state=='COMPLETE' and proc.returncode==0 and cr['resumedTargets']==25 and sha(wal)==wsha and sha(receipt)==rsha and 'Anchor population durably completed' not in data
with (s/'cold-strict.txt').open('wb') as f:coldraw=subprocess.run(base+[str(db)],stdout=f,stderr=subprocess.STDOUT)
assert coldraw.returncode==raw.returncode and sig((s/'cold-strict.txt').read_text())==diffs
with (s/'cold-meta.txt').open('wb') as f:subprocess.run(meta+[str(before),str(db)],stdout=f,stderr=subprocess.STDOUT,check=True)
with (s/'cold-all-cells.txt').open('wb') as f:subprocess.run([str(p/'jdk25/bin/java'),'-Xmx1500m','-XX:ActiveProcessorCount=2','-cp',cp,'org.powernukkitx.terra.crosschunk.journal.CompareStoppedTerrainCells',str(before),str(db),'warmup25'],stdout=f,stderr=subprocess.STDOUT,check=True)
full=(s/'cold-all-cells.txt').read_text();assert 'TOTAL chunks=25 checked=4915200 changed=0' in full and full.count('equal=true')==100 and 'equal=false' not in full
cr.update(verdict='STRICT_PASS' if not diffs else 'FORENSIC_SETTLED_STABLE_RAW_RED',strictRaw=not diffs,physicalMismatchRows=len(diffs),matchingAll4915200CellsAnd100Meta=True,noNewAnchors=True)
(s/'cold-result.json').write_text(json.dumps(cr,indent=2));print('COLD_RESULT',json.dumps(cr),flush=True)
