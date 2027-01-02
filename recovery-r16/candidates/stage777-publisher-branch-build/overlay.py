#!/usr/bin/env python3
"""Build-only frozen kit extraction, exact class overlay and complete ZIP delta gate."""
import pathlib,sys,zipfile,io,hashlib,json
H=lambda b:hashlib.sha256(b).hexdigest()
def need(x,m):assert x,m
B=pathlib.Path('build777');C='org/powernukkitx/level/PlayerChunkManager.class';prefix='org/powernukkitx/level/Stage777PublisherProbe'
def inputs():
 a=B/'703.zip';b=B/'metrics.zip';need(H(a.read_bytes())=='5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722','outer kit')
 need(H(b.read_bytes())=='a7a8d588c59cbf321a1ac9566c1f3be4c38a5bf940079058781180d74b25a879','metrics outer')
 z=zipfile.ZipFile(a);need(z.testzip() is None,'outer CRC');k=z.read('stage703-built/PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip')
 need(H(k)=='2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8','inner kit')
 kit=zipfile.ZipFile(io.BytesIO(k));need(kit.testzip() is None,'kit CRC')
 for name,sha in [('powernukkitx.jar','89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'),('plugins/PNX-Terra-1.0.0.jar','6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0')]:
  data=kit.read(name);need(H(data)==sha,name);out=B/name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
 m=zipfile.ZipFile(b);need(m.testzip() is None,'metrics CRC');jar=m.read('NetworkReadinessProbe.jar');need(H(jar)=='d3f1652ae33afd14b91f96b93480fdfe3c07552186480684e4b6fe4729424521','metrics jar')
 j=zipfile.ZipFile(io.BytesIO(jar));need(H(j.read('org/powernukkitx/terra/probe/R16NetworkReadinessProbe.class'))=='761289d76898985128b2c4caf19d1de3a0d1747f05f6b751098bcc0129c33b21','matching metrics source image')
 (B/'plugins/NetworkReadinessProbe.jar').write_bytes(jar);print('P121_STAGE777_EXACT_INPUTS_PASS')
def overlay():
 old=B/'powernukkitx.jar';new=B/'candidate.jar';cls=B/'classes'
 values={str(p.relative_to(cls)):p.read_bytes() for p in cls.rglob('*.class')}
 need(set(values)=={C,prefix+'.class',prefix+'$State.class',prefix+'$Row.class'},'overlay exact whitelist')
 need(H(values[C])=='102ddd3668e3ddf69cd5bca333fd6399282a3a043784fc08de244da3a2b93872','candidate class frozen')
 with zipfile.ZipFile(old) as a,zipfile.ZipFile(new,'w',allowZip64=True) as b:
  names=a.namelist();need(len(names)==len(set(names)),'original duplicate');need(set(values)&set(names)=={C},'unexpected helper collision')
  for n in a.infolist():b.writestr(n,values.get(n.filename,a.read(n)))
  for k,v in sorted(values.items()):
   if k not in names:b.writestr(k,v,compress_type=zipfile.ZIP_DEFLATED)
 with zipfile.ZipFile(old) as a,zipfile.ZipFile(new) as b:
  need(a.testzip() is None and b.testzip() is None,'ZIP CRC');need(set(b.namelist())-set(a.namelist())==set(values)-{C},'added set')
  need({n for n in a.namelist() if H(a.read(n))!=H(b.read(n))}=={C},'only PCM changed')
 proof={'oldCore':H(old.read_bytes()),'candidateCore':H(new.read_bytes()),'changes':{n:H(v) for n,v in values.items()},'nativeRun':False,'nonTargetMembersByteExact':True}
 (B/'overlay-proof.json').write_text(json.dumps(proof,indent=2));print('P121_STAGE777_EXACT_OVERLAY_PASS')
if __name__=='__main__': {'inputs':inputs,'overlay':overlay}[sys.argv[1]]()
