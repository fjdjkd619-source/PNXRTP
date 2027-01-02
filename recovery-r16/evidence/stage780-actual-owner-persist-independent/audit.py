import io,zipfile,hashlib,gzip,struct,ctypes,collections,json,re,sys,pathlib
raw=sys.stdin.buffer.read() if len(sys.argv)==1 else pathlib.Path(sys.argv[1]).read_bytes()
h=lambda b:hashlib.sha256(b).hexdigest()
z=zipfile.ZipFile(io.BytesIO(raw))
assert len(raw)==29677834 and h(raw)=="3285d3140a9501850d5e3b32c398de28403eea304a3de25704a25a534d1f6400" and len(z.namelist())==184 and z.testzip() is None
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
 assert len(rows)==22 and all(collections.Counter(v)==collections.Counter(expect) for v in ss.values())
 assert 'P121_STAGE763_PROFILE_READY ' in server
 motion={};markers={}
 sv=[q.groups() for q in map(N.fullmatch,server.splitlines()) if q]
 ts=[q.groups() for q in map(T.match,server.splitlines()) if q];ls=[q.groups() for q in map(L.fullmatch,server.splitlines()) if q]
 for name in ['R16FixtureA','R16FixtureB']:
  cl=z.read(p+name+'.log').decode(errors='replace')
  rowsc=[C.fullmatch(q) for q in cl.splitlines() if q.startswith('P121_STAGE771_CLIENT ')]
  assert all(rowsc)
  seq=[(q[3],q[4]) for q in rowsc];assert all(q[1]==name for q in rowsc)
  expectc=[('CONNECT','FUTURE_SUCCESS'),('SETTINGS_REQUEST','QUEUED_ORIGINAL_CALL_RETURNED'),('NETWORK_SETTINGS','RECEIVED'),('LOGIN','QUEUED_ORIGINAL_CALL_RETURNED'),('PLAY_STATUS','LOGIN_SUCCESS'),('PLAY_STATUS','PLAYER_SPAWN'),('CLIENT_FINALLY','OWN_CLOSE'),('DISCONNECT_CALLBACK','OTHER')]
  assert collections.Counter(seq)==collections.Counter(expectc) and seq[2:]==expectc[2:],(m,name,seq)
  markers[name]=seq
  st={q[1]:(int(q[2]),int(q[3])) for q in map(start.fullmatch,cl.splitlines()) if q}
  en={q[1]:(int(q[2]),int(q[3])) for q in map(end.fullmatch,cl.splitlines()) if q}
  assert int(rowsc[-2][2])>max(t for t,w in en.values()) and int(rowsc[-1][2])>=int(rowsc[-2][2])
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
actual=json.loads(z.read('pair-evidence/stage780-prearm-trace.json'))
assert actual['allActualPrearmSuccess'] and actual['mapping']=='unknown' and not actual['priorDisconnectAssumedFixed']
owner=json.loads(z.read('pair-evidence/stage780-owner-phase-witness.json'))
assert owner['specificDiagnosticPositive'] and not owner['strictPass'] and not owner['issues'] and not owner['productionAcceptance']
gate=json.loads(z.read('build771/proof/rawcomp-report.json'));assert gate['validateChainExact'] and not gate['unallowed'] and gate['sameMethods']==142 and gate['allowedChangedMethods']==13

# Parse owner windows independently from source log, including exact same callback.
def kv(line):
 return dict(re.findall(r'(\w+)=([^ ]+)',line))
