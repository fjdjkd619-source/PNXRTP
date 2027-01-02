#!/usr/bin/env python3
"""Stage743 independent bounded native state-5 blocker diagnostic. Never grants release."""
import collections,ctypes,gzip,hashlib,json,pathlib,re,struct,sys

ARMS=('off','off-cold','on','on-cold')
NAMES={'R16FixtureA','R16FixtureB'}
PHASES=('survival-walk','survival-sprint')
STATES=('null','NEEDS_GENERATION','GENERATING','NEEDS_STRUCTURE_PP','STRUCTURE_PP',
        'NEEDS_POPULATION','POPULATING','NEEDS_CFRD','CFRD','NEEDS_LIGHTING','LIGHTING','NEEDS_COMPLETION','COMPLETE')
ID={s:i-1 for i,s in enumerate(STATES)}
ACTIVE={'GENERATING','STRUCTURE_PP','POPULATING','CFRD','LIGHTING'}
STABLE=set(STATES)-ACTIVE-{'null'}
ANSI=re.compile(r'\x1b\[[0-9;]*m')
BASE=re.compile(r'^P121_STAGE743_BARRIER id=(\d+) name=(\S+) center=(-?\d+),(-?\d+) root=(-?\d+),(-?\d+) target=(-?\d+),(-?\d+) atMs=(\d+) status=(\S+)(.*)$')
BIND=re.compile(r'^P121_STAGE743_BIND classes=14 exact=true owner=true levelIdentity=(-?\d+)$')
NEAR=re.compile(r'^P121_NEAR_SAMPLE center=(-?\d+),(-?\d+) ready=(\d+) sent=(\d+) demand=(\d+) holes=\[(.*)\]$')
SURV=re.compile(r'^P121_SURVIVAL_STATE name=(\S+) .*? survival=(true|false) flying=(true|false) grounded=(true|false) sprint=(true|false) nearReady=(\d+) nearUsed=(\d+) atMs=(\d+) health=(\d+(?:\.\d+)?)$')
TAIL=re.compile(r'^ copyMs=(\d+) expected=(\d+) completed=(\d+) retryPolls=(\d+) required=(\S+) incomplete=(\S+) sameActiveAfter=(true|false) endMs=(\d+)$')
ANCHOR=re.compile(r'^(-?\d+),(-?\d+):([01])([01])([01])([01])$')
WAIT=re.compile(r'^([0-9:]+).*?Cross-chunk apply (waiting|ready) chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]$')
DONE=re.compile(r'^([0-9:]+).*?Anchor population durably completed chunk=\((-?\d+), (-?\d+)\)$')
NATIVE=re.compile(r'^(-?\d+),(-?\d+):(\w+)/(\w+)/(\w+)/(true|false)/(true|false)/(true|false)/(-?\d+)/(-?\d+)/(\d+)/(\d+)/(\d+)/([^/;\s]+)/(-?\d+)/(-?\d+)/(-?\d+)/(\d+)$')
MISSING_DEP=re.compile(r'^-?\d+,-?\d+@-?\d+~\d+$')

def req(yes,why):
    if not yes:raise AssertionError(why)
def b(v):return v=='true'
def category(a,d):
    # Flags from exact barrier copy; native diagnostics sampled later and independently.
    # An active native state is *not* proof of on-CPU execution.
    if d['state']=='null':return 'physical_not_loaded_after_copy'
    if ID[d['state']]>=4:return 'at_or_past_population_boundary_after_copy'
    if d['state'] in ACTIVE:
        if d['queued'] or d['requestState']!='null':return 'non_atomic_active_and_registered'
        return 'active_or_suspended_native_phase'
    if d['queued']:
        if d['requestState']!=d['state']:return 'non_atomic_queue_state_mismatch'
        if MISSING_DEP.fullmatch(d['dependency']):return 'registered_queued_but_dependency_observed_blocked'
        if d['dependency'] in ('ready','none','independent'):return 'registered_queued_dependency_observed_ready'
        return 'registered_queued_other_dependency'
    if d['requestState']!='null':return 'registered_not_queued_snapshot'
    if MISSING_DEP.fullmatch(d['dependency']):return 'stable_unregistered_dependency_observed_blocked'
    if d['driveScheduled']:return 'stable_unregistered_demand_handoff_observed'
    return 'stable_unregistered_other_snapshot'

