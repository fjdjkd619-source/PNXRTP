#!/usr/bin/env python3
"""Independent Stage737 retained ZIP evidence reader (cloud fixtures only).
Build crc_hw.c with gcc -O3 -shared -fPIC -msse4.2 -o crc_hw.so crc_hw.c.
Usage: audit.py seed999.zip seed20261228.zip crc_hw.so OUTPUT.json.
No game/server execution; actual raw WAL CRC32C replay uses independent SSE4.2."""
import collections,ctypes,gzip,hashlib,io,json,pathlib,re,struct,sys,zipfile
NAMES=('R16FixtureA','R16FixtureB')
SEEDS={999:(18436670281,'c821a2ae8602d14c512bcafc26fbdb7aa4b813e6758d2f3712fb865bcd9e1aa8',31031123),
       20261228:(18435783968,'9c48a29edff96933ab885e28ae6c0f314278b4e47f9df2820eb56745093b3306',23343655)}
def req(b,m):
 if not b:raise AssertionError(m)
def h(x):return hashlib.sha256(x).hexdigest()
def canon(x):return h(json.dumps(x,sort_keys=True,separators=(',',':')).encode())
def fields(line):
 # Original logger emits one atomic stdout line. NEAR includes a native holes
 # list with comma-space separators so retain the suffix verbatim.
 p=line.split(' ',2);kind=p[1];s=p[2]
 if kind=='NEAR':
  left,sep,holes=s.partition(' holes=');req(bool(sep),'near holes absent');items=left.split()+['holes='+holes]
 else:items=s.split()
 out=dict(x.split('=',1) for x in items);req(len(out)==len(items),'duplicate field')
 for k,v in out.copy().items():
  if re.fullmatch(r'-?\d+',v) and k not in ('key','digest','sid'):out[k]=int(v)
  elif v in ('true','false'):out[k]=v=='true'
 return kind,out
def markers(text):
 d=collections.defaultdict(list)
 for l in text.splitlines():
  if l.startswith('P121_STAGE737 '):
   k,v=fields(l);d[k].append(v)
 return d
def fk(x):return tuple(x[k] for k in ('name','sid','frame'))
def pk(x):return tuple(x[k] for k in ('name','key','dim','x','z','sections','bytes'))
def unique(rows,key):
 d={}
 for r in rows:
  k=key(r);req(k not in d,'duplicate native identity');d[k]=r
 return d
def wal(z,p,d,crc):
 gz=z.read(p+'stage737-stopped-wal.gz');P=d['stage737WalArchive']
 req(h(gz)==P['gzipSha256'] and len(gz)==P['gzipSize'],'exact compressed WAL')
 raw=hashlib.sha256();n=0;seq=0;acks={};kinds=collections.Counter()
 with gzip.GzipFile(fileobj=io.BytesIO(gz)) as f:
  def take(nbytes):
   nonlocal n
   b=f.read(nbytes);raw.update(b);n+=len(b);req(n<=134217728,'bounded WAL');return b
  while hd:=take(8):
   req(len(hd)==8,'partial header')
   magic,sz=struct.unpack('!II',hd);req(magic==0x50584a31 and 14<=sz<=134217720,'frame header')
   b=take(sz);k=take(4);req(len(b)==sz and len(k)==4,'truncated frame')
   req(crc(b,len(b))==int.from_bytes(k,'big'),'independent hardware CRC mismatch')
   seq+=1;req(b[0]==4 and int.from_bytes(b[2:10],'big',signed=True)==seq,'WAL version/order')
   kind=b[1];kinds[kind]+=1
   if kind!=4:continue
   wlen=int.from_bytes(b[10:14],'big',signed=True);req(0<=wlen<=len(b)-26,'ACK worldlen')
   x,j,ln=struct.unpack_from('!iii',b,14+wlen);strdata=b[26+wlen:].decode('ascii')
   req(ln==len(strdata)==64 and re.fullmatch('[a-f0-9]{64}',strdata),'ACK digest')
   coord=f'{x},{j}';req(coord not in acks or acks[coord]==strdata,'conflicting ACK');acks[coord]=strdata
 req(n==P['rawSize'] and raw.hexdigest()==P['rawSha256'],'exact decompressed WAL SHA/length')
 req(seq==d['walFrames'] and acks==d['acks'] and acks,'independent ACK/frame map')
 return {'rawSha256':raw.hexdigest(),'gzipSha256':h(gz),'rawBytes':n,'frames':seq,'frameKinds':dict(kinds),'acks':len(acks),'canonicalAckMapSha256':canon(acks)},acks
def phase_rows(log):
 starts={m:(int(n),int(w)) for m,n,w in re.findall(r'^LOCAL_MOTION_PHASE_START mode=(\S+).*?startNanos=(\d+) wallMs=(\d+)$',log,re.M)}
 ends={m:(int(n),int(w)) for m,n,w in re.findall(r'^LOCAL_MOTION_PHASE_END mode=(\S+).*?endNanos=(\d+) wallMs=(\d+)$',log,re.M)}
 first={(int(x),int(z)):(int(n),int(b)) for x,z,b,n in re.findall(r'^LOCAL_RECEIVED_COORD (-?\d+) (-?\d+) bytes=(\d+) atNanos=(\d+)$',log,re.M)}
 return starts,ends,first
