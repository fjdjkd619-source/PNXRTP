#!/usr/bin/env python3
"""Independent Stage780b/atomic/Stage783 actual artifact audit; no native."""
import hashlib,io,json,pathlib,re,sys,zipfile
P=pathlib.Path;H=lambda b:hashlib.sha256(b).hexdigest()
here=P(__file__).resolve().parent;repo=here.parent.parent.parent
def load(path,pin):
 b=path.read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==pin
 n={'__name__':'audit_dependency','__file__':str(path)};exec(compile(b,str(path),'exec'),n);return n
def zopen(b):
 z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()));return z
def archive(b,size,sha):
 assert len(b)==size and H(b)==sha
 return zopen(b)
PRE='org/powernukkitx/terra/probe/'
F='org/powernukkitx/terra/crosschunk/finalize/'
J='org/powernukkitx/terra/crosschunk/journal/'
MAIN=PRE+'R16NetworkReadinessProbe.class';HELP=PRE+'AtomicMetricLine.class';GUARD=F+'OwnerPersistenceGuard779b.class'
def synthetic(z):
 p=re.compile(r'^P121_STAGE783_JOURNAL id=(\d+) outerReturn=(\d+) returns=(\d+(?:,\d+){2}) counts=(\d+(?:,\d+){35}) wallNs=(\d+(?:,\d+){35}) cpuNs=(\d+(?:,\d+){35}) valid=(true|false)$')
 q=re.compile(r'^P121_STAGE783_CONTRACT mode=(off|unarmed|on) rows=(\d+) outerRows=17 syntheticElapsedNs=(\d+) clockPairs=100000 clockLoopWallNs=(\d+) clockLoopCpuNs=(\d+) native=false$')
 out={}
 for mode in ('off','unarmed','on'):
  rows=[];summ=[]
  for l in z.read('synthetic-proof/'+mode+'.log').decode().splitlines():
   a=p.fullmatch(l)
   if a:rows.append((int(a[1]),int(a[2]),*[list(map(int,a[i].split(','))) for i in range(3,7)],a[7]=='true'))
   else:
    a=q.fullmatch(l);assert a and a[1]==mode;summ.append(a)
  assert len(summ)==1 and int(summ[0][2])==len(rows) and int(summ[0][3])>0 and 0<=int(summ[0][5])<=int(summ[0][4])
  if mode!='on':assert not rows
  else:
   assert [(i,r,ret,v) for i,r,ret,c,w,cpu,v in rows]==[(1,2,[1,1,2],True),(5,1,[1,1,0],True),(9,2,[1,1,1],True),(13,2,[1,1,2],False),(17,0,[0,0,0],False)]
   slots=lambda xs:[int(i in xs) for i in range(12)]
   pre=slots([0,1,2,3,4,5,6]);read=slots([0,1,2,7])
   assert [r[3] for r in rows[:3]]==[pre+read+slots(range(12)),pre+read+[0]*12,pre+read+slots(range(8))]
   for _,_,_,counts,w,cpu,valid in rows:
    assert all(0<=c<=v for c,v in zip(cpu,w)) and all(x in (0,1) for x in counts)
    assert all(c==1 or (v==0 and a==0) for c,v,a in zip(counts,w,cpu))
    if valid:
     for x in (w,cpu):
      for j in (0,12,24):
       a=x[j:j+12];assert a[4]+a[5]<=a[3] and a[6]<=a[5] and sum(a[k] for k in (3,7,8,9,10,11))<=a[1]
  out[mode]={'rows':[[i,v] for i,r,ret,c,w,cpu,v in rows],'clockPairs':100000,'wallNs':int(summ[0][4]),'cpuNs':int(summ[0][5])}
 return out
