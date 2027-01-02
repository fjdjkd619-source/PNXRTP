#!/usr/bin/env python3
"""Stage777b exact local fixture composition and actual Stage773c/777 member proof. Build only."""
import hashlib,zipfile,pathlib,sys,json,importlib.util,copy
H=lambda b:hashlib.sha256(b).hexdigest()
P=pathlib.Path(__file__).resolve().parents[1]/'stage777-publisher-branch-build/transform.py'
spec=importlib.util.spec_from_file_location('t777',P);t=importlib.util.module_from_spec(spec);spec.loader.exec_module(t)
B=pathlib.Path('build777b');C=t.C+'.class';PREFIX=t.H
PRE='org/powernukkitx/';NET=PRE+'network/process/handler/';AUTH=PRE+'network/process/auth/'
TRACE={NET+'LoginHandler$ChainOutcome.class':'2efd99f6411b38188bba7ec7685a1503fee24932573f4eb59336f07771416a3f',NET+'LoginHandler$ClientJwtValidationResult.class':'1d001ef3c624ba3aadd01eef98048d62f974c7316b467949a1e6a75e7a464aaa',NET+'LoginHandler$ClientOutcome.class':'45982029508ee05c406e4343999ca2fe4404e2e3574d3484007a0179d32aab6e',NET+'LoginHandler$Credentials.class':'d884201991323dbe6272d754d752ddca7e2b6fb7f843899effe610545469acd5',NET+'LoginHandler.class':'04d9c82899ae8f154f4d38490c0d08fe46bbf67463f9b299125dc11bb220bb57',NET+'LoginHandler$ThrowingSupplier.class':'ba6d5ad3de237d7e9cf5525f1c1001aa94ee82cb10684d6a8e82f0bf299fb056',NET+'Stage771PrearmTrace.class':'1b41d36c0c75032d2a363ce00d8d4998d4188ca511ac5231af4450db9924392f',NET+'Stage771PrearmTrace$TraceCounter.class':'521f50133baedd5105027beacc82cb752e93762d17974b111433cbf51e7a85b9'}
ID={PRE+'Player.class':'3a008aee2a97e1d9bf4762e925fff0ff64a1e74cb2b880b432c395488451dadc',PRE+'Server.class':'e75f7f2b60289ef28a2fbcbd5b3b013c1241aa2909f2f50a3a887c297a701518'}
ADAPTER={PRE+'terra/crosschunk/bounds/P121SparseReach.class':'181e10b7c5f3990fe1783d37e9fbacf2e3497b3a0779dab948b230c43f9881ce',PRE+'terra/crosschunk/bounds/SparseVerifyMirror712.class':'bb3a80abd886a7e90a5ad50bfc94e9cf7aa5654151c1388d9bdf146b89091fc1',PRE+'terra/crosschunk/bounds/SparseVerifyMirror712$Entry.class':'59fc8cedc7b3d7f8b322fce9259a9ce9d3778af7c55d1c807cb1117056215ee3'}
HIST={'core':'daf22217123d5a168256add0e9f149bce9b67b3776fb097f1221a4584812facb','adapter':'a12fbc4fc6bbd8e43e7dd9bb80780ca4879970242a602db95b42573cf5e0fdf2','metrics':'d3f1652ae33afd14b91f96b93480fdfe3c07552186480684e4b6fe4729424521'}
ACT={C:'102ddd3668e3ddf69cd5bca333fd6399282a3a043784fc08de244da3a2b93872',PREFIX+'.class':'24f1e486f3c1f92a0368d5ec923e6330fe73d9495493c3db328807b758ae8c57',PREFIX+'$Row.class':'687fc42bfe4faf39e6fbdb19d4414c277130cf03756321a421079a56d0eaebec',PREFIX+'$State.class':'42d343f10d15fbff0036fce56ae831e802891f6c19e5e69812f8b35fce2cec22'}
def need(x,m):assert x,m
def openexact(p,sha,count):
 need(H(p.read_bytes())==sha,'archive SHA '+str(p));z=zipfile.ZipFile(p);need(len(z.namelist())==count==len(set(z.namelist())) and z.testzip() is None,'archive CRC '+str(p));return z
