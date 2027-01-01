#!/usr/bin/env python3
"""Actual plugin coexistence attribution on Stage659 isolated grounded protocol fixture."""
import collections,json,math,re,sys
from pathlib import Path
KEYS={
 'ENABLED':'nearMode speed mode atMs',
 'START':'nearMode speed mode requests pending atMs',
 'STOP':'automatic running requests completed failures pending atMs',
 'NATIVE_ENTRY':'id x z pending suspended flight hadCompleteDemand near memory tps atMs',
 'TRACE_ERROR':'id reason atMs',
 'ISSUE':'id x z tick elapsed interval memory tps ownPending cap pending suspended flight nearPriority near storage atMs',
 'CANCEL':'id reason atMs',
 'RESULT':'id success error atMs',
 'PROBE_READY':'tick rows epochMatch atMs',
 'PROBE_SUBMIT':'tick rows atMs',
 'NO_TARGET':'tick corridor atMs',
}
GUARDS={
 'MEMORY_TPS':'reason tick memory tps ownPending atMs',
 'HYSTERESIS':'reason tick memory tps ownPending atMs',
 'EMPTY':'reason tick memory tps ownPending atMs',
 'QUEUE':'reason tick memory tps ownPending pending suspended flight nearPriority atMs',
 'ALLOW':'reason tick memory tps ownPending pending suspended flight nearPriority cap corridor atMs',
}
BOOL={'nearMode','automatic','running','hadCompleteDemand','near','nearPriority','success','error','epochMatch'}
STR={'reason','storage','mode'}
def parse(raw):
    rows=collections.defaultdict(list)
    for line in raw.splitlines():
        if 'P121_STAGE668_' not in line or 'P121_STAGE668_ROUTE_' in line:continue
        assert line.count('P121_STAGE668_')==1,('multiple marks',line[:250])
        tail=line.split('P121_STAGE668_',1)[1]
        parts=tail.split()
        kind=parts[0];assert kind in KEYS or kind=='GUARD',('unexpected trace',tail)
        row={}
        for field in parts[1:]:
            k,v=field.split('=',1);assert k not in row
            if k in BOOL:
                assert v in ('true','false');row[k]=v=='true'
            elif k in STR:row[k]=v
            elif k=='tps':
                row[k]=float(v);assert math.isfinite(row[k]) and row[k]>=0
            else:
                row[k]=int(v)
                assert k in ('x','z') or row[k]>=0,(k,v)
        expected=(GUARDS[row['reason']] if kind=='GUARD' else KEYS[kind]).split()
        assert list(row)==expected,('trace field mismatch',kind,row,expected)
        rows[kind].append(row)
    return rows
def by_id(rows):
    result={}
    for x in rows:
        assert x['id'] not in result,('duplicate trace id',x)
        result[x['id']]=x
    return result
def target(row):return (row['x'],row['z'])
def nearest(samples,at):
    if not samples:return None
    t,used,maxMem=min(samples,key=lambda r:abs(r[0]-at))
    if abs(t-at)>1000 or maxMem!=6442450944 or not 0<=used:return None
    return {'atMs':t,'deltaMs':abs(t-at),'percent':100*used/maxMem}
def pressure_allowed(x,one=False):
    nearPriority=x['pending']>32 and x['memory']<65 and x['tps']>=19 and x['near']
    return x['memory']<75 and x['tps']>=18 and x['suspended']<=8 and x['flight']<=2 and (x['pending']<=32 or nearPriority)
def issue_valid(x):
    expectedCap=1 if x['memory']>=65 or x['nearPriority'] else 2
    expectedInt=8 if x['memory']>=65 else 4 # pinned config speed 1
    return pressure_allowed(x) and x['cap']==expectedCap and x['interval']==expectedInt and x['elapsed']>=x['interval'] and x['ownPending']<x['cap'] and x['nearPriority']==(x['pending']>32 and x['memory']<65 and x['tps']>=19) and (not x['nearPriority'] or x['near']) and x['storage'] in ('MISSING','INCOMPLETE')
