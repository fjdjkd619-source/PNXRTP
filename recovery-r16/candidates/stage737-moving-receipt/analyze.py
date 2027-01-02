#!/usr/bin/env python3
"""Stage737 native moving passive receipt diagnostic, independent of unchanged Stage735 gates.
Never interprets local submission, first decode or non-atomic owner snapshot as rendered visibility."""
import collections,gzip,hashlib,json,math,pathlib,re,struct,sys
NAMES=('R16FixtureA','R16FixtureB')
MODES=('survival-walk','survival-sprint')
SHA=re.compile(r'[0-9a-f]{64}')
SID=re.compile(r'[0-9a-f]{32}')
SCHEMAS={
 'ERROR':('sid','reason'),
 'ARM':('name','armNanos','armMs'),
 'CLIENT_ARM':('name','at','wallMs'),
 'FRAME':('name','sid','frame','bucket','digest','bytes','uncompressed','members','at','wallMs','observerCostNanos'),
 'SUBMIT':('name','sid','frame','bucket','digest','bytes','queuedBefore','writable','at','wallMs','frameToSubmitNanos'),
 'MEMBER':('name','sid','frame','bucket','key','dim','x','z','sections','bytes'),
 'DECODE':('name','seq','key','dim','x','z','sections','bytes','at','wallMs'),
 'NEAR':('name','center','readyMask','usedMask','demandMask','alive','survival','flying','atMs','holes'),
}
STRINGS={'name','sid','digest','key','center','holes','reason'}
BOOLS={'writable','alive','survival','flying'}
def need(x,m):
    if not x:raise AssertionError(m)
def parse_rows(text,allowed):
    result=collections.defaultdict(list)
    for line in text.splitlines():
      if 'P121_STAGE737 ' not in line:continue
      need(line.startswith('P121_STAGE737 '),'unexpected marker prefix')
      kind,sep,fields=line[len('P121_STAGE737 '):].partition(' ')
      need(bool(sep) and kind in allowed,f'unexpected diagnostic row {kind}')
      # Hole snapshots use existing exact native state/dependency strings, with embedded spaces.
      if kind=='NEAR':
        prefix,sep,holes=fields.partition(' holes=')
        need(bool(sep) and holes.startswith('[') and holes.endswith(']'),'malformed near holes')
        items=prefix.split()+['holes='+holes]
      else:items=fields.split()
      parts=[v.split('=',1) for v in items];need(all(len(p)==2 for p in parts),'malformed diagnostic field')
      row=dict(parts)
      need(len(parts)==len(row) and set(row)==set(SCHEMAS[kind]),'missing or duplicated diagnostic keys')
      if kind=='ERROR':
        need((row['sid']=='none' or bool(SID.fullmatch(row['sid']))) and bool(re.fullmatch(r'[A-Za-z0-9_]+',row['reason'])),'invalid diagnostic error row')
        result[kind].append(row);continue
      need(row['name'] in NAMES,'nonfixture identity')
      for key in ('key','digest'):
        if key in row:need(bool(SHA.fullmatch(row[key])),f'invalid {key}')
      if 'sid' in row:need(bool(SID.fullmatch(row['sid'])),'invalid native session id')
      if 'center' in row:need(bool(re.fullmatch(r'-?\d+,-?\d+',row['center'])),'invalid native center')
      for k in set(row)-STRINGS:
        v=row[k]
        if k in BOOLS:
            need(v in ('true','false'),'invalid boolean');row[k]=(v=='true')
        else:
            need(bool(re.fullmatch(r'-?\d+',v)),'invalid numeric field');row[k]=int(v)
            if k not in ('x','z','dim','at','armNanos'):need(row[k]>=0,'negative diagnostic count/time')
      if 'sections' in row:need(row['dim']==0 and row['sections']>0 and 0<row['bytes']<=1048576,'invalid actual overworld full-inline packet')
      if kind=='NEAR':need(all(0<=row[k]<=511 for k in ('readyMask','usedMask','demandMask')),'invalid near bit mask')
      result[kind].append(row)
    return result
def unique(rows,key):
    result={}
    for row in rows:
        k=key(row);need(k not in result,'duplicate exact evidence identity '+str(k));result[k]=row
    return result