def ziphashes(z):
 names=z.namelist();need(len(names)==len(set(names)),'ZIP names');return {n:H(z.read(n)) for n in names}
def canonical(rows):return H(''.join(n+'\t'+rows[n]+'\n' for n in sorted(rows)).encode())
def inputs():
 z=openexact(B/'773c.zip','6edf6578eda1bd307f22d344163c119f32d393caf917dd20c619180a6fe66ab9',166)
 for mode in ('off','on','off-cold','on-cold'):
  d=json.loads(z.read('pair-evidence/'+mode+'/result.json'))
  need(d['localFixtureCoreSha']==HIST['core'] and d['adapterSha']==HIST['adapter'] and d['stage767MetricsSHA']==HIST['metrics'],'actual arm pins')
 for n in TRACE:need(H(z.read('build771/proof/raw-capture/new/classes/'+n))==TRACE[n],'actual trace class '+n)
 need(H(z.read('build705/exact-fixture-identity.log'))=='8130a799e3e402f56bd5da8c1bfb64571fc8b2a3ea56a070b6d4ea94a85c06e9','actual UUID proof')
 need(H(z.read('build705/exact-sparse-mirror.log'))=='119b4b4d4b5fd2bc79140fc5acd445a61cd5114df219a850f0561f638321aca3','actual mirror proof')
 need(H(z.read('build705/767-metrics-proof.json'))=='136b4f3417b3090b15bd19ebd0e367482a55cb3364f3d9d7034a30019e7bbfd7','actual metrics proof')
 z2=openexact(B/'777.zip','ddcbf69d286cf2c2931e7f2a18a384a5c8ce67ca32496a41ecce06f9d12de349',9)
 for n,h in ACT.items():
  b=z2.read('classes/'+n);need(H(b)==h,'actual Stage777 class '+n)
  d=B/'777-old'/n;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(b)
 with zipfile.ZipFile('build705/production-core.jar') as old,zipfile.ZipFile('build771/fixture-trace.jar') as base:
  o=ziphashes(old);n=ziphashes(base);need(len(o)==44353 and len(n)==44358,'exact count')
  added={AUTH+'OfflineSelfSignedChain.class',AUTH+'OfflineSelfSignedChain$Verified.class',PRE+'OfflinePlayerUuid.class',NET+'Stage771PrearmTrace.class',NET+'Stage771PrearmTrace$TraceCounter.class'}
  changed=set(ID)|{k for k in TRACE if 'LoginHandler' in k and 'ThrowingSupplier' not in k}
  need(set(n)-set(o)==added and {k for k in o if o[k]!=n[k]}==changed,'exact historical local auth/UUID/trace payload delta')
  need(all(n[k]==v for k,v in {**TRACE,**ID}.items()),'actual archived class pins')
  for k in (AUTH+'OfflineSelfSignedChain.class',AUTH+'OfflineSelfSignedChain$Verified.class'):need(base.read(k)==(pathlib.Path('build705/auth-classes')/k).read_bytes(),'exact patched auth rebuild '+k)
  need(base.read(PRE+'OfflinePlayerUuid.class')==(pathlib.Path('build705/identity-classes')/(PRE+'OfflinePlayerUuid.class')).read_bytes(),'exact UUID helper rebuild')
  t.proof(old.read(C),z2.read('classes/'+C))
  input_core={'actualRebuiltWholeSHA':H(pathlib.Path('build771/fixture-trace.jar').read_bytes()),'historicalWholeSHA':HIST['core'],'canonicalEntrySHA':canonical(n),'deltaPins':{k:n[k] for k in sorted(added|changed)},'historicalClassPins':{**TRACE,**ID},'otherEntriesExact':True,'historicalFullJarByteIdenticalClaim':False}
 with zipfile.ZipFile('stage703/plugins/PNX-Terra-1.0.0.jar') as old,zipfile.ZipFile('build705/712-adapter.jar') as base:
  o=ziphashes(old);n=ziphashes(base);need(set(n)-set(o)==set(ADAPTER)-set(o) and {k for k in o if o[k]!=n[k]}==set(ADAPTER)&set(o),'adapter exact payload delta')
  need(all(n[k]==v for k,v in ADAPTER.items()),'actual archived adapter class pins')
  need(len(n)==6339 and canonical(n)=='e8830d332ace1e1f4c72599a5416381b500771998bf8829423c4c47cb375e3bd','adapter complete canonical payload')
  input_adapter={'actualRebuiltWholeSHA':H(pathlib.Path('build705/712-adapter.jar').read_bytes()),'historicalWholeSHA':HIST['adapter'],'canonicalEntrySHA':canonical(n),'otherEntriesExact':True,'historicalFullJarByteIdenticalClaim':False}
 need(H(pathlib.Path('build705/NetworkReadinessProbe.jar').read_bytes())==HIST['metrics'],'exact archived metrics')
 (B/'input-proof.json').write_text(json.dumps({'historical':HIST,'core':input_core,'adapter':input_adapter,'nativeRun':False,'actual777':ACT},indent=2));print('P121_STAGE777B_EXACT_COMPOSED_INPUTS_PASS')
