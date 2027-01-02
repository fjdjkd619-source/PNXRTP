#!/usr/bin/env python3
"""Actual Stage780b atomic rebind + disjoint Stage783 unarmed payload; build only."""
import hashlib,io,json,pathlib,subprocess,sys,zipfile,os
P=pathlib.Path;H=lambda b:hashlib.sha256(b).hexdigest()
here=P(__file__).resolve().parent;repo=here.parent.parent.parent
def source(path,sha):
 b=path.read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==sha
 return b
def load(path,sha,edit=None):
 b=source(path,sha)
 if edit:b=edit(b)
 n={'__name__':'composition_dependency','__file__':str(path)};exec(compile(b,str(path),'exec'),n);return n
def zopen(b):
 z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()));return z
def archive(path,sha,size=None):
 b=path.read_bytes();assert H(b)==sha and (size is None or len(b)==size);return zopen(b)
def run(*a,**kw):
 r=subprocess.run([str(x) for x in a],text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,**kw);print(r.stdout,end='');r.check_returncode();return r.stdout
PRE='org/powernukkitx/terra/probe/'
F='org/powernukkitx/terra/crosschunk/finalize/'
J='org/powernukkitx/terra/crosschunk/journal/'
MAIN=PRE+'R16NetworkReadinessProbe.class';HELP=PRE+'AtomicMetricLine.class'
BRIDGE=PRE+'Stage780bPersistPrepareBridge.class'
GUARD=F+'OwnerPersistenceGuard779b.class'
OLD_M='25b413f6827c8e0090ade78037ac8a631e88c954723d132eea848483704be0a8'
NEW_M='661976503b2456191b28cdf1f088f3a35d53cdb1a4dbc67c6af051a1486d40b6'
OLD_C='06894bf5eae457759e9886bdbe426d073b3f2ff4bd4b5d9e3d2bd1c12f56524d'
NEW_C='5af9dc44b824fbc2522cdfb01513267c98d5c4e07877509370d1aa90b89d7edb'
OLD_G='ff843e4045eadb5c90c98fb487a557325ec420b75210753f5f4ff51dffe94f94'
NEW_G='eca8f28cfab2d0f18b373a94f17b867065181b08cf5f6ddd7058fb88967cfeb0'
def add_patch_pin(b):
 x=b"}[expected]";y=(","+repr(OLD_C)+":"+repr(NEW_C)+"}[expected]").encode()
 assert b.count(x)==1
 c=b.replace(x,y);assert c.replace(y,x)==b
 return c
def bind_guard(g,rc):
 assert H(g)==OLD_G and len(g)==13388
 pairs=[(OLD_M,NEW_M,2),(OLD_C,NEW_C,1)]
 new=g
 for a,b,count in pairs:
  assert new.count(a.encode())==count and new.count(b.encode())==0
  new=new.replace(a.encode(),b.encode())
 old=rc['CF'](g);after=rc['CF'](new)
 assert old.major==after.major==69 and old.methods==after.methods and old.fields==after.fields and old.attrs==after.attrs
 assert old.access==after.access and old.this==after.this and old.super==after.super and old.interfaces==after.interfaces and len(old.cp)==len(after.cp)
 changes=[(i,a,b) for i,(a,b) in enumerate(zip(old.cp,after.cp)) if a!=b]
 assert [i for i,a,b in changes]==[275,277,632] and all(a[0]==b[0]==1 for _,a,b in changes)
 for i,a,b in changes:
  exp=bytes.fromhex(a[1])
  for x,y,_ in pairs:exp=exp.replace(x.encode(),y.encode())
  assert exp==bytes.fromhex(b[1])
 inv=new
 for a,b,count in reversed(pairs):
  assert inv.count(b.encode())==count;inv=inv.replace(b.encode(),a.encode())
 assert inv==g and H(new)==NEW_G
 return new,{'oldGuardSHA':OLD_G,'newGuardSHA':NEW_G,'cpChanged':changes,'exactMethodAttributes':len(old.methods),'exactInverse':True}