phaseNames='heartbeat,blockLight,timeWeather,mobSpawn,blockUpdates,entities,blockEntities,tickChunks,netSync,cleanup'.split(',')
ownerArms={}
for m in ('off','off-cold','on','on-cold'):
 p='pair-evidence/'+m+'/';lines=z.read(p+'server.log').decode().splitlines();groups=[];current=None;ready=[];armed=[];refused=[];previous=None;allWindows=[]
 for num,line in enumerate(lines):
  if line.startswith('P121_TICK_SAMPLE '):
   current={'tick':kv(line),'states':{},'nears':{}};groups.append(current)
  elif line.startswith('P121_STAGE763_PROFILE_READY '):
   assert line=='P121_STAGE763_PROFILE_READY nativeLevelSHA=1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01 noCoreOverlay=true';ready.append(num)
  elif line.startswith('P121_STAGE763_PROFILE_ARM '):
   assert current and not armed and len(ready)==1
   f=kv(line);armed.append((int(f['atMs']),int(f['serverTick'])));previous=armed[-1]
  elif line.startswith('P121_STAGE763_PROFILE_REFUSE '):
   assert current and not refused;refused.append((kv(line)['guard'],int(current['tick']['atMs'])))
  elif line.startswith('P121_STAGE763_PROFILE_WINDOW '):
   assert current and 'window' not in current and not refused and previous
   f=kv(line);n,a,b,elapsed,t0,t1,count,last,rate=[int(f[k]) for k in ('n','startAtMs','endAtMs','elapsedNs','firstServerTick','endServerTick','ownerSamples','lastOwnerTickNs','rate')]
   assert n==len(allWindows)+1 and n<=80 and (a,t0)==previous and 0<t1-t0<=200 and 0<count<=t1-t0 and 1<=rate<=20 and 0<elapsed<=10**10 and abs((b-a)*10**6-elapsed)<=250000000 and 0<=last<=elapsed
   avg=list(map(int,f['avgNs'].split(',')));maxs=list(map(int,f['maxNs'].split(',')))
   assert f['phases'].split(',')==phaseNames and len(avg)==len(maxs)==10 and all(0<=x<=y<=elapsed for x,y in zip(avg,maxs)) and sum(avg)*count<=elapsed
   w=(n,a,b,elapsed,t0,t1,count,last,rate,avg,maxs);current['window']=w;allWindows.append(w);previous=(b,t1)
  elif current and line.startswith('P121_ACTUAL_LEVEL_CADENCE '):
   assert 'cadence' not in current;current['cadence']=kv(line)
  elif current and line.startswith('P121_SURVIVAL_STATE '):
   f=kv(line);assert f['name'] not in current['states'];current['states'][f['name']]=f;current['last']=f['name']
  elif current and line.startswith('P121_NEAR_SAMPLE '):
   assert 'last' in current;current['nears'][current.pop('last')]=line
 assert len(ready)==len(armed)==1
 windows={}
 for n in ('R16FixtureA','R16FixtureB'):
  cl=z.read(p+n+'.log').decode().splitlines()
  st={q[1]:int(q[3]) for q in map(start.fullmatch,cl) if q};en={q[1]:int(q[3]) for q in map(end.fullmatch,cl) if q}
  windows[n]={mode:(st[mode],en[mode]) for mode in st}
 shared={mode:(max(v[mode][0] for v in windows.values())+100,min(v[mode][1] for v in windows.values())-100) for mode in windows['R16FixtureA']}
 if refused:assert refused[0][0]=='owner-or-player-ended' and refused[0][1]>=max(v[1] for v in shared.values())
 selected=collections.defaultdict(list);declines=0
 for g in groups:
  if 'window' not in g:continue
  n,a,b,elapsed,t0,t1,count,last,rate,avg,maxs=g['window'];tick=g['tick'];states=g['states'];near=g['nears']
  if 'cadence' not in g or set(states)!={'R16FixtureA','R16FixtureB'} or set(near)!=set(states):declines+=1;continue
  c=g['cadence'];assert int(c['serverTick'])==t1 and int(c['rate'])==rate and c['auto']=='true' and c['threaded']=='false' and c['base']=='1' and c['limit']=='20' and tick['compute']=='2'
  assert abs(float(c['lastMs'])*1e6-last)<=501
  assert all(x['survival']=='true' and x['flying']=='false' for x in states.values())
  ts=[int(tick['atMs']),b,int(c['atMs'])]+[int(x['atMs']) for x in states.values()]
  # Independently validate matching physical near rows, including rounded center and counts.
  ok=True
  for name,x in states.items():
   r=kv(near[name]);nx,nz=map(int,r['center'].split(','))
   import math
   if (nx,nz)!=(math.floor(float(x['x'])/16),math.floor(float(x['z'])/16)) or int(r['ready'])!=int(x['nearReady']) or int(r['sent'])!=int(x['nearUsed']):ok=False
  if not ok:declines+=1;continue
  for mode,(lo,hi) in shared.items():
   if lo<=a<=b<=hi and lo<=min(ts)<=max(ts)<=hi and max(ts)-min(ts)<=200 and all((x['sprint']=='true')==(mode=='survival-sprint') for x in states.values()):
    row=(count,last,avg,maxs,rate,min(int(x['nearReady']) for x in states.values()),float(c['levelTps']),all(x['grounded']=='true' for x in states.values()),max(ts)-min(ts))
    selected[mode].append(row)
    if last>=50000000 or max(maxs)>=50000000:selected['slow'].append(row)
 def aggregate(rows):
  weighted=[sum(r[0]*r[2][i] for r in rows) for i in range(10)]
  return {'windows':len(rows),'ownerSamples':sum(r[0] for r in rows),'phaseTotalLowerBoundNs':dict(zip(phaseNames,weighted)),'phaseMaxNs':dict(zip(phaseNames,[max(r[3][i] for r in rows) for i in range(10)])),'phaseAverageSharePct':dict(zip(phaseNames,[100*v/sum(weighted) for v in weighted])),'rateGt1':sum(r[4]>1 for r in rows),'actualNearMissing':sum(r[5]<9 for r in rows),'levelLt18':sum(r[6]<18 for r in rows),'bothGrounded':sum(r[7] for r in rows),'lastOwnerAtLeast50ms':sum(r[1]>=50000000 for r in rows),'anyPhaseMaxAtLeast50ms':sum(max(r[3])>=50000000 for r in rows),'maxSampleSpanMs':max(r[8] for r in rows)}
 vals={k:aggregate(v) for k,v in selected.items()}
 expect=owner['arms'][m]
 assert all(vals[k]==expect['sharedWindowsByMode'][k] for k in shared),(m,vals,expect['sharedWindowsByMode'])
 assert vals['slow']==expect['slowOwnerWindows']
 ownerArms[m]={'readyCount':len(ready),'arm':armed[0],'refused':refused,'allWindows':len(allWindows),'declines':declines,'sharedWindows':shared,'aggregates':vals}