def parse_row(line,prior_near,prior_survival):
    m=BASE.fullmatch(line);req(m,'malformed diagnostic line')
    idx,name,cx,cz,rx,rz,tx,tz,at,status,suffix=m.groups()
    idx,cx,cz,rx,rz,tx,tz,at=map(int,(idx,cx,cz,rx,rz,tx,tz,at))
    req(name in NAMES and 1<=idx<=32 and at>0,'fixture/name/cap')
    dx,dz=rx-cx,rz-cz
    req(abs(dx)<=1 and abs(dz)<=1 and max(abs(rx-tx),abs(rz-tz))==1,'exact near root/neighbor')
    n=NEAR.fullmatch(prior_near);s=SURV.fullmatch(prior_survival)
    req(n and s and s[1]==name and (s[2],s[3])==('true','false') and float(s[9])>0,'actual native survival/near row')
    req((int(n[1]),int(n[2]))==(cx,cz) and int(n[3])==int(s[6]) and int(n[4])==int(s[7]),'native near/actual survival center/counts')
    req(0<=at-int(s[8])<=3000,'near row wall bound')
    hole=f"{dx},{dz}:NEEDS_LIGHTING/r11/d0/s0/qnull/queuedfalse/drive-1/wait{tx},{tz}@5/8/age0"
    req(hole in n[6].split(', '),'actual state8 near hole waited on exact state5 target')
    out={'id':idx,'name':name,'center':[cx,cz],'root':[rx,rz],'target':[tx,tz],'atMs':at,'status':status,'sourceNearHole':hole}
    if status!='snapshot':
        req(status in ('target-raced-before','lock-busy','barrier-raced','envelope-cap','error'),'unknown inconclusive status')
        if status in ('target-raced-before','lock-busy','barrier-raced'):req(suffix=='','unexpected status suffix')
        elif status=='envelope-cap':req(re.fullmatch(r' expected=\d+ completed=\d+',suffix),'bad cap row')
        else:req(re.fullmatch(r' type=\w+ reason=[A-Za-z0-9._-]+',suffix),'bad error row')
        out['detail']=suffix
        return out
    t=TAIL.fullmatch(suffix);req(t,'malformed snapshot')
    copy,expected,completed,polls,required,incomplete,same,end=t.groups()
    copy,expected,completed,polls,end=map(int,(copy,expected,completed,polls,end))
    req(1<=expected<=128 and 0<=completed<expected and 1<=expected-completed<=64 and at<=copy<=end and polls>=0,'bounded exact snapshot time/cardinality')
    anchors={}
    for x in required.split(';'):
        a=ANCHOR.fullmatch(x);req(a,'bad anchor membership')
        xx,zz=map(int,a.groups()[:2]);flags=[v=='1' for v in a.groups()[2:]]
        key=f'{xx},{zz}';req(key not in anchors,'duplicate required anchor')
        complete,requested,submitting,session=flags
        req(not submitting or requested,'submitting membership without requested (same barrier lock)')
        anchors[key]={'complete':complete,'requested':requested,'submitting':submitting,'session':session}
    req(len(anchors)==expected and sum(a['complete'] for a in anchors.values())==completed,'exact completed bitset cardinality')
    native={}
    for x in incomplete.split(';'):
        d=NATIVE.fullmatch(x);req(d,'malformed native diagnostic')
        xx,zz,state,target,request,queued,drive,view,ceiling,driven,drivenCount,age,deferrals,dependency,pending,active,suspended,ts=d.groups()
        key=f'{int(xx)},{int(zz)}';req(key in anchors and not anchors[key]['complete'] and key not in native,'native incomplete set differs')
        req(state in STATES and target in STABLE|{'null'} and request in STABLE|{'null'},'native state enum')
        ceiling,driven,drivenCount,age,deferrals,pending,active,suspended,ts=map(int,(ceiling,driven,drivenCount,age,deferrals,pending,active,suspended,ts))
        req(-1<=ceiling<=11 and -1<=driven<=11 and min(drivenCount,age,deferrals,pending,active,suspended)>=0 and copy<=ts<=end,'bounded native fields')
        req(dependency in ('none','independent','ready','executing','unloaded') or MISSING_DEP.fullmatch(dependency),'native dependency grammar')
        rec={'state':state,'demandTarget':target,'requestState':request,'queued':b(queued),'driveScheduled':b(drive),
             'view':b(view),'viewCeiling':ceiling,'drivenCeiling':driven,'drivenChunkCount':drivenCount,'requestAgeMillis':age,
             'deferrals':deferrals,'dependency':dependency,'pendingCount':pending,'inFlightCount':active,'suspended':suspended,'atMs':ts}
        rec['classification']=category(anchors[key],rec);native[key]=rec
    req(set(native)=={k for k,a in anchors.items() if not a['complete']},'all incomplete anchors sampled exactly')
    out.update(copyMs=copy,expected=expected,completed=completed,retryPolls=polls,required=anchors,incomplete=native,sameActiveAfter=b(same),endMs=end)
    return out

