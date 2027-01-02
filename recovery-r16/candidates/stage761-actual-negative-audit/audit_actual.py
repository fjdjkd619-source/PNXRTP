#!/usr/bin/env python3
# Read-only in-memory independent artifact replay. libabsl implementation verified by standard vector.
import sys,io,zipfile,hashlib,json,re,collections,struct,gzip,ctypes
D=open(sys.argv[1],'rb').read() if len(sys.argv)==2 else sys.stdin.buffer.read();z=zipfile.ZipFile(io.BytesIO(D));sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(D)=='5098c863c944d44d88495df8a06b4370eae3ea700ef1ec5a8dda61250f1ed5a2' and z.testzip() is None
lib=ctypes.CDLL('/lib/x86_64-linux-gnu/libabsl_crc32c.so.20240722');crc=lib._ZN4absl7debian713ComputeCrc32cENS0_11string_viewE;crc.argtypes=[ctypes.c_char_p,ctypes.c_size_t];crc.restype=ctypes.c_uint32
assert crc(b'123456789',9)==0xe3069283 and crc(b'',0)==0
arms={};res={};phys={}
for a in ('off','off-cold','on','on-cold'):
 p='pair-evidence/'+a+'/'
 log=z.read(p+'server.log').decode(errors='replace');log=re.sub(r'\x1b\[[0-9;]*m','',log);lines=log.splitlines()
 d=json.loads(z.read(p+'result.json'));res[a]=d
 c=z.read(p+'stage743-stopped-wal.gz');b=gzip.decompress(c);m=d['stage743WalArchive']
 assert sha(c)==m['gzipSha256'] and sha(b)==m['rawSha256'] and len(c)==m['gzipSize'] and len(b)==m['rawSize']
 i=0;n=0;counts=collections.Counter();ack={};worlds=set()
 while i<len(b):
  magic,size=struct.unpack_from('!II',b,i);assert magic==0x50584a31 and size>=14 and i+size+12<=len(b)
  data=b[i+8:i+8+size];tail=struct.unpack_from('!I',b,i+size+8)[0];assert crc(data,len(data))==tail
  version,kind,seq=struct.unpack_from('!BBq',data);n+=1
  assert version==4 and seq==n and kind in (1,2,3,4)
  counts[kind]+=1;i+=size+12
  if kind!=4:continue
  wlen=struct.unpack_from('!i',data,10)[0];assert 0<=wlen<=len(data)-26
  world=data[14:14+wlen].decode();worlds.add(world)
  x,y,nln=struct.unpack_from('!iii',data,14+wlen);dg=data[26+wlen:].decode();key=f'{x},{y}'
  assert nln==64 and re.fullmatch('[a-f0-9]{64}',dg) and (key not in ack or dg==ack[key])
  ack[key]=dg
 assert i==len(b) and n==d['walFrames'] and ack==d['acks'] and worlds=={'world|20261228|dimension=0'}
 phys[a]={'rawBytes':len(b),'rawSHA':sha(b),'gzipSHA':sha(c),'frames':n,'counts':dict(counts),'ackCount':len(ack),'ackDigest':sha(json.dumps(ack,sort_keys=True,separators=(',',':')).encode())}
 # result raw contains independently extracted LevelDB hashes; do not pretend DB bytes here, snapshot only.
 assert set(d['raw'])<=set(ack)
 # All diagnostic lines exactly counted, from full raw server log.
 events=[l for l in lines if l.startswith('P121_STAGE760_EVENT ')]
 assert len(events)==sum('P121_STAGE760_EVENT' in l for l in lines)
 rows=[dict(v.split('=',1) for v in x.split()[1:]) for x in events]
 owners=collections.Counter(q['phase'] for q in rows);pools=collections.Counter(q['eventPool'] for q in rows);actions=collections.Counter(q['result'] for q in rows)
 windows={}
 for m in ['survival-walk','survival-sprint']:
  ints=[]
  for name in ['R16FixtureA','R16FixtureB']:
   cl=z.read(p+name+'.log').decode()
   st=re.findall(r'^LOCAL_MOTION_PHASE_START mode='+m+r'.*?startNanos=(\d+) wallMs=(\d+)$',cl,re.M)
   en=re.findall(r'^LOCAL_MOTION_PHASE_END mode='+m+r'.*?endNanos=(\d+) wallMs=(\d+)$',cl,re.M)
   assert len(st)==len(en)==1
   s,ws=map(int,st[0]);e,we=map(int,en[0]);assert e>s and we>ws and abs((e-s)/1e6-(we-ws))<=100
   ints.append((ws,we))
  windows[m]=[max(x[0] for x in ints)+10,min(x[1] for x in ints)-10]
  assert windows[m][1]>windows[m][0]
 assert all(not any(s<=int(q['wallMs'])<=e for s,e in windows.values()) for q in rows)
 def metric(f):
  return {k:f[k] for k in ['mode','receivedPerSecond','rollingBelow1','rollingZero','maxReceiveGapSeconds','radialBlocks','samples','groundedSamples','nearReadyMin','nearUsedMin','minHealth'] }|{'minTPS':f['resources']['minGlobalTPS'],'minLevelTPS':f['resources']['minLevelTPS'],'maxIntervalMs':f['resources']['maxIntervalMs']}
 near=collections.Counter(); states=collections.Counter()
 for j,l in enumerate(lines):
  sm=re.search(r'^P121_SURVIVAL_STATE .*?atMs=(\d+)',l)
  if not sm or not any(s<=int(sm[1])<=e for s,e in windows.values()):continue
  nearline=next((x for x in lines[max(0,j-3):j+4] if x.startswith('P121_NEAR_SAMPLE ')),None)
  # survival line count and native near metrics independently via logged row
  q=re.search(r'nearReady=(\d+) nearUsed=(\d+)',l);assert q
  near[(int(q[1]),int(q[2]))]+=1
  if nearline:
   for q in re.findall(r'(-?\d+),(-?\d+):(\w+)',nearline.split('holes=')[-1]):states[q[2]]+=1
 arms[a]={'resultState':d['state'],'armedDriver':d['armed'],'exits':[d['serverExit'],*d['clientExit'].values()],'durableError':d['durableError'],'serverLogSHA':sha(z.read(p+'server.log')),'serverLogLines':len(lines),'diagnosticOwners':dict(owners),'diagnosticPools':dict(pools),'diagnosticActions':dict(actions),'diagnosticMarkerArmed':dict(collections.Counter(q['motionMarkerArmed'] for q in rows)),'eventTimes':[min(int(q['wallMs']) for q in rows),max(int(q['wallMs']) for q in rows)] if rows else [],'firstMotionWindows':windows,'nearCounts':{str(k):v for k,v in sorted(near.items())},'nearStateCountsLooseAdjacentMatch':dict(states),'totalWaiting':sum('Cross-chunk apply waiting' in x for x in lines),'totalReady':sum('Cross-chunk apply ready' in x for x in lines),'anchorDurable':sum('Anchor population durably completed' in x for x in lines),'rawCount':len(d['raw']),'startup':d['startupSeconds'],'spawn':d['spawnSeconds'],'metrics':{name:[metric(f) for f in fs] for name,fs in d['phases'].items()},'memoryEvents':z.read(p+'cgroup-memory-events.txt').decode(),'memoryPeak':int(z.read(p+'cgroup-memory-peak.txt'))}