# Independent raw persistence rows: exact guard chronology and predeclared owner window enclosure.
PERSIST=re.compile(r'^P121_STAGE779_PERSIST id=(\d+) startAtMs=(\d+) endAtMs=(\d+) elapsedNs=(\d+) phaseNs=(\d+(?:,\d+){8}) terminal=(\d+) coordinatorReturn=(\d+) originalReturned=(true|false) valid=(true|false)$')
GREADY=re.compile(r'^P121_STAGE779B_READY atMs=(\d+) serverTick=(\d+) exact775b=true levelOwner=true$')
GARM=re.compile(r'^P121_STAGE779B_ARM atMs=(\d+) serverTick=(\d+) sameLevel=true sameOwner=true actualProfiler=true$')
PMAIN=re.compile(r'.*\[main\].*Cross-chunk target persisted chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]$')
PHASES='outerPre,preflight,save,entity,blockEntity,physics,ack,coordinatorTail,outerPost'.split(',')
persist=json.loads(z.read('pair-evidence/stage780-owner-persist-witness.json'))
assert not persist['specificDiagnosticPositive'] and not persist['strictPass'] and not persist['productionAcceptance']
assert persist['issues']==['on-cold: AssertionError: actual guard READY/ARM and persistence rows required']
persistence={}
for m in ('off','off-cold','on','on-cold'):
 p='pair-evidence/'+m+'/';lines=[re.sub(r'\x1b\[[0-9;]*m','',x) for x in z.read(p+'server.log').decode().splitlines()]
 marker=[(i,l) for i,l in enumerate(lines,1) if l.startswith('P121_STAGE779B_')]
 limit=[l for l in lines if l.startswith('P121_STAGE779_LIMIT')]
 rows=[];prevEnd=0
 for i,l in enumerate(lines,1):
  if not l.startswith('P121_STAGE779_PERSIST '):continue
  q=PERSIST.fullmatch(l);assert q
  ident,a,b,elapsed=map(int,q.groups()[:4]);ns=list(map(int,q[5].split(',')));term,ret=map(int,q.groups()[5:7])
  assert ident==len(rows)+1 and ident<=512 and 0<a<=b and a>=prevEnd and sum(ns)==elapsed and elapsed>0 and term==8 and ret==2 and q[8]==q[9]=='true'
  prevEnd=b;rows.append({'line':i,'id':ident,'startAtMs':a,'endAtMs':b,'elapsedNs':elapsed,'phaseNs':ns,'terminal':term,'return':ret,'returned':True,'valid':True,'wallDriftNs':abs((b-a)*10**6-elapsed)})
 o=owner['arms'][m];ownerRows=o['profileRows'];armLine=o['arm'][0]['line'];result=persist['arms'][m]
 assert not limit
 if not m.startswith('on'):
  assert not marker and not rows and result['offZero']
  persistence[m]={'zeroObservation':True};continue
 if m=='on-cold':
  # First scheduled-persist operation is after native profile ARM; exact late guard refused once.
  prep=next((i,l) for i,l in enumerate(lines,1) if 'Cross-chunk target prepared' in l)
  first=next((i,l) for i,l in enumerate(lines,1) if PMAIN.fullmatch(l))
  assert len(marker)==1 and marker[0][1]=='P121_STAGE779B_REFUSE guard=late-prearm' and not rows and armLine<prep[0]<marker[0][0]<first[0]
  persistence[m]={'refused':'late-prearm','markerLine':marker[0][0],'nativeProfileArmLine':armLine,'firstPreparedLine':prep[0],'firstPersistedLine':first[0],'rows':0,'rawBracket':lines[prep[0]-1:first[0]],'reason':'no eligible scheduled persistence callback before native profile/motion; original guard refused exactly at first one, no relaxation'}
  continue
 assert len(marker)==2 and GREADY.fullmatch(marker[0][1]) and GARM.fullmatch(marker[1][1]) and len(rows)==151 and rows==result['allRows']
 gr=GREADY.fullmatch(marker[0][1]);ga=GARM.fullmatch(marker[1][1]);old=o['arm'][0]
 assert marker[0][0]<armLine<marker[1][0]<rows[0]['line'] and int(gr[1])<=old['atMs']<=int(ga[1])<=rows[0]['startAtMs'] and int(gr[2])<=old['serverTick']<=int(ga[2])
 assert int(gr[1])<min(lo for lo,hi in o['sharedWindows'].values())
 # Map each selected row independently to a full native heartbeat window; no use of logged selection result.
 allChosen=[];exclusions={};perMode={}
 for mode in ('survival-walk','survival-sprint'):
  wins=[w for w in ownerRows if w['sharedPhase']==mode][:32];assert len(wins)>=8
  lower=sum(w['avgNs']['heartbeat']*w['ownerSamples'] for w in wins);upper=lower+sum(w['ownerSamples']-1 for w in wins)
  chosen=[];per=[]
  for w in wins:
   n=w['n'];prev=armLine if n==1 else ownerRows[n-2]['line'];here=[]
   for r in rows:
    a,b=r['startAtMs'],r['endAtMs'];lo,hi=w['startAtMs'],w['endAtMs']
    if b<lo or a>hi:continue
    if not lo+2<a<=b<hi-2:
     exclusions.setdefault(r['id'],set()).add('boundary-or-margin');continue
    assert prev<r['line']<w['line'] and r['wallDriftNs']<=2000000
    assert r['id'] not in allChosen
    here.append(r);chosen.append(r);allChosen.append(r['id'])
   nativeLower=w['avgNs']['heartbeat']*w['ownerSamples'];nativeUpper=nativeLower+w['ownerSamples']-1;used=sum(x['elapsedNs'] for x in here)
   assert used<=nativeUpper
   per.append({'window':n,'rows':[x['id'] for x in here],'ackRows':len(here),'heartbeatLowerNs':nativeLower,'heartbeatUpperNs':nativeUpper,'wrapperElapsedNs':used,'actualNear':w['physicalNear'],'globalTPS':w['globalTPS'],'levelTPS':w['levelTPS']})
  assert len(chosen)>=3 and sum(bool(x['rows']) for x in per)>=2
  total=sum(x['elapsedNs'] for x in chosen)
  q={'selectedWindows':[w['n'] for w in wins],'selectedWindowCount':len(wins),'allSharedOwnerWindows':sum(w['sharedPhase']==mode for w in ownerRows),'perWindow':per,'completeACKCount':len(chosen),'earlyCount':0,'wrapperElapsedNs':total,'heartbeatLowerNs':lower,'heartbeatUpperNs':upper,'wrapperShareLowerPct':100*total/upper,'ackPhaseSumNs':dict(zip(PHASES,[sum(x['phaseNs'][i] for x in chosen) for i in range(9)])),'ackPhaseMaxNs':dict(zip(PHASES,[max(x['phaseNs'][i] for x in chosen) for i in range(9)]))}
  assert q==result['byMode'][mode]
  perMode[mode]=q
 assert len(allChosen)==138 and sorted(allChosen)==result['selectedRows']
 for r in rows:
  ident=r['id']
  if ident not in allChosen and ident not in exclusions:exclusions[ident]={'outside-selected-shared-windows'}
 exc={str(i):sorted(v) for i,v in exclusions.items() if i not in allChosen}
 assert exc==result['excludedReasons'] and not result['ambiguousRows']
 # Actual synchronous INFO completion co-occurrence between previous trace row/arm and each wrapper record.
 prev=marker[1][0];ordinalPersist=[]
 for r in rows:
  done=[(i,l) for i,l in enumerate(lines[prev:r['line']-1],prev+1) if PMAIN.fullmatch(l)]
  ordinalPersist.append(len(done));prev=r['line']
 persistence[m]={'ready':marker[0],'nativeArm':old,'arm':marker[1],'totalRows':len(rows),'allRows':rows,'selectedRows':sorted(allChosen),'excludedReasons':exc,'byMode':perMode,'ordinalMainPersistCompletions':dict(collections.Counter(ordinalPersist)),'specificFreshPositive':True,'pairDiagnosticPositive':False}
strict=json.loads(z.read('pair-evidence/paired-stage780-strict.json'))
assert strict['allNativeDurableClean'] and not strict['issues'] and not strict['rawDifferences'] and not strict['ackDifferences'] and len(strict['motionIssues'])>0

print(json.dumps({'persistence':persistence,'strictIssues':strict['motionIssues'],'ownerWindows':ownerArms,'artifactSHA':h(raw),'members':len(z.namelist()),'frames':frames,'rawWALBytes':totalBytes,'pair':pair,'arms':arms,'strictRed':True,'allActualPrearmSuccess':True,'actualFailureReproduced':False,'mapping':'unknown','release':False},sort_keys=True))
