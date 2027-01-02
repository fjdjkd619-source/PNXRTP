import zipfile,io,json,hashlib,struct,ctypes,collections,re,gzip,sys
from pathlib import Path
C=ctypes.CDLL('libabsl_crc32c.so.20240722')._ZN4absl7debian713ComputeCrc32cENS0_11string_viewE
C.argtypes=[ctypes.c_char_p,ctypes.c_size_t];C.restype=ctypes.c_uint32
assert C(b'123456789',9)==0xe3069283 and C(b'',0)==0
sha=lambda b:hashlib.sha256(b).hexdigest()
maphash=lambda m:sha(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def wal(w):
  offs=0;seq=0;types=collections.Counter();ack={};keys={i:set() for i in range(1,5)};maxlen=collections.Counter();maxseq={}
  while offs<len(w):
    magic,size=struct.unpack_from('>II',w,offs)
    assert magic==0x50584a31 and size>=14 and offs+12+size<=len(w)
    data=w[offs+8:offs+8+size]
    expected=struct.unpack_from('>I',w,offs+8+size)[0]
    assert C(data,len(data))==expected,(seq,offs)
    ver,typ,actual=struct.unpack_from('>BBQ',data,0);seq+=1
    assert ver==4 and actual==seq
    types[typ]+=1
    f=io.BytesIO(data[10:])
    def read_str():
      n=struct.unpack('>i',f.read(4))[0];assert 0<n<=1048576
      b=f.read(n);assert len(b)==n
      return b.decode()
    world=read_str();assert world=='world|999|dimension=0'
    if typ==1:
      seed,x,z=struct.unpack('>qii',f.read(16));feature,structure=read_str(),read_str()
      ox,oy,oz,r,o=struct.unpack('>iiiiq',f.read(24))
      assert seed==999 and all('\x1f' not in a for a in (world,feature,structure)) and 0<=r<=3 and o>=0
      key=hashlib.sha256('\x1f'.join(map(str,(world,seed,x,z,feature,structure,ox,oy,oz,r,o))).encode()).digest()
    else:
      x,z=struct.unpack('>ii',f.read(8));key=(world,x,z)
    assert key not in keys[typ],(typ,actual)
    keys[typ].add(key)
    if size>maxlen[typ]:maxlen[typ]=size;maxseq[typ]=actual
    if typ==4:
      f=io.BytesIO(data[10:])
      def getn():
        n=int.from_bytes(f.read(4),'big',signed=True)
        assert n>0
        b=f.read(n);assert len(b)==n
        return b.decode()
      world=getn()
      x,z=struct.unpack('>ii',f.read(8))
      digest=getn()
      assert len(digest)==64 and all(t in '0123456789abcdef' for t in digest) and not f.read(1)
      k=f'{x},{z}';row=(world,digest)
      assert k not in ack or ack[k]==row
      ack[k]=row
    offs+=12+size
  assert offs==len(w)
  return seq,dict(types),ack,dict(maxlen),maxseq,{i:len(v) for i,v in keys.items()}
def raw(log):
  m={}
  for line in log.splitlines():
    if 'DURABLE_PREPHYSICS_PROJECTION_PASS' not in line:continue
    tokens=line.split('DURABLE_PREPHYSICS_PROJECTION_PASS ',1)[1]
    match=re.fullmatch(r'ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})', tokens.strip())
    assert match, tokens
    x,z,n,digest=match.groups(); k=f'{x},{z}';row=[int(n),digest]
    assert k not in m or m[k]==row; m[k]=row
  return m
ART_SHA='28769c1a30a08f4e00b2464571ff82961b16f487c25c484f55e5bfcd5953a3e7'
KIT_SHA='5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722'
PREFIX='saved-evidence/off/'
COUNTS=re.compile(r'Обёртки запросов: (\d+); входов в ядро: (\d+); отложено до входа: (\d+); COMPLETE\+lighting без hold: (\d+); ошибок/отмен: (\d+)')
DONE=re.compile(r'Подтверждённые записи DONE в LevelDB \(наблюдения, не уникальный итог мира\): (\d+); готовые в памяти: (\d+)')
PENDING=re.compile(r'Незавершённые собственные запросы: (\d+)/(\d+); память (\d+)%; TPS ([\d.]+)')
def class_constants(raw):
 f=io.BytesIO(raw)
 u1=lambda:struct.unpack('>B',f.read(1))[0]
 u2=lambda:struct.unpack('>H',f.read(2))[0]
 u4=lambda:struct.unpack('>I',f.read(4))[0]
 assert u4()==0xcafebabe
 minor,major=u2(),u2();assert major in (65,69)
 cnt=u2();cp=[None]*cnt;i=1
 while i<cnt:
  t=u1()
  if t==1:cp[i]=f.read(u2()).decode('utf-8','replace')
  elif t in (3,4):cp[i]=(t,u4())
  elif t in (5,6):cp[i]=(t,struct.unpack('>Q',f.read(8))[0]);i+=1
  elif t in (7,8,16,19,20):cp[i]=(t,u2())
  elif t in (9,10,11,12,17,18):cp[i]=(t,u2(),u2())
  elif t==15:cp[i]=(t,u1(),u2())
  else:raise AssertionError(t)
  i+=1
 u2();u2();u2()
 for _ in range(u2()):u2()
 def attrs(n):
  result={}
  for _ in range(n):
   k=cp[u2()];ln=u4();result[k]=f.read(ln)
  return result
 fields={}
 for _ in range(u2()):
  u2();n=cp[u2()];d=cp[u2()];a=attrs(u2())
  if 'ConstantValue' in a:fields[n]=cp[struct.unpack('>H',a['ConstantValue'])[0]]
 return fields
def audit(archive,kit):
 assert len(archive)==27562878 and sha(archive)==ART_SHA
 assert len(kit)==122477164 and sha(kit)==KIT_SHA
 with zipfile.ZipFile(io.BytesIO(kit)) as k:
  assert k.testzip() is None
  inner=k.read(next(n for n in k.namelist() if n.endswith('PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip')))
 assert sha(inner)=='2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8'
 with zipfile.ZipFile(io.BytesIO(inner)) as k:
  a=k.read('plugins/PNX-Terra-1.0.0.jar')
 assert sha(a)=='6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0'
 pins={'JournalHeapBudget':'d6f1f56c17a42551f2c23c565c342d11325301232f2f04ecf566e1a0374af925','JournalMaintenanceGate':'0afcd7d1e2ee24dc663eb4c0b16f6021cc091e27a8c5cb85762eebce7b758ced','PlacementJournal':'7556b5afdff483f70377e986d035c34cf8fd9078533f9ad56b395120dd912731'}
 with zipfile.ZipFile(io.BytesIO(a)) as ar:
  constants={}
  for n,h in pins.items():
   r=ar.read('org/powernukkitx/terra/crosschunk/journal/'+n+'.class')
   assert sha(r)==h
   constants[n]=class_constants(r)
  assert constants['JournalMaintenanceGate']['MAINTENANCE_HEAP_RESERVATION_BYTES']==(5,1111490560)
  assert constants['JournalMaintenanceGate']['MAINTENANCE_RESERVATION_BYTES']==(5,1610612736)
  assert constants['PlacementJournal']['COMPACTION_EVENT_INTERVAL']==(3,450000)
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==131
  assert not any(n.startswith('saved-evidence/off-cold/') for n in z.namelist())
  q=json.loads(z.read(PREFIX+'pregen-result.json'))
  assert q['seed']==999 and q['state']=='STARTUP_TIMEOUT' and q['error']=='RuntimeError: offline 145 minute cutoff; graceful stop required'
  assert q['serverExit']==0 and not q['pass'] and not q['armed'] and not q['spawnSeconds'] and not q['clientExit'] and q['nativeCgroupAttached']
  assert z.read(PREFIX+'driver-exit.txt')==b'1\n'
  gz=z.read(PREFIX+'stage743-stopped-wal.gz');w=gzip.decompress(gz)
  seq,types,ack,maxlen,maxseq,identities=wal(w);assert seq==q['walFrames']==q['physical']['frames']==450021
  assert sha(w)==q['physical']['sha256']==q['stage743WalArchive']['rawSha256']
  assert len(w)==q['physical']['bytes']==q['stage743WalArchive']['rawSize']==186107690
  assert sha(gz)==q['stage743WalArchive']['gzipSha256']
  assert {str(k):v for k,v in types.items()}==q['physical']['kinds']
  assert identities==types and maxlen=={1:243902,2:43,3:43,4:111} and maxseq[1]==81294
  assert {k:v[1] for k,v in ack.items()}==q['acks']==q['physical']['acks']
  assert all(a[0]=='world|999|dimension=0' for a in ack.values())
  s=z.read(PREFIX+'server.log').decode(errors='strict');m=raw(s)
  assert set(ack)==set(m) and m==q['raw'] and len(m)==1405
  assert all(int(k.split(',')[0])**2+int(k.split(',')[1])**2<=32*32 for k in m)
  l=re.sub(r'\x1b\[[0-9;]*m','',s).splitlines()
  ii=[i for i,x in enumerate(l) if '----- RTPGen' in x];ii.append(len(l));status=[]
  for i,j in zip(ii,ii[1:]):
   block='\n'.join(l[i:j]);c=COUNTS.findall(block);d=DONE.findall(block);p=PENDING.findall(block)
   assert len(c)==len(d)==len(p)==1
   status.append([l[i][:8],list(map(int,c[0]+d[0]+p[0][:2]))])
  frozen=[v for t,v in status if t>'13:44:27'];assert len(status)==578 and len(frozen)==427 and all(v==[1411,1406,5,1404,0,1405,0,2,2] for v in frozen)
  persisted=[x for x in l if 'Cross-chunk target persisted' in x]
  coords=set()
  for x in persisted:
   c=re.search(r'ChunkPos\[x=(-?\d+), z=(-?\d+)\]',x);assert c;coords.add(','.join(c.groups()))
  assert len(persisted)==len(coords)==1405 and coords==set(m)
  assert persisted[0][:8]=='13:07:06' and persisted[-1][:8]=='13:44:26'
  denials=[x for x in l if 'Process-wide journal heap admission denied' in x]
  errs=[x for x in l if '[ERROR]' in x and 'Terra population failed' in x]
  assert len(denials)==49221 and len(errs)==5056 and all('chunk (22, 20)' in x for x in errs)
  assert errs[0][:8]=='13:44:27' and errs[-1][:8]=='15:31:30'
  assert 'requested=1111490560, available=1053198667' in denials[0]
  assert not any('Canonical ordered history checkpoint published' in x or 'Automatic journal compaction is paused' in x for x in l)
  assert not any(re.search(r'P121_LOCAL_DUAL connected=[1-9]',x) for x in l)
  assert sum('Controlled generation shutdown: 2 incomplete stages rolled back' in x for x in l)==1
  assert 'at org.powernukkitx.terra.crosschunk.journal.PlacementJournal.compact(PlacementJournal.java:857)' in s
  assert 'at org.powernukkitx.terra.crosschunk.journal.PlacementJournal.ensureEventCapacity(PlacementJournal.java:1648)' in s
  inventory_raw=z.read(PREFIX+'stopped-world-inputs.json');inventory=json.loads(inventory_raw)
  assert len(inventory)==14283 and sha(inventory_raw)==q['checkpointProof']['stoppedStateSha256']
  assert any(v.get('sha256')==sha(w) and v.get('size')==len(w) for v in inventory.values())
  policy=z.read(PREFIX+'stopped-native.generation-policy')
  assert sha(policy)==q['policyBefore']==q['policyAfter']
  assert not any(n.startswith(PREFIX+'worlds/') for n in z.namelist())
  events={k:int(v) for k,v in (x.split() for x in z.read(PREFIX+'cgroup-memory-events.txt').decode().splitlines())}
  assert events['oom']==events['oom_kill']==events['oom_group_kill']==0
  peak=int(z.read(PREFIX+'cgroup-memory-peak.txt'));assert peak==2650767360
  return {'archiveBytes':len(archive),'archiveSHA':sha(archive),'zipMembers':len(z.namelist()),'walFrames':seq,'walTypes':types,'uniqueLogicalIdentities':identities,'duplicateLogicalIdentities':0,'maxPayloadBytesIncludingVersionTypeSequence':maxlen,'maxPayloadSequence':maxseq,'walBytes':len(w),'walSHA':sha(w),'ackMapSha256':maphash(ack),'rawMapSha256':maphash(m),'rawProjectedCells':sum(v[0] for v in m.values()),'uniqueDiskTargets':len(m),'requiredDiskTargets':3209,'firstPersisted':persisted[0],'lastPersisted':persisted[-1],'persistingWindowSeconds':2240,'durableTargetsPerSecondWhileProgressing':1405/2240,'actualFirstPopulationError':errs[0],'actualLastPopulationError':errs[-1],'stalledSeconds':6423,'populationErrorLines':len(errs),'admissionDenialMentions':len(denials),'actualFirstAdmission':denials[0],'statusFields':['wrappers','nativeEntries','deferredBeforeEntry','completeLighting','pluginErrorsCancels','persistedObservations','readyInMemory','pending','cap'],'statusSamples':len(status),'frozenStatusSamples':len(frozen),'lastStatus':status[-1],'stoppedInventoryEntries':len(inventory),'stoppedInventorySHA':sha(inventory_raw),'policySHA':sha(policy),'actualWorldDbBytesArchived':False,'actualLevelDBReread':False,'phaseBLaunched':False,'actualClientMetrics':False,'serverExit':q['serverExit'],'driverExit':1,'peakCgroupMemoryBytes':peak,'memoryEvents':events,'allResources':q['allResources'],'classPins':pins,'compactionInterval':450000,'fixedMaintenanceHeapReservationBytes':1111490560,'fixedMaintenanceDiskReservationBytes':1610612736,'stage703KitSHA':sha(kit),'actualSavedAreaGate':False,'productionAcceptance':False}
if __name__=='__main__':
 assert len(sys.argv)==3,'pass exact actual saved-area outer ZIP and Stage703 actual outer ZIP'
 print(json.dumps(audit(Path(sys.argv[1]).read_bytes(),Path(sys.argv[2]).read_bytes()),indent=2,sort_keys=True))
