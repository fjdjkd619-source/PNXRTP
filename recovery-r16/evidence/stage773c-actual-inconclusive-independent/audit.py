import io,zipfile,hashlib,gzip,struct,ctypes,collections,json,re,sys,pathlib
raw=pathlib.Path(sys.argv[1]).read_bytes()
h=lambda b:hashlib.sha256(b).hexdigest()
z=zipfile.ZipFile(io.BytesIO(raw))
assert len(raw)==28670085 and h(raw)=="6edf6578eda1bd307f22d344163c119f32d393caf917dd20c619180a6fe66ab9" and len(z.namelist())==166 and z.testzip() is None
lib=ctypes.CDLL('libabsl_crc32c.so.20240722');crc=lib._ZN4absl7debian713ComputeCrc32cENS0_11string_viewE;crc.argtypes=[ctypes.c_char_p,ctypes.c_size_t];crc.restype=ctypes.c_uint32
assert crc(b'123456789',9)==0xe3069283
S=re.compile(r'^P121_STAGE771_SERVER id=([12]) nano=(-?\d+) stage=([A-Z_]+) detail=([A-Z0-9_]+) mapping=unknown$')
C=re.compile(r'^P121_STAGE771_CLIENT fixture=(R16Fixture[AB]) nano=(-?\d+) stage=([A-Z_]+) detail=([A-Z0-9_]+) mapping=unknown$')
P=re.compile(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})')
N=re.compile(r'^P121_SURVIVAL_STATE name=(R16Fixture[AB]).*?survival=(\w+) flying=(\w+) grounded=(\w+) sprint=(\w+) nearReady=(\d+) nearUsed=(\d+) atMs=(\d+) health=([\d.]+)$')
T=re.compile(r'^P121_TICK_SAMPLE .*?\btps=([\d.]+).*?\batMs=(\d+)')
L=re.compile(r'^P121_ACTUAL_LEVEL_CADENCE .*?\blevelTps=([\d.]+) atMs=(\d+)$')
coords=re.compile(r'^LOCAL_RECEIVED_COORD (-?\d+) (-?\d+) bytes=(\d+) atNanos=(\d+)$')
start=re.compile(r'^LOCAL_MOTION_PHASE_START mode=(\S+).*?startNanos=(\d+) wallMs=(\d+)$')
end=re.compile(r'^LOCAL_MOTION_PHASE_END mode=(\S+).*?endNanos=(\d+) wallMs=(\d+)$')
arms={};maps={};raws={};frames=0;totalBytes=0
for m in ['off','off-cold','on','on-cold']:
 p='pair-evidence/'+m+'/';d=json.loads(z.read(p+'result.json'));g=z.read(p+'stage743-stopped-wal.gz');w=gzip.decompress(g);meta=d['stage743WalArchive']
 assert len(g)==meta['gzipSize'] and h(g)==meta['gzipSha256']
 assert len(w)==meta['rawSize'] and h(w)==meta['rawSha256']
 n=0;i=0;acks={};worlds=set();types=collections.Counter()
 while i<len(w):
  magic,size=struct.unpack_from('!II',w,i);assert magic==0x50584a31 and size>=14
  b=w[i+8:i+8+size];c=struct.unpack_from('!I',w,i+8+size)[0];i+=12+size;n+=1
  assert crc(b,len(b))==c and b[0]==4 and int.from_bytes(b[2:10],'big',signed=True)==n
  kind=b[1];types[kind]+=1
  if kind!=4:continue
  l=int.from_bytes(b[10:14],'big',signed=True);worlds.add(b[14:14+l].decode());x,y,j=struct.unpack_from('!iii',b,14+l);dg=b[26+l:].decode();key=f'{x},{y}'
  assert len(dg)==j==64 and acks.get(key,dg)==dg
  acks[key]=dg
 assert n==d['walFrames'] and acks==d['acks'] and worlds=={'world|20261228|dimension=0'}
 assert d['state']=='CLIENT_MOTION_COMPLETE' and d['armed'] and d['serverExit']==0 and all(v==0 for v in d['clientExit'].values()) and not d['rawError'] and not d['walError'] and not d['durableError'] and d['nativeCgroupAttached']
 frames+=n;totalBytes+=len(w);maps[m]=acks;raws[m]=d['raw']
 server=z.read(p+'server.log').decode(errors='replace');project={}
 for x,y,c,dg in P.findall(server):
  key=f'{x},{y}';row=[int(c),dg];assert project.get(key,row)==row;project[key]=row
 assert project==d['raw'],(m,len(project),len(d['raw']))
 rows=[S.fullmatch(q) for q in server.splitlines() if q.startswith('P121_STAGE771_SERVER ')]
 assert all(rows)
 ss={k:[] for k in ['1','2']}
 for q in rows:
  ident,nano,stage,detail=q.groups();ss[ident].append((stage,detail))
 expect=[('HANDLE','ENTRY'),('ADMISSION','ADMITTED'),('CHAIN','EXECUTOR_ACCEPT'),('CHAIN','WORK_START'),('CHAIN','WORK_DONE'),('CHAIN','CALLBACK_CONNECTED'),('CLIENT','EXECUTOR_ACCEPT'),('CLIENT','WORK_START'),('CLIENT','WORK_DONE'),('CLIENT','CALLBACK_CONNECTED'),('LOGIN','SUCCESS_SEND')]
 # Executor accept and worker start may be concurrent. Actual sequence still exact set and complete.
 if m.startswith('on'):assert len(rows)==22 and all(collections.Counter(v)==collections.Counter(expect) for v in ss.values())
 else:assert not rows
 assert 'P121_STAGE763_PROFILE_' not in server
 motion={};markers={}
 sv=[q.groups() for q in map(N.fullmatch,server.splitlines()) if q]
 ts=[q.groups() for q in map(T.match,server.splitlines()) if q];ls=[q.groups() for q in map(L.fullmatch,server.splitlines()) if q]
 for name in ['R16FixtureA','R16FixtureB']:
  cl=z.read(p+name+'.log').decode(errors='replace')
  rowsc=[C.fullmatch(q) for q in cl.splitlines() if q.startswith('P121_STAGE771_CLIENT ')]
  assert all(rowsc)
  seq=[(q[3],q[4]) for q in rowsc];assert all(q[1]==name for q in rowsc)
  expectc=[('CONNECT','FUTURE_SUCCESS'),('SETTINGS_REQUEST','QUEUED_ORIGINAL_CALL_RETURNED'),('NETWORK_SETTINGS','RECEIVED'),('LOGIN','QUEUED_ORIGINAL_CALL_RETURNED'),('PLAY_STATUS','LOGIN_SUCCESS'),('PLAY_STATUS','PLAYER_SPAWN'),('CLIENT_FINALLY','OWN_CLOSE'),('DISCONNECT_CALLBACK','OTHER')]
  if m.startswith('on'):assert seq==expectc,(m,name,seq)
  else:assert not seq
  markers[name]=seq
  st={q[1]:(int(q[2]),int(q[3])) for q in map(start.fullmatch,cl.splitlines()) if q}
  en={q[1]:(int(q[2]),int(q[3])) for q in map(end.fullmatch,cl.splitlines()) if q}
  if m.startswith('on'):assert int(rowsc[-2][2])>max(t for t,w in en.values()) and int(rowsc[-1][2])>=int(rowsc[-2][2])
  receipts=[(int(q[1]),int(q[2]),int(q[3]),int(q[4])) for q in map(coords.fullmatch,cl.splitlines()) if q]
  assert len({(x,y) for x,y,b,t in receipts})==len(receipts)
  motion[name]={}
  for ph in d['phases'][name]:
   mode=ph['mode'];n0,w0=st[mode];n1,w1=en[mode]
   c=[q for q in receipts if n0<=q[3]<=n1]
   assert len(c)==ph['receivedLogCount']==ph['received']
   ns=sorted(q[3] for q in c);wins=[sum(w<t<=w+6_000_000_000 for t in ns) for w in range(n0,n1-6_000_000_000+1,1_000_000_000)]
   gaps=[b-a for a,b in zip([n0]+ns,ns+[n1])]
   assert len(wins)==ph['rolling6sWindows'] and sum(v<6 for v in wins)==ph['rollingBelow1'] and sum(v==0 for v in wins)==ph['rollingZero'] and max(gaps,default=0)/1e9==ph['maxReceiveGapSeconds']
   s=[q for q in sv if q[0]==name and w0<=int(q[7])<=w1]
   # Raw grouped server state used by existing driver; may differ by phase boundary only, report raw literal bounds separately.
   floor=min(int(q[5]) for q in s);used=min(int(q[6]) for q in s)
   nearHole=sum(int(q[5])<9 for q in s)
   assert len(s)==ph['samples'] and floor==ph['nearReadyMin'] and used==ph['nearUsedMin'] and sum(q[3]=='true' for q in s)==ph['groundedSamples'] and min(float(q[8]) for q in s)==ph['minHealth']
   tps=min(float(v) for v,t in ts if w0<=int(t)<=w1);ltps=min(float(v) for v,t in ls if w0<=int(t)<=w1)
   motion[name][mode]={'received':len(c),'receivedPerSecond':ph['receivedPerSecond'],'rollingBelow1':ph['rollingBelow1'],'maxGapSeconds':ph['maxReceiveGapSeconds'],'rawNearReadyMin':floor,'rawNearUsedMin':used,'rawNearMissingSamples':nearHole,'rawNativeSamples':len(s),'rawMinGlobalTPS':tps,'rawMinLevelTPS':ltps,'groundedSamples':sum(q[3]=='true' for q in s),'rawMinHealth':min(float(q[8]) for q in s),'walkedRadialBlocks':ph['radialBlocks']}
 mem=dict(q.split() for q in z.read(p+'cgroup-memory-events.txt').decode().splitlines());assert int(mem['oom'])==0 and int(mem['oom_kill'])==0
 peak=int(z.read(p+'cgroup-memory-peak.txt').decode().strip());assert 0<peak<=6442450944
 arms[m]={'cgroupMemoryPeakBytes':peak,'cgroupOOM':int(mem['oom']),'cgroupOOMKill':int(mem['oom_kill']),'WALFrames':n,'WALBytes':len(w),'ackCount':len(acks),'projectionRows':len(project),'serverMarkers':ss,'clientMarkers':markers,'startupSeconds':d['startupSeconds'],'spawnSeconds':d['spawnSeconds'],'motion':motion,'serverExit':d['serverExit'],'nativeState':d['state']}
