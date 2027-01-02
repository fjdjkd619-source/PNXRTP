#!/usr/bin/env python3
"""Independent Stage768 archive replay; does not import candidate verifier/analyzer."""
import collections,ctypes,ctypes.util,gzip,hashlib,io,json,math,re,statistics,struct,sys,zipfile
from pathlib import Path
C=ctypes.CDLL(ctypes.util.find_library('absl_crc32c') or 'libabsl_crc32c.so.20240722')
crc=getattr(C,'_ZN4absl7debian713ComputeCrc32cENS0_11string_viewE')
crc.argtypes=(ctypes.c_char_p,ctypes.c_size_t);crc.restype=ctypes.c_uint32
assert crc(b'123456789',9)==0xe3069283
SHA=lambda b:hashlib.sha256(b).hexdigest()
COORDS={(x,z) for x in range(4,8) for z in range(11,14)}
ANSI=re.compile(r'\x1b\[[0-?]*[ -/]*[@-~]')
KEYS=[f'section_{i}' for i in range(-4,20)]+['biome','blockEntities','extra']
FIELDS=('digest','ack','raw','biome','blockEntities','extra','records','sections','water0','water1','waterColumns')
ORDER={999:['off','on','on','off'],20261228:['on','off','off','on']}
def must(ok,message='invariant'):
    if not ok:raise AssertionError(message)
def fields(line):
    return dict(re.findall(r'(\w+)=([^\s]+)',line))
def nearly(a,b):
    return math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12)
def equivalent(a,b):
    if isinstance(a,dict):
        must(isinstance(b,dict) and a.keys()==b.keys(),'keys')
        for k in a:equivalent(a[k],b[k])
    elif isinstance(a,list):
        must(isinstance(b,list) and len(a)==len(b),'list')
        for x,y in zip(a,b):equivalent(x,y)
    elif isinstance(a,(int,float)) and not isinstance(a,bool):must(nearly(a,b),(a,b))
    else:must(a==b,(a,b))
def wal(z,prefix,seed,claimed):
    gz=z.read(prefix+'-stopped-wal.gz');data=gzip.decompress(gz)
    must((len(gz),SHA(gz),len(data),SHA(data))==(claimed['gzipSize'],claimed['gzipSha256'],claimed['rawSize'],claimed['rawSha256']))
    src=io.BytesIO(data);acks={};types=collections.Counter();seq=0
    while head:=src.read(8):
        must(len(head)==8)
        magic,n=struct.unpack('>II',head);must(magic==0x50584a31 and 14<=n<=134217720)
        body=src.read(n);tail=src.read(4);must(len(body)==n and len(tail)==4)
        must(crc(body,len(body))==int.from_bytes(tail,'big'),'independent Abseil CRC32C')
        ver,kind,idx=struct.unpack_from('>BBq',body);seq+=1
        must(ver==4 and idx==seq and kind in (1,2,3,4))
        types[kind]+=1
        if kind==4:
            ln=int.from_bytes(body[10:14],'big',signed=True);must(ln>=0)
            must(body[14:14+ln].decode()==f'world|{seed}|dimension=0')
            pos=14+ln;x,y,n=struct.unpack_from('>iii',body,pos);d=body[pos+12:].decode()
            must(n==len(d)==64 and re.fullmatch('[a-f0-9]{64}',d))
            k=f'{x},{y}';must(k not in acks or acks[k]==d);acks[k]=d
    must(src.tell()==len(data) and seq==claimed['frames'] and acks==claimed['allAcks'] and len(acks)==claimed['totalAcks'])
    must(claimed['fixedAcks']=={f'{x},{y}':acks[f'{x},{y}'] for x,y in COORDS})
    return {'frames':seq,'types':{str(k):v for k,v in sorted(types.items())},'rawSize':len(data),'rawSha256':SHA(data),'allAcks':acks},data
