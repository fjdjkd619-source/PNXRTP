import os,re,json,time,subprocess,hashlib,shutil
from pathlib import Path
s=Path(__file__).resolve().parent;p=s.parent;root=s/'result/world-fixture';r=s/'result';jdk=p/'jdk25/bin/java'
def sha(f):
 with f.open('rb') as x:return hashlib.file_digest(x,'sha256').hexdigest()
def text(f):return re.sub(r'\x1b\[[0-9;]*m','',f.read_text(errors='replace'))
deadline=time.monotonic()+800
while time.monotonic()<deadline and not (r/'ordinary-view.json').exists():
 if 'Traceback' in text(s/'run.log'):raise RuntimeError('fresh runner failed')
 time.sleep(2)
f=json.loads((r/'ordinary-view.json').read_text());assert f['verdict']=='ORDINARY_VIEW_PASS' and f['childExit']==0 and f['stop']=='console stop',f
wal,=list((root/'plugins/PNX-Terra/journal').glob('*.pnxterra.wal'));receipt=Path(str(wal)+'.generation-policy')
# Existing strict raw verifier consumes WAL-only fixture. If native compaction
# is present, preserve data and explicitly hold this verification, never fake.
assert not Path(str(wal)+'.checkpoint').exists(),'checkpoint needs independent logical verifier'
wsha,rsha=sha(wal),sha(receipt)
cp=os.pathsep.join(map(str,(p/'technical-runtime-209/verify-classes',root/'engine/powernukkitx.jar',root/'plugins/PNX-Terra-1.0.0.jar')))
db=root/'worlds/world/db';before=s/'db-before-cold';shutil.copytree(db,before)
base=[str(jdk),'-Xmx1800m','-XX:ActiveProcessorCount=2','-Dpnx.verify.twoOrdinaryFullReachVd2Views=true','-Dpnx.verify.physicalBlocks=true','-Dpnx.verify.collectAllPhysicalDifferences=true','-Dpnx.verify.verbosePhysicalFailures=true','-Dpnx.verify.legacyWithoutProjection=false','-cp',cp,'org.powernukkitx.terra.crosschunk.journal.VerifySmokePersistence',str(wal),'world|20261227|dimension=0','0','0','256']
with (s/'fresh-strict.txt').open('wb') as f:raw=subprocess.run(base+[str(db)],stdout=f,stderr=subprocess.STDOUT)
strict=(s/'fresh-strict.txt').read_text();assert len(re.findall(r'^Physical WAL/LevelDB ',strict,re.M))==30
sig=lambda t:sorted(re.findall(r'^PHYSICAL_MISMATCH x=(-?\d+) y=(-?\d+) z=(-?\d+) layer=(\d+) expected=(minecraft:[\w_]+) actual=(minecraft:[\w_]+)',t,re.M))
diffs=sig(strict);assert (raw.returncode==0 and not diffs) or (raw.returncode==1 and diffs and 'all-target strict physical WAL winner mismatch' in strict)
meta=[x.replace('-Dpnx.verify.physicalBlocks=true','-Dpnx.verify.physicalBlocks=false') for x in base]
with (s/'fresh-meta.txt').open('wb') as f:subprocess.run(meta+[str(db)],stdout=f,stderr=subprocess.STDOUT,check=True)
(root/'plugins/OrdinaryRetainedViewProbe.jar').unlink();shutil.copyfile(s/'ReadOnlyViewResumeProbe.jar',root/'plugins/ReadOnlyViewResumeProbe.jar');(root/'plugins/ReadOnlyViewResumeProbe').mkdir()
start=time.monotonic();state='TIMEOUT';log=s/'cold.log'
args=[str(jdk),'-Xms512m','-Xmx2560m','-XX:+UseG1GC','-XX:ActiveProcessorCount=3','-Djava.awt.headless=true','-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true','-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.testOnly.verifyImmutableBaseNative=true','-jar',str(root/'engine/powernukkitx.jar')]
with log.open('wb') as x:
 proc=subprocess.Popen(args,cwd=root,stdin=subprocess.PIPE,stdout=x,stderr=subprocess.STDOUT)
 try:
  while proc.poll() is None and time.monotonic()-start<420:
   content=text(log)
   if 'VIEW_RESUME_FAILED' in content or 'Cannot open durable Terra cross-chunk journal' in content:state='FAIL';break
   if 'VIEW_RESUME_COMPLETE 30/30' in content and 'Placement journal recovered world=' in content:state='COMPLETE';break
   time.sleep(1)
  if proc.poll() is None:proc.stdin.write(b'stop\n');proc.stdin.flush();proc.wait(timeout=45)
 finally:
  if proc.poll() is None:proc.kill();proc.wait(timeout=15)
content=text(log);cr={'scope':'same directory actual ordinary retained view30 cold','state':state,'seconds':round(time.monotonic()-start,2),'childExit':proc.returncode,'resumedTargets':len(set(re.findall(r'VIEW_RESUMED (-?\d+) (-?\d+) ([0-9a-f]{64})',content))),'walBefore':wsha,'walAfter':sha(wal),'receiptBefore':rsha,'receiptAfter':sha(receipt)}
(s/'cold.json').write_text(json.dumps(cr,indent=2));assert state=='COMPLETE' and proc.returncode==0 and cr['resumedTargets']==30 and sha(wal)==wsha and sha(receipt)==rsha and 'Anchor population durably completed' not in content
with (s/'cold-strict.txt').open('wb') as f:res=subprocess.run(base+[str(db)],stdout=f,stderr=subprocess.STDOUT)
assert res.returncode==raw.returncode and sig((s/'cold-strict.txt').read_text())==diffs
with (s/'cold-meta.txt').open('wb') as f:subprocess.run(meta+[str(before),str(db)],stdout=f,stderr=subprocess.STDOUT,check=True)
with (s/'cold-all-cells.txt').open('wb') as f:subprocess.run([str(jdk),'-Xmx1500m','-XX:ActiveProcessorCount=2','-cp',cp,'org.powernukkitx.terra.crosschunk.journal.CompareStoppedTerrainCells',str(before),str(db),'ordinary30'],stdout=f,stderr=subprocess.STDOUT,check=True)
full=(s/'cold-all-cells.txt').read_text();assert 'TOTAL chunks=30 checked=5898240 changed=0' in full and full.count('equal=true')==120 and 'equal=false' not in full
cr.update(strictRaw=not diffs,physicalMismatchRows=len(diffs),matchingAll5898240CellsAnd120Meta=True,noNewAnchors=True)
(s/'cold.json').write_text(json.dumps(cr,indent=2));print('STAGE215_COLD_CONSERVATIVE_PASS',json.dumps(cr),flush=True)