def audit(blobs,raw,rc,atom):
 b,oldb,atomicb,subb=blobs
 z=archive(b,48090,'9d8d83439de681460d857dd48c06eb5ee48aeaa5e944d02a193eca5a17a83e71')
 old=archive(oldb,45233,'2c1d69b4fc6644dbf05e53b91d2c60713e82590304e11def04ebcb507d7b041d')
 atomic=archive(atomicb,52035,'b857712a6cc4ee5fcf12068d2d83ca4daf0c507e374f940435026dd07ad1815b')
 sub=archive(subb,55585,'30aa20b779e9cbe1d2a351cdbea4b6f57f4ca14589345c5240cb46d6c617691f')
 assert len(z.namelist())==13
 p=json.loads(z.read('proof.json'));assert H(z.read('proof.json'))=='50b356da51ec4036b14af7217bd483f973e137506b2990a4b02c7851b450f281'
 om=old.read('NetworkReadinessProbe.jar');nm=z.read('composed-metrics.jar')
 assert H(om)=='25b413f6827c8e0090ade78037ac8a631e88c954723d132eea848483704be0a8' and H(nm)=='661976503b2456191b28cdf1f088f3a35d53cdb1a4dbc67c6af051a1486d40b6'
 a=zopen(om);c=zopen(nm)
 hb=z.read('candidate-classes/'+HELP);mb=z.read('candidate-classes/'+MAIN)
 assert hb==atomic.read('helper/'+HELP)==c.read(HELP) and H(hb)=='80f4e05098ce1910f2efcd98bac2ce21716f4765c13a10b3f13da53a1403716e'
 assert mb==c.read(MAIN) and H(mb)=='5af9dc44b824fbc2522cdfb01513267c98d5c4e07877509370d1aa90b89d7edb'
 # Reproduce exact raw archive and independent full class inverse from actual old and new class payloads.
 rebuilt,mp=raw['splice'](om,{MAIN:mb},{HELP:hb})
 assert rebuilt==nm and mp==p['metrics'] and mp['untouchedRawLocalRecordsExact']==9
 ip=atom['class_audit'](a.read(MAIN),mb);assert ip==p['independentClass']
 assert any(x=='onEnable()V' for x in ip['unchangedMethods'])
 hp=atom['helper_audit'](hb)
 # Compare raw guard independently: same method/field/class attrs; only exact three UTF8s.
 g=old.read('guard/'+GUARD);ng=z.read('candidate-classes/'+GUARD)
 assert H(g)=='ff843e4045eadb5c90c98fb487a557325ec420b75210753f5f4ff51dffe94f94' and H(ng)=='eca8f28cfab2d0f18b373a94f17b867065181b08cf5f6ddd7058fb88967cfeb0' and len(g)==len(ng)==13388
 gc=rc['CF'](g);nc=rc['CF'](ng)
 assert gc.methods==nc.methods and gc.attrs==nc.attrs and gc.fields==nc.fields and len(gc.methods)==16
 assert gc.access==nc.access and gc.this==nc.this and gc.super==nc.super and gc.interfaces==nc.interfaces and len(gc.cp)==len(nc.cp)
 pairs=[(H(a.read(MAIN)),H(mb)),(H(om),H(nm))]
 changes=[(i,x,y) for i,(x,y) in enumerate(zip(gc.cp,nc.cp)) if x!=y]
 assert [i for i,x,y in changes]==[275,277,632] and all(x[0]==y[0]==1 for _,x,y in changes)
 for _,x,y in changes:
  v=bytes.fromhex(x[1])
  for l,r in pairs:v=v.replace(l.encode(),r.encode())
  assert v==bytes.fromhex(y[1])
 inv=ng
 for l,r in pairs:inv=inv.replace(r.encode(),l.encode())
 assert inv==g
 assert json.loads(json.dumps(changes))==p['guard']['cpChanged']
 # Verify actual archived Stage783 disjoint payloads; do not pretend its whole combined adapter was published.
 targets={F+'OwnerPersistence779.class':'330fd2de02c85a33d9b1794ec278001cc924539b47ecd27b1ef4bc7af5bb3130',J+'PlacementJournal.class':'9593e960329eabb6c021d88b224f422d9bf1e5db28a8395403ef1136992e0a3c',F+'JournalPhases783.class':'3ce4312d0773b4791b8b0c80417c077cdf37b8bfbdcfab24c6d3811462e1ebdf',F+'JournalPhases783$Acc.class':'99587bd9b8680b0feb7eb3ad173449eedbce78b99d7f2aaef9820921a925c1da'}
 assert all(H(sub.read('classes/'+n))==sha for n,sha in targets.items())
 assert {n for n in targets if b'armForContract' in sub.read('classes/'+n)}=={F+'JournalPhases783.class'}
 op,rp,sp=[p[k] for k in ('guardOriginalOverlay','guardRebindOverlay','subphaseOverlay')]
 assert op['candidateSHA']==rp['originalSHA']==rp['inverseSHA'] and rp['candidateSHA']==sp['originalSHA']==sp['inverseSHA']
 for v in (op,rp,sp):assert v['exactArchiveInverse'] and v['allOriginalMetadataExact'] and v['originalEntries']==6343 and not v['nativeRun']
 assert op['changedEntries']==rp['changedEntries']==[GUARD] and not op['addedEntries'] and not rp['addedEntries']
 assert sp['untouchedRawLocalRecordsExact']==6341 and set(sp['changedEntries'])=={F+'OwnerPersistence779.class',J+'PlacementJournal.class'} and set(sp['addedEntries'])=={F+'JournalPhases783.class',F+'JournalPhases783$Acc.class'}
 for label,v in [('atomic-only',rp),('atomic-unarmed-subphase',sp)]:
  log=z.read(label+'-guard.log');assert log.decode().splitlines()==['P121_STAGE780B_BRIDGE_OFF zero selected setup','P121_STAGE779B_REFUSE guard=actual-setup-plugin','P121_STAGE780B_SPLIT_CONTRACT positiveLayout=2 bridgeExact=true negative=8 noServerOrLevelStarted=true']
  assert p['setupContracts'][label]=={'adapterSHA':v['candidateSHA'],'logSHA':H(log)}
 assert z.read('atomic-only-guard.log')==z.read('atomic-unarmed-subphase-guard.log')
 assert z.read('journal-link.log')==sub.read('proof/link.log')
 assert z.read('synthetic-proof/contract.log')==sub.read('proof/contract.log')
 assert z.read('link.log')==atomic.read('out/heartbeat-link.log')
 assert p['actualLink'] and not p['nativeArmPath'] and not p['nativeRun'] and not p['nativeActivationAuthorized']
 return {'artifactSHA':H(b),'size':len(b),'members':{n:{'sha':H(z.read(n)),'bytes':len(z.read(n))} for n in z.namelist()},'metricArchiveExactReconstruction':mp,'independentClass':ip,'helper':hp,'guardExactInverse':True,'guardCPIndices':[275,277,632],'guardExactMethodAttributes':16,'stage783ActualPayloadPins':targets,'synthetic':synthetic(z),'actualSetupBothPass':True,'adapterCIInverseChain':{'base':op['originalSHA'],'guarded':op['candidateSHA'],'atomic':rp['candidateSHA'],'unarmed':sp['candidateSHA']},'adapterFullBytesIndependentlyAvailable':False,'nativeRun':False,'nativeActivationAuthorized':False}
def main():
 raw=load(repo/'recovery-r16/candidates/stage782-heartbeat-native-contrast-design/raw_splice.py','305bbd032b56f30d5193401ffdf9591a1711d739')
 rc=load(repo/'recovery-r16/evidence/stage773b-independent-raw-bytecode-proof/rawcomp.py','7c4ead185f8ece3862f809be138983919088e015')
 atom=load(repo/'recovery-r16/evidence/atomic-metric-capture-actual-independent/replay.py','d9632b693ca85aacd9044e54f4587449cc949f4d')
 print(json.dumps(audit([P(x).read_bytes() for x in sys.argv[1:]],raw,rc,atom),indent=2))
if __name__=='__main__':main()