def guard_valid(x):
    reason=x['reason']
    if reason=='MEMORY_TPS':return x['memory']>=75 or x['tps']<18
    if reason=='HYSTERESIS':return x['memory']>=65 or x['tps']<19
    if reason=='EMPTY':return x['memory']<75 and x['tps']>=18
    near=x['pending']>32 and x['memory']<65 and x['tps']>=19
    reject=(x['pending']>32 and not near) or x['suspended']>8 or x['flight']>2
    if x['nearPriority']!=near or x['memory']>=75 or x['tps']<18:return False
    if reason=='QUEUE':return reject
    return not reject and x['cap']==(1 if x['memory']>=65 or near else 2) and 0<x['corridor']<=24
def read_receives(path):
    hits={}
    for line in path.read_text(errors='replace').splitlines():
        if 'LOCAL_RECEIVED_COORD ' not in line:continue
        m=re.fullmatch(r'LOCAL_RECEIVED_COORD (-?\d+) (-?\d+) bytes=(\d+) atNanos=(\d+) wallMs=(\d+)',line)
        assert m,('malformed client delivery row',line[:250])
        x,z,b,n,t=map(int,m.groups());assert b>0 and (x,z) not in hits
        hits[x,z]=t
    return hits
def route_proof(raw):
    out={'raw':collections.defaultdict(list),'ack':collections.defaultdict(list)}
    for line in raw.splitlines():
        if 'P121_STAGE668_ROUTE_' not in line:continue
        row=line.split('P121_STAGE668_ROUTE_',1)[1]
        m=re.fullmatch(r'RAW x=(-?\d+) z=(-?\d+) cells=(\d+) sha=([0-9a-f]{64}) atMs=(\d+)',row)
        if m:
            x,z,cells,h,t=m.groups();assert int(cells)>0
            kind='raw';value=[int(cells),h]
        else:
            m=re.fullmatch(r'ACK x=(-?\d+) z=(-?\d+) sha=([0-9a-f]{64}) atMs=(\d+)',row)
            assert m,('malformed route proof',row)
            x,z,h,t=m.groups();kind='ack';value=[h]
        xy=(int(x),int(z));assert max(map(abs,xy))<=32 and int(t)>0
        out[kind][xy].append((int(t),value))
    return out

def target_proof(proof,xy,entry):
    # Existing verified native durable proof calls, never infer persistence from receipt alone.
    raw=proof['raw'].get(xy,[]);ack=proof['ack'].get(xy,[])
    if not raw or not ack:return None
    if len({tuple(v) for _,v in raw})!=1 or len({tuple(v) for _,v in ack})!=1:return None
    for a,v in raw:
        for b,w in ack:
            if entry<=a<=b:return {'raw':v,'ack':w,'rawAtMs':a,'ackAtMs':b}
    return None

