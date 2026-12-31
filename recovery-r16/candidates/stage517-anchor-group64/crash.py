import hashlib,json,os,re,pathlib,subprocess
base=pathlib.Path('group64-crash-evidence').resolve();base.mkdir()
cp=os.pathsep.join(str(pathlib.Path(p).resolve()) for p in ['build-candidate/digest-contracts','build-candidate/adapter','ready/plugins/PNX-Terra-1.0.0.jar','build-candidate/production-candidate-core.jar'])
aff=set(sorted(os.sched_getaffinity(0))[:3]);assert len(aff)==3
def hashes(root):
 return {str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('tail-*.wal') if p.is_file() and p.stat().st_size>0}
def receipt(root):
 p=list((root/'journal').glob('*.generation-policy'));assert len(p)==1;return hashlib.sha256(p[0].read_bytes()).hexdigest()
def phase(root,name,crash=False):
 cmd=['java','-Xms512m','-Xmx2560m','-XX:ActiveProcessorCount=3','-Dpnxterra.fixture.anchorGroup64=true','-Dpnxterra.fixture.haltAfter64GroupForce='+str(crash).lower(),'-Dpnxterra.fixture.compositeJournal=true','-Dpnxterra.fixture.retireDerived=true','-Dpnxterra.fixture.deferDerived=true','-Dpnxterra.fixture.rollBytes=1048576','-Dpnxterra.fixture.batchStableDelta=true','-Dpnxterra.fixture.compactLocator=true','-Dpnxterra.fixture.thinPlacementMemory=true','-Dpnxterra.fixture.fullTailMemory=true','-Dpnxterra.fixture.aggregateIndexAdmission=true','-Dpnxterra.fixture.fastSmallMemory=true','-Dpnxterra.fixture.rollHeapPressureRelief=true','-cp',cp,'org.powernukkitx.terra.crosschunk.journal.Group64CrashWitness',name]
 p=base/(root.name+'-'+name+'.log')
 with p.open('wb') as f:
  result=subprocess.run(cmd,cwd=root,stdout=f,stderr=subprocess.STDOUT,timeout=300,preexec_fn=lambda:os.sched_setaffinity(0,aff))
 s=p.read_text(errors='replace');print(root.name,name,result.returncode,'\n'+'\n'.join(s.splitlines()[-8:]),flush=True)
 assert result.returncode==(23 if crash else 0)
 if crash:assert 'P121_GROUP64_HALTED_AFTER_FORCE_BEFORE_DERIVED' in s
 if name=='resume':assert 'P121_GROUP64_RESUME exact=64 prior_ack=false dedup=true' in s
 return re.findall(r'P121_GROUP64_FINAL placements=(\d+) seq=(\d+) digest=([0-9a-f]{64})',s)
finals={}
for name in ('control','crash'):
 root=base/name;root.mkdir();(root/'.pnxterra-local-protocol-fixture').write_text('pnxterra-local-protocol-fixture-v1\n'+str(root)+'\n')
 phase(root,'prefix');before=hashes(root);r=receipt(root);assert before
 if name=='crash':
  phase(root,'crash',True);mid=hashes(root);unchanged={k:v for k,v in before.items() if mid.get(k)==v};assert unchanged and receipt(root)==r
  prior=phase(root,'resume');assert all(hashes(root).get(k)==v for k,v in unchanged.items())
 else:prior=phase(root,'control')
 final=phase(root,'verify');assert prior==final and final and receipt(root)==r;finals[name]=final
assert finals['control']==finals['crash']
print('P121_GROUP64_CRASH_PASS',json.dumps(finals),flush=True)