def fkey(r):return r['name'],r['sid'],r['frame']
def pkey(r):return tuple(r[k] for k in ('name','key','dim','x','z','sections','bytes'))
def strict_correlation(rows,client_rows):
    issues=[];matches=[];ambiguous=[];unmatched=[]
    arms=unique(rows['ARM'],lambda x:x['name'])
    f=unique(rows['FRAME'],fkey);t=unique(rows['SUBMIT'],fkey)
    mem=collections.defaultdict(list)
    for v in rows['MEMBER']:mem[fkey(v)].append(v)
    need(set(mem)==set(f),'membership/frame identity mismatch')
    need(set(t)<=set(f),'submission without observed frame')
    if set(t)!=set(f):issues.append('sampled compressed frames lack exact native submission')
    owner_sids=collections.defaultdict(set)
    bysid=collections.defaultdict(list);buckets=collections.Counter();bucketmembers=collections.Counter()
    for k,b in f.items():
      name,sid,frame=k;owner_sids[name].add(sid);bysid[(name,sid)].append(frame)
      need(name in arms and 0<=b['bucket']<12 and 0<b['bytes']<=1048576 and b['uncompressed']>0,'unbound/invalid moving frame')
      need((b['at']-arms[name]['armNanos'])//6_000_000_000==b['bucket'],'native arm/bucket clock mismatch')
      need(b['members']==len(mem[k]) and all(x['bucket']==b['bucket'] for x in mem[k]),'invalid frame members')
      buckets[(name,sid,b['bucket'])]+=1;bucketmembers[(name,sid,b['bucket'])]+=len(mem[k])
      need(b['observerCostNanos']>=0,'invalid observer time')
      if k in t:
        q=t[k];need((b['bucket'],b['digest'],b['bytes'])==(q['bucket'],q['digest'],q['bytes']) and q['at']-b['at']==q['frameToSubmitNanos']>=0,'exact compressed byte submission mismatch')
    need(all(len(v)==1 for v in owner_sids.values()),'native identity bound to multiple sessions')
    need(len(set.union(*owner_sids.values()))==len(owner_sids) if owner_sids else True,'one native session bound to two players')
    need(all(sorted(v)==list(range(1,len(v)+1)) and len(v)<=24 for v in bysid.values()),'frame sequence/cap')
    need(all(v<=2 for v in buckets.values()) and all(v<=4 for v in bucketmembers.values()),'moving time bucket cap')
    for phase in client_rows.values():
      ds=phase['DECODE']
      need([r['seq'] for r in ds]==list(range(1,len(ds)+1)) and len(ds)<=512,'client decode sequence/cap')
      if ds:need(all(a['at']<=b['at'] for a,b in zip(ds,ds[1:])),'client decode monotonic')
    decoded=collections.defaultdict(list)
    for phase in client_rows.values():
      for r in phase['DECODE']:decoded[pkey(r)].append(r)
    members=collections.defaultdict(list)
    for r in rows['MEMBER']:members[pkey(r)].append(r)
    for key,rs in members.items():
      ds=decoded[key]
      if len(rs)!=1 or len(ds)>1:
        ambiguous.append({'packet':list(key),'members':len(rs),'nativeDecodes':len(ds)})
        continue
      r=rs[0];k=fkey(r)
      if k not in t or len(ds)!=1:
        unmatched.append({'member':r,'submissionObserved':k in t,'nativeDecodes':len(ds)})
        continue
      matches.append({'member':r,'frame':f[k],'submission':t[k],'decode':ds[0]})
    if ambiguous:issues.append('ambiguous repeated fingerprints retained, not counted as positive')
    if unmatched:issues.append('sampled member has no exact unique client decode/submission')
    return {'issues':issues,'matches':matches,'ambiguous':ambiguous,'unmatched':unmatched,'arms':list(arms.values()),
         'frames':list(f.values()),'submissions':list(t.values()),'members':rows['MEMBER'],
         'clientDecodes':[r for p in client_rows.values() for r in p['DECODE']],
         'maxFrameToLocalSubmitNanos':max((q['frameToSubmitNanos'] for q in t.values()),default=None),
         'maxObservedNativeQueuedBytes':max((q['queuedBefore'] for q in t.values()),default=None),
         'totalObservedFrameCostNanos':sum(q['observerCostNanos'] for q in f.values())}
# Independent exact stopped native WAL byte archive, never while a game JVM is alive.
CRC_TABLE=[]
for i in range(256):
    n=i
    for _ in range(8):n=(n>>1)^(0x82f63b78 if n&1 else 0)
    CRC_TABLE.append(n)
def crc32c(data):
    n=0xffffffff
    for b in data:n=CRC_TABLE[(n^b)&255]^(n>>8)
    return n^0xffffffff
def replay_wal(path,driver):
    proof=driver.get('stage737WalArchive')
    need(driver.get('stage737WalArchiveError') is None and proof is not None,'stopped WAL artifact not available')
    need(path.is_file() and not path.is_symlink() and path.stat().st_size==proof['gzipSize'],'stopped WAL gzip size')
    with path.open('rb') as g:need(hashlib.file_digest(g,'sha256').hexdigest()==proof['gzipSha256'],'stopped WAL gzip sha')
    raw=hashlib.sha256();n=0;frames=0;acks={}
    with gzip.open(path,'rb') as f:
      def take(size):
        nonlocal n
        data=f.read(size);n+=len(data);need(n<=134217728,'stopped raw WAL cap');raw.update(data);return data
      while h:=take(8):
        need(len(h)==8,'partial frame header')
        magic,size=struct.unpack('>II',h);need(magic==0x50584a31 and 14<=size<=134217720,'bad frame header')
        data=take(size);tail=take(4);need(len(data)==size and len(tail)==4 and crc32c(data)==struct.unpack('>I',tail)[0],'stopped frame CRC/length')
        version,kind,seq=struct.unpack_from('>BBq',data);frames+=1
        need(version==4 and seq==frames,'stopped WAL version/sequence')
        if kind!=4:continue
        wlen=struct.unpack_from('>i',data,10)[0];need(wlen>=0 and 14+wlen+12<=len(data),'ACK world/coordinate length')
        x,z,sz=struct.unpack_from('>iii',data,14+wlen);pos=26+wlen
        need(sz>0 and pos+sz==len(data),'ACK digest length')
        digest=data[pos:].decode('ascii');need(bool(SHA.fullmatch(digest)),'ACK digest syntax')
        key=f'{x},{z}';need(key not in acks or acks[key]==digest,'conflicting stopped ACK')
        acks[key]=digest
    need(n==proof['rawSize'] and raw.hexdigest()==proof['rawSha256'],'stopped WAL raw length/SHA')
    need(frames>0 and frames==driver['walFrames'] and acks and acks==driver['acks'],'independent stopped WAL frames/ACK differ')
    return {'rawSha256':raw.hexdigest(),'gzipSha256':proof['gzipSha256'],'rawSize':n,'frames':frames,'exactAcks':len(acks)}
HOLE=re.compile(r'(-?\d+),(-?\d+):([^/]+)/r(-?\d+)/d([01])/s([01])/q([^/]+)/queued(true|false)/drive(-?\d+)/wait(.+)/age(\d+)')
def native_holes(near):
    # Frozen native getGenerationDiagnostic computes ageMillis from the
    # GenerationRequest.createdNanos under its existing queue lock. It is
    # request age at snapshot, NOT exact admission/start or whole demand age.
    out={}
    raw=near['holes'][1:-1]
    for item in raw.split(', ') if raw else []:
      v=HOLE.fullmatch(item);need(v is not None,'unrecognized native hole diagnostic '+item)
      dx,dz,state,view,demand,used,request,queued,driven,dependency,age=v.groups()
      p=(int(dx),int(dz));need(p not in out and all(-1<=d<=1 for d in p),'duplicate/nonnear diagnostic offset')
      bit=1<<((p[0]+1)*3+(p[1]+1))
      need(not (near['readyMask']&bit and near['usedMask']&bit) and bool(near['demandMask']&bit)==(demand=='1') and bool(near['usedMask']&bit)==(used=='1'),'native hole mask mismatch')
      out[p]={'nativeState':state,'viewCeiling':int(view),'registeredRequestState':request,'currentlyQueued':queued=='true',
              'drivenCeiling':int(driven),'dependency':dependency,'schedulerRequestAgeMillis':int(age)}
    need(len(out)==9-(near['readyMask']&near['usedMask']).bit_count(),'missing native hole snapshot')
    return out
def geometry(near,first,anchor_nano,anchor_wall):
    # Non-atomic, approximate wall-time observation only. No assumption of exact
    # cross-process nanoTime equivalence, no rendered visibility claim.
    at=anchor_nano+(near['atMs']-anchor_wall)*1_000_000
    cx,cz=map(int,near['center'].split(','));cells=collections.defaultdict(list);holes=native_holes(near)
    for dx in (-1,0,1):
      for dz in (-1,0,1):
        bit=1<<((dx+1)*3+(dz+1));coord=(cx+dx,cz+dz)
        ready=bool(bit&near['readyMask']);used=bool(bit&near['usedMask']);dem=bool(bit&near['demandMask'])
        recv=first.get(coord)
        if not ready:status='native_not_ready_marked_used' if used else 'native_not_ready'
        elif not used:status='native_ready_not_marked_used'
        elif recv is not None and abs(recv-at)<=10_000_000:status='sample_boundary_ambiguous'
        elif recv is None or recv>at:status='marked_used_first_client_decode_not_yet_observed'
        else:status='ready_used_prior_unique_client_decode'
        cell={'x':coord[0],'z':coord[1],'explicitCompleteDemandObserved':dem}
        if (dx,dz) in holes:cell['nativeSchedulerSnapshot']=holes[(dx,dz)]
        cells[status].append(cell)
    return {'atMs':near['atMs'],'center':near['center'],'alive':near['alive'],'survival':near['survival'],'flying':near['flying'],
            'cells':cells,'nativeHoleDiagnostic':near['holes']}
def phases(client,name,driver,near,cor):
    starts=unique([{'mode':a,'coords':int(b),'x':float(x),'z':float(z),'at':int(n),'wall':int(t)} for a,b,x,z,n,t in re.findall(r'^LOCAL_MOTION_PHASE_START mode=(\S+) coords=(\d+) x=([-\d.]+) z=([-\d.]+) startNanos=(\d+) wallMs=(\d+)$',client,re.M)],lambda x:x['mode'])
    ends=unique([{'mode':a,'coords':int(b),'after':int(c),'seconds':float(d),'x':float(x),'z':float(z),'at':int(n),'wall':int(t)} for a,b,c,d,x,z,n,t in re.findall(r'^LOCAL_MOTION_PHASE_END mode=(\S+) before=(\d+) after=(\d+) seconds=([\d.]+) x=([-\d.]+) z=([-\d.]+) corrections=\d+ endNanos=(\d+) wallMs=(\d+)$',client,re.M)],lambda x:x['mode'])
    first={}
    for x,z,b,n in re.findall(r'^LOCAL_RECEIVED_COORD (-?\d+) (-?\d+) bytes=(\d+) atNanos=(\d+)$',client,re.M):
      key=int(x),int(z);need(key not in first and int(b)>0,'duplicate/nonpositive actual unique receipt');first[key]=int(n)
    out={}
    for mode,s in starts.items():
      need(mode in MODES,'unexpected native movement phase')
      e=ends.get(mode)
      if e is None:
        out[mode]={'completed':False,'start':s,'receivedUniqueAfterStartLowerBound':sum(t>=s['at'] for t in first.values())};continue
      need(e['coords']==s['coords'] and e['at']>s['at'] and e['wall']>=s['wall'],'native motion start/end mismatch')
      duration=e['at']-s['at'];drift=(e['wall']-s['wall'])-duration/1e6
      # Anchor conversion is only for coarse per-gap owner-state sampling. Large
      # disagreement means do not align different JVMs' observations.
      aligned=abs(drift)<=100
      got=sorted(v for v in first.values() if s['at']<=v<=e['at'])
      phase_driver=[x for x in driver['phases'][name] if x['mode']==mode]
      need(len(phase_driver)==1,'native driver phase witness missing')
      # Require coarse same-host B/T wall timestamps definitely inside the actual
      # client-designated motion window as well as exact same-client monotonic C.
      # Never use the different JVMs' nanoTime origins to compare these events.
      exact=[m for m in cor['matches'] if aligned and m['member']['name']==name and s['at']<=m['decode']['at']<=e['at']
          and s['wall']+10<=m['frame']['wallMs']<=e['wall']-10 and s['wall']+10<=m['submission']['wallMs']<=e['wall']-10]
      gaps=[]
      for a,b in zip([s['at']]+got,got+[e['at']]):
        if b-a<3_000_000_000:continue
        aa=s['wall']+(a-s['at'])/1e6;bb=s['wall']+(b-s['at'])/1e6
        obs=[geometry(v,first,s['at'],s['wall']) for v in near if v['name']==name and aa+10<=v['atMs']<=bb-10] if aligned else []
        in_frame=[v for v in cor['frames'] if v['name']==name and aa<=v['wallMs']<=bb] if aligned else []
        in_submit=[v for v in cor['submissions'] if v['name']==name and aa<=v['wallMs']<=bb] if aligned else []
        in_decode=[v for v in cor['clientDecodes'] if v['name']==name and a<=v['at']<=b]
        gaps.append({'durationSeconds':(b-a)/1e9,'clientStartNanos':a,'clientEndNanos':b,'approxWallStartMs':aa,'approxWallEndMs':bb,
                     'ownerSamples':obs,'sampledFrames':in_frame,'sampledSubmissions':in_submit,'sampledDecodes':in_decode})
      native=phase_driver[0]
      out[mode]={'completed':True,'actualDriver':native,'clientUniqueFirstReceipts':len(got),'clockAnchorDriftMs':drift,'coarseOwnerAlignment':aligned,
                 'nativeGroundedHealthEvidence':native.get('allSurvivalNonflight') and native.get('groundedSamples',0)>0 and native.get('minHealth',0)>0 and native.get('radialBlocks',0)>0,
                 'matchedSampledDecodes':len(exact),'matchingPacketKeys':[m['member']['key'] for m in exact],'gapsOverOrEqual3s':gaps}
    return out
def arm_result(path):
    d=json.loads((path/'result.json').read_text())
    need(set(d['names'])==set(NAMES) and d['cloudPathMarkerBound'] and d['localLoopbackOnly'] and d['nativeCgroupAttached'],'exact local dual fixture required')
    log=(path/'server.log').read_text(errors='replace');clients={n:(path/(n+'.log')).read_text(errors='replace') for n in NAMES}
    rows=parse_rows(log,{'ARM','FRAME','SUBMIT','MEMBER','NEAR','ERROR'})
    cr={n:parse_rows(l,{'CLIENT_ARM','DECODE','ERROR'}) for n,l in clients.items()}
    for n,r in cr.items():need(all(x['name']==n for k in ('CLIENT_ARM','DECODE') for x in r[k]) and len(r['CLIENT_ARM'])<=1,'client process identity binding')
    cor=strict_correlation(rows,cr);issues=list(cor['issues'])
    errors=rows['ERROR']+[x for r in cr.values() for x in r['ERROR']]
    if errors:issues.append('native observer emitted error; partial matches retained')
    cor['nativeObserverErrors']=errors
    phase={n:phases(clients[n],n,d,rows['NEAR'],cor) for n in NAMES}
    for n in NAMES:
      if len(cr[n]['CLIENT_ARM'])!=1 or not any(v['name']==n for v in rows['ARM']):issues.append(n+': actual movement receipt arm absent')
      if set(phase[n])!=set(MODES) or not all(v.get('completed') and v.get('nativeGroundedHealthEvidence') and v.get('matchedSampledDecodes',0)>0 for v in phase[n].values()):
        issues.append(n+': full real grounded two-phase positive receipt witness unavailable')
    try:wal=replay_wal(path/'stage737-stopped-wal.gz',d)
    except Exception as e:wal=None;issues.append('independent stopped WAL: '+type(e).__name__+': '+str(e))
    return {'phase':phase,'correlation':cor,'issues':issues,'independentWal':wal,'nativeState':d.get('state'),'nativeDurableError':d.get('durableError'),
            'realCoTravel':d.get('coTravel'),'positiveDiagnostic':not issues}
def selftest():
    need(crc32c(b'123456789')==0xe3069283,'CRC32C known vector')
    s='P121_STAGE737 NEAR name=R16FixtureA center=-1,2 readyMask=510 usedMask=510 demandMask=1 alive=true survival=true flying=false atMs=1000 holes=[-1,-1:NEEDS_GENERATION/r6/d1/s0/qNEEDS_GENERATION/queuedtrue/drive6/wait1,2@3/6/age10]'
    n=parse_rows(s,{'NEAR'})['NEAR'][0]
    g=geometry(n,{(-2,1):1},0,1000);need(len(g['cells']['native_not_ready'])==1 and len(g['cells']['marked_used_first_client_decode_not_yet_observed'])==8 and g['cells']['native_not_ready'][0]['nativeSchedulerSnapshot']['schedulerRequestAgeMillis']==10,'coarse geometry classification')
    for bad in (s.replace('usedMask=510','usedMask=512'),s.replace('name=R16FixtureA','name=unknown'),s+' extra',s.replace('alive=true','alive=true alive=false')):
      try:parse_rows(bad,{'NEAR'})
      except AssertionError:pass
      else:raise AssertionError('malformed row not refused')
    # Synthetic cross-session same payload is not ambiguous: immutable native
    # channel identity and independent client process name are part of the key.
    k='a'*64;f='b'*64
    lines=[];dec={}
    for i,name in enumerate(NAMES):
      sid=str(i+1)*32
      lines.extend([f'P121_STAGE737 ARM name={name} armNanos=0 armMs=1000',
        f'P121_STAGE737 MEMBER name={name} sid={sid} frame=1 bucket=0 key={k} dim=0 x=1 z=-2 sections=8 bytes=4',
        f'P121_STAGE737 FRAME name={name} sid={sid} frame=1 bucket=0 digest={f} bytes=8 uncompressed=8 members=1 at=1 wallMs=1001 observerCostNanos=2',
        f'P121_STAGE737 SUBMIT name={name} sid={sid} frame=1 bucket=0 digest={f} bytes=8 queuedBefore=0 writable=true at=4 wallMs=1002 frameToSubmitNanos=3'])
      dec[name]=parse_rows(f'P121_STAGE737 DECODE name={name} seq=1 key={k} dim=0 x=1 z=-2 sections=8 bytes=4 at=5 wallMs=1003',{'DECODE'})
    rows=parse_rows('\n'.join(lines),{'ARM','FRAME','MEMBER','SUBMIT'})
    proof=strict_correlation(rows,dec);need(not proof['issues'] and len(proof['matches'])==2,'cross-session exact identity contract')
    duplicate=dict(dec[NAMES[0]]['DECODE'][0]);duplicate['seq']=2;dec[NAMES[0]]['DECODE'].append(duplicate)
    bad=strict_correlation(rows,dec);need(len(bad['ambiguous'])==1 and len(bad['matches'])==1,'same-session ambiguity contract')
    print('P121_STAGE737_ANALYZER_CONTRACT_PASS')
def main(base):
    result={};errors=[]
    for arm in ('off','off-cold','on','on-cold'):
      try:
        r=arm_result(base/arm);result[arm]=r
        errors.extend(arm+': '+x for x in r['issues'])
      except Exception as e:errors.append(arm+': '+type(e).__name__+': '+str(e))
    report={'scope':'native loopback grounded co-travel only; B compressed frame/T exact local native submission/C decoded fingerprint plus coarse non-atomic native near-state snapshots. No real mobile rendering or throughput/causality acceptance. Original Stage735 independent strict gates unchanged. Both mirror arms use same diagnostic flags.',
            'arms':result,'issues':errors,'allDiagnosticAndIndependentWalPass':not errors and len(result)==4,'productionAcceptance':False}
    (base/'stage737-moving-receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    print('P121_STAGE737_RESULT',json.dumps({'issues':errors,'positiveArms':{a:r['positiveDiagnostic'] for a,r in result.items()},'matches':{a:len(r['correlation']['matches']) for a,r in result.items()},'productionAcceptance':False},sort_keys=True))
    need(report['allDiagnosticAndIndependentWalPass'],'diagnostic/independent WAL gate red; original motion gate separate')
if __name__=='__main__':
    if sys.argv[1:] == ['--self-test']:selftest()
    else:main(pathlib.Path(sys.argv[1]))
