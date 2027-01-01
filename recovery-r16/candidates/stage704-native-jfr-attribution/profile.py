"""Summarize actual native server JFR; no speed/causality or release claims.
JFR JSON streamed; only synthetic local workload. Wall-time boundaries come from
actual client phase events, not nominal durations. Wait durations clipped by overlap.
"""
import bisect,collections,datetime,hashlib,json,math,pathlib,re,subprocess,sys
P=pathlib.Path(sys.argv[1])
d=json.loads((P/'result.json').read_text())
assert d['profileEnabled'] and d['names']==['R16FixtureA','R16FixtureB']
owner=d['ownerRows'];assert len(owner)==1 and owner[0][1:]==['true','false','true']
owner_tid=int(owner[0][0])
profile=P/'server.jfr';assert profile.is_file() and 0<profile.stat().st_size<=600*1024*1024
timeline=d['timeline']; windows={
 'startup':(timeline['serverBeginMs'],timeline['serverStartupMs']),
 'login':(timeline['clientBeginMs'],timeline['jointSpawnMs']),
 # Native shutdown intentionally NOT profiled: Runtime.halt() prevents exit dump.
}
for mode in ('survival-walk','survival-sprint'):
    rows=[next(v for v in d['phases'][n] if v['mode']==mode) for n in d['names']]
    windows[mode]=(max(v['wallStartMs'] for v in rows),min(v['wallEndMs'] for v in rows))