def audit_arm(z,p,r,d,crc):
 s=markers(z.read(p+'server.log').decode(errors='replace'));clientlogs={n:z.read(p+n+'.log').decode(errors='replace') for n in NAMES}
 clients={n:markers(l) for n,l in clientlogs.items()};cor=r['correlation']
 F=unique(s['FRAME'],fk);T=unique(s['SUBMIT'],fk)
 req(set(F)==set(T),'not all sampled exact native B submitted')
 for k,f in F.items():
  t=T[k];req(all(f[n]==t[n] for n in ('bucket','digest','bytes')) and t['at']-f['at']==t['frameToSubmitNanos'],'B/T identity/duration')
 for k,native in (('frames',s['FRAME']),('submissions',s['SUBMIT']),('members',s['MEMBER'])):
  req(cor[k]==native,k+' differs from actual stdout')
 dec=[row for n in NAMES for row in clients[n]['DECODE']];req(cor['clientDecodes']==dec,'C exact stdout')
 M=collections.defaultdict(list);C=collections.defaultdict(list)
 for m in s['MEMBER']:M[pk(m)].append(m)
 for c in dec:C[pk(c)].append(c)
 matched=[];ambiguous=[];unmatched=[]
 for k,ms in M.items():
  cs=C[k]
  if len(ms)!=1 or len(cs)>1:
   ambiguous.append({'packet':list(k),'memberFrames':[{'frame':m['frame'],'bWallMs':F[fk(m)]['wallMs'],'tWallMs':T[fk(m)]['wallMs']} for m in ms],
                     'decodedInstances':[{'seq':c['seq'],'wallMs':c['wallMs'],'clientNanos':c['at']} for c in cs]});continue
  if len(cs)!=1:
   m=ms[0];b=F[fk(m)];t=T[fk(m)];name=m['name'];arm=clients[name]['CLIENT_ARM'][0];_,_,first=phase_rows(clientlogs[name]);fr=first.get((m['x'],m['z']))
   unmatched.append({'member':m,'bWallMs':b['wallMs'],'tWallMs':t['wallMs'],'clientArm':arm,'firstCoordinateDecode':None if fr is None else {'clientNanos':fr[0],'bytes':fr[1]},
                    'preClientArmCoordinateObserved':bool(fr and fr[0]<arm['at'] and t['wallMs']<arm['wallMs'])});continue
  m=ms[0];cc=cs[0];matched.append({'member':m,'frame':F[fk(m)],'submission':T[fk(m)],'decode':cc})
 req(matched==cor['matches'],'independent exact B/T/C match list differs')
 req(len(ambiguous)==len(cor['ambiguous']) and len(unmatched)==len(cor['unmatched']),'ambiguous/unmatched count differs')
 # Independently reproduce unique first-receipt gap calculation and near masks.
 counts=collections.Counter();phase={}
 near=unique(s['NEAR'],lambda q:(q['name'],q['atMs'],q['center']))
 for name,l in clientlogs.items():
  starts,ends,first=phase_rows(l);phase[name]={}
  for mode,a in starts.items():
   if mode not in ends:continue
   end=ends[mode];P=r['phase'][name][mode]
   got=sorted(n for n,_ in first.values() if a[0]<=n<=end[0]);gaps=[(x,y) for x,y in zip([a[0]]+got,got+[end[0]]) if y-x>=3_000_000_000]
   req(len(gaps)==len(P['gapsOverOrEqual3s']) and len(got)==P['clientUniqueFirstReceipts'],'actual first-receipt gaps differ')
   pc=collections.Counter();ages=[]
   for (x,y),G in zip(gaps,P['gapsOverOrEqual3s']):
    req((x,y)==(G['clientStartNanos'],G['clientEndNanos']),'exact gap times')
    for s0 in G['ownerSamples']:
     q=near[(name,s0['atMs'],s0['center'])];req(q['holes']==s0['nativeHoleDiagnostic'],'near raw diagnostic differs')
     cx,cz=map(int,q['center'].split(','));at=a[0]+(q['atMs']-a[1])*1_000_000
     seen=set()
     for cat,cells in s0['cells'].items():
      for cell in cells:
       pos=cell['x'],cell['z'];dx=pos[0]-cx;dz=pos[1]-cz
       req(pos not in seen and abs(dx)<=1 and abs(dz)<=1,'near coords')
       seen.add(pos);bit=1<<((dx+1)*3+dz+1);ready=bool(q['readyMask']&bit);used=bool(q['usedMask']&bit)
       recv=first.get(pos);rn=None if recv is None else recv[0]
       expected=('native_not_ready_marked_used' if used else 'native_not_ready') if not ready else 'native_ready_not_marked_used' if not used else 'sample_boundary_ambiguous' if rn is not None and abs(rn-at)<=10_000_000 else 'marked_used_first_client_decode_not_yet_observed' if rn is None or rn>at else 'ready_used_prior_unique_client_decode'
       req(expected==cat and bool(q['demandMask']&bit)==cell['explicitCompleteDemandObserved'],'independent near mask/first decode category')
       pc[cat]+=1
       if 'nativeSchedulerSnapshot' in cell:ages.append(cell['nativeSchedulerSnapshot']['schedulerRequestAgeMillis'])
     req(len(seen)==9,'near mask must cover all 9 cells')
   counts.update(pc);phase[name][mode]={'gapCount':len(gaps),'maxGapSeconds':max(((y-x)/1e9 for x,y in gaps),default=0),'nearCategories':dict(pc),
       'schedulerAgeSamples':len(ages),'maxObservedSchedulerRequestAgeMillis':max(ages,default=None),'matchedMovingDecodes':P['matchedSampledDecodes'],'clockDriftMs':P['clockAnchorDriftMs']}
 w,acks=wal(z,p,d,crc);req(w['frames']==r['independentWal']['frames'] and w['acks']==r['independentWal']['exactAcks'],'independent retained WAL original proof disagreement')
 return {'nativeDiagnosticPositive':r['positiveDiagnostic'],'originalDiagnosticIssues':r['issues'],'frameCount':len(F),'submittedCount':len(T),'memberCount':sum(map(len,M.values())),
   'decodeCount':len(dec),'uniqueMatchedCount':len(matched),'canonicalExactMatchesSha256':canon(matched),'maxFrameToLocalSubmitNanos':max(t['frameToSubmitNanos'] for t in T.values()),
   'maxObservedQueuedBeforeBytes':max(t['queuedBefore'] for t in T.values()),'totalFrameObserverNanos':sum(f['observerCostNanos'] for f in F.values()),
   'ambiguous':ambiguous,'unmatched':unmatched,'phase':phase,'totalNearCategories':dict(counts),'stoppedWal':w,
   'rawProjectionCount':len(d['raw']),'rawProjectionCanonicalSha256':canon(d['raw']),'nativeState':d['state'],'serverExit':d['serverExit'],'durableError':d['durableError']},acks