def raw(z,prefix,proof):
    evidence={}
    for coord in COORDS:
        x,y=coord;k=str(coord);values={};meta={}
        for key in KEYS:
            name=f'{prefix}-raw/{x}_{y}/{key}'
            have=[suffix for suffix in ('.bin','.absent') if name+suffix in z.namelist()]
            must(len(have)==1)
            b=z.read(name+have[0])
            if have[0]=='.absent':must(not b);b=None
            values[key]=b;meta[key]={'len':-1 if b is None else len(b),'sha256':None if b is None else SHA(b)}
        def frame(i,v):return struct.pack('>ii',i,-1 if v is None else len(v))+(b'' if v is None else v)
        p=proof[k]
        must(SHA(b''.join(frame(i,values[f'section_{i}']) for i in range(-4,20)))==p['raw'])
        must(sum(values[f'section_{i}'] is not None for i in range(-4,20))==p['sections'])
        for key in ('biome','blockEntities','extra'):must(SHA(frame(0,values[key]))==p[key])
        evidence[k]={'values':values,'meta':meta}
    return evidence
WORK={
 'featureStages':r'Terra feature stages completed count=(\d+) chunk=\((-?\d+), (-?\d+)\) pack=overworld$',
 'anchorApplying':r'Anchor writes applying chunk=\((-?\d+), (-?\d+)\) stagedBlocks=(\d+)$',
 'anchorApplied':r'Anchor writes applied chunk=\((-?\d+), (-?\d+)\)$',
 'anchorDurable':r'Anchor population durably completed chunk=\((-?\d+), (-?\d+)\)$',
 'applyReady':r'Cross-chunk apply ready chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]$',
 'prepared':r'Cross-chunk target prepared chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]$',
 'persisted':r'Cross-chunk target persisted chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]$',
 'projection':r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=[0-9a-f]{64}$'}
def native(z,prefix,phase):
    rows=[ANSI.sub('',l) for l in z.read(prefix+'-server.log').decode(errors='strict').splitlines()]
    must(not any('P121_STAGE764_COORDINATE_LOOKUP' in l for l in rows),'timed candidate trace not off')
    must(any(re.search(r'\[info\]\[gc\] Using G1$',l) for l in rows))
    events=collections.defaultdict(list);window={};projection={};persist={};prepare={}
    for i,line in enumerate(rows):
        if line.startswith('P121_STAGE765_PROBE '):
            event=line.split()[1];d=fields(line);must(d.get('phase')==phase)
            events[event].append(d)
            if event=='PHASE_WINDOW':must(d['boundary'] not in window);window[d['boundary']]=i
        m=re.search(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})$',line)
        if m:
            x,y,c,d=m.groups();coord=int(x),int(y)
            if coord in COORDS:
                must(coord not in projection)
                projection[coord]=(i,int(c),d)
        for tag,out in [('prepared',prepare),('persisted',persist)]:
            m=re.search(r'Cross-chunk target '+tag+r' chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]$',line)
            if m:
                coord=tuple(map(int,m.groups()))
                if coord in COORDS:must(coord not in out);out[coord]=i
    must(set(window)=={'start','end'} and window['start']<window['end'] and not events['ERROR'])
    timed=rows[window['start']:window['end']+1]
    result={}
    for key,regex in WORK.items():
        matches=[tuple(map(int,m.groups())) for l in timed if (m:=re.search(regex,l))]
        coords=[(m[1],m[2]) if key=='featureStages' else m[:2] for m in matches]
        result[key+'Rows']=len(matches);result[key+'Unique']=len(set(coords))
        if key=='featureStages':result['featureStagesTotal']=sum(m[0] for m in matches)
        if key=='anchorApplying':result['anchorStagedBlocks']=sum(m[2] for m in matches)
        if key=='projection':result['projectionCells']=sum(m[2] for m in matches)
    pauses=[];full=[]
    for l in timed:
        if re.search(r'\[info\]\[gc\].*GC\(\d+\).*Pause',l):
            m=re.search(r'([0-9.]+)ms$',l);must(m)
            pauses.append(float(m[1]))
            if 'Pause Full' in l:full.append(l)
    def single(k):
        a=events[k];must(len(a)==1,k);return a[0]
    def coordmap(k):
        out={}
        for d in events[k]:
            c=int(d['x']),int(d['z']);must(c not in out);out[c]=d
        must(set(out)==COORDS);return out
    a,b,c=map(coordmap,('REQUEST','READY','PROOF'))
    proof={};ready=[]
    for pos in COORDS:
        x,y=pos;p=c[pos];r=b[pos];q=a[pos]
        must(int(q['wave'])==int(r['wave'])==x-4 and q['preReady']==r['preReady'])
        must(all(r[k]=='true' for k in ('exact','lighting','available')) and r['pending']=='false' and int(r['wallNs'])>0)
        must(p['digest']==p['ack'])
        proof[str(pos)]={k:p[k] if k in FIELDS[:6] else int(p[k]) for k in FIELDS}
        ready.append(int(r['wallNs']))
    if phase=='fresh':must(set(projection)==set(persist)==COORDS and all(projection[k][0]<persist[k] for k in COORDS) and all(v['preReady']=='false' for v in a.values()))
    else:must(not projection and not persist and not prepare)
    workers={d['name']:{k:int(d[k]) for k in ('id','cpuNs','allocationBytes')} for d in events['WORKER']}
    must(len(events['WORKER'])==2 and set(workers)=={'ComputeThreadPool-thread-0','ComputeThreadPool-thread-1'} and len({d['id'] for d in workers.values()})==2 and all(min(d.values())>0 for d in workers.values()))
    must(single('WORKER_DONE')['valid']=='true' and single('GEN_BEGIN')['workers']=='2')
    g=single('GEN_DONE');must(g['targets']=='12')
    for k in ('ARMED','JOURNAL','DONE'):single(k)
    windows={d['boundary']:int(d['wallMs']) for d in events['PHASE_WINDOW']}
    return {'proof':proof,'projection':{str(k):{'cells':v[1],'sha256':v[2],'observations':1} for k,v in projection.items()},
            'wallNs':int(g['wallNs']),'processCpuNs':int(g['processCpuNs']),'ownerCpuNs':int(g['ownerCpuNs']),'ownerAllocationBytes':int(g['ownerAllocBytes']),
            'minLevelTps':float(g['minLevelTps']),'readyP95Ns':max(ready),'workers':workers,'computeAllocationBytes':sum(d['allocationBytes'] for d in workers.values()),
            'computeCpuNs':sum(d['cpuNs'] for d in workers.values()),'nativeWorkWindow':result,'gc':{'pauseMs':sum(pauses),'pauseCount':len(pauses),'pauseMaxMs':max(pauses,default=0),'fullGC':len(full)},
            'fullGcLines':full,'nativeMarkerMs':windows}
