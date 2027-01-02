#!/usr/bin/env python3
"""Stage761 diagnostic-only early event witness. Strict Stage735b result is separate, never waived."""
import collections,ctypes,importlib.util,json,os,pathlib,re,sys
SOURCE=pathlib.Path("recovery-r16/candidates/stage743-native-barrier-blockers/analyze.py")
spec=importlib.util.spec_from_file_location("stage743_exact",SOURCE)
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
ARMS=old.ARMS;PHASES=old.PHASES;NAMES=old.NAMES;req=old.req
BASE=re.compile(r'^P121_STAGE760_EVENT phase=(PRESPAWN_VIEW|SPAWNED_VIEW) root=(-?\d+),(-?\d+) target=(-?\d+),(-?\d+) anchor=(-?\d+),(-?\d+) acceptedWallMs=(\d+) ownerSnapshotAgeMs=(\d+) ownerSent=(\d+) ownerThreshold=(\d+) motionMarkerArmed=(true|false) eventPool=(PRE_MOTION|MOTION) (.*)$')
ACTION=re.compile(r'^result=(LAUNCH|DEFER|DEFER_COUNT_MISMATCH|NO_ACTION|NO_ACTION_PREVIOUS_REFILL) success=(true|false) requestIdentity=(-?\d+) candidateIdentity=(-?\d+) requestBornNanos=(-?\d+) anchorState=(0|2) stateAgeMs=(\d+) priorDeferrals=(\d+) afterDeferrals=(-?\d+) candidateIndex=(\d+) nativeAllowance=(\d+) rootStateAtNative=(\d+) rootIdentity=(-?\d+) targetIdentity=(-?\d+) barrierIdentity=(-?\d+) ownerIdentity=(-?\d+) eventToNativeMs=(\d+) currentOwnerAgeMs=(\d+) wallMs=(\d+)$')
DECLINE=re.compile(r'^result=(EXPIRED|CANDIDATE_CAP_OR_BUDGET|OWNER_CHANGED|EARLY_ROOT_OR_TARGET_CHANGED|BINDING_CHANGED|ADAPTER_BUSY|ACCEPTED_EVENT_RACED|OWNER_OR_PHYSICAL_RACED|CANDIDATE_TYPE|REQUEST_TYPE|ANCHOR_PHYSICAL_RACED|ONLY_OLD_REQUEST|EVENT_REPLACED|NO_MATCHING_VIABLE_CANDIDATE|ROOT_RACED|EXPIRED_DURING_OBSERVE) attempts=(\d+) wallMs=(\d+)$')
def parse(line):
    m=BASE.fullmatch(line);req(m,'malformed exact early event')
    phase,rx,rz,tx,tz,ax,az,accepted,owner_age,sent,threshold,armed,pool,rest=m.groups()
    rx,rz,tx,tz,ax,az,accepted,owner_age,sent,threshold=map(int,(rx,rz,tx,tz,ax,az,accepted,owner_age,sent,threshold))
    req(max(abs(rx-tx),abs(rz-tz))==1 and all(-2147483648<=v<=2147483647 for v in (rx,rz,tx,tz,ax,az)), 'actual root/target proximity and coordinate range')
    req(0<accepted and 0<=owner_age<=3250 and sent>=0 and threshold>0,'accepted event owner/time bounds')
    req((pool=='MOTION')==(armed=='true' and phase=='SPAWNED_VIEW'),'reserved marker/owner pool predicate')
    row={'phaseOwner':phase,'root':[rx,rz],'target':[tx,tz],'anchor':[ax,az],'acceptedWallMs':accepted,
         'ownerSnapshotAgeMs':owner_age,'ownerSent':sent,'ownerThreshold':threshold,'markerArmed':armed=='true','pool':pool,'positive':False}
    if d:=DECLINE.fullmatch(rest):
        result,attempts,wall=d.groups();attempts=int(attempts);wall=int(wall)
        req(0<=attempts<=3 and wall>=accepted,'bounded decline')
        return dict(row,result=result,attempts=attempts,wallMs=wall)
    a=ACTION.fullmatch(rest);req(a,'malformed native action identity')
    result,success,rid,cid,born,state,age,prior,after,index,allowance,root_state,root_id,target_id,barrier_id,owner_id,lag,current_age,wall=a.groups()
    rid,cid,born,state,age,prior,after,index,allowance,root_state,root_id,target_id,barrier_id,owner_id,lag,current_age,wall=map(int,(rid,cid,born,state,age,prior,after,index,allowance,root_state,root_id,target_id,barrier_id,owner_id,lag,current_age,wall))
    req(age<10000 or prior<8,'only old request is not early action')
    req(0<=index<16384 and allowance>0 and 0<=root_state<8 and 0<=lag<=2500 and 0<=current_age<=750 and wall>=accepted,'native old order/root/time bounds')
    req(all(-2147483648<=v<=2147483647 for v in (rid,cid,root_id,target_id,barrier_id,owner_id)),'identity range')
    if result=='DEFER':req(success=='true' and after==prior+1 and index>=allowance and rid!=0,'actual exact early deferral increment and original outside allowance')
    if result=='DEFER_COUNT_MISMATCH':req(success=='false' and after!=prior+1,'mismatch not positive')
    if result.startswith('NO_ACTION'):req(success=='false' and after==-1,'no action cannot succeed')
    if result=='LAUNCH':req(after==-1,'launch not deferral')
    return dict(row,result=result,success=success=='true',requestIdentity=rid,candidateIdentity=cid,requestBornNanos=born,anchorState=state,
                requestAgeMillis=age,priorDeferrals=prior,afterDeferrals=after,candidateIndex=index,nativeAllowance=allowance,
                rootStateAtNative=root_state,rootIdentity=root_id,targetIdentity=target_id,barrierIdentity=barrier_id,ownerIdentity=owner_id,
                eventToNativeMillis=lag,currentOwnerAgeMillis=current_age,wallMs=wall)