def main(argv):
 lib=ctypes.CDLL(str(pathlib.Path(argv[2]).resolve()));crc=lib.crc32c;crc.argtypes=[ctypes.c_char_p,ctypes.c_size_t];crc.restype=ctypes.c_uint32
 req(crc(b'123456789',9)==0xe3069283,'hardware CRC known vector')
 output={'scope':'independent retained cloud native fixture archive, exact B/T/C and near samples, independent hardware WAL replay; no performance/mobile/rendering/causality or release claim','seeds':{}}
 for seed,file in zip(SEEDS,argv[:2]):
  aid,digest,size=SEEDS[seed];f=pathlib.Path(file)
  with f.open('rb') as q:req(hashlib.file_digest(q,'sha256').hexdigest()==digest and f.stat().st_size==size,'archive size/SHA')
  with zipfile.ZipFile(f) as z:
   req(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),'ZIP CRC/entries')
   B='pair-evidence/';rawdiag=z.read(B+'stage737-moving-receipt.json');rawmotion=z.read(B+'paired-stage735.json')
   diag=json.loads(rawdiag);motion=json.loads(rawmotion);arms={};maps={};drivers={}
   for arm,r in diag['arms'].items():
    p=B+arm+'/';d=json.loads(z.read(p+'result.json'));drivers[arm]=d
    req(d['seed']==seed and d['names']==list(NAMES),'pinned seed/fixture identity')
    arms[arm],maps[arm]=audit_arm(z,p,r,d,crc)
   req(set(arms)=={'off','off-cold','on','on-cold'},'all retained independent arms')
   for mode in ('off','on'):req(all(maps[mode+'-cold'].get(k)==v for k,v in maps[mode].items()),'actual prior stopped ACK not preserved')
   shared=set(drivers['off']['raw'])&set(drivers['on']['raw'])&set(maps['off'])&set(maps['on'])
   req(len(shared)==motion['rawAckCommon'] and all(drivers['off']['raw'][k]==drivers['on']['raw'][k] and maps['off'][k]==maps['on'][k] for k in shared),'common raw/ACK exact')
   output['seeds'][str(seed)]={'artifactId':aid,'zipSha256':digest,'zipBytes':size,'zipEntries':len(z.namelist()),'originalDiagnosticSha256':h(rawdiag),'originalMotionSha256':h(rawmotion),
      'originalDiagnosticIssues':diag['issues'],'originalMotionIssues':motion['motionIssues'],'originalFunctionalIssues':motion['issues'],'originalStrictMotionRed':bool(motion['motionIssues']),
      'commonFreshRawAckExact':len(shared),'coldPriorAcksExact':{m:len(maps[m]) for m in ('off','on')},'arms':arms}
 pathlib.Path(argv[3]).write_text(json.dumps(output,indent=2,sort_keys=True)+'\n')
 print('INDEPENDENT_STAGE737_ARCHIVE_PASS both exact ZIP, all 8 physical CRC/ACK and direct native trace/gap replay, strict motion red retained')
if __name__=='__main__':main(sys.argv[1:])
