#!/usr/bin/env python3
"""Stage751 independent actual same-rank trace, shared grounded motion, and physical stopped WAL proof.
Strict Stage735b motion/durable result is separate and never waived."""
import collections,ctypes,hashlib,importlib.util,json,math,os,pathlib,re,sys

SOURCE=pathlib.Path("recovery-r16/candidates/stage743-native-barrier-blockers/analyze.py")
spec=importlib.util.spec_from_file_location("stage743_exact",SOURCE)
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
ARMS=old.ARMS;PHASES=old.PHASES;NAMES=old.NAMES;req=old.req
RANK=re.compile(r'^P121_STAGE749_RANK enabled=(true|false) target=(-?\d+),(-?\d+) root=(-?\d+),(-?\d+) anchor=(-?\d+),(-?\d+) from=(\d+) slot=(\d+) limit=(\d+) opportunity=(-?\d+) ageMs=(\d+) priorDeferrals=(\d+) requestIdentity=(-?\d+) chosenWallMs=(\d+) nativeQueueUnlocked=true exactBarrier=true action=(launch|defer) success=(true|false) wallMs=(\d+)$')
DECLINED=re.compile(r'^P121_STAGE749_BIND_DECLINED type=[A-Za-z0-9_$]+$')

def parse(line,enabled):
    m=RANK.fullmatch(line);req(m,'malformed exact rank witness')
    mode,tx,tz,rx,rz,ax,az,origin,slot,limit,opp,age,defs,identity,chosen,action,success,wall=m.groups()
    tx,tz,rx,rz,ax,az,origin,slot,limit,opp,age,defs,identity,chosen,wall=map(int,(tx,tz,rx,rz,ax,az,origin,slot,limit,opp,age,defs,identity,chosen,wall))
    req((mode=='true')==enabled and max(abs(rx-tx),abs(rz-tz))==1,'actual mode and root/target proximity')
    req(0<=slot<limit<=origin<16384 and (opp+slot)&7!=7 and all((opp+i)&7==7 for i in range(slot+1,limit)),'outside-prefix, last normal slot, fairness untouched')
    req(age>=10000 and defs>=8 and 0<chosen<=wall and opp>=0 and all(-2147483648<=v<=2147483647 for v in (tx,tz,rx,rz,ax,az,identity)),'old native request/time/coordinate bounds')
    req(action!='defer' or success=='true','native deferral increment witness')
    return {'enabled':enabled,'target':[tx,tz],'root':[rx,rz],'anchor':[ax,az],'oldIndex':origin,'slot':slot,'limit':limit,'opportunity':opp,
            'requestAgeMillis':age,'priorDeferrals':defs,'requestIdentity':identity,'chosenWallMs':chosen,'wallMs':wall,
            'action':action,'success':success=='true'}

def arm(p,mode,crc,expected_core,expected_adapter):
    state=json.loads((p/'result.json').read_text())
    enabled=mode.startswith('on')
    req(state['stage751ConfiguredFlags']=={'anchorRank':enabled,'anchorRankTrace':True,'verifyMirror':True},'exact paired flag configuration')
    req(state['localFixtureCoreSha']==expected_core and state['adapterSha']==expected_adapter,'exact fixture core/adapter in actual stopped result')
    req(state['frozenCoreSha']=='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02','untouched root core')
    req(state['cold']==mode.endswith('-cold') and state['arm']==mode.split('-')[0] and set(state['names'])==NAMES,'actual same paired fixture')
    wal=old.physical_wal(p,state,crc)
    lines=old.ANSI.sub('',(p/'server.log').read_text(errors='replace')).splitlines()
    windows={n:old.phase_windows((p/(n+'.log')).read_text(errors='replace')) for n in NAMES}
    shared={q:(max(v[q][0] for v in windows.values())+10,min(v[q][1] for v in windows.values())-10)
            for q in PHASES if all(q in v for v in windows.values())}
    wait=collections.defaultdict(list);done=collections.defaultdict(list)
    for i,line in enumerate(lines,1):
        if m:=old.WAIT.fullmatch(line):wait[(int(m[3]),int(m[4]))].append((i,m[2],m[1]))
        if m:=old.DONE.fullmatch(line):done[(int(m[2]),int(m[3]))].append((i,m[1]))
    rows=[];declined=[];positive=[]
    for i,line in enumerate(lines,1):
        if 'P121_STAGE749_BIND_DECLINED' in line:
            req(DECLINED.fullmatch(line),'malformed binding-decline witness');declined.append(i);continue
        if 'P121_STAGE749_RANK' not in line:continue
        row=parse(line,enabled);row['line']=i
        target=tuple(row['target']);anchor=tuple(row['anchor'])
        prior=[v for v in wait[target] if v[0]<i]
        future=[v for v in wait[target] if v[0]>i and v[1]=='ready']
        pops=[v for v in done[anchor] if v[0]>i]
        row['priorBarrier']=prior[-1] if prior else None
        row['nextBarrierReady']=future[0] if future else None
        row['anchorPopulationAfter']=pops[0] if pops else None
        row['phase']=next((q for q,(lo,hi) in shared.items() if lo<=row['chosenWallMs']<=row['wallMs']<=hi),None)
        row['actualActionExpected']=row['action']==('launch' if enabled else 'defer') and row['success']
        row['positive']=bool(row['phase'] and row['actualActionExpected'] and prior and prior[-1][1]=='waiting'
            and future and pops and pops[0][0]<future[0][0])
        if row['positive']:positive.append(row)
        rows.append(row)
    req(len(rows)+len(declined)<=128,'trace bound')
    issues=[]
    if declined:issues.append('runtime exact binding declined; no selection')
    if any(v['enabled'] and v['action']=='defer' for v in rows):issues.append('ON chosen-in-prefix request unexpectedly deferred')
    if state['state']!='CLIENT_MOTION_COMPLETE' or state['serverExit']!=0 or state['durableError'] or state['rawError'] or state['walError']:
        issues.append('actual native client/stop/durable red')
    return {'issues':issues,'positiveCount':len(positive),'positiveKeys':sorted({f"{v['target'][0]},{v['target'][1]}:{v['anchor'][0]},{v['anchor'][1]}" for v in positive}),
        'rows':rows,'declinedLines':declined,'sharedWindows':shared,'physicalWAL':wal,
        'actualFixtureCoreSHA':expected_core,'actualAdapterSHA':expected_adapter,'nativeState':state['state']}