def main():
 inputs,base,frozen,out=map(lambda x:P(x).resolve(),sys.argv[1:])
 assert not out.exists();out.mkdir()
 raw=load(repo/'recovery-r16/candidates/stage782-heartbeat-native-contrast-design/raw_splice.py','305bbd032b56f30d5193401ffdf9591a1711d739')
 rc=load(repo/'recovery-r16/evidence/stage773b-independent-raw-bytecode-proof/rawcomp.py','7c4ead185f8ece3862f809be138983919088e015')
 audit=load(repo/'recovery-r16/evidence/atomic-metric-capture-actual-independent/replay.py','d9632b693ca85aacd9044e54f4587449cc949f4d')
 patch=load(repo/'recovery-r16/candidates/owner-metrics-atomic-line-build-only/patch.py','c11f95652f80e5d8237cfb255272164ffd3be69c',add_patch_pin)
 z=archive(inputs/'18465463157.zip','2c1d69b4fc6644dbf05e53b91d2c60713e82590304e11def04ebcb507d7b041d',45233)
 assert len(z.namelist())==18
 mf={}
 for row in z.read('SHA256SUMS').decode().splitlines():
  sha,name=row.split(maxsplit=1);assert name not in mf;mf[name]=sha
 assert set(mf)==set(z.namelist())-{'SHA256SUMS'} and all(H(z.read(n))==sha for n,sha in mf.items())
 m=z.read('NetworkReadinessProbe.jar');assert H(m)==OLD_M
 mz=zopen(m);assert H(mz.read(MAIN))==OLD_C and len(mz.namelist())==10
 assert H(mz.read(BRIDGE))=='8c54f1494410491df79f514f4e349a112f2e59b65d0d44288415851508457109'
 atom=archive(inputs/'18465189904.zip','b857712a6cc4ee5fcf12068d2d83ca4daf0c507e374f940435026dd07ad1815b',52035)
 hb=atom.read('helper/'+HELP);assert H(hb)=='80f4e05098ce1910f2efcd98bac2ce21716f4765c13a10b3f13da53a1403716e'
 main,cproof=patch['patch_class'](mz.read(MAIN),OLD_C)
 assert H(main)==NEW_C
 independent=audit['class_audit'](mz.read(MAIN),main);audit['helper_audit'](hb)
 newm,mproof=raw['splice'](m,{MAIN:main},{HELP:hb})
 assert H(newm)==NEW_M and mproof['exactArchiveInverse'] and mproof['untouchedRawLocalRecordsExact']==9
 assert zopen(newm).read(BRIDGE)==mz.read(BRIDGE)
 g,gproof=bind_guard(z.read('guard/'+GUARD),rc)
 a=base.read_bytes();az=zopen(a)
 assert len(az.namelist())==6343 and az.read(GUARD)==z.read('original-guard/'+GUARD)
 assert H(az.read(GUARD))=='fba0435a2128984c9b4c8452bb5b134074cfdf962fa4b1fe9ba297d66c8c7bd2'
 pins={F+'ChunkFinalizationCoordinator.class':'343d8bb53572f4f8ec74726617eb6fe6028178747b5fa6709a0fd310d3374bac',F+'PnxCrossChunkFinalizer.class':'ecd0ed4964ec8fdacdbbda6cd07de7a706c5c11573080c8cae3ee9bc3d7d2ca5',F+'OwnerPersistence779.class':'aadeb6c7365a174432a315484b204fd410743a48cf5ade547a14dae054b4328f',J+'PlacementJournal.class':'7556b5afdff483f70377e986d035c34cf8fd9078533f9ad56b395120dd912731',F+'OwnerPersistence779$State.class':'0bdbe152e9b317e4174e2c5e85a975a33c0845e5ede1ac5747ff3ae85d53cdea',F+'OwnerPersistence779$Sample.class':'7ec536f76f9901dbdc2294c2af4d47ccdca4657c0b52134a840529c162baafeb'}
 assert all(H(az.read(n))==v for n,v in pins.items())
 # Reproduce original actual Stage780b guard-only image by exact payload, retaining all original records.
 stage780b,oldp=raw['splice'](a,{GUARD:z.read('guard/'+GUARD)}, {})
 only,onlyp=raw['splice'](stage780b,{GUARD:g},{})
 # Archived Stage783 payload is disjoint from guard; it remains unarmed outside explicit synthetic contract.
 sub=archive(inputs/'18464714934.zip','30aa20b779e9cbe1d2a351cdbea4b6f57f4ca14589345c5240cb46d6c617691f',55585)
 members=json.loads(source(repo/'recovery-r16/evidence/stage783-actual-build-only/proof.json','b2ac8b38012050c9fa490ae9124ed85384daca77'))['archive']['members']
 assert set(members)==set(sub.namelist()) and all(H(sub.read(n))==v['sha256'] and len(sub.read(n))==v['bytes'] for n,v in members.items())
 changes={n.removeprefix('classes/'):sub.read(n) for n in members if n.startswith('classes/')}
 replace={F+'OwnerPersistence779.class',J+'PlacementJournal.class'}
 added={F+'JournalPhases783.class',F+'JournalPhases783$Acc.class'}
 assert set(changes)==replace|added and GUARD not in changes
 combined,ap=raw['splice'](only,{n:changes[n] for n in replace},{n:changes[n] for n in added})
 cz=zopen(combined)
 assert cz.read(GUARD)==g and len(cz.namelist())==6345
 # No native callsite to the synthetic-only arm method anywhere outside its defining class.
 assert {n for n in cz.namelist() if n.endswith('.class') and b'armForContract' in cz.read(n)}=={F+'JournalPhases783.class'}
 assert {n for n in cz.namelist() if n.endswith('.class') and b'JournalPhases783' in cz.read(n)}==replace|added
 oldproof={'metrics':mproof,'class':cproof,'independentClass':independent,'guard':gproof,'guardOriginalOverlay':oldp,'guardRebindOverlay':onlyp,'subphaseOverlay':ap,'nativeArmPath':False,'nativeRun':False,'nativeActivationAuthorized':False}
 b=archive(inputs/'18461787962.zip','553e9287e55a13be97d7f715256d2c37c21a7deb43fbe41b5308a85b1afbe559',89805706)
 engine=b.read('build771/fixture-trace.jar');assert H(engine)=='fdd46dfde84fd3be21274f6acae20e81a91aa448bfc7afcbbde402d773e8614f'
 fb=frozen.read_bytes();assert H(fb)=='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
 work=out/'work';work.mkdir();root=work/'build771'/'paired-on';(root/'engine').mkdir(parents=True);(root/'plugins').mkdir()
 (root/'powernukkitx.jar').write_bytes(fb)
 eng=root/'engine/powernukkitx.jar';eng.write_bytes(engine)
 met=root/'plugins/NetworkReadinessProbe.jar';met.write_bytes(newm)
 adapter=root/'plugins/PNX-Terra-1.0.0.jar'
 guardSource=repo/'recovery-r16/candidates/stage780b-owner-postworld-prearm/GuardSplit780bContract.java'
 source(guardSource,'490f465e5accf08a7c3e4cd35b2bca8a3d7d1323')
 contract=work/'contracts';contract.mkdir()
 run('javac','--release','25','-proc:none','-implicit:none','-sourcepath','','-cp',eng,'-d',contract,guardSource)
 for name,value in {'.pnxterra-nexuz-bench':'PNXRTP-NEXUZ-BENCH-v1\n','.pnxterra-stage695-cloud-test':'PNXRTP-STAGE695-CLOUD-TEST-v1\n'+str(root)+'\n','.pnxterra-stage763-owner-phase':'PNXRTP-STAGE763-OWNER-PHASE-v1\n'+str(root)+'\n'+H(fb)+'\n','.pnxterra-stage771-prearm':'PNXRTP-STAGE771-PREARM-v1\n'+str(root)+'\n'+H(fb)+'\n'}.items():(root/name).write_text(value)
 setup={}
 for label,ab in [('atomic-only',only),('atomic-unarmed-subphase',combined)]:
  adapter.write_bytes(ab);asha=H(ab)
  marker='PNXRTP-STAGE780B-OWNER-PERSIST-v1\n'+str(root)+'\n42d32eca824dc2827ca783660481524bcdd14270aef7b07f00b451d3d5db993e\nc71984495f4f34253d1bcfb2858c163ba4988067cd4ad8bf6612e7eb72513f48\n'+NEW_M+'\n'+asha+'\n'
  (root/'.pnxterra-stage779-owner-persist').write_text(marker)
  cp=os.pathsep.join(map(str,(contract,eng)))
  off=run('java','-Xverify:all','-cp',cp,'GuardSplit780bContract',root,'off')
  assert 'P121_STAGE780B_BRIDGE_OFF zero selected setup' in off
  on=run('java','-Xverify:all','-Dpnxterra.stage779.ownerPersistProfile=true','-Dpnxterra.stage763.ownerPhaseProfile=true','-Dpnxterra.stage771.prearmTrace=true','-Dpnxterra.stage780b.adapterSHA='+asha,'-cp',cp,'GuardSplit780bContract',root)
  assert 'P121_STAGE780B_SPLIT_CONTRACT positiveLayout=2 bridgeExact=true negative=8 noServerOrLevelStarted=true' in on
  (out/(label+'-guard.log')).write_text(off+on);setup[label]={'adapterSHA':asha,'logSHA':H((out/(label+'-guard.log')).read_bytes())}
 assert not (root/'.begin-native-motion').exists() and not (root/'worlds/world/db').exists() and not (root/'plugins/PNX-Terra/journal').exists()
 # Explicit linkage only, exact prior sources.
 link=repo/'recovery-r16/candidates/owner-metrics-atomic-line-build-only/MetricLineContract.java'
 source(link,'20833ab514868758ba08a2bb61c3955c7e1bb420')
 run('javac','--release','25','-proc:none','-implicit:none','-sourcepath','','-cp',met,'-d',contract,link)
 l=run('java','-Xverify:all','-cp',os.pathsep.join(map(str,(contract,met,eng))),'MetricLineContract','link',met)
 assert 'P121_METRIC_LINE_LINK noServerStarted=true' in l;(out/'link.log').write_text(l)
 # Artifact contains class/proof, not a runnable adapter/root. Native activation separate.
 for n,v in {GUARD:g,MAIN:main,HELP:hb}.items():
  p=out/'candidate-classes'/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(v)
 (out/'composed-metrics.jar').write_bytes(newm)
 oldproof['setupContracts']=setup;oldproof['actualLink']=True
 (out/'proof.json').write_text(json.dumps(oldproof,indent=2)+'\n')
 print('P121_STAGE780B_ATOMIC_783_UNARMED_BUILD_ONLY',json.dumps(oldproof,sort_keys=True))
if __name__=='__main__':main()
