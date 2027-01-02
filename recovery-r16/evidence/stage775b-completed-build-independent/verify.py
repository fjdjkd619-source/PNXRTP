#!/usr/bin/env python3
"""Independent Stage775b downloaded artifact replay, no native run."""
import importlib.util,io,json,hashlib,pathlib,re,sys,zipfile
PINS={"build705/767-metrics-proof.json":"136b4f3417b3090b15bd19ebd0e367482a55cb3364f3d9d7034a30019e7bbfd7","build771/proof/overlay.json":"96224da3c9fb0ebeabd1b4047f4c13720d074af0a7b995a09cc89b4a75a14796","build771/proof/raw-gate.log":"6968882e1be280797e043dec69f1ba6e298a535d5221ebe54241c1ea93250afa","build771/proof/rawcomp-report.json":"d742fac3178149c376d26f6a21111f755e49f4960b1acdb17665986676a97964","build775/NetworkReadinessProbe.jar":"2ef92b29a53b820031132bd81862258ba1c6cf88a29e8707ae535fe94329ce6a","build775/helper/org/powernukkitx/terra/probe/Stage763OwnerPhaseProbe.class":"24985e0bafef4c4424402528848861b9bc69952db7bddc62f999dcf1c15da105","build775/proof/guard.log":"56da257c89b673c35ff9361f340dc14bc53ac84b6f74ac9629cceed3818245a2","build775/proof/method-proof.json":"ca27e8c8fc274a0178245dabb84a68baa82158de1d828e111eadc1fd548e8fcd","build775/proof/method-proof.log":"9e783cd277276c7b57fb3afd20ed6376c740b40ff8cde3bece7b09df4ec7c0b7","build775/proof/output-sha.txt":"9eaea449b4cd779138c2b79261c6a4af4803d680503a231e12baa5ecb9f18bc0","build775/proof/overlay.json":"ff6abf6702529a4551ea5579cf08965ea143cfff63a812ed1f9da9849ea1d41d","build775/proof/overlay.log":"29928fcf3f86ea660b41b3ee44d093d6fd71be76ebdf3c59a5153596da342fe4","build775/proof/source-inverse.log":"5b1e55a2932bf71236e03d5ac80f7b03aa6fb7c08f8411b66a0ce6189484ca67","build775/proof/split-loader.log":"e8a99df1d777691690eec8d5379bade3584b866ccab96cf331f5c2c98dec80ce"}
def h(b):return hashlib.sha256(b).hexdigest()
def imp(name,p):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def zread(p,size,sha,count):
 b=p.read_bytes();assert len(b)==size and h(b)==sha
 z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==count
 return z
orig,fail,actual,overlay,comparator=map(pathlib.Path,sys.argv[1:])
a=zread(orig,34826,'a7a8d588c59cbf321a1ac9566c1f3be4c38a5bf940079058781180d74b25a879',5)
f=zread(fail,38544,'f19b2c211e622192f72f350b481551e8ebaa21ca41f77aa4184ffc98be27eeb5',8)
z=zread(actual,44220,'649441a3fdc410a86470c122841fa3877fc5fdfff55ff7e50bfeb39744b9835e',14)
assert {n:h(z.read(n)) for n in z.namelist()}==PINS
old=a.read('NetworkReadinessProbe.jar');donor=f.read('build775/NetworkReadinessProbe.jar')
new=z.read('build775/NetworkReadinessProbe.jar');p='org/powernukkitx/terra/probe/Stage763OwnerPhaseProbe.class'
helper=z.read('build775/helper/'+p)
assert helper==f.read('build775/helper/'+p)
o=imp('splice',overlay);expected,report=o.build(old,donor,helper);second,r2=o.build(old,donor,helper)
assert expected==second==new and report==r2 and len(new)==20768 and h(new)=='2ef92b29a53b820031132bd81862258ba1c6cf88a29e8707ae535fe94329ce6a'
report['deterministicRepeat']=True;assert report==json.loads(z.read('build775/proof/overlay.json'))
m=imp('rawexact',comparator);x=m.CF(zipfile.ZipFile(io.BytesIO(old)).read(p));y=m.CF(zipfile.ZipFile(io.BytesIO(new)).read(p));same=[];changed=[]
for k in sorted(set(x.methods)|set(y.methods)):
 l=m.method(x,k,x.methods[k])[0] if k in x.methods else None
 r=m.method(y,k,y.methods[k])[0] if k in y.methods else None
 if l==r:same.append(k[0]+k[1])
 else:
  assert k[0] in {'create','validLayout','validTraceImage'};changed.append(k[0]+k[1])
assert len(same)==16 and len(changed)==3
method={'sameMethods':same,'guardChangedMethods':changed,'unchangedOwnerObservationAndWindowSemantics':True,'actualWrongOwnerRuntimeTested':False,'nativeRun':False}
assert method==json.loads(z.read('build775/proof/method-proof.json'))
g=z.read('build775/proof/guard.log').decode().splitlines();contract='P121_STAGE763_OWNER_PHASE_CONTRACTS expected='
exp=[(l.split('expected=')[1].split()[0]) for l in g if l.startswith(contract)]
assert exp==['true','true']+['false']*16+['true']
ready='P121_STAGE763_PROFILE_READY nativeLevelSHA=1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01 noCoreOverlay=true'
assert g.count(ready)==3 and sum(l.startswith('P121_STAGE763_PROFILE_REFUSE guard=') for l in g)==14 and len(g)==36
assert z.read('build775/proof/split-loader.log').decode().splitlines()==['P121_STAGE763_PROFILE_REFUSE guard=IllegalStateException','P121_STAGE775_SPLIT_LOADER_REFUSED exactOrigins=true noServerOrLevelStarted=true']
r=json.loads(z.read('build771/proof/rawcomp-report.json'));assert r['selectedClasses']==17 and r['sameMethods']==142 and r['allowedChangedMethods']==13 and not r['unallowed'] and r['validateChainExact']
print(json.dumps({'actualArtifactSHA':h(actual.read_bytes()),'memberPins':PINS,'rawOverlay':report,'rawMethodProof':method,'guardPositive':3,'guardNegative':16,'ready':3,'explicitRefusals':14,'splitLoaderRefused':True,'priorFixtureRawMethodProof':{'classes':17,'same':142,'allowed':13,'unallowed':0},'nativeRun':False},sort_keys=True))