def scout_evidence(root,native):
    intervals={};rows={};problems=[]
    for p in root.glob('R16Fixture*.log'):
        name=p.stem;s=p.read_text(errors='replace')
        def one(pat):
            m=re.findall(pat,s,re.M);return int(m[0]) if len(m)==1 else None
        main=one(r'^LOCAL_STAGE668_MAIN_COMPLETE atMs=(\d+)$')
        idleA=one(r'^LOCAL_STAGE668_IDLE_BEGIN atMs=(\d+)$')
        idleB=one(r'^LOCAL_STAGE668_IDLE_END atMs=(\d+)$')
        scoutA=one(r'^LOCAL_MOTION_PHASE_START mode=survival-scout [^\n]*wallMs=(\d+)$')
        scoutB=one(r'^LOCAL_MOTION_PHASE_END mode=survival-scout [^\n]*wallMs=(\d+)$')
        q=native['players'].get(name,{}).get('stage668Scout',[])
        if not (None not in (main,idleA,idleB,scoutA,scoutB) and main<=idleA<=idleB<=scoutA<scoutB and idleB-idleA>=35000 and scoutB-scoutA>=63000 and len(q)==1):
            problems.append([name,'missingOrIncompleteDiagnostic']);continue
        p=q[0]
        if not (p['actualNetBlocks']>=20 and p['sampleCount']>=30 and p['survivalSamples']==p['sampleCount'] and not p['flyingSamples'] and p['minNativeHealth']>0 and p['groundedSamples']>=0.60*p['sampleCount'] and p['sprintSamples']<=1 and p['minNear3x3']==p['minNativeReady']==p['minNativeUsed']==9 and len(p['edgeMotion'])==3 and p['edgeMotion'][0]>0):
            problems.append([name,'nativeScoutMotionNotProven'])
        intervals[name]={'mainDone':main,'idleStart':idleA,'idleEnd':idleB,'scoutStart':scoutA,'scoutEnd':scoutB}
        rows[name]=p
    if len(intervals)!=2 or len(rows)!=2:
        return {'valid':False,'intervals':intervals,'problems':problems or ['twoActualPlayersRequired']}
    a,b=rows.values()
    distances=[]
    for x in a['nativeSamples']:
        if not b['nativeSamples']:continue
        y=min(b['nativeSamples'],key=lambda t:abs(t['atMs']-x['atMs']))
        if abs(x['atMs']-y['atMs'])<=1500:distances.append(math.hypot(x['x']-y['x'],x['z']-y['z']))
    av,bv=a['netVector'],b['netVector'];denom=math.hypot(*av)*math.hypot(*bv)
    cosine=sum(x*y for x,y in zip(av,bv))/denom if denom else -1
    if len(distances)<20 or max(distances,default=999)>48 or cosine<.5:problems.append('scoutCoTravel')
    idleStart=max(v['idleStart'] for v in intervals.values());idleEnd=min(v['idleEnd'] for v in intervals.values())
    start=max(v['scoutStart'] for v in intervals.values());end=min(v['scoutEnd'] for v in intervals.values())
    if idleEnd-idleStart<30000 or end-start<58000:problems.append('diagnosticOverlap')
    return {'valid':not problems,'intervals':intervals,'problems':problems,'idleStart':idleStart,'idleEnd':idleEnd,'scoutStart':start,'scoutEnd':end,
            'players':{name:{k:q[k] for k in ('actualNetBlocks','packetRate','groundedSamples','sampleCount','minNear3x3','minNativeHealth')} for name,q in rows.items()},
            'matchedNativeSamples':len(distances),'maxSeparation':max(distances,default=None),'directionCosine':cosine}