def compare(a,b):
 x,y=res[a],res[b];ar=x['raw'].keys()&y['raw'].keys();ak=x['acks'].keys()&y['acks'].keys()
 return {'rawCommon':len(ar),'ackCommon':len(ak),'rawAckCommon':len(ar&ak),'rawDiff':[k for k in sorted(ar) if x['raw'][k]!=y['raw'][k]],'ackDiff':[k for k in sorted(ak) if x['acks'][k]!=y['acks'][k]],'oldAckCount':len(x['acks']),'oldAckMissing':len(x['acks'].keys()-y['acks'].keys())}
out={'artifact':{'bytes':len(D),'sha':sha(D),'entries':len(z.infolist())},'physicalWAL':phys,'arms':arms,'compare':{a+'__'+b:compare(a,b) for a,b in [('off','on'),('off-cold','on-cold'),('off','off-cold'),('on','on-cold')]},'strict':{k:v for k,v in json.loads(z.read('pair-evidence/paired-stage761-strict.json')).items() if k in ['issues','motionIssues','allNativeDurableClean','rawAckCommon','rawCommon','ackCommon','rawDifferences','ackDifferences','productionAcceptance','routeStartComparable']}}
audit=out
for a in audit['arms']: del audit['arms'][a]['nearStateCountsLooseAdjacentMatch']
import sys,io,zipfile,json,re,collections
out={}
for a in ('off','off-cold','on','on-cold'):
 p='pair-evidence/'+a+'/'
 log=re.sub(r'\x1b\[[0-9;]*m','',z.read(p+'server.log').decode(errors='replace'));lines=log.splitlines();d=json.loads(z.read(p+'result.json'))
 raw={}
 for x,y,n,h in re.findall(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})',log):
  c=f'{x},{y}';row=[int(n),h];assert c not in raw or raw[c]==row;raw[c]=row
 assert raw==d['raw']
 t0=min(f['wallStartMs'] for fs in d['phases'].values() for f in fs);t1=max(f['wallEndMs'] for fs in d['phases'].values() for f in fs)
 nrows=0;states=collections.Counter();wait5=0;r11=0;totalholes=0;boundrows=0;survrows=0
 lastmode=None;waits=collections.Counter();pops=0
 for i,l in enumerate(lines):
  sm=re.search(r'^P121_SURVIVAL_STATE .*?nearReady=(\d+) nearUsed=(\d+) atMs=(\d+)',l)
  if not sm:continue
  t=int(sm[3])
  if not t0<=t<=t1:continue
  # Scope exact player label and wall time only; loose full movement union not shared.
  survrows+=1
  if int(sm[1])==9 and int(sm[2])==9:continue
  near=None
  for x in lines[i+1:]:
   if x.startswith('P121_SURVIVAL_STATE '):break
   if x.startswith('P121_NEAR_SAMPLE '):
    if near is not None: raise AssertionError('duplicate')
    near=x;break
  assert near is not None
  m=re.fullmatch(r'P121_NEAR_SAMPLE center=(-?\d+),(-?\d+) ready=(\d+) sent=(\d+) demand=(\d+) holes=\[(.*)\]',near);assert m and m.groups()[2:4]==sm.groups()[0:2]
  nrows+=1
  for part in m[6].split(', '):
   if not part:continue
   q=re.fullmatch(r'(-?\d+),(-?\d+):(\w+)/(.*)',part);assert q,part
   states[q[3]]+=1;totalholes+=1
   if q[4].startswith('r11/'):r11+=1
   if '/wait' in q[4] and re.search(r'/wait-?\d+,-?\d+@5/8/',q[4]):wait5+=1
 out[a]={'rawLogProjectionRows':len(raw),'rawMatchesResult':True,'motionUnionSurvivalRows':survrows,'motionUnionNearMissingRows':nrows,'motionUnionHoleStates':dict(states),'holeRows':totalholes,'rootRole11':r11,'firstWaitNative5Required8':wait5}
audit['projectionAndMotionHoleRows']=out
print(json.dumps(audit,indent=2,sort_keys=True))
