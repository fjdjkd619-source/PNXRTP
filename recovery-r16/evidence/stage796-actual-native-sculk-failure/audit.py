import zipfile,io,json,hashlib,struct,ctypes,collections,re,gzip,sys,zlib,math
from pathlib import Path
C=ctypes.CDLL('libabsl_crc32c.so.20240722')._ZN4absl7debian713ComputeCrc32cENS0_11string_viewE
C.argtypes=[ctypes.c_char_p,ctypes.c_size_t];C.restype=ctypes.c_uint32
assert C(b'123456789',9)==0xe3069283 and C(b'',0)==0
sha=lambda b:hashlib.sha256(b).hexdigest()
maphash=lambda m:sha(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
P='saved-evidence/off/'
W='world|999|dimension=0'
class Replay:
 def __init__(self):
  self.seq=0;self.types=collections.Counter();self.ids={n:set() for n in range(1,5)};self.acks={};self.events=hashlib.sha256();self.total=0;self.mx=0;self.sculk=[]
 def event(self,data,offset=0):
  a=offset
  def read(fmt):
   nonlocal a
   r=struct.unpack_from(fmt,data,a);a+=struct.calcsize(fmt);return r
  def take(n):
   nonlocal a
   assert 0<=n<=64*1024**2 and a+n<=len(data)
   r=data[a:a+n];a+=n;return r
  def blob(maxn,empty=False):
   n,=read('>i');assert int(not empty)<=n<=maxn;return take(n)
  def string(maxn=1048576):
   return blob(maxn,True).decode('utf-8','strict')
  def count(maxn):
   n,=read('>i');assert 0<=n<=maxn;return n
  kind,seq=read('>BQ');assert kind in self.ids and seq==self.seq+1
  self.seq=seq; self.types[kind]+=1
  world=string(256);assert world==W
  if kind==1:
   seed,x,z=read('>qii'); f,s=string(),string(); ox,oy,oz,r,o=read('>iiiiq')
   assert seed==999 and f.strip() and s.strip() and all('\x1f' not in v for v in (world,f,s)) and 0<=r<=3 and o>=0
   key=hashlib.sha256('\x1f'.join(map(str,(world,seed,x,z,f,s,ox,oy,oz,r,o))).encode()).digest()
   writes=count(2_000_000)
   for _ in range(writes):
    assert take(13)[-1] in (0,1);blob(65536)
   bes=count(65536);seen=set()
   for _ in range(bes):
    pos=read('>iii');assert pos not in seen;seen.add(pos)
    name=string();assert name.strip() and len(name.encode('utf-16-le'))<=512
    nbt=blob(1048576)
    if 'sculk' in name.lower():
     self.sculk.append({'seq':seq,'anchor':[x,z],'feature':f,'structure':s,'pos':pos,'target':[pos[0]//16,pos[2]//16],'name':name,'nbtBytes':len(nbt),'nbtSHA':sha(nbt),'hasAsciiVibrationListener':b'VibrationListener' in nbt,'nbtHex':nbt.hex() if len(nbt)<=512 else None})
   physics=count(2_000_000)
   assert all(v in (0,1) for v in take(physics*13)[12::13])
   ents=count(65536);seen=set()
   for _ in range(ents):
    ident=take(16);assert ident not in seen;seen.add(ident)
    name=string();assert len(name)<=256 and re.fullmatch(r'[a-z0-9_.-]+:[a-z0-9_./-]+',name)
    pos=read('>dddff');assert all(math.isfinite(v) for v in pos) and all(-2**31<=v<=2**31-1 for v in pos[:3]);blob(1048576,True)
   assert writes+bes+physics+ents
  else:
   x,z=read('>ii');key=(x,z)
   if kind==4:
    digest=string();assert re.fullmatch('[a-f0-9]{64}',digest);k=f'{x},{z}';assert k not in self.acks;self.acks[k]=digest
  assert key not in self.ids[kind],(kind,seq);self.ids[kind].add(key)
  self.events.update(data[offset:a]);self.total+=a-offset;self.mx=max(self.mx,a-offset)
  return a
 def checkpoint(self,b):
  magic,ver,n=struct.unpack_from('>III',b);assert magic==0x50584350 and ver==2 and n+44==len(b) and hashlib.sha256(b[:-32]).digest()==b[-32:]
  d=zlib.decompressobj();raw=d.decompress(b[12:-32],2*1024**3+1);assert d.eof and not d.unused_data and not d.unconsumed_tail
  water,count=struct.unpack_from('>qi',raw);assert water==count==450021
  a=12
  for _ in range(count):a=self.event(raw,a)
  assert a==len(raw) and self.seq==count
  return {'version':ver,'watermark':water,'events':count,'bytes':len(b),'sha256':sha(b),'logicalBytes':len(raw)-12,'logicalSHA256':self.events.hexdigest(),'maximumLogicalEventBytes':self.mx}
 def wal(self,b):
  a=0;first=self.seq+1
  while a<len(b):
   magic,n=struct.unpack_from('>II',b,a);assert magic==0x50584a31 and 14<=n<=64*1024**2 and a+n+12<=len(b)
   d=b[a+8:a+8+n];assert C(d,len(d))==struct.unpack_from('>I',b,a+8+n)[0] and d[0]==4
   assert self.event(d,1)==len(d);a+=n+12
  assert a==len(b)
  return {'bytes':len(b),'sha256':sha(b),'frames':self.seq-first+1,'firstSequence':first,'lastSequence':self.seq}
def raw(log):
 m={}
 for line in log.splitlines():
  if 'DURABLE_PREPHYSICS_PROJECTION_PASS' not in line:continue
  t=line.split('DURABLE_PREPHYSICS_PROJECTION_PASS ',1)[1]
  x,z,n,d=re.fullmatch(r'ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})',t.strip()).groups();k=f'{x},{z}';r=[int(n),d]
  assert k not in m or m[k]==r;m[k]=r
 return m
def audit(b,old):
 assert len(b)==41996817 and sha(b)=='5183c9b3cae3629dec5eb23498507937deb3916ab07f3076ba234e444b005c5d'
 assert len(old)==27562878 and sha(old)=='28769c1a30a08f4e00b2464571ff82961b16f487c25c484f55e5bfcd5953a3e7'
 with zipfile.ZipFile(io.BytesIO(b)) as z,zipfile.ZipFile(io.BytesIO(old)) as zo:
  assert len(z.namelist())==len(set(z.namelist()))==143 and z.testzip() is None
  assert len(zo.namelist())==len(set(zo.namelist()))==131 and zo.testzip() is None
  assert not any(n.startswith('saved-evidence/off-cold/') for n in z.namelist())
  q=json.loads(z.read(P+'pregen-result.json'));o=json.loads(zo.read(P+'pregen-result.json'))
  assert q['seed']==999 and q['state']=='STARTUP_TIMEOUT' and q['error']=='AssertionError: native durable failure' and q['serverExit']==0 and not q['pass'] and not q['clientExit'] and not q['spawnSeconds'] and z.read(P+'driver-exit.txt')==b'1\n'
  cpz=z.read(P+'stage796-stopped-checkpoint.gz');wz=z.read(P+'stage743-stopped-wal.gz');cb=gzip.decompress(cpz);wb=gzip.decompress(wz)
  m=json.loads(z.read(P+'stage796-authority-archives.json'));assert m['marker'] is None
  for kind,rb,gb in [('checkpoint',cb,cpz),('tail',wb,wz)]:
   assert m[kind]=={'rawSize':len(rb),'rawSha256':sha(rb),'gzipSize':len(gb),'gzipSha256':sha(gb)}
  r=Replay();cp=r.checkpoint(cb);tail=r.wal(wb)
  assert cp==q['physical']['checkpoint'] and tail==q['physical']['tail']
  assert r.seq==879108==q['physical']['frames'] and r.events.hexdigest()==q['physical']['logicalSHA256'] and r.total==q['physical']['logicalBytes'] and r.mx==q['physical']['maximumLogicalEventBytes']
  assert {str(k):v for k,v in r.types.items()}==q['physical']['kinds']==q['physical']['uniqueLogicalIdentities']
  assert all(len(r.ids[k])==r.types[k] for k in r.ids)
  log=z.read(P+'server.log').decode('utf-8','strict');l=re.sub(r'\x1b\[[0-9;]*m','',log).splitlines()
  rawmap=raw(log);assert rawmap==q['raw'] and r.acks==q['acks']==q['physical']['acks'] and set(rawmap)==set(r.acks) and len(rawmap)==3143
  disk={(x,z) for x in range(-32,33) for z in range(-32,33) if x*x+z*z<=1024}; assert len(disk)==3209
  target={tuple(map(int,k.split(','))) for k in rawmap};assert target<=disk
  ro=Replay();oldtail=ro.wal(gzip.decompress(zo.read(P+'stage743-stopped-wal.gz')))
  assert oldtail['frames']==450021 and oldtail['sha256']==o['physical']['sha256']
  oldraw=raw(zo.read(P+'server.log').decode('utf-8','strict'))
  assert oldraw==o['raw'] and ro.acks==o['acks']==o['physical']['acks'] and set(oldraw)==set(ro.acks) and len(oldraw)==1405
  prior=json.loads(z.read('saved-build/796-prior-maps.json'))
  assert prior['raw']==oldraw and prior['acks']==ro.acks
  assert all(rawmap.get(k)==v for k,v in oldraw.items()) and all(r.acks.get(k)==v for k,v in ro.acks.items())
  assert maphash(oldraw)==prior['rawMapSHA256']=='63baa9ee63793161c6adb935e0cc3415067084019bded53750623781600ae9c9'
  assert maphash({k:[W,v] for k,v in ro.acks.items()})==prior['ackMapSHA256']=='1cd406f20e3635ee39fc06bcedb1d108a55df89ff1a60f9b8eff1a023bb18567'
  pol=z.read(P+'stopped-native.generation-policy');oldpol=zo.read(P+'stopped-native.generation-policy')
  assert sha(pol)==q['policyBefore']==q['policyAfter']==m['policySHA256'] and pol.splitlines()[:6]==oldpol.splitlines()[:6]
  assert pol.splitlines()[-1].decode()==sha(('immutable-base-v1\0'+q['pins']['engine/powernukkitx.jar']+'\0'+q['pins']['plugins/PNX-Terra-1.0.0.jar']).encode())
  invb=z.read(P+'stopped-world-inputs.json');inv=json.loads(invb); assert len(inv)==18344 and sha(invb)==q['checkpointProof']['stoppedStateSha256']
  for s,x in [('.wal',tail),('.wal.checkpoint',cp),('.wal.generation-policy',{'bytes':len(pol),'sha256':sha(pol)})]:
   found=[v for k,v in inv.items() if k.startswith('plugins/PNX-Terra/journal/') and k.endswith(s)];assert found==[{'kind':'file','size':x['bytes'],'sha256':x['sha256']}]
  assert not any(k.startswith('plugins/PNX-Terra/journal/') and k.endswith('.compact') for k in inv)
  matches=[(i,x) for i,x in enumerate(l) if 'P121_STAGE794_CANONICAL_ADMITTED' in x];assert len(matches)==1
  mi,ml=matches[0];assert 'events=450,021 maximum=243,901 heapBytes=82,718,528' in ml
  pubs=[(i,x) for i,x in enumerate(l) if 'Canonical ordered history checkpoint published' in x];assert len(pubs)==1 and '450,021' in pubs[0][1] and mi<pubs[0][0]
  assert not any('Process-wide journal heap admission denied' in x or 'Automatic journal compaction is paused' in x for x in l)
  err=[x for x in l if '[ERROR]' in x and 'Could not create a block entity of type SculkSensor' in x]
  rolls=[x for x in l if '[ERROR]' in x and 'Initial Lighting' in x];assert len(err)==len(rolls)==4 and all('(-1, -30)' in x for x in rolls)
  assert sum('Missing VibrationListener compound' in x for x in l)==4
  assert sum('PNXRTP failure circuit opened' in x for x in l)==1
  pers=[x for x in l if 'Cross-chunk target persisted' in x]
  assert len(pers)==3143 and {','.join(re.search(r'ChunkPos\[x=(-?\d+), z=(-?\d+)\]',x).groups()) for x in pers}==set(rawmap)
  assert pers[0][:8]=='16:25:34' and pers[-1][:8]=='18:13:20'
  events={k:int(v) for k,v in (x.split() for x in z.read(P+'cgroup-memory-events.txt').decode().splitlines())};assert events['oom']==events['oom_kill']==0
  peak=int(z.read(P+'cgroup-memory-peak.txt'));assert peak==2887090176
  return {'archiveBytes':len(b),'archiveSHA':sha(b),'zipMembers':len(z.namelist()),'checkpoint':cp,'tail':tail,'logicalEvents':r.seq,'logicalBytes':r.total,'logicalSHA':r.events.hexdigest(),'uniqueIdentities':dict(r.types),'rawMapSHA':maphash(rawmap),'ackMapSHA':maphash(r.acks),'rawCells':sum(v[0] for v in rawmap.values()),'uniqueDiskTargets':len(rawmap),'requiredDiskTargets':len(disk),'missingDiskTargets':sorted(disk-target),'priorCommonExact':len(oldraw),'priorWAL':oldtail,'priorArchiveSHA':sha(old),'policySHA':sha(pol),'inventorySHA':sha(invb),'inventoryEntries':len(inv),'compactionAdmissionContext':l[mi-1:mi+1],'compactionPublishContext':l[pubs[0][0]-1:pubs[0][0]+1],'errorLines':err,'rollbackLines':rolls,'circuitLines':[x for x in l if 'PNXRTP failure circuit opened' in x],'sculkIntents':r.sculk,'firstPersisted':pers[0],'lastPersisted':pers[-1],'persistingIntervalSeconds':6466,'targetsPerSecondDuringPersistingInterval':3143/6466,'cgroupPeakBytes':peak,'memoryEvents':events,'allResources':q['allResources'],'driverError':q['error'],'driverState':q['state'],'phaseBLaunched':False,'actualLevelDBReread':False,'actualSavedAreaGate':False,'productionAcceptance':False}
if __name__=='__main__':
 assert len(sys.argv)==3
 print(json.dumps(audit(Path(sys.argv[1]).read_bytes(),Path(sys.argv[2]).read_bytes()),indent=2,sort_keys=True))