def phase_windows(log):
    starts={m:(int(n),int(w)) for m,n,w in re.findall(r'^LOCAL_MOTION_PHASE_START mode=(\S+).*?startNanos=(\d+) wallMs=(\d+)$',log,re.M)}
    ends={m:(int(n),int(w)) for m,n,w in re.findall(r'^LOCAL_MOTION_PHASE_END mode=(\S+).*?endNanos=(\d+) wallMs=(\d+)$',log,re.M)}
    result={}
    for mode in PHASES:
        if mode not in starts or mode not in ends:continue
        n0,w0=starts[mode];n1,w1=ends[mode]
        if n1>n0 and w1>w0 and abs((n1-n0)/1e6-(w1-w0))<=100:result[mode]=(w0,w1)
    return result

def physical_wal(p,d,crc):
    """Physical stopped bytes replay, independent hardware Castagnoli CRC."""
    meta=d.get('stage743WalArchive')
    req(meta is not None and not d.get('stage743WalArchiveError'),'stopped WAL missing')
    q=p/'stage743-stopped-wal.gz'
    req(q.is_file() and q.stat().st_size==meta['gzipSize'],'exact compressed archive size')
    with q.open('rb') as f:req(hashlib.file_digest(f,'sha256').hexdigest()==meta['gzipSha256'],'exact compressed archive digest')
    raw=hashlib.sha256();n=0;seq=0;acks={};worlds=set();kinds=collections.Counter()
    with gzip.open(q,'rb') as f:
        def take(size):
            nonlocal n
            data=f.read(size);n+=len(data);raw.update(data);req(n<=134217728,'bounded stopped WAL');return data
        while hd:=take(8):
            req(len(hd)==8,'partial frame header')
            magic,size=struct.unpack('!II',hd);req(magic==0x50584a31 and 14<=size<=134217720,'frame header')
            data=take(size);tail=take(4);req(len(data)==size and len(tail)==4,'truncated frame')
            req(crc(data,len(data))==int.from_bytes(tail,'big'),'independent hardware CRC mismatch')
            seq+=1;req(data[0]==4 and int.from_bytes(data[2:10],'big',signed=True)==seq,'WAL version/order')
            kind=data[1];kinds[kind]+=1
            if kind!=4:continue
            wlen=int.from_bytes(data[10:14],'big',signed=True);req(0<=wlen<=len(data)-26,'ACK world length')
            worlds.add(data[14:14+wlen].decode('utf-8'));x,z,ln=struct.unpack_from('!iii',data,14+wlen);digest=data[26+wlen:].decode('ascii')
            req(ln==len(digest)==64 and re.fullmatch('[a-f0-9]{64}',digest),'ACK digest')
            k=f'{x},{z}';req(k not in acks or acks[k]==digest,'conflicting ACK');acks[k]=digest
    req(n==meta['rawSize'] and raw.hexdigest()==meta['rawSha256'],'exact decompressed WAL SHA/length')
    req(seq==d['walFrames'] and acks==d['acks'] and acks and len(worlds)==1,'independent single-world ACK/frame map')
    return {'rawSha256':raw.hexdigest(),'gzipSha256':meta['gzipSha256'],'rawBytes':n,'frames':seq,'types':dict(kinds),
        'ackCount':len(acks),'ackMapSha256':hashlib.sha256(json.dumps(acks,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'ackWorlds':sorted(worlds)}

def analyze_arm(p,crc):
    issues=[];log=ANSI.sub('',(p/'server.log').read_text(errors='replace')).splitlines()
    result=json.loads((p/'result.json').read_text());req(set(result['names'])==NAMES,'fixture names')
    windows={name:phase_windows((p/(name+'.log')).read_text(errors='replace')) for name in NAMES}
    shared={mode:(max(w[mode][0] for w in windows.values())+10,min(w[mode][1] for w in windows.values())-10)
            for mode in PHASES if all(mode in w for w in windows.values())}
    wait=collections.defaultdict(list);done=collections.defaultdict(list)
    for i,line in enumerate(log):
        if m:=WAIT.fullmatch(line):
            wait[f'{m[3]},{m[4]}'].append((i+1,m[2],m[1]))
        if m:=DONE.fullmatch(line):
            done[f'{m[2]},{m[3]}'].append((i+1,m[1]))
    rows=[];binds=[];near='';survival='';statuses=collections.Counter();categories=collections.Counter();accepted=collections.Counter()
    ages=[];good=0;goodTargets=set()
    for i,line in enumerate(log,1):
        if line.startswith('P121_SURVIVAL_STATE '):survival=line
        if line.startswith('P121_NEAR_SAMPLE '):near=line
        if line.startswith('P121_STAGE743_BIND '):
            q=BIND.fullmatch(line);req(q,'malformed exact binding');binds.append(int(q[1]))
        if not line.startswith('P121_STAGE743_BARRIER '):continue
        row=parse_row(line,near,survival);row['line']=i
        req(row['id']==len(rows)+1,'bounded monotonic attempt IDs')
        statuses[row['status']]+=1
        if row['status']=='error':issues.append(f"native probe error at {i}")
        k=','.join(map(str,row['target']));prev=[e for e in wait[k] if e[0]<i];nxt=[e for e in wait[k] if e[0]>i]
        row['crossApplyPrior']=prev[-1] if prev else None;row['crossApplyNext']=nxt[0] if nxt else None
        row['phase']=next((phase for phase,(start,end) in shared.items() if start<=row['atMs']<=row.get('endMs',row['atMs'])<=end),None)
        if row['status']=='snapshot':
            row['observedSameActiveBarrierDuringSharedMotion']=bool(row['sameActiveAfter'] and row['phase'] and prev and prev[-1][1]=='waiting')
            if row['observedSameActiveBarrierDuringSharedMotion']:
                good+=1;goodTargets.add(k)
                for a,d in row['incomplete'].items():
                    cat=d['classification'];categories[cat]+=1
                    membership=row['required'][a]
                    if membership['requested'] and not membership['submitting'] and not membership['session']:
                        accepted[cat]+=1
                        if cat=='registered_queued_dependency_observed_ready':ages.append(d['requestAgeMillis'])
                    d['actualPopulationCompletionLogAfter']=next((e for e in done[a] if e[0]>i),None)
        rows.append(row)
    req(len(rows)<=32 and len(binds)<=1 and all(r['id']==i+1 for i,r in enumerate(rows)),'diagnostic bound')
    if any(r['status']=='snapshot' for r in rows):req(len(binds)==1,'exact native class and level binding required')
    if not good:issues.append('no non-raced active blocker snapshot during actual shared designated motion (inconclusive)')
    strict=result.get('state')=='CLIENT_MOTION_COMPLETE' and result.get('serverExit')==0 and not result.get('durableError') and not result.get('walError') and not result.get('rawError')
    if not strict:issues.append('original native motion/close/durability result red')
    stopped=None
    try:stopped=physical_wal(p,result,crc)
    except Exception as e:issues.append('physical stopped WAL replay: '+type(e).__name__+': '+str(e))
    return {'independentStoppedWAL':stopped,'nativeDiagnosticOnly':True,'nativeState':result.get('state'),'nativeExit':result.get('serverExit'),'durableError':result.get('durableError'),'actualPhaseWindows':shared,
        'binding':binds,'attempts':len(rows),'statuses':dict(statuses),'positiveSharedMotionSnapshots':good,'positiveDistinctBlockers':len(goodTargets),
        'allIncompleteObservations':dict(categories),'acceptedNotSubmittingNotSessionObservations':dict(accepted),'acceptedReadyQueuedAgeMillis':ages,
        'maxAcceptedReadyQueuedAgeMillis':max(ages,default=None),'issues':issues,'rows':rows}

def self_test():
    near='P121_NEAR_SAMPLE center=5,0 ready=8 sent=8 demand=0 holes=[1,-1:NEEDS_LIGHTING/r11/d0/s0/qnull/queuedfalse/drive-1/wait7,-2@5/8/age0]'
    surv='P121_SURVIVAL_STATE name=R16FixtureA x=1 y=2 z=3 survival=true flying=false grounded=true sprint=false nearReady=8 nearUsed=8 atMs=900 health=20.000'
    line='P121_STAGE743_BARRIER id=1 name=R16FixtureA center=5,0 root=6,-1 target=7,-2 atMs=1000 status=snapshot copyMs=1001 expected=3 completed=1 retryPolls=4 required=1,2:1000;3,4:0100;5,6:0101 incomplete=3,4:NEEDS_STRUCTURE_PP/NEEDS_POPULATION/NEEDS_STRUCTURE_PP/true/false/true/2/4/1/2000/10/ready/30/12/20/1002;5,6:STRUCTURE_PP/NEEDS_POPULATION/null/false/false/true/2/4/1/0/0/executing/29/12/20/1003 sameActiveAfter=true endMs=1004'
    r=parse_row(line,near,surv)
    req(r['incomplete']['3,4']['classification']=='registered_queued_dependency_observed_ready','synthetic queue cat')
    req(r['incomplete']['5,6']['classification']=='active_or_suspended_native_phase','synthetic active cat')
    for label,bad in (
        ('wrong-root',line.replace('root=6,-1','root=7,-1')),
        ('wrong-target',line.replace('target=7,-2','target=7,-1')),
        ('duplicate',line.replace('5,6:0101','3,4:0101')),
        ('wrong-completed',line.replace('completed=1','completed=2')),
        ('wrong-incomplete',line.replace('3,4:NEEDS_STRUCTURE_PP','1,2:NEEDS_STRUCTURE_PP')),
        ('bad-submitting',line.replace('3,4:0100','3,4:0010')),
        ('over-cap',line.replace('expected=3','expected=129')),
        ('bad-time',line.replace('/1002;','/2000;')),
        ('bad-queue-enum',line.replace('/NEEDS_STRUCTURE_PP/true/','/FAKE/true/')),
        ('bad-dependency',line.replace('/ready/','/bad/')),
        ('wrong-name',line.replace('name=R16FixtureA','name=R16FixtureB'))):
        try:parse_row(bad,near,surv)
        except AssertionError:print('P121_STAGE743_CONTRACT_NEGATIVE_PASS',label)
        else:raise AssertionError('unexpected synthetic acceptance '+label)
    # Small synthetic physical WAL, independent of fixture/game. This tests reader geometry
    # and refusal of a recompressed corrupted frame; actual CI uses separately pinned hardware CRC.
    import io,types
    def crc_soft(data,size):
        c=0xffffffff
        for byte in data[:size]:
            c^=byte
            for _ in range(8):c=(c>>1)^(0x82f63b78 if c&1 else 0)
        return c^0xffffffff
    req(crc_soft(b'123456789',9)==0xe3069283,'soft CRC known vector')
    wk=b'world|999|dimension=0';digest=b'a'*64
    payload=struct.pack('!BBqi',4,4,1,len(wk))+wk+struct.pack('!iii',3,-4,len(digest))+digest
    good=struct.pack('!II',0x50584a31,len(payload))+payload+struct.pack('!I',crc_soft(payload,len(payload)))
    old=gzip.open
    try:
        for corrupt in (False,True):
            content=good if not corrupt else good[:-1]+bytes([good[-1]^1])
            gz=gzip.compress(content)
            class Fake:
                def __truediv__(self,key):return self
                def is_file(self):return True
                def stat(self):return types.SimpleNamespace(st_size=len(gz))
                def open(self,mode):return io.BytesIO(gz)
            gzip.open=lambda *a,**kw:io.BytesIO(content)
            meta={'rawSize':len(content),'rawSha256':hashlib.sha256(content).hexdigest(),'gzipSize':len(gz),'gzipSha256':hashlib.sha256(gz).hexdigest()}
            d={'stage743WalArchive':meta,'walFrames':1,'acks':{'3,-4':'a'*64}}
            if corrupt:
                try:physical_wal(Fake(),d,crc_soft)
                except AssertionError:print('P121_STAGE743_CONTRACT_NEGATIVE_PASS physical-wal-crc')
                else:raise AssertionError('corrupted physical WAL accepted')
            else:req(physical_wal(Fake(),d,crc_soft)['ackCount']==1,'synthetic physical WAL positive')
    finally:gzip.open=old
    print('P121_STAGE743_SYNTHETIC_PASS not native evidence')

def main():
    if len(sys.argv)==2 and sys.argv[1]=='--self-test':self_test();return
    p=pathlib.Path(sys.argv[1]);lib=ctypes.CDLL(str(pathlib.Path(sys.argv[2]).resolve()));crc=lib.crc32c;crc.argtypes=[ctypes.c_char_p,ctypes.c_size_t];crc.restype=ctypes.c_uint32
    req(crc(b'123456789',9)==0xe3069283,'hardware CRC vector')
    original=int((p/'original-stage735b-exit.txt').read_text().strip())
    arms={};issues=[]
    for arm in ARMS:
        try:arms[arm]=analyze_arm(p/arm,crc)
        except Exception as e:arms[arm]={'issues':[type(e).__name__+': '+str(e)],'positiveSharedMotionSnapshots':0}
        issues.extend(f'{arm}: {x}' for x in arms[arm]['issues'])
    ok=not issues and all(a['positiveSharedMotionSnapshots']>0 for a in arms.values())
    out={'scope':'native read-only actual target-barrier membership and later non-atomic native anchor scheduler observations; no performance/causality or release',
        'originalStrictStage735bExit':original,'originalStrictPass':original==0,'arms':arms,'issues':issues,
        'allActualDiagnosticProof':ok,'productionAcceptance':False,'selected':False}
    (p/'stage743-blocker-diagnostics.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print('P121_STAGE743_DIAGNOSTIC',json.dumps({'originalStrictExit':original,'allActualDiagnosticProof':ok,'issues':issues,'arms':{a:{k:v for k,v in x.items() if k!='rows'} for a,x in arms.items()}},sort_keys=True))
    req(ok,'Stage743 actual bounded diagnostic inconclusive or red')
    req(original==0,'original strict native gameplay remains red, no selection')
if __name__=='__main__':main()