def analyze(root,mode):
    control=json.loads((root/'pregen-control.json').read_text())
    native=json.loads((root/'result.json').read_text())
    assert control['mode']==mode and control['motionArmedAtMs'] and not control['memoryErrors']
    fresh=parse((root/'server.log').read_text(errors='replace'))
    cold=parse((root/'cold-server.log').read_text(errors='replace'))
    for run in (fresh,cold):
        assert len(run['ENABLED'])==1 and run['ENABLED'][0]['mode']=='TRAVEL' and run['ENABLED'][0]['nearMode'] and run['ENABLED'][0]['speed']==1
    assert not any(v for k,v in cold.items() if k!='ENABLED'),'plugin not idle in cold reconnect'
    clients={p.stem:read_receives(p) for p in root.glob('R16Fixture*.log')}
    assert clients and all(clients.values())
    scout=scout_evidence(root,native)
    proof=route_proof((root/'server.log').read_text(errors='replace'))
    if mode=='off':
        assert control['startRequestedAtMs'] is None and control['stopRequestedAtMs'] is None
        assert not any(v for k,v in fresh.items() if k!='ENABLED'),'OFF not idle'
        return {'observedIdle':True,'issues':0,'ownerEntries':0,'nativeCompletions':0,'positive':[],
                'survivalGate':native['survivalMotionGate'],'nativeFunctional':native['functionalPass'],'nativeRecovery':native['combinedRecoveryAcceptance'],'inventoryAcceptance':native.get('inventoryAcceptance',False),'scout':scout}
    starts=fresh['START'];stops=fresh['STOP']
    assert len(starts)==1 and starts[0]['mode']=='TRAVEL' and starts[0]['nearMode'] and starts[0]['speed']==1 and starts[0]['requests']==starts[0]['pending']==0
    assert control['motionArmedAtMs']<=control['startRequestedAtMs']<=starts[0]['atMs']
    assert control['stopRequestedAtMs'] is not None and not control.get('stopError')
    assert any(not x['automatic'] and x['atMs']>=control['stopRequestedAtMs'] for x in stops)
    start=starts[0]['atMs'];stop=min(x['atMs'] for x in stops)
    assert fresh['GUARD'] and all(guard_valid(x) and start<=x['atMs']<=stop for x in fresh['GUARD'])
    issues=by_id(fresh['ISSUE']);entries=by_id(fresh['NATIVE_ENTRY']);results=by_id(fresh['RESULT']);cancels=by_id(fresh['CANCEL'])
    assert sorted(issues)==list(range(1,len(issues)+1))
    assert set(entries)<=set(issues) and set(results)<=set(entries) and set(cancels)<=set(issues) and not set(cancels)&set(entries)
    violations=[];memory=[];positive=[]
    guardMemory=[dict(reason=x['reason'],tick=x['tick'],plugin=x['memory'],nested=nearest(control['memorySamples'],x['atMs'])) for x in fresh['GUARD']]
    if any(x['nested'] is None for x in guardMemory):violations.append(['guardNestedMemoryUnknown'])
    idleProof=scout.get('idleStart',0)>0 and sum(x['reason']=='EMPTY' and scout['idleStart']+2000<=x['atMs']<=scout['idleEnd'] for x in fresh['GUARD'])>=5 and not any(scout['idleStart']+2000<=x['atMs']<=scout['idleEnd'] for x in issues.values())
    guard_by_tick={x['tick']:x for x in fresh['GUARD'] if x['reason']=='ALLOW'}
    for i,x in issues.items():
        assert start<=x['atMs']<=stop
        guard=guard_by_tick[x['tick']]
        assert all(x[k]==guard[k] for k in ('memory','tps','ownPending','pending','suspended','flight','nearPriority','cap'))
        if not issue_valid(x):violations.append(['producerPolicy',i])
        if i>1 and x['tick']-issues[i-1]['tick']<x['interval']:violations.append(['rate',i])
        nested=nearest(control['memorySamples'],x['atMs'])
        memory.append({'kind':'issue','id':i,'pluginPercent':x['memory'],'nested':nested})
        if nested is None or nested['percent']>=75 or (nested['percent']>=65 and (x['cap']>1 or x['interval']<8 or x['nearPriority'])):violations.append(['nestedMemoryAtIssueUnknownOrPolicyDiffers',i])
        if i not in entries:continue
        e=entries[i];assert target(x)==target(e) and e['atMs']>=x['atMs']
        # Queue and demand fields remain diagnostic snapshots, not atomic admission locks.
        if not pressure_allowed(e) or (e['pending']>32 and x['cap']>1) or (x['nearPriority'] and not e['near']):violations.append(['ownerPressureSnapshot',i])
        nested=nearest(control['memorySamples'],e['atMs'])
        memory.append({'kind':'owner','id':i,'pluginPercent':e['memory'],'nested':nested})
        if nested is None or nested['percent']>=75 or (nested['percent']>=65 and (x['cap']>1 or x['interval']<8 or e['pending']>32)):violations.append(['nestedMemoryAtEntryUnknownOrPolicyDiffers',i])
        if i not in results:continue
        r=results[i];assert r['atMs']>=e['atMs']
        if not r['success'] or r['error'] or e['hadCompleteDemand']:continue
        # Exact client first-delivery timestamp on same host, not inferred from speed;
        # correlation only (ordinary native demands may coalesce/race with this invocation).
        xy=target(e);key=','.join(map(str,xy))
        delivered={name:hits[xy] for name,hits in clients.items() if xy in hits and hits[xy]>=e['atMs']}
        durable=target_proof(proof,xy,e['atMs'])
        if delivered and durable:
            inScout=scout.get('valid',False) and scout['scoutStart']<=x['atMs']<=scout['scoutEnd']
            positive.append({'id':i,'coord':list(xy),'entryAtMs':e['atMs'],'completedAtMs':r['atMs'],'firstDeliveryAtMs':delivered,'inScout':inScout,**durable})
    if fresh['TRACE_ERROR']:violations.append(['traceError',fresh['TRACE_ERROR']])
    if any(x['automatic'] for x in stops):violations.append(['automaticStop',stops])
    if any(x['error'] for x in results.values()):violations.append(['nativeFutureError',list(results.values())])
    if any(x['failures'] for x in stops):violations.append(['pluginFailure',stops])
    return {'startObserved':True,'stopObserved':True,'issues':len(issues),'ownerEntries':len(entries),
            'entryWithoutAlreadyCompleteDemand':sum(not x['hadCompleteDemand'] for x in entries.values()),
            'nativeCompletions':sum(x['success'] and not x['error'] for x in results.values()),
            'cancelledBeforeEntry':len(cancels),'guards':dict(collections.Counter(x['reason'] for x in fresh['GUARD'])),
            'issuesDetail':list(issues.values()),'entryDetail':list(entries.values()),'resultsDetail':list(results.values()),
            'sampledMemory':memory,'guardMemory':guardMemory,'probeEvents':{k:fresh[k] for k in ('PROBE_READY','PROBE_SUBMIT','NO_TARGET')},'violations':violations,'positive':positive,
            'scout':scout,'idleProof':bool(idleProof),'nativeRecovery':native['combinedRecoveryAcceptance'],'inventoryAcceptance':native.get('inventoryAcceptance',False),
            'survivalGate':native['survivalMotionGate'],'nativeFunctional':native['functionalPass'],
            'players':{name:[{k:r[k] for k in ('mode','packetRate','actualNetBlocks','window6sBelowSix','minNear3x3','sampleCount','groundedSamples')} for r in p['phases']] for name,p in native['players'].items()},
            'tps':native['minTickTps'],'p95':native['p95TickIntervalMs']}
