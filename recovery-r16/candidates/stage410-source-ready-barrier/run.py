import hashlib,json,os,pathlib,re,subprocess,time
root=pathlib.Path('scale-fixture').resolve();root.mkdir()
(root/'.pnxterra-local-protocol-fixture').write_text('pnxterra-local-protocol-fixture-v1\n'+str(root)+'\n')
cp=os.pathsep.join(str(pathlib.Path(p).resolve()) for p in ['scale-classes','ready/plugins/PNX-Terra-1.0.0.jar','ready/powernukkitx.jar'])
aff=set(sorted(os.sched_getaffinity(0))[:3]);assert len(aff)==3
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sealed():
 return {str(f.relative_to(root)):sha(f) for f in root.rglob('tail-*.wal') if f.is_file() and f.stat().st_size>0}
rows=[];prior={};receipt=None;mixed=os.environ.get('PNX_LOCATOR_MIXED')=='true'
for phase in ['write','verify']:
 compact=not mixed or phase!='write'
 path=pathlib.Path('scale-phase-'+phase+'.log');t=time.monotonic()
 with path.open('wb') as log:
  proc=subprocess.Popen(['java','-Xms512m','-Xmx2560m','-XX:ActiveProcessorCount=3','-Dpnxterra.fixture.compositeJournal=true','-Dpnxterra.fixture.retireDerived=true','-Dpnxterra.fixture.deferDerived=true','-Dpnxterra.fixture.rollBytes=8388608','-Dpnxterra.fixture.batchStableDelta=true','-Dpnxterra.fixture.compactLocator='+str(compact).lower(),'-Dpnxterra.fixture.sourcePlanV1=true','-Dpnxterra.fixture.sourcePlanScheduling=true','-cp',cp,'org.powernukkitx.terra.crosschunk.journal.SourceBarrierWitness',phase],cwd=root,stdout=log,stderr=subprocess.STDOUT,preexec_fn=lambda:os.sched_setaffinity(0,aff))
  try:code=proc.wait(timeout=300)
  except subprocess.TimeoutExpired:proc.kill();code=proc.wait()
 text=path.read_text(errors='replace');print(text[-18000:],flush=True);current=sealed();oldRaw=all(current.get(k)==v for k,v in prior.items())
 receipts=list((root/'journal').glob('*.generation-policy'));rsha=sha(receipts[0]) if len(receipts)==1 else None
 receiptOk=rsha is not None and (receipt is None or receipt==rsha);receipt=rsha
 expected=code==23 and 'SOURCE_PLAN_PARTIAL_CRASH_READY' in text if phase=='crash' else code==0 and 'SOURCE_BARRIER_PHASE_PASS phase='+phase in text and 'SOURCE_BARRIER_CLEAN_CLOSE' in text
 row=dict(phase=phase,compact=compact,exit=code,wall=round(time.monotonic()-t,3),oldRaw=oldRaw,receipt=receiptOk,sealed=len(current),expected=expected,sequence=re.findall(r'SOURCE_BARRIER_PHASE_PASS phase=\w+ seq=(\d+)',text),opens=re.findall(r'COMPOSITE_RUNTIME_OPEN epoch=(\d+) sealed=(\d+) total=(\d+) mountMs=([0-9.]+)',text))
 rows.append(row);print(json.dumps(row),flush=True);pathlib.Path('scale-result.json').write_text(json.dumps(dict(scope='actual native scheduler and journal barrier with synthetic marker inputs; no physical chunks or player test',mixed=mixed,rows=rows,pass_=False),indent=2))
 if not expected or not oldRaw or not receiptOk:break
 if phase!='crash':prior=current
result=dict(scope='actual native scheduler and journal barrier with synthetic marker inputs; no physical chunks or player test',mixed=mixed,rows=rows,pass_=len(rows)==2 and all(r['expected'] and r['oldRaw'] and r['receipt'] for r in rows) and bool(rows[-1]['opens']))
pathlib.Path('scale-result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True);assert result['pass_']