def host(phase,bounds,windows):
    must(set(bounds)==set(windows)=={'start','end'})
    for k,d in bounds.items():must(d['phase']==phase and d['markerMs']==windows[k] and 0<=d['observedMs']-d['markerMs']<=2000 and not d.get('error'))
    a,b=bounds['start'],bounds['end'];elapsed=(b['observedMs']-a['observedMs'])*1000;must(elapsed>0)
    delta={k:b['cpuStat'][k]-a['cpuStat'][k] for k in ('usage_usec','nr_periods','nr_throttled','throttled_usec')};must(min(delta.values())>=0)
    must(len(a['nativeCpuTicks'])==3 and a['nativeCpuTicks'].keys()==b['nativeCpuTicks'].keys())
    ticks=[y-x for k in a['nativeCpuTicks'] for x,y in zip(a['nativeCpuTicks'][k],b['nativeCpuTicks'][k],strict=True)];must(len(ticks)==24 and min(ticks)>=0 and sum(ticks)>0)
    return {'cpuDelta':delta,'observerElapsedUs':elapsed,'observerLagMs':[d['observedMs']-d['markerMs'] for d in (a,b)],
            'throttleFraction':delta['throttled_usec']/(3*elapsed),'irqStealFraction':sum(ticks[i] for i in range(24) if i%8 in (5,6,7))/sum(ticks)}
def gain(rows,get):
    a=[get(r) for r in rows if r['arm']=='off'];b=[get(r) for r in rows if r['arm']=='on']
    m,n=statistics.median(a),statistics.median(b)
    sa=abs(a[0]-a[1])/m;sb=abs(b[0]-b[1])/n;threshold=max(.10,sa+.05)
    adjacent=[]
    for i in (0,2):
        x,y=rows[i:i+2];old,new=(x,y) if x['arm']=='off' else (y,x)
        adjacent.append(1-get(new)/get(old))
    return {'off':a,'on':b,'medianOff':m,'medianOn':n,'offSpread':sa,'onSpread':sb,'relativeGain':1-n/m,'requiredGain':threshold,'adjacentGain':adjacent,'pass':1-n/m>=threshold and min(adjacent)>0}