def helper_inverse():
 old=B/'777-old';new=B/'classes';changed_allowed={'stageMarker','validLayout','prepare','expectedAdapter','canonicalEntries','classAt','flags','marker','lambda$canonicalEntries$0'}
 for suffix in ('.class','$Row.class','$State.class'):
  a=t.CF((old/(PREFIX+suffix)).read_bytes());b=t.CF((new/(PREFIX+suffix)).read_bytes())
  existing=set(a.methods)&set(b.methods);delta={k for k in existing if t.raw.method(a,k,a.methods[k])[0]!=t.raw.method(b,k,b.methods[k])[0]}|(set(a.methods)^set(b.methods))
  # All publisher hook/counter/defaultOFF begin/finish methods identical, guard-only modifications allowed.
  need(all(k[0] in changed_allowed for k in delta) if suffix=='.class' else not delta,'helper changed outside guard '+str(delta))
  print('P121_STAGE777B_HELPER_METHOD_SCOPE',suffix,sorted(delta))
def overlay():
 helper_inverse()
 old=pathlib.Path('build771/fixture-trace.jar');out=B/'candidate.jar'
 changes={p.relative_to(B/'classes').as_posix():p.read_bytes() for p in (B/'classes').rglob('*.class')}
 changes[C]=(B/'777-old'/C).read_bytes()
 need(set(changes)==set(ACT),'only exact PCM and guard helper classes')
 with zipfile.ZipFile(old) as a,zipfile.ZipFile(out,'w') as b:
  names=a.namelist();need(len(names)==len(set(names)) and set(changes)&set(names)=={C},'exact original whitelist')
  for e in a.infolist():b.writestr(e,changes[e.filename] if e.filename in changes else a.read(e))
  for k in sorted(set(changes)-set(names)):b.writestr(k,changes[k],compress_type=zipfile.ZIP_DEFLATED)
 with zipfile.ZipFile(old) as a,zipfile.ZipFile(out) as b:
  x=ziphashes(a);y=ziphashes(b);need(set(y)-set(x)==set(changes)-{C} and {k for k in x if x[k]!=y[k]}=={C},'full exact overlay')
  need(a.testzip() is None and b.testzip() is None,'CRC')
  need(all(y[k]==v for k,v in {**TRACE,**ID}.items()),'historical local auth/UUID/trace retained')
  need(y[C]==ACT[C],'same already-proven PCM')
  (B/'overlay-proof.json').write_text(json.dumps({'parentWholeSHA':H(old.read_bytes()),'candidateWholeSHA':H(out.read_bytes()),'changes':{k:y[k] for k in sorted(changes)},'canonicalEntrySHA':canonical(y),'otherEntriesExact':True,'nativeRun':False},indent=2))
 print('P121_STAGE777B_EXACT_ENGINE_OVERLAY_PASS')
if __name__=='__main__':{'inputs':inputs,'overlay':overlay}[sys.argv[1]]()
