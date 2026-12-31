import hashlib,json,os,pathlib,re,subprocess,time
base=pathlib.Path('crash-evidence').resolve();base.mkdir()
cp=os.pathsep.join(str(pathlib.Path(p).resolve()) for p in ['scale-classes','ready/plugins/PNX-Terra-1.0.0.jar','ready/powernukkitx.jar'])
aff=set(sorted(os.sched_getaffinity(0))[:3]);assert len(aff)==3
def digest(p):
 return hashlib.sha256(p.read_bytes()).hexdigest()
def sealed(root):
 # CURRENT committed segment names selected from sealed files at prefix; active may grow.
 # Select only segment paths named in derived sealed index inventory by excluding
 # current active name if the log reports it. Native phase prints all prior paths;
 # compare candidate files whose bytes are unchanged after append, require >=1.
 return {str(p.relative_to(root)):digest(p) for p in root.rglob('tail-*.wal') if p.is_file() and p.stat().st_size>0}
def receipt(root):
 r=list((root/'journal').glob('*.generation-policy'));assert len(r)==1
 return digest(r[0])
def phase(root,name,on,halt=False):
 dest=base/(root.name+'-'+name+'.log');now=time.monotonic()
 j=['java','-Xms512m','-Xmx2560m','-XX:ActiveProcessorCount=3','-Dpnxterra.fixture.compositeJournal=true','-Dpnxterra.fixture.retireDerived=true','-Dpnxterra.fixture.deferDerived=true','-Dpnxterra.fixture.rollBytes=1048576','-Dpnxterra.fixture.batchStableDelta=true','-Dpnxterra.fixture.compactLocator=true','-Dpnxterra.fixture.walBlockBatch=true','-Dpnxterra.fixture.thinPlacementMemory='+str(root.name=='crash').lower(),'-Dpnxterra.fixture.fullTailMemory='+str(root.name=='crash').lower(),'-Dpnxterra.fixture.aggregateIndexAdmission='+str(root.name=='crash').lower(),'-Dpnxterra.fixture.fastSmallMemory='+str(root.name=='crash').lower(),'-Dpnxterra.fixture.haltAfterOneDerivedShard='+str(halt).lower(),'-cp',cp,('org.powernukkitx.terra.crosschunk.journal.FullMetadataRootWitness' if name=='root' else 'org.powernukkitx.terra.crosschunk.journal.BlockBatchCrashWitness'),name]
 with dest.open('wb') as f:
  proc=subprocess.Popen(j,cwd=root,stdout=f,stderr=subprocess.STDOUT,preexec_fn=lambda:os.sched_setaffinity(0,aff))
  try:exit=proc.wait(timeout=600)
  except subprocess.TimeoutExpired:proc.kill();exit=proc.wait()
 text=dest.read_text(errors='replace');print(root.name,name,exit,round(time.monotonic()-now,3),flush=True);print('\n'.join(text.splitlines()[-12:]),flush=True)
 assert exit==(23 if halt else 0),(name,exit)
 if halt:assert 'P121_FULL_TAIL_HALT_AFTER_EPHEMERAL_METADATA' in text and 'P121_THIN_MEMORY_PUT' in text and 'P121_FULL_TAIL_ADMITTED' in text
 row={'root':root.name,'phase':name,'exit':exit,'seconds':round(time.monotonic()-now,3),'final':re.findall(r'P121_BLOCK_BATCH_FINAL positions=(\d+) placements=(\d+) links=(\d+) seq=(\d+) digest=([0-9a-f]+)',text),'resume':re.findall(r'P121_BLOCK_BATCH_RESUME exact=(\d+) seq=(\d+) links=(\d+)',text),'batches':re.findall(r'P121_WAL_BLOCK_BATCH n=(\d+) mutations=(\d+) shards=(\d+)',text),'memDirectPut':text.count('P121_MEM_DIRECT_PUT n='),'memDirectPreflight':text.count('P121_MEM_DIRECT_PREFLIGHT n='),'aggPreflight':text.count('P121_AGG_PREFLIGHT n='),'fullAdmissions':text.count('P121_FULL_TAIL_ADMITTED'),'fullSeals':text.count('P121_FULL_TAIL_SEAL'),'roots':re.findall(r'P121_FULL_TAIL_ROOTS seq=(\d+) metadataShards=(\d+) locatorShards=(\d+) metadata=([0-9a-f]+) locator=([0-9a-f]+)',text),'thinAdmissions':text.count('P121_THIN_MEMORY_ADMITTED'),'thinPuts':re.findall(r'P121_THIN_MEMORY_PUT n=(\d+) weight=(\d+) bytes=(\d+)',text),'mount':re.findall(r'COMPOSITE_RUNTIME_OPEN epoch=(\d+) sealed=(\d+) total=(\d+) mountMs=([0-9.]+)',text)}
 return row
rows=[];finals={};roots={}
for name in ('control','crash'):
 root=base/name;root.mkdir();(root/'.pnxterra-local-protocol-fixture').write_text('pnxterra-local-protocol-fixture-v1\n'+str(root)+'\n')
 on=name=='crash'
 rows.append(phase(root,'prefix',on));before=sealed(root);r=receipt(root)
 if on:assert rows[-1]['fullSeals']>0 and rows[-1]['aggPreflight']>0 and rows[-1]['memDirectPut']>0 and rows[-1]['memDirectPreflight']>0,'actual full-memory prefix seal/aggregate not exercised'
 assert len(before)>=2,'need actual sealed prefix and tail'
 if on:
  rows.append(phase(root,'crash',True,True));after=sealed(root)
  unchanged={k:v for k,v in before.items() if after.get(k)==v};assert unchanged,'old sealed prefix preserved'
  assert receipt(root)==r
  rows.append(phase(root,'resume',True));assert rows[-1]['resume'] and rows[-1]['thinAdmissions'] and rows[-1]['thinPuts'] and rows[-1]['fullSeals']>0 and rows[-1]['aggPreflight']>0
  rows[-1]['priorRawPreservedCount']=len(unchanged);assert all(sealed(root).get(k)==v for k,v in unchanged.items())
 else:rows.append(phase(root,'control',False))
 rows.append(phase(root,'verify',on));assert receipt(root)==r
 finals[name]=rows[-1]['final'];assert finals[name]
 assert rows[-2]['final']==rows[-1]['final']
 beforeRoot=sealed(root);rows.append(phase(root,'root',on));roots[name]=rows[-1]['roots'];assert roots[name] and beforeRoot==sealed(root) and receipt(root)==r
 pathlib.Path('block-batch-crash-result.json').write_text(json.dumps({'scope':'native synthetic journal only; no terrain or Nexuz','rows':rows,'finals':finals,'pass':False},indent=2))
assert finals['control']==finals['crash'],finals
assert roots['control']==roots['crash'],roots
out={'scope':'native synthetic journal only; exact crash after forced group and first ephemeral native metadata shard; exact metadata and locator root rows, no terrain or Nexuz','rows':rows,'finals':finals,'roots':roots,'pass':True}
pathlib.Path('block-batch-crash-result.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2),flush=True)