def audit(blob,seed):
    expected={999:(12960172,'b10e3be29a50ce967401910bdc00f08dba8e34ca9adef6ac84daa5f8b87616bc'),
              20261228:(14578583,'dcc27a6901ff3a3eb7f3b6263783f8609f5fd558c726090d0273b6cb3d58be7b')}
    must((len(blob),SHA(blob))==expected[seed],'actual pinned archive mismatch')
    z=zipfile.ZipFile(io.BytesIO(blob));must(z.testzip() is None and len(z.namelist())==len(set(z.namelist())))
    result=json.loads(z.read('pair-evidence/stage768-balanced-proof.json'))
    must(result['seed']==seed and not result['productionAcceptance'] and not result['specificMaterialScreenPositive'] and result['order']==ORDER[seed])
    must(z.read('pair-evidence/order.txt').decode().splitlines()==ORDER[seed])
    pins=json.loads(z.read('build765-proof/final-artifact-pins.json'));reports=[];raw_baseline=None;proof_baseline=None;projection_baseline=None;allAck=None
    frames=0;rawBytes=0;fixedKeys=0;water={}
    for i,arm in enumerate(ORDER[seed]):
        repeat='first' if i<2 else 'second';base=f'pair-evidence/{repeat}/{arm}';pair=json.loads(z.read(f'pair-evidence/{repeat}/stage765-paired-proof.json'))
        must(pair['functionalPaired'] and not pair['issues'] and not pair['specificFixedWindowPositive'] and not pair['specificFreshProcessPositive'])
        d=json.loads(z.read(base+'/driver.json'));must(d['seed']==seed and d['arm']==arm and d['trace']=='false' and not d['failed'] and d['artifactPins']==pins)
        must(d['cgroup']=={'memory.max':'6442450944','memory.swap.max':'0','cpu.max':'300000 100000'} and len(d['cpuAffinity'])==3 and list(d['policy'])==['preparation','fresh','cold'] and len(set(d['policy'].values()))==1)
        claims=pair['arms'][arm];summary=result['arms'][i];must(claims['driver']==d and summary['arm']==arm)
        events=dict(l.split() for l in z.read(base+'/cgroup-memory-events.txt').decode().splitlines())
        peak=int(z.read(base+'/cgroup-memory-peak.txt'));must(events['oom']==events['oom_kill']=='0' and 0<peak<=6442450944 and peak==summary['peakMemoryBytes'])
        r={'arm':arm,'position':i+1,'peakMemoryBytes':peak}
        freshwal=None;freshAcks=None
        for phase in ('fresh','cold'):
            p=next(x for x in d['phases'] if x['phase']==phase)
            must(p['success'] and p['exit']==0 and p['graceful'] and p['actualJavaMembership']['cpus']==d['cpuAffinity'] and p['actualJavaMembership']['pid']>0)
            prefix=base+'/'+phase;n=native(z,prefix,phase)
            w,body=wal(z,prefix,seed,p['stoppedWal']);must(w==claims[phase]['independentWAL'])
            frames+=w['frames'];rawBytes+=w['rawSize']
            evidence=raw(z,prefix,n['proof']);fixedKeys+=len(evidence)*len(KEYS)
            must({k:v['meta'] for k,v in evidence.items()}==claims[phase]['independentRaw']==summary[phase]['raw'])
            if raw_baseline is None:raw_baseline=evidence;proof_baseline=n['proof']
            else:must(evidence==raw_baseline and n['proof']==proof_baseline,'actual all-eight raw bytes and water/ACK exact')
            if phase=='fresh':
                if projection_baseline is None:projection_baseline=n['projection']
                else:must(n['projection']==projection_baseline)
                freshwal=body;freshAcks=w['allAcks']
            else:must(body==freshwal and freshAcks==w['allAcks'],'own cold physical WAL bytes not changed')
            if allAck is None:allAck=w['allAcks']
            else:must(w['allAcks']==allAck,'all-eight exact full ACK maps')
            must(all(w['allAcks'][f'{x},{y}']==n['proof'][str((x,y))]['ack'] for x,y in COORDS))
            n['host']=host(phase,p['hostBoundaries'],n['nativeMarkerMs'])
            n['computeAllocationPerFeatureStage']=n['computeAllocationBytes']/n['nativeWorkWindow']['featureStagesTotal'] if phase=='fresh' else None
            expected=summary[phase]
            for k in ('wallNs','processCpuNs','ownerCpuNs','ownerAllocationBytes','minLevelTps','readyP95Ns','workers','computeAllocationBytes','computeCpuNs','nativeWorkWindow','computeAllocationPerFeatureStage','gc','host'):
                equivalent(n[k],expected[k])
            must(n['proof']==expected['fixedProof'] and n['projection']==expected['prephysics'])
            water[phase]=[sum(v['water0'] for v in n['proof'].values()),sum(v['water1'] for v in n['proof'].values()),sum(v['waterColumns'] for v in n['proof'].values())]
            r[phase]={k:v for k,v in n.items() if k not in ('proof','projection','workers')}
            r[phase]['walFrames']=w['frames'];r[phase]['walRawSize']=w['rawSize'];r[phase]['walRawSha256']=w['rawSha256'];r[phase]['ackCount']=len(w['allAcks'])
        reports.append(r)
    gains={'freshWallNs':gain(reports,lambda r:r['fresh']['wallNs']),'freshProcessCpuNs':gain(reports,lambda r:r['fresh']['processCpuNs']),
           'freshComputeAllocationPerFeatureStage':gain(reports,lambda r:r['fresh']['computeAllocationPerFeatureStage'])}
    equivalent(gains,result['gains'])
    issues=set()
    for k,v in gains.items():
        if not v['pass']:issues.add('material balanced gain not established '+k)
    for p in ('fresh','cold'):
        for r in reports:
            x=r[p]
            if x['gc']['fullGC'] or x['host']['throttleFraction']>.10 or x['host']['irqStealFraction']>.05 or x['gc']['pauseMs']/(x['wallNs']/1e6)>.10:issues.add('abnormal host throttle/IRQ/steal/GC '+p)
        keys=reports[0][p]['nativeWorkWindow']
        for k in keys:
            v=[r[p]['nativeWorkWindow'][k] for r in reports]
            rr=(max(v)-min(v))/min(v) if min(v)>0 else (0 if max(v)==0 else None)
            equivalent({'values':v,'relativeRange':rr},result['sameWorkCounts'][p][k])
            if rr is None or rr>.05:issues.add('actual non-target stage work differs >5% '+p+'/'+k)
    for k,v in result['regressions'].items():
        if k=='peakMemoryBytes':values=[r[k] for r in reports];higher=False
        else:
            p='fresh' if k.startswith('fresh') else 'cold';metric=k[len(p):];values=[r[p][metric] for r in reports];higher=metric=='minLevelTps'
        a=[v for r,v in zip(reports,values) if r['arm']=='off'];b=[v for r,v in zip(reports,values) if r['arm']=='on']
        m,n=statistics.median(a),statistics.median(b);worsening=1-n/m if higher else n/m-1
        limit=max(.10,abs(a[0]-a[1])/m,abs(b[0]-b[1])/n)
        equivalent({'off':a,'on':b,'medianOff':m,'medianOn':n,'worsening':worsening,'limit':limit,'pass':worsening<=limit},v)
        if worsening>limit:issues.add('material regression '+k)
    must(issues==set(result['issues']),('issues',issues,result['issues']))
    return {'archiveBytes':len(blob),'archiveSHA256':SHA(blob),'archiveMembers':len(z.namelist()),'seed':seed,'nativeOrder':ORDER[seed],
            'physicalWALFrames':frames,'physicalWALBytes':rawBytes,'rawCapturedKeyValues':fixedKeys,'allEightRawBytesExact':True,'allEightFullAckMapsExact':True,'fixedAckCount':12,'fullAckCount':len(allAck),
            'eachOwnColdWALExact':True,'fixedFreshProjectionsExact':True,'waterLayerCounts':water,'issues':sorted(issues),'gains':gains,'regressions':result['regressions'],'arms':reports,'selected':False}
if __name__=='__main__':
    seed=int(sys.argv[1]);blob=sys.stdin.buffer.read() if len(sys.argv)==2 else Path(sys.argv[2]).read_bytes()
    print(json.dumps(audit(blob,seed),sort_keys=True,allow_nan=False))