assert d['profileDump']['verified'] and d['profileDump']['reason']=='live-before-native-stop'
assert max(b for a,b in windows.values())<=timeline['profileDumpBeginMs']<=timeline['profileDumpCompleteMs']<=timeline['stopRequestedMs']<=timeline['serverExitMs']
assert all(a<b for a,b in windows.values())
assert all(windows[m][1]-windows[m][0]>=25000 for m in ('survival-walk','survival-sprint'))
assert all(a[1]<=b[0] for a,b in zip(sorted(windows.values()),sorted(windows.values())[1:])),windows
# Pair the native hole row with the immediately preceding matching owner's
# survival-state sample. No chunk-specific causality assigned to JFR events.
state=re.compile(r'P121_SURVIVAL_STATE name=(\S+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) survival=(true|false) flying=(true|false) grounded=(true|false) sprint=(true|false) nearReady=(\d+) nearUsed=(\d+) atMs=(\d+) health=([-\d.]+)')
near=re.compile(r'P121_NEAR_SAMPLE center=(-?\d+),(-?\d+) ready=(\d+) sent=(\d+) demand=(\d+) holes=(.*)$')
hole=re.compile(r'(-?\d+),(-?\d+):([^/,\s]+)/r(\d+)/d([01])/s([01])/q([^/]+)/queued(true|false)/drive([^/]+)/wait([^/]+)/age(-?\d+)')
samples={n:[] for n in d['names']};pending=None;unmatched=0
for line in (P/'server.log').read_text(errors='replace').splitlines():
    m=state.search(line)
    if m:
        if pending:unmatched+=1
        pending=m.groups();continue
    m=near.search(line)
    if not m:continue
    if pending is None:
        unmatched+=1;continue
    s=pending;pending=None
    if s[0] not in samples:continue
    q=m.groups()
    if (int(q[0]),int(q[1]))!=(math.floor(float(s[1]))//16,math.floor(float(s[3]))//16) or (q[2],q[3])!=(s[8],s[9]):
        unmatched+=1;continue
    rows=[{'dx':int(v[0]),'dz':int(v[1]),'state':v[2],'ceiling':int(v[3]),'demand':v[4]=='1','sent':v[5]=='1',
      'request':v[6],'queued':v[7]=='true','drive':v[8],'wait':v[9],'ageMs':int(v[10])} for v in hole.findall(q[5])]
    samples[s[0]].append({'atMs':int(s[10]),'ready':int(q[2]),'sent':int(q[3]),'holes':rows,'rawHoleText':q[5]})
if pending:unmatched+=1
times={}
for n,rows in samples.items():
    rows.sort(key=lambda x:x['atMs']);times[n]=[v['atMs'] for v in rows]
assert all(len(rows)>=25 for rows in samples.values()),'native near sample pairing missing'
def near_group(t):
    matched=[]
    for n,ts in times.items():
        i=bisect.bisect_left(ts,t)
        choices=[j for j in (i-1,i) if 0<=j<len(ts)]
        if not choices:continue
        j=min(choices,key=lambda j:abs(ts[j]-t))
        if abs(ts[j]-t)<=500:matched.append(samples[n][j])
    if not matched:return 'unsampled'
    if any(v['ready']<9 or v['sent']<9 for v in matched):return 'nearHole'
    return 'allObservedNear9' if len(matched)==len(samples) else 'onePlayerNear9'
near_summary={}
for label,(a,b) in windows.items():
    rows=[v for rr in samples.values() for v in rr if a<=v['atMs']<b]
    states=collections.Counter();waits=collections.Counter()
    for r in rows:
        for h in r['holes']:
            states[h['state']]+=1;waits[h['wait']]+=1
    near_summary[label]={'matchedNativeSamples':len(rows),'nearHoleSamples':sum(v['ready']<9 or v['sent']<9 for v in rows),
     'holeChunkStates':dict(states),'holeWaitReasons':dict(waits),'maxObservedAgeMs':max((h['ageMs'] for v in rows for h in v['holes']),default=None)}
def t_ms(s):
    if not s:return None
    return datetime.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()*1000
def duration_ms(s):
    if not s:return 0
    m=re.fullmatch(r'PT(?:(\d+(?:\.\d+)?)H)?(?:(\d+(?:\.\d+)?)M)?(?:(\d+(?:\.\d+)?)S)?',s)
    assert m,s
    h,mn,ss=[float(v or 0) for v in m.groups()]
    return (h*3600+mn*60+ss)*1000
def fr_name(fr):
    m=fr.get('method') or {};c=(m.get('type') or {}).get('name','?').replace('/','.')
    return c+'.'+m.get('name','?')
def thread_role(t):
    if not t:return 'unknown'
    if t.get('javaThreadId')==owner_tid:return 'levelOwner'
    n=t.get('javaName') or t.get('osName') or ''
    if 'ComputeThreadPool' in n:return 'compute'
    if 'ForkJoinPool' in n:return 'otherForkJoin'
    if 'GC Thread' in n or 'G1' in n:return 'gc'
    if 'Netty' in n or 'RakNet' in n:return 'network'
    return 'other'
def category(frames):
    for f in frames:
        if 'PnxLevelExecutor' in f:return 'ownerFIFO'
        if 'crosschunk.journal' in f or 'PlacementJournal' in f:return 'journal'
        if 'crosschunk.finalize' in f:return 'publicationPreparePersist'
        if 'crosschunk.scheduler' in f:return 'crosschunkDependency'
        if 'ChunkGenerationManager' in f or 'ChunkGenerationTask' in f:return 'nativeChunkScheduler'
        if 'terra' in f.lower():return 'Terra'
        if 'org.powernukkitx.level.format.leveldb.' in f or 'org.iq80.leveldb.' in f:return 'LevelDB'
        if 'org.powernukkitx.' in f:return 'nativePNX'
    return 'JDKNativeOther'
def nearest_application(frames):
    return next((f for f in frames if f.startswith(('org.powernukkitx.','com.dfsek.','org.iq80.'))),frames[0] if frames else '<no stack>')
# Streaming array reader: jfr print --json can be hundreds of MB. Avoid
# loading all event stacks into memory at once and retain only aggregate counters.
def event_stream(stream):
    decoder=json.JSONDecoder();buf=''
    while True:
        more=stream.read(65536)
        if not more:raise ValueError('recording.events array not found')
        buf+=more
        match=re.search(r'"events"\s*:\s*\[',buf)
        if match:
            buf=buf[match.end():];break
        assert len(buf)<1024*1024
    while True:
        buf=buf.lstrip()
        if buf.startswith(','):buf=buf[1:].lstrip()
        if buf.startswith(']'):return
        if not buf:
            more=stream.read(65536)
            if not more:raise ValueError('truncated events array')
            buf+=more;continue
        try:event,end=decoder.raw_decode(buf)
        except json.JSONDecodeError:
            more=stream.read(65536)
            if not more:raise ValueError('truncated JFR event')
            buf+=more;assert len(buf)<16*1024*1024;continue
        assert isinstance(event,dict) and 'type' in event and 'values' in event
        yield event;buf=buf[end:]
class Bucket:
    def __init__(self):
        self.count=0;self.total=0;self.missingStack=0
        self.leaf=collections.Counter();self.app=collections.Counter();self.cats=collections.Counter()
        self.thread=collections.Counter();self.lock=collections.Counter();self.near=collections.Counter()
        self.stacks=collections.Counter()
    def add(self,value,frames,thr,lock,ng):
        self.count+=1;self.total+=value;self.missingStack+=not frames
        leaf=frames[0] if frames else '<no stack>';app=nearest_application(frames)
        self.leaf[leaf]+=value;self.app[app]+=value;self.cats[category(frames)]+=value
        self.thread[thr]+=value
        if lock:self.lock[lock]+=value
        if ng:self.near[ng]+=value
        self.stacks[' <- '.join(frames[:12]) or '<no stack>']+=value
    def export(self,kind):
        top=lambda x:x.most_common(12)
        return {'events':self.count,'total':round(self.total,3),'unit':('weightedAllocationBytes' if kind=='jdk.ObjectAllocationSample' else 'overlappingWaitMilliseconds' if kind in WAITS else 'sampleCount'),
         'missingStacks':self.missingStack,'topLeaf':top(self.leaf),'topApplicationFrame':top(self.app),'exclusiveNearestApplicationCategory':top(self.cats),
         'topThread':top(self.thread),'lockOrParkClass':top(self.lock),'nearSampleCorrelation':top(self.near),'topStackPrefix':top(self.stacks)}
WAITS={'jdk.JavaMonitorEnter','jdk.ThreadPark','jdk.JavaMonitorWait'}
KINDS=['jdk.ExecutionSample','jdk.NativeMethodSample','jdk.ObjectAllocationSample',*sorted(WAITS)]
counts=collections.Counter();globalThreads=collections.Counter();first=math.inf;last=-math.inf
buckets=collections.defaultdict(Bucket)
proc=subprocess.Popen(['jfr','print','--json','--events',','.join(KINDS),'--stack-depth','128',str(profile)],stdout=subprocess.PIPE,text=True)
try:
    for event in event_stream(proc.stdout):
        k=event['type'];v=event['values'];counts[k]+=1
        t=t_ms(v.get('startTime'));assert t is not None
        dt=duration_ms(v.get('duration')) if k in WAITS else 0
        first=min(first,t);last=max(last,t+dt)
        thread=v.get('sampledThread') or v.get('eventThread') or {}
        role=thread_role(thread)
        name=(thread.get('javaName') or thread.get('osName') or '<unknown>')+'#'+str(thread.get('javaThreadId','?'))
        globalThreads[role+' '+name]+=1
        trace=v.get('stackTrace') or {};frames=[fr_name(f) for f in trace.get('frames',[])]
        obj=v.get('monitorClass') or v.get('parkedClass') or v.get('objectClass') or {}
        lock=obj.get('name') if isinstance(obj,dict) else str(obj)
        if k=='jdk.ObjectAllocationSample':
            value=v.get('weight');assert isinstance(value,(int,float)) and value>0
        else:value=1
        for phase,(a,b) in windows.items():
            n=None
            if k in WAITS:
                amount=max(0,min(t+dt,b)-max(t,a))
                if amount<=0:continue
            else:
                if not a<=t<b:continue
                amount=value
                if phase.startswith('survival-'):n=near_group(t)
            buckets[(phase,role,k)].add(amount,frames,name,lock,n)
    # consume trailing JSON so no broken pipe; parser stops at events-array end
    for _ in proc.stdout:pass
finally:
    proc.stdout.close()
    if proc.poll() is None:proc.wait(timeout=120)
assert proc.returncode==0
result={}
issues=[]
for phase,(a,b) in windows.items():
    rows={role:{k:bucket.export(k) for (ph,r,k),bucket in buckets.items() if ph==phase and r==role}
       for role in sorted({r for ph,r,k in buckets if ph==phase})}
    result[phase]={'startMs':a,'endMs':b,'seconds':(b-a)/1000,'roles':rows,'near':near_summary[phase]}
    if phase.startswith('survival-'):
        for k in ('jdk.ExecutionSample','jdk.ObjectAllocationSample'):
            if not sum(x.get(k,{}).get('events',0) for x in rows.values()):issues.append(phase+' missing '+k)
        if not any(x.get('jdk.ExecutionSample',{}).get('events',0)>0 for r,x in rows.items() if r in ('levelOwner','compute')):
            issues.append(phase+' owner/compute execution samples absent')
        if near_summary[phase]['matchedNativeSamples']<30:issues.append(phase+' insufficient paired native near samples')
# No positive wait event is mandatory: exact event config plus zero waits is a legitimate result.
if not counts['jdk.ExecutionSample'] or not counts['jdk.ObjectAllocationSample']:issues.append('execution/allocation recording empty')
if first>timeline['serverBeginMs']+15000 or last<windows['survival-sprint'][1]-1000 or last>timeline['profileDumpCompleteMs']+1000:issues.append('live recording does not span startup and full movement before native stop')
if not any(k.startswith('levelOwner ') for k in globalThreads) or not any(k.startswith('compute ') for k in globalThreads):
    issues.append('actual Level owner and compute JFR thread IDs not both observed')
paired=json.loads((P.parent/'paired-stage704.json').read_text()) if (P.parent/'paired-stage704.json').exists() else {}
with profile.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
assert sha==d['profileDump']['recordingSHA256'] and profile.stat().st_size==d['profileDump']['recordingBytes']
report={'scope':'native Stage703 diagnostic profile, actual local co-travel only; no Nexuz, no speed acceptance; timings profiled',
 'seed':d['seed'],'ownerJavaThreadId':owner_tid,'recordingSHA256':sha,'recordingBytes':profile.stat().st_size,
 'profileSettingsSHA':d['profileSettingsSHA'],'eventCounts':dict(counts),'threadEventCounts':dict(globalThreads),
 'recordingFirstEventMs':first,'recordingLastEventEndMs':last,'profileDump':d['profileDump'],'shutdownProfile':'NOT_MEASURED: snapshot taken before native stop; native shutdown raw/ACK/error gates retained separately','phases':result,'nearPairingUnmatchedRows':unmatched,'nativeNearSamples':samples,
 'issues':issues,'profileAttributionPass':not issues,'profiledFunctionalRawAckPass':paired.get('specificCombinedFunctionalProofPass',False),
 'strictMotionIndependent':paired.get('motionIssues',['missing functional comparison']),
 'limitations':['ExecutionSample and NativeMethodSample counts are sampling observations, not exact CPU nanoseconds. AllocationSample weight is sampled allocation estimate, not live heap.',
 'Monitor/park waits are durations clipped to phase overlap, never CPU; concurrent thread waits may exceed wall time. Idle FJP parks can be benign.',
 'Near samples correlated only within ±500ms; no per-chunk causal attribution, no inference that stack event caused a hole. Missing sample is unsampled.',
 'Exclusive nearest application category uses first matching stack frame. Driver durations are profiler-perturbed.'],
 'productionAcceptance':False}
(P/'jfr-attribution.json').write_text(json.dumps(report,indent=2,allow_nan=False))
print('P121_STAGE704_JFR',json.dumps({k:v for k,v in report.items() if k not in ('nativeNearSamples',)}),flush=True)
assert not issues,issues