def positive_gate(out,equivalent):
    return equivalent and any(x['inScout'] for x in out['on'].get('positive',[])) and out['on'].get('idleProof',False) and out['on'].get('scout',{}).get('valid',False) and out['off'].get('scout',{}).get('valid',False) and out['on'].get('inventoryAcceptance',False) and out['off'].get('inventoryAcceptance',False) and not out['on'].get('violations') and 'traceError' not in out['on'] and out['off'].get('observedIdle',False) and out['on'].get('nativeFunctional',False) and out['off'].get('nativeFunctional',False) and out['on'].get('nativeRecovery',False) and out['off'].get('nativeRecovery',False)
def selftest():
    x=parse('P121_STAGE668_ISSUE id=1 x=-2 z=3 tick=4 elapsed=4 interval=4 memory=40 tps=20.0 ownPending=0 cap=2 pending=16 suspended=2 flight=1 nearPriority=false near=false storage=MISSING atMs=100')['ISSUE'][0]
    assert issue_valid(x)
    assert not issue_valid(dict(x,flight=3)) and not issue_valid(dict(x,ownPending=2)) and not issue_valid(dict(x,pending=33))
    near=dict(x,pending=33,nearPriority=True,near=True,cap=1)
    assert issue_valid(near) and not issue_valid(dict(near,near=False))
    assert nearest([[100,3000000,6442450944]],100)['percent']<1 and nearest([[100,1,1]],100) is None and nearest([[100,1,6442450944]],2000) is None
    try:parse('P121_STAGE668_RESULT id=1 success=true error=false junk=true atMs=1')
    except (AssertionError,ValueError):pass
    else:raise AssertionError('malformed marker accepted')
    # Synthetic parser/decision matrix only; never reported as native evidence.
    raw='P121_STAGE668_ROUTE_RAW x=7 z=-6 cells=100 sha='+'a'*64+' atMs=110\nP121_STAGE668_ROUTE_ACK x=7 z=-6 sha='+'b'*64+' atMs=111'
    p=route_proof(raw);assert target_proof(p,(7,-6),100) and not target_proof(p,(7,-6),112)
    assert not target_proof(route_proof(raw+'\n'+raw.replace('a'*64,'c'*64)),(7,-6),100)
    try:route_proof(raw.replace('x=7','x=33'))
    except AssertionError:pass
    else:raise AssertionError('unbounded route proof accepted')
    class Fake:
        def __init__(self,name,db):self.name=name;self.db=db
        @property
        def stem(self):return self.name.rsplit('.',1)[0]
        def __truediv__(self,key):return Fake(key,self.db)
        def read_text(self,**kwargs):return self.db[self.name]
        def glob(self,pattern):return [Fake(k,self.db) for k in self.db if k.startswith('R16Fixture') and k.endswith('.log')]
    enabled='P121_STAGE668_ENABLED nearMode=true speed=1 mode=TRAVEL atMs=0\n'
    ctrl={'mode':'on','motionArmedAtMs':1,'startRequestedAtMs':2,'stopRequestedAtMs':200,'memorySamples':[[100,2000000000,6442450944],[110,2000000000,6442450944]],'memoryErrors':[]}
    native={'survivalMotionGate':False,'functionalPass':True,'combinedRecoveryAcceptance':True,'fixedRawProof':{'-2,3':['100','a'*64]},'fixedAckProof':{'-2,3':['b'*64]},'players':{},'minTickTps':17,'p95TickIntervalMs':1000}
    db={'pregen-control.json':json.dumps(ctrl),'result.json':json.dumps(native),'cold-server.log':enabled,
        'R16FixtureA.log':'LOCAL_RECEIVED_COORD -2 3 bytes=32 atNanos=925 wallMs=120\n',
        'server.log':enabled+
          'P121_STAGE668_START nearMode=true speed=1 mode=TRAVEL requests=0 pending=0 atMs=3\n'+
          'P121_STAGE668_GUARD reason=ALLOW tick=4 memory=40 tps=20.0 ownPending=0 pending=16 suspended=2 flight=1 nearPriority=false cap=2 corridor=8 atMs=99\n'+
          'P121_STAGE668_ISSUE id=1 x=-2 z=3 tick=4 elapsed=4 interval=4 memory=40 tps=20.0 ownPending=0 cap=2 pending=16 suspended=2 flight=1 nearPriority=false near=false storage=MISSING atMs=100\n'+
          'P121_STAGE668_NATIVE_ENTRY id=1 x=-2 z=3 pending=16 suspended=2 flight=1 hadCompleteDemand=false near=false memory=40 tps=20.0 atMs=110\n'+
          'P121_STAGE668_RESULT id=1 success=true error=false atMs=115\n'+
          'P121_STAGE668_ROUTE_RAW x=-2 z=3 cells=100 sha='+'a'*64+' atMs=111\n'+
          'P121_STAGE668_ROUTE_ACK x=-2 z=3 sha='+'b'*64+' atMs=112\n'+
          'P121_STAGE668_STOP automatic=false running=true requests=1 completed=1 failures=0 pending=0 atMs=201\n'}
    good=analyze(Fake('',db),'on');assert len(good['positive'])==1 and not good['violations'] and not good['survivalGate'] and good['nativeRecovery']
    decisive=dict(on=dict(good,positive=[{'inScout':True}],idleProof=True,scout={'valid':True},inventoryAcceptance=True),
                  off={'observedIdle':True,'nativeFunctional':True,'nativeRecovery':True,'inventoryAcceptance':True,'scout':{'valid':True}})
    assert positive_gate(decisive,True) and not positive_gate(decisive,False)
    for k in ('idleProof','inventoryAcceptance','nativeRecovery','nativeFunctional'):
        bad=dict(decisive,on=dict(decisive['on'],**{k:False}));assert not positive_gate(bad,True)
    duplicate=dict(db,**{'server.log':db['server.log'].replace('hadCompleteDemand=false','hadCompleteDemand=true')})
    assert not analyze(Fake('',duplicate),'on')['positive']
    late=dict(db,**{'R16FixtureA.log':db['R16FixtureA.log'].replace('wallMs=120','wallMs=109')})
    assert not analyze(Fake('',late),'on')['positive']
    noAck=dict(db,**{'server.log':re.sub(r'P121_STAGE668_ROUTE_ACK[^\n]*\n','',db['server.log'])})
    assert not analyze(Fake('',noAck),'on')['positive']
    high=dict(ctrl,memorySamples=[[100,4500000000,6442450944],[110,4500000000,6442450944]])
    unsafe=dict(db,**{'pregen-control.json':json.dumps(high)})
    assert analyze(Fake('',unsafe),'on')['violations']
    idle=dict(db,**{'pregen-control.json':json.dumps(dict(ctrl,mode='off',startRequestedAtMs=None,stopRequestedAtMs=None)),'server.log':enabled})
    assert analyze(Fake('',idle),'off')['observedIdle']
    print('P121_STAGE668_ANALYZER_CONTRACT_PASS')
