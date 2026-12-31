import hashlib,json,os,pathlib,re,subprocess,time
root=pathlib.Path('scale-fixture').resolve();root.mkdir()
(root/'.pnxterra-local-protocol-fixture').write_text('pnxterra-local-protocol-fixture-v1\n'+str(root)+'\n')
cp=os.pathsep.join(str(pathlib.Path(p).resolve()) for p in ['scale-classes','ready/plugins/PNX-Terra-1.0.0.jar','ready/powernukkitx.jar'])
aff=sorted(os.sched_getaffinity(0));assert len(aff)>=3;aff=set(aff[:3])
def digest(f):
 h=hashlib.sha256()
 with f.open('rb') as r:
  for data in iter(lambda:r.read(1024*1024),b''):h.update(data)
 return h.hexdigest()
def sealed():
 return {str(f.relative_to(root)):digest(f) for f in root.rglob('tail-*.wal') if f.is_file() and f.stat().st_size>0}
before=0;previous={};previousReceipt=None;rows=[];error=None
mixed=os.environ.get('PNX_LOCATOR_MIXED')=='true'
phases=(256,1024,4096,4096) if mixed else (256,1024,4096,8192,16384,32768,32768)
for after in phases:
 compact=not mixed or before>0
 path=pathlib.Path(f'scale-phase-{before}-{after}.log')
 t=time.monotonic()
 with path.open('wb') as log:
  proc=subprocess.Popen(['java','-Xms512m','-Xmx2560m','-XX:ActiveProcessorCount=3','-Dpnxterra.fixture.compositeJournal=true','-Dpnxterra.fixture.retireDerived=true','-Dpnxterra.fixture.deferDerived=true','-Dpnxterra.fixture.rollBytes=8388608','-Dpnxterra.fixture.batchStableDelta=true','-Dpnxterra.fixture.compactLocator='+str(compact).lower(),'-cp',cp,'org.powernukkitx.terra.crosschunk.journal.NativeScaleWitness',str(before),str(after)],cwd=root,stdout=log,stderr=subprocess.STDOUT,preexec_fn=lambda:os.sched_setaffinity(0,aff))
  try:code=proc.wait(timeout=1800)
  except subprocess.TimeoutExpired:proc.kill();code=proc.wait();error='phase timeout'
 text=path.read_text(errors='replace');current=sealed();unchanged=all(current.get(k)==v for k,v in previous.items())
 receipts=list((root/'journal').glob('*.generation-policy'));receipt=digest(receipts[0]) if len(receipts)==1 else None;receiptUnchanged=receipt is not None and (previousReceipt is None or previousReceipt==receipt)
 opens=re.findall(r'COMPOSITE_RUNTIME_OPEN epoch=(\d+) sealed=(\d+) total=(\d+) mountMs=([0-9.]+)',text)
 phase=re.findall(r'NATIVE_SCALE_PHASE_PASS anchors=(\d+) placements=(\d+) seq=(\d+) appendMs=([0-9.]+)',text)
 closed='NATIVE_SCALE_CLEAN_CLOSE' in text
 leftovers=[str(f.relative_to(root)) for f in root.rglob('tail-*.wal.indexes') if f.is_dir() and (root/str(f.relative_to(root)).removesuffix('.indexes')).is_file() and (root/str(f.relative_to(root)).removesuffix('.indexes')).stat().st_size>0]
 disk=sum(f.stat().st_size for f in root.rglob('*') if f.is_file())
 row={'compact':compact,'mountableBytes':re.findall(r'COMPOSITE_MOUNTABLE_BYTES metadata=(\d+) locator=(\d+) total=(\d+) compact=(\w+)',text),'before':before,'after':after,'exit':code,'wallSeconds':round(time.monotonic()-t,3),'opens':opens,'phase':phase,'oldSealedBytesUnchanged':unchanged,'receiptUnchanged':receiptUnchanged,'cleanClose':closed,'sealedCount':len(current),'diskBytes':disk,'leftovers':leftovers[:20]}
 rows.append(row);print(json.dumps(row),flush=True);print('\n'.join(text.splitlines()[-15:]),flush=True)
 pathlib.Path('scale-result.json').write_text(json.dumps({'scope':'native synthetic 1.14m WAL record stress, not terrain chunks or Nexuz','rows':rows,'error':error,'pass':False},indent=2))
 if code!=0 or not unchanged or not receiptUnchanged or not closed or not phase:
  error=error or 'native phase failed';break
 before=after;previous=current;previousReceipt=receipt
 if after>=4096:
  authority=list((root/'journal').glob('*.epochs/CURRENT'));assert len(authority)==1
  currentPointer=digest(authority[0]);gcpath=pathlib.Path(f'scale-gc-{after}-{len(rows)}.log');gt=time.monotonic()
  with gcpath.open('wb') as log:
   gc=subprocess.Popen(['java','-Xms512m','-Xmx2560m','-XX:ActiveProcessorCount=3','-Dpnxterra.fixture.selectedCowRetirement=true','-cp',cp,'org.powernukkitx.terra.crosschunk.journal.SelectedCowRetirement'],cwd=root,stdout=log,stderr=subprocess.STDOUT,preexec_fn=lambda:os.sched_setaffinity(0,aff))
   try:gcode=gc.wait(timeout=900)
   except subprocess.TimeoutExpired:gc.kill();gcode=gc.wait()
  gtlog=gcpath.read_text(errors='replace');graw=sealed();gsize=sum(f.stat().st_size for f in root.rglob('*') if f.is_file())
  gcrow={'exit':gcode,'seconds':round(time.monotonic()-gt,3),'diskBefore':disk,'diskAfter':gsize,'savedBytes':disk-gsize,'rawUnchanged':graw==current,'receiptUnchanged':digest(receipts[0])==receipt,'pointerUnchanged':digest(authority[0])==currentPointer,'removed':re.findall(r'SELECTED_COW_RETIRE_PASS removed=(\d+) removedBytes=(\d+)',gtlog)}
  row['stoppedGc']=gcrow;print(json.dumps(gcrow),flush=True);print('\n'.join(gtlog.splitlines()[-8:]),flush=True)
  pathlib.Path('scale-result.json').write_text(json.dumps({'scope':'native synthetic journal records only, no generated chunks or Nexuz','rows':rows,'error':error,'pass':False},indent=2))
  if gcode!=0 or not gcrow['rawUnchanged'] or not gcrow['receiptUnchanged'] or not gcrow['pointerUnchanged'] or not gcrow['removed']:error='stopped derived retirement gate failed';break
  disk=gsize
 if disk>12*1024**3:error='bounded fixture disk limit';break
result={'scope':'native synthetic journal records only, no generated chunks or Nexuz','mixed':mixed,'rows':rows,'error':error,'pass':len(rows)==len(phases) and error is None and all(x['exit']==0 and x['oldSealedBytesUnchanged'] and x['cleanClose'] for x in rows)}
pathlib.Path('scale-result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));assert result['pass']