def arm(p,mode,crc,expected_core,expected_adapter):
    state=json.loads((p/'result.json').read_text())
    req(state['stage761ConfiguredFlags']=={'earlyEvent':True,'verifyMirror':True,'nativeLayout':True,'rankOrAuthorityChange':False},'exact diagnostic flags')
    req(state['localFixtureCoreSha']==expected_core and state['adapterSha']==expected_adapter,'exact fixture core/adapter in stopped result')
    req(state['frozenCoreSha']=='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02','untouched root core')
    req(state['cold']==mode.endswith('-cold') and state['arm']==mode.split('-')[0] and set(state['names'])==NAMES and state['seed']==20261228,'exact representative fixture')
    wal=old.physical_wal(p,state,crc)
    lines=old.ANSI.sub('',(p/'server.log').read_text(errors='replace')).splitlines()
    windows={n:old.phase_windows((p/(n+'.log')).read_text(errors='replace')) for n in NAMES}
    shared={q:(max(v[q][0] for v in windows.values())+10,min(v[q][1] for v in windows.values())-10)
            for q in PHASES if all(q in v for v in windows.values())}
    wait=collections.defaultdict(list);done=collections.defaultdict(list)
    for i,line in enumerate(lines,1):
        if m:=old.WAIT.fullmatch(line):wait[(int(m[3]),int(m[4]))].append((i,m[2],m[1]))
        if m:=old.DONE.fullmatch(line):done[(int(m[2]),int(m[3]))].append((i,m[1]))
    rows=[];positive=[]
    for i,line in enumerate(lines,1):
        if 'P121_STAGE760_EVENT' not in line:continue
        row=parse(line);row['line']=i
        target=tuple(row['target']);anchor=tuple(row['anchor'])
        prior=[v for v in wait[target] if v[0]<i]
        future=[v for v in wait[target] if v[0]>i and v[1]=='ready']
        pops=[v for v in done[anchor] if v[0]>i]
        row['priorBarrier']=prior[-1] if prior else None
        row['nextBarrierReady']=future[0] if future else None
        row['anchorPopulationAfter']=pops[0] if pops else None
        row['sharedPhase']=next((q for q,(lo,hi) in shared.items() if lo<=row['acceptedWallMs']<=row['wallMs']<=hi),None)
        row['positive']=bool(row['pool']=='MOTION' and row['sharedPhase'] and row['result']=='DEFER' and row.get('success') and prior
            and prior[-1][1]=='waiting' and future and pops and pops[0][0]<future[0][0])
        if row['positive']:positive.append(row)
        rows.append(row)
    counts=collections.Counter(r['pool'] for r in rows)
    req(len(rows)<=16 and all(v<=8 for v in counts.values()),'separate event quota bound')
    issues=[]
    if state['state']!='CLIENT_MOTION_COMPLETE' or state['serverExit']!=0 or state['durableError'] or state['rawError'] or state['walError']:
        issues.append('actual native client/stop/durable red')
    return {'issues':issues,'positiveCount':len(positive),'positiveKeys':sorted({f"{v['target'][0]},{v['target'][1]}:{v['anchor'][0]},{v['anchor'][1]}" for v in positive}),
        'rows':rows,'poolCounts':dict(counts),'sharedWindows':shared,'physicalWAL':wal,
        'actualFixtureCoreSHA':expected_core,'actualAdapterSHA':expected_adapter,'nativeState':state['state']}