def selftest():
    line='P121_STAGE749_RANK enabled=false target=7,-3 root=6,-2 anchor=11,-7 from=21 slot=4 limit=5 opportunity=1 ageMs=165884 priorDeferrals=119 requestIdentity=191919 chosenWallMs=1000 nativeQueueUnlocked=true exactBarrier=true action=defer success=true wallMs=1002'
    req(parse(line,False)['priorDeferrals']==119,'baseline synthetic')
    on=line.replace('enabled=false','enabled=true').replace('action=defer','action=launch')
    req(parse(on,True)['success'],'ON synthetic')
    cases=[line.replace('from=21','from=4'),line.replace('slot=4','slot=3'),line.replace('opportunity=1','opportunity=3'),line.replace('priorDeferrals=119','priorDeferrals=7'),
        line.replace('ageMs=165884','ageMs=9999'),line.replace('root=6,-2','root=5,-2'),line.replace('nativeQueueUnlocked=true','nativeQueueUnlocked=false'),
        line.replace('exactBarrier=true','exactBarrier=false'),line.replace('wallMs=1002','wallMs=999'),line.replace('success=true','success=false'),on]
    for v in cases:
        try:parse(v,False)
        except AssertionError:pass
        else:raise AssertionError('malformed rank witness accepted')
    print('P121_STAGE751_TRACE_CONTRACT 11 negative rows and two positives; synthetic only')

def main():
    if len(sys.argv)==2 and sys.argv[1]=='--self-test':selftest();return
    p=pathlib.Path(sys.argv[1])
    lib=ctypes.CDLL(str(pathlib.Path(sys.argv[2]).resolve()))
    crc=lib.crc32c;crc.argtypes=[ctypes.c_char_p,ctypes.c_size_t];crc.restype=ctypes.c_uint32
    req(crc(b'123456789',9)==0xe3069283,'hardware CRC vector')
    expected_core=os.environ['PNX_STAGE751_FIXTURE_CORE_SHA'];expected_adapter=os.environ['PNX_STAGE712_ADAPTER_SHA']
    strict_exit=int((p/'strict-stage751-exit.txt').read_text().strip())
    arms={};issues=[]
    for mode in ARMS:
        try:arms[mode]=arm(p/mode,mode,crc,expected_core,expected_adapter)
        except Exception as e:arms[mode]={'issues':[type(e).__name__+': '+str(e)],'positiveCount':0,'positiveKeys':[]}
        issues.extend(f'{mode}: {x}' for x in arms[mode]['issues'])
    off={k for m in ('off','off-cold') for k in arms[m]['positiveKeys']}
    on={k for m in ('on','on-cold') for k in arms[m]['positiveKeys']}
    common=sorted(off&on)
    if not off:issues.append('actual same-seed OFF ready candidate deferral in shared motion missing')
    if not on:issues.append('actual same-seed ON successful real native launch in shared motion missing')
    if not common:issues.append('no common exact target:anchor positive in OFF/ON; paired causal scope inconclusive')
    cold_common={}
    try:
        a,b=[json.loads((p/m/'result.json').read_text()) for m in ('off-cold','on-cold')]
        ca=set(a['acks'])&set(b['acks']);cr=set(a['raw'])&set(b['raw']);co=ca&cr
        cold_common={'rawCommon':len(cr),'ackCommon':len(ca),'rawAckCommon':len(co),'rawDiff':sorted(k for k in cr if a['raw'][k]!=b['raw'][k]),'ackDiff':sorted(k for k in ca if a['acks'][k]!=b['acks'][k])}
        req(len(co)>=9 and not cold_common['rawDiff'] and not cold_common['ackDiff'] and any(a['raw'][k][0]>0 for k in co),'exact paired cold common raw/ACK mismatch or absence')
    except Exception as e:issues.append('cold cross-arm raw/ACK: '+type(e).__name__+': '+str(e))
    report={'scope':'actual cloud native existing-slot rank experiment only; paired exact core/adapter, mirror ON both, no Nexuz or release',
        'arms':arms,'positiveOffTargetAnchors':sorted(off),'positiveOnTargetAnchors':sorted(on),'commonPositiveExactTargetAnchors':common,
        'coldCrossArmRawAck':cold_common,'strictStage735bAdaptedExit':strict_exit,'strictPass':strict_exit==0,'issues':issues,'specificPositive':not issues,
        'productionAcceptance':False,'selected':False}
    (p/'stage751-rank-witness.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print('P121_STAGE751_RANK_RESULT',json.dumps({**report,'arms':{m:{k:v for k,v in a.items() if k!='rows'} for m,a in arms.items()}},sort_keys=True))
    req(not issues,'actual paired exact anchor rank witness or durability red')
    req(strict_exit==0,'original strict native grounded gameplay red; not selected')
if __name__=='__main__':main()
