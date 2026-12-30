import os,re,json,time,subprocess,hashlib,shutil
from pathlib import Path
s=Path(__file__).resolve().parent;p=s.parent;root=s/'payload'
env=os.environ.copy();env['PNX_JAVA']=str(s/'cloud-java-probe');env['PNX_TERRA_ACTIVE_PROCESSORS']='3'
for k in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS'):env.pop(k,None)
def sha(f):
 with f.open('rb') as r:return hashlib.file_digest(r,'sha256').hexdigest()
def text(f):return re.sub(r'\x1b\[[0-9;]*m','',f.read_text(errors='replace'))
m=json.loads((root/'MANIFEST.json').read_text());assert m['status']=='diagnostic-not-ready';assert 'verifyDurableProjection' not in (s/'cloud-java-probe').read_text()
fresh=json.loads((s/'fresh-result.json').read_text());assert fresh['prephysics25'] and fresh['strict420'] and fresh['state']=='COMPLETE'
db=root/'worlds/world/db';before=s/'db-before-cold';assert before.is_dir() and (root/'plugins/ReadOnlyWarmupResumeProbe.jar').is_file()
wal,=list((root/'plugins/PNX-Terra/journal').glob('*.pnxterra.wal'));receipt=Path(str(wal)+'.generation-policy');wsha,rsha=fresh['walSHA256'],fresh['receiptSHA256'];assert sha(wal)==wsha and sha(receipt)==rsha
cp=os.pathsep.join(map(str,(s/'verify-classes',root/'powernukkitx.jar',root/'plugins/PNX-Terra-1.0.0.jar')))
base=[str(p/'jdk25/bin/java'),'-Xmx1800m','-XX:ActiveProcessorCount=2','-Dpnx.verify.spawnWarmupRadius2=true','-Dpnx.verify.physicalBlocks=true','-Dpnx.verify.verbosePhysicalFailures=true','-Dpnx.verify.collectAllPhysicalDifferences=true','-Dpnx.verify.legacyWithoutProjection=false','-cp',cp,'org.powernukkitx.terra.crosschunk.journal.VerifySmokePersistence',str(wal),'world|20261228|dimension=0','0','0','256']
meta=[x.replace('-Dpnx.verify.physicalBlocks=true','-Dpnx.verify.physicalBlocks=false') for x in base]
sig=lambda t:sorted(re.findall(r'^PHYSICAL_MISMATCH x=(-?\d+) y=(-?\d+) z=(-?\d+) layer=(\d+) expected=(minecraft:[\w_]+) actual=(minecraft:[\w_]+)',t,re.M))
diffs=sig((s/'fresh-strict.txt').read_text());expected_raw_return=0 if fresh['strictRaw'] else 1
assert len(diffs)==fresh['physicalMismatchRows']
start=time.monotonic();state='TIMEOUT';log=s/'cold.log'
with log.open('wb') as f:
 proc=subprocess.Popen(['bash',str(root/'start-immutable-new-world.sh'),'resume'],cwd=root,env=env,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
 try:
  while proc.poll() is None and time.monotonic()-start<420:
   data=text(log)
   if 'WARMUP_RESUME_FAILED' in data or 'Cannot open durable Terra cross-chunk journal' in data:state='FAIL';break
   if 'WARMUP_RESUME_COMPLETE 25/25' in data and 'Placement journal recovered world=' in data:state='COMPLETE';break
   time.sleep(1)
  if proc.poll() is None:proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(timeout=90)
 finally:
  if proc.poll() is None:proc.kill();proc.wait(timeout=15)
data=text(log);cr={'scope':'same-directory actual storage candidate bound cold read-only25','state':state,'seconds':round(time.monotonic()-start,2),'childExit':proc.returncode,'resumedTargets':len(set(re.findall(r'WARMUP_RESUMED (-?\d+) (-?\d+) ([0-9a-f]{64})',data))),'walBefore':wsha,'walAfter':sha(wal),'receiptBefore':rsha,'receiptAfter':sha(receipt)}
(s/'cold-result.json').write_text(json.dumps(cr,indent=2))
assert state=='COMPLETE' and proc.returncode==0 and cr['resumedTargets']==25 and sha(wal)==wsha and sha(receipt)==rsha and 'Anchor population durably completed' not in data
with (s/'cold-strict.txt').open('wb') as f:coldraw=subprocess.run(base+[str(db)],stdout=f,stderr=subprocess.STDOUT)
assert coldraw.returncode==expected_raw_return and sig((s/'cold-strict.txt').read_text())==diffs
with (s/'cold-meta.txt').open('wb') as f:subprocess.run(meta+[str(before),str(db)],stdout=f,stderr=subprocess.STDOUT,check=True)
with (s/'cold-all-cells.txt').open('wb') as f:subprocess.run([str(p/'jdk25/bin/java'),'-Xmx1500m','-XX:ActiveProcessorCount=2','-cp',cp,'org.powernukkitx.terra.crosschunk.journal.CompareStoppedTerrainCells',str(before),str(db),'warmup25'],stdout=f,stderr=subprocess.STDOUT,check=True)
full=(s/'cold-all-cells.txt').read_text();assert 'TOTAL chunks=25 checked=4915200 changed=0' in full and full.count('equal=true')==100 and 'equal=false' not in full
cr.update(verdict='STRICT_PASS' if not diffs else 'FORENSIC_SETTLED_STABLE_RAW_RED',strictRaw=not diffs,physicalMismatchRows=len(diffs),matchingAll4915200CellsAnd100Meta=True,noNewAnchors=True)
(s/'cold-result.json').write_text(json.dumps(cr,indent=2));print('COLD_RESULT',json.dumps(cr),flush=True)