def selftest():
    line='P121_STAGE760_EVENT phase=SPAWNED_VIEW root=6,-2 target=7,-3 anchor=11,-7 acceptedWallMs=1000 ownerSnapshotAgeMs=20 ownerSent=57 ownerThreshold=56 motionMarkerArmed=true eventPool=MOTION result=DEFER success=true requestIdentity=191919 candidateIdentity=123 requestBornNanos=100 anchorState=0 stateAgeMs=2000 priorDeferrals=2 afterDeferrals=3 candidateIndex=21 nativeAllowance=5 rootStateAtNative=4 rootIdentity=1 targetIdentity=2 barrierIdentity=3 ownerIdentity=4 eventToNativeMs=200 currentOwnerAgeMs=50 wallMs=1202'
    req(parse(line)['priorDeferrals']==2,'synthetic exact early deferral')
    decline=line.split(' result=')[0]+' result=NO_MATCHING_VIABLE_CANDIDATE attempts=3 wallMs=1500'
    req(parse(decline)['positive'] is False,'decline never positive')
    for bad in (line.replace('root=6,-2','root=5,-2'),line.replace('motionMarkerArmed=true','motionMarkerArmed=false'),line.replace('afterDeferrals=3','afterDeferrals=2'),
        line.replace('candidateIndex=21','candidateIndex=4'),line.replace('rootStateAtNative=4','rootStateAtNative=8'),
        line.replace('stateAgeMs=2000 priorDeferrals=2 afterDeferrals=3','stateAgeMs=10000 priorDeferrals=8 afterDeferrals=9'),
        line.replace('eventToNativeMs=200','eventToNativeMs=2501'),line.replace('wallMs=1202','wallMs=999'),line.replace('requestIdentity=191919','requestIdentity=0'),
        decline.replace('attempts=3','attempts=4')):
        try:parse(bad)
        except AssertionError:pass
        else:raise AssertionError('malformed early event accepted')
    print('P121_STAGE761_EVENT_CONTRACT ten malformed rows and two valid synthetic-only rows')
def main():
    if len(sys.argv)==2 and sys.argv[1]=='--self-test':selftest();return
    p=pathlib.Path(sys.argv[1])
    lib=ctypes.CDLL(str(pathlib.Path(sys.argv[2]).resolve()))
    crc=lib.crc32c;crc.argtypes=[ctypes.c_char_p,ctypes.c_size_t];crc.restype=ctypes.c_uint32
    req(crc(b'123456789',9)==0xe3069283,'hardware CRC vector')
    expected_core=os.environ['PNX_STAGE761_FIXTURE_CORE_SHA'];expected_adapter=os.environ['PNX_STAGE712_ADAPTER_SHA']
    strict_exit=int((p/'strict-stage761-exit.txt').read_text().strip())
    arms={};issues=[]
    for mode in ARMS:
        try:arms[mode]=arm(p/mode,mode,crc,expected_core,expected_adapter)
        except Exception as e:arms[mode]={'issues':[type(e).__name__+': '+str(e)],'positiveCount':0,'positiveKeys':[]}
        issues.extend(f'{mode}: {x}' for x in arms[mode]['issues'])
    positive=sorted({k for a in arms.values() for k in a['positiveKeys']})
    if not positive:issues.append('no actual early accepted-token same-request deferral in shared grounded phase; diagnostic inconclusive')
    cold_common={}
    try:
        a,b=[json.loads((p/m/'result.json').read_text()) for m in ('off-cold','on-cold')]
        ca=set(a['acks'])&set(b['acks']);cr=set(a['raw'])&set(b['raw']);co=ca&cr
        cold_common={'rawCommon':len(cr),'ackCommon':len(ca),'rawAckCommon':len(co),'rawDiff':sorted(k for k in cr if a['raw'][k]!=b['raw'][k]),'ackDiff':sorted(k for k in ca if a['acks'][k]!=b['acks'][k])}
        req(len(co)>=9 and not cold_common['rawDiff'] and not cold_common['ackDiff'] and any(a['raw'][k][0]>0 for k in co),'exact paired cold common raw/ACK mismatch or absence')
    except Exception as e:issues.append('cold cross-arm raw/ACK: '+type(e).__name__+': '+str(e))
    report={'scope':'actual cloud native early event diagnostic only; identical diagnostic and mirror flags both arms, no rank/authority/use changes, no phone/Nexuz or release',
        'arms':arms,'positiveExactTargetAnchors':positive,'coldCrossArmRawAck':cold_common,'strictStage735bAdaptedExit':strict_exit,
        'strictPass':strict_exit==0,'issues':issues,'specificPositive':not issues,'productionAcceptance':False,'selected':False}
    (p/'stage761-early-event-witness.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print('P121_STAGE761_EVENT_RESULT',json.dumps({**report,'arms':{m:{k:v for k,v in a.items() if k!='rows'} for m,a in arms.items()}},sort_keys=True))
    req(not issues,'actual early event witness or durability red')
    req(strict_exit==0,'original strict native grounded gameplay red; not selected')
if __name__=='__main__':main()