if __name__=='__main__':
    if sys.argv[1:] == ['--selftest']:selftest();raise SystemExit(0)
    root=Path(sys.argv[1]);out={'scope':'native protocol surrogate, exact plugin scheduling plus fixture telemetry; not Nexuz/real mobile; correlation, not sole attribution'}
    for m in ('off','on'):
        try:out[m]=analyze(root/m,m)
        except (AssertionError,KeyError,OSError,ValueError,TypeError) as e:out[m]={'traceError':str(e)}
    # Supplementary completed route witness, independent of the fixed ±4 gate.
    # No proof from an unverified/missing coordinate, no mismatch ignored.
    routeMaps={}
    for m in ('off','on'):
        p=route_proof((root/m/'server.log').read_text(errors='replace'))
        routeMaps[m]={k:{xy:{tuple(v) for _,v in values} for xy,values in p[k].items()} for k in ('raw','ack')}
    equiv={}
    for k in ('raw','ack'):
        a,b=routeMaps['off'][k],routeMaps['on'][k]
        common=a.keys()&b.keys()
        bad=[list(xy) for xy in sorted(common) if a[xy]!=b[xy]]
        inconsistent={m:[list(xy) for xy,v in routeMaps[m][k].items() if len(v)!=1] for m in ('off','on')}
        equiv[k]={'common':len(common),'off':len(a),'on':len(b),'mismatch':bad,'inconsistent':inconsistent}
    out['routeEquivalence']=equiv
    equivalent=all(not v['mismatch'] and not any(v['inconsistent'].values()) for v in equiv.values())
    out['positivePass']=positive_gate(out,equivalent)
    (root/'stage668-actual.json').write_text(json.dumps(out,indent=2,sort_keys=True))
    print('P121_STAGE668_ACTUAL',json.dumps(out,sort_keys=True))
    assert out['positivePass'],'actual plugin admission+completed+client delivery+raw/ACK or pressure proof absent; inconclusive/rejected, not release'