def common(a,b,vals):
 k=set(vals[a])&set(vals[b]);diff=sorted(x for x in k if vals[a][x]!=vals[b][x]);assert not diff;return len(k)
pair={'freshRawCommon':common('off','on',raws),'freshAckCommon':common('off','on',maps),'coldRawCommon':common('off-cold','on-cold',raws),'coldAckCommon':common('off-cold','on-cold',maps)}
for m in ['off','on']:
 assert all(maps[m+'-cold'].get(k)==v for k,v in maps[m].items())
 pair[m+'OwnPriorAckRetained']=len(maps[m]);pair[m+'OwnPriorRawCommon']=common(m,m+'-cold',raws)
actual=json.loads(z.read('pair-evidence/stage773-prearm-witness.json'))
assert not actual['actualFailureWitness'] and not actual['actualSpecificFailureEvent'] and not actual['strictPass'] and not actual['issues'] and not actual['productionAcceptance']
gate=json.loads(z.read('build771/proof/rawcomp-report.json'));assert gate['validateChainExact'] and not gate['unallowed'] and gate['sameMethods']==142 and gate['allowedChangedMethods']==13
print(json.dumps({'artifactSHA':h(raw),'members':len(z.namelist()),'frames':frames,'rawWALBytes':totalBytes,'pair':pair,'arms':arms,'strictRed':True,'actualFailureReproduced':False,'mapping':'unknown','release':False},sort_keys=True))
