#!/usr/bin/env python3
"""Stage756 independent actual one-shot rank control trace, shared grounded motion, and physical stopped WAL proof.
Strict Stage735b motion/durable result is separate and never waived."""
import collections,ctypes,hashlib,importlib.util,json,math,os,pathlib,re,sys

SOURCE=pathlib.Path("recovery-r16/candidates/stage743-native-barrier-blockers/analyze.py")
spec=importlib.util.spec_from_file_location("stage743_exact",SOURCE)
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
ARMS=old.ARMS;PHASES=old.PHASES;NAMES=old.NAMES;req=old.req
RANK=re.compile(r'^P121_STAGE755_ACTION enabled=(true|false) target=(-?\d+),(-?\d+) root=(-?\d+),(-?\d+) anchor=(-?\d+),(-?\d+) from=(\d+) slot=(\d+) limit=(\d+) opportunity=(-?\d+) ageMs=(\d+) priorDeferrals=(\d+) requestIdentity=(-?\d+) chosenWallMs=(\d+) nativeQueueUnlocked=true exactBarrier=true nearRoots=(\d+) neighborReads=(\d+) state5Targets=(\d+) checkedTargets=(\d+) rotationStart=(\d+) matchedTargets=(\d+) eligibleOutside=(\d+) action=(launch|defer) success=(true|false) wallMs=(\d+)$')
DECLINED=re.compile(r'^P121_STAGE755_BIND_DECLINED type=[A-Za-z0-9_$]+$')

def parse(line,enabled):
    m=RANK.fullmatch(line);req(m,'malformed exact rank witness')
    mode,tx,tz,rx,rz,ax,az,origin,slot,limit,opp,age,defs,identity,chosen,roots,neighbors,targets,checked,rotation,matched,eligible,action,success,wall=m.groups()
    tx,tz,rx,rz,ax,az,origin,slot,limit,opp,age,defs,identity,chosen,roots,neighbors,targets,checked,rotation,matched,eligible,wall=map(int,(tx,tz,rx,rz,ax,az,origin,slot,limit,opp,age,defs,identity,chosen,roots,neighbors,targets,checked,rotation,matched,eligible,wall))
    req((mode=='true')==enabled and max(abs(rx-tx),abs(rz-tz))==1,'actual mode and root/target proximity')
    req(0<=slot<limit<=origin<16384 and (opp+slot)&7!=7 and all((opp+i)&7==7 for i in range(slot+1,limit)),'outside-prefix, last normal slot, fairness untouched')
    req(age>=10000 and defs>=8 and 0<chosen<=wall and opp>=0 and all(-2147483648<=v<=2147483647 for v in (tx,tz,rx,rz,ax,az,identity)),'old native request/time/coordinate bounds')
    req(action!='defer' or success=='true','native deferral increment witness')
    req(1<=roots<=18 and 1<=targets<=neighbors<=50 and checked==min(8,targets) and rotation==(opp>>3)%targets and 1<=matched<=checked and 1<=eligible<=1024,'actual bounded near-root/target/eligible/rotation witness')
    return {'enabled':enabled,'target':[tx,tz],'root':[rx,rz],'anchor':[ax,az],'oldIndex':origin,'slot':slot,'limit':limit,'opportunity':opp,
            'requestAgeMillis':age,'priorDeferrals':defs,'requestIdentity':identity,'chosenWallMs':chosen,'wallMs':wall,
            'nearRoots':roots,'neighborReads':neighbors,'state5Targets':targets,'checkedTargets':checked,'rotationStart':rotation,'matchedTargets':matched,'eligibleOutside':eligible,
            'action':action,'success':success=='true'}

def controlled_chain(rows,control,shared,enabled):
    known=([7,2],[6,1],[11,6])
    binding=r'requestIdentity=(-?\d+) barrierIdentity=(-?\d+) target=(-?\d+),(-?\d+) root=(-?\d+),(-?\d+) anchor=(-?\d+),(-?\d+)'
    armre=re.compile(r'^P121_STAGE755_ARM '+binding+r' priorDeferrals=(\d+) afterDeferrals=(\d+) wallMs=(\d+)$')
    attre=re.compile(r'^P121_STAGE755_ATTEMPT '+binding+r' elapsedNanos=(\d+) priorDeferrals=(\d+) armedAfterDeferrals=(\d+) armWallMs=(\d+) wallMs=(\d+)$')
    terminal=re.compile(r'^P121_STAGE755_(?:EXPIRED requestIdentity=-?\d+ barrierIdentity=-?\d+ wallMs=\d+|ARM_REJECTED reason=(?:identity_counter_or_expiry|binding))$')
    arms=[];attempts=[];term=[]
    for i,line in control:
        if m:=armre.fullmatch(line):arms.append((i,*map(int,m.groups())))
        elif m:=attre.fullmatch(line):attempts.append((i,*map(int,m.groups())))
        else:
            req(terminal.fullmatch(line),'malformed control trace');term.append((i,line))
    launched=[r for r in rows if r['enabled']]
    req(len(arms)<=1 and len(attempts)<=1 and len(launched)<=1 and len(term)<=1,'one shot control bound')
    req(enabled or not (control or launched),'control forbidden outside ON fresh')
    out={'positive':False,'arm':arms,'attempt':attempts,'terminal':term,'launchRows':launched,'reason':'not enabled' if not enabled else 'no complete same-identity arm/attempt/launch'}
    if not enabled or not arms or not attempts or not launched or term:return out
    ai,rid,bid,tx,tz,rx,rz,ax,az,prior,after,aw=arms[0]
    ti,rid2,bid2,tx2,tz2,rx2,rz2,ax2,az2,elapsed,defs,after2,aw2,tw=attempts[0]
    if not (([tx,tz],[rx,rz],[ax,az])==known and (rid,bid,tx,tz,rx,rz,ax,az)==(rid2,bid2,tx2,tz2,rx2,rz2,ax2,az2)
            and after==prior+1 and after2==after and defs>=after and aw==aw2 and 0<=elapsed<=3000000000 and 0<aw<=tw and ai<ti):
        out['reason']='identity/counter/TTL mismatch';return out
    l=launched[0]
    matches=lambda r:(r['target'],r['root'],r['anchor'])==known and r['requestIdentity']==rid
    d=[r for r in rows if matches(r) and not r['enabled'] and r['action']=='defer' and r['success'] and r['priorDeferrals']==prior and r['line']<ai and r['wallMs']<=aw]
    if len(d)!=1 or not matches(l) or l['action']!='launch' or not l['success'] or not l['positive'] or not (ti<l['line'] and l['priorDeferrals']==defs):
        out['reason']='actual deferral or successful native launch missing/mismatch';return out
    d=d[0]
    phase=l['phase'];lo,hi=shared[phase]
    if not (d['phase']==phase and lo<=d['chosenWallMs']<=d['wallMs']<=aw<=tw<=l['wallMs']<=hi
            and d['priorBarrier'] and d['priorBarrier'][1]=='waiting'
            and l['anchorPopulationAfter'][0]<l['nextBarrierReady'][0]):
        out['reason']='shared motion and ordered natural barrier chain missing';return out
    out.update(positive=True,reason='same native request and exact barrier weak identity, bounded real defer/arm/attempt/launch, later anchor population then barrier ready',deferral=d,launch=l)
    return out

def arm(p,mode,crc,expected_core,expected_adapter):
    state=json.loads((p/'result.json').read_text())
    enabled=mode=='on'
    req(state['stage756ConfiguredFlags']=={'controlledOneShot':enabled,'controlledTrace':True,'verifyMirror':True},'exact paired flag configuration')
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
    rows=[];declined=[];positive=[];control=[]
    for i,line in enumerate(lines,1):
        if 'P121_STAGE755_BIND_DECLINED' in line:
            req(DECLINED.fullmatch(line),'malformed binding-decline witness');declined.append(i);continue
        if any('P121_STAGE755_'+k in line for k in ('ARM','ATTEMPT','EXPIRED')):
            control.append((i,line));continue
        if 'P121_STAGE755_ACTION' not in line:continue
        row=parse(line,'enabled=true' in line)
        req(enabled or not row['enabled'],'rank action forbidden outside ON fresh');row['line']=i
        target=tuple(row['target']);anchor=tuple(row['anchor'])
        prior=[v for v in wait[target] if v[0]<i]
        future=[v for v in wait[target] if v[0]>i and v[1]=='ready']
        pops=[v for v in done[anchor] if v[0]>i]
        row['priorBarrier']=prior[-1] if prior else None
        row['nextBarrierReady']=future[0] if future else None
        row['anchorPopulationAfter']=pops[0] if pops else None
        row['phase']=next((q for q,(lo,hi) in shared.items() if lo<=row['chosenWallMs']<=row['wallMs']<=hi),None)
        row['actualActionExpected']=row['action']==('launch' if row['enabled'] else 'defer') and row['success']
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
    chain=controlled_chain(rows,control,shared,enabled)
    if enabled and not chain['positive']:issues.append('controlled actual one-shot mechanism inconclusive: '+chain['reason'])
    return {'controlled':chain,'issues':issues,'positiveCount':len(positive),'positiveKeys':sorted({f"{v['target'][0]},{v['target'][1]}:{v['anchor'][0]},{v['anchor'][1]}" for v in positive}),
        'rows':rows,'declinedLines':declined,'sharedWindows':shared,'physicalWAL':wal,
        'actualFixtureCoreSHA':expected_core,'actualAdapterSHA':expected_adapter,'nativeState':state['state']}

def selftest():
    line='P121_STAGE755_ACTION enabled=false target=7,-3 root=6,-2 anchor=11,-7 from=21 slot=4 limit=5 opportunity=1 ageMs=165884 priorDeferrals=119 requestIdentity=191919 chosenWallMs=1000 nativeQueueUnlocked=true exactBarrier=true nearRoots=6 neighborReads=32 state5Targets=10 checkedTargets=8 rotationStart=0 matchedTargets=2 eligibleOutside=20 action=defer success=true wallMs=1002'
    req(parse(line,False)['priorDeferrals']==119,'baseline synthetic')
    on=line.replace('enabled=false','enabled=true').replace('action=defer','action=launch')
    req(parse(on,True)['success'],'ON synthetic')
    cases=[line.replace('from=21','from=4'),line.replace('slot=4','slot=3'),line.replace('opportunity=1','opportunity=3'),line.replace('priorDeferrals=119','priorDeferrals=7'),
        line.replace('ageMs=165884','ageMs=9999'),line.replace('root=6,-2','root=5,-2'),line.replace('nativeQueueUnlocked=true','nativeQueueUnlocked=false'),
        line.replace('exactBarrier=true','exactBarrier=false'),line.replace('wallMs=1002','wallMs=999'),line.replace('success=true','success=false'),on,
        line.replace('nearRoots=6','nearRoots=19'),line.replace('neighborReads=32','neighborReads=51'),line.replace('checkedTargets=8','checkedTargets=9'),line.replace('rotationStart=0','rotationStart=1'),line.replace('eligibleOutside=20','eligibleOutside=1025')]
    for v in cases:
        try:parse(v,False)
        except AssertionError:pass
        else:raise AssertionError('malformed rank witness accepted')
    d=parse(line.replace('7,-3','7,2').replace('6,-2','6,1').replace('11,-7','11,6'),False)
    d.update(line=2,phase='walk',priorBarrier=(1,'waiting','x'))
    l=dict(d,enabled=True,action='launch',priorDeferrals=120,line=5,chosenWallMs=1004,wallMs=1006,positive=True,anchorPopulationAfter=(6,'x'),nextBarrierReady=(7,'ready','x'))
    am='P121_STAGE755_ARM requestIdentity=191919 barrierIdentity=42 target=7,2 root=6,1 anchor=11,6 priorDeferrals=119 afterDeferrals=120 wallMs=1003'
    at='P121_STAGE755_ATTEMPT requestIdentity=191919 barrierIdentity=42 target=7,2 root=6,1 anchor=11,6 elapsedNanos=1000000 priorDeferrals=120 armedAfterDeferrals=120 armWallMs=1003 wallMs=1005'
    shared={'walk':(990,1010)}
    req(controlled_chain([d,l],[(3,am),(4,at)],shared,True)['positive'],'valid same identity chain')
    for bad in (at.replace('barrierIdentity=42','barrierIdentity=43'),at.replace('elapsedNanos=1000000','elapsedNanos=3000000001'),at.replace('priorDeferrals=120','priorDeferrals=119')):
        req(not controlled_chain([d,l],[(3,am),(4,bad)],shared,True)['positive'],'bad identity/TTL accepted')
    req(not controlled_chain([d],[(3,am),(4,at)],shared,True)['positive'],'missing native launch accepted')
    print('P121_STAGE756_TRACE_CONTRACT original action negatives and exact controlled chain positives/negatives; synthetic only')

def overhead(p):
    """Actual paired runtime resource comparison, not separate discovery-cost attribution.
    Discovery/trace run in BOTH arms; only rank switch changes."""
    q=json.loads((p/'paired-stage756-strict.json').read_text())
    out={'scope':'paired descriptive resources only; one-shot control, no performance claim','fresh':{},'cold':{},'fullRun':{}}
    def delta(a,b):
        if type(a) not in (int,float) or type(b) not in (int,float):return None
        return {'off':a,'on':b,'deltaOnMinusOff':b-a}
    for phase,key in (('fresh','motion'),('cold','coldMotion')):
        d=q.get(key,{})
        if not {'off','on'}<=set(d):continue
        a,b=d['off'].get('phases',{}),d['on'].get('phases',{})
        for name in sorted(set(a)&set(b)):
            out[phase][name]={}
            aa={v['mode']:v for v in a[name]};bb={v['mode']:v for v in b[name]}
            for mode in PHASES:
                if mode not in aa or mode not in bb:continue
                l,r=aa[mode],bb[mode]
                m={k:delta(l.get(k),r.get(k)) for k in ('receivedPerSecond','maxReceiveGapSeconds','nearReadyMin','nearUsedMin','minHealth','radialBlocks')}
                m.update({k:delta((l.get('resources') or {}).get(k),(r.get('resources') or {}).get(k)) for k in
                    ('averageCpuCores','peakHeapUsedBytes','peakResidentSampleBytes','minGlobalTPS','minLevelTPS','maxIntervalMs','throttledUsec')})
                out[phase][name][mode]=m
    hw=q.get('hardware',{})
    if {'off','on'}<=set(hw):
        a,b=hw['off'],hw['on']
        out['fullRun']={k:delta(a.get(k),b.get(k)) for k in ('cgroupPeakBytes','cpuUsec','throttledUsec','startupSeconds')}
        out['fullRun']['spawnSeconds']={n:delta(a.get('spawnSeconds',{}).get(n),b.get('spawnSeconds',{}).get(n)) for n in sorted(set(a.get('spawnSeconds',{}))&set(b.get('spawnSeconds',{})))}
        out['fullRun']['resources']={k:delta(a.get('resourceSamples',{}).get(k),b.get('resourceSamples',{}).get(k)) for k in
            ('averageCpuCores','peakHeapUsedBytes','peakResidentSampleBytes','minGlobalTPS','minLevelTPS','maxIntervalMs','cgroupSampledSeconds')}
    out['wholeProcessByPhase']={}
    for phase,off,on in (('fresh','off','on'),('cold','off-cold','on-cold')):
        a=json.loads((p/off/'result.json').read_text());b=json.loads((p/on/'result.json').read_text())
        m={k:delta((a.get('allResources') or {}).get(k),(b.get('allResources') or {}).get(k)) for k in
            ('averageCpuCores','peakHeapUsedBytes','peakResidentSampleBytes','minGlobalTPS','minLevelTPS','maxIntervalMs','cgroupSampledSeconds','cpuUsec','throttledUsec')}
        m['startupSeconds']=delta(a.get('startupSeconds'),b.get('startupSeconds'))
        m['spawnSeconds']={n:delta(a.get('spawnSeconds',{}).get(n),b.get('spawnSeconds',{}).get(n)) for n in sorted(set(a.get('spawnSeconds',{}))&set(b.get('spawnSeconds',{})))}
        m['cgroupMemoryPeakBytes']=delta(int((p/off/'cgroup-memory-peak.txt').read_text()),int((p/on/'cgroup-memory-peak.txt').read_text()))
        out['wholeProcessByPhase'][phase]=m
    return out

def main():
    if len(sys.argv)==2 and sys.argv[1]=='--self-test':selftest();return
    p=pathlib.Path(sys.argv[1])
    lib=ctypes.CDLL(str(pathlib.Path(sys.argv[2]).resolve()))
    crc=lib.crc32c;crc.argtypes=[ctypes.c_char_p,ctypes.c_size_t];crc.restype=ctypes.c_uint32
    req(crc(b'123456789',9)==0xe3069283,'hardware CRC vector')
    expected_core=os.environ['PNX_STAGE751_FIXTURE_CORE_SHA'];expected_adapter=os.environ['PNX_STAGE712_ADAPTER_SHA']
    strict_exit=int((p/'strict-stage756-exit.txt').read_text().strip())
    arms={};issues=[]
    for mode in ARMS:
        try:arms[mode]=arm(p/mode,mode,crc,expected_core,expected_adapter)
        except Exception as e:arms[mode]={'issues':[type(e).__name__+': '+str(e)],'positiveCount':0,'positiveKeys':[]}
        issues.extend(f'{mode}: {x}' for x in arms[mode]['issues'])
    off=set(arms['off']['positiveKeys'])
    on={'7,2:11,6'} if arms.get('on',{}).get('controlled',{}).get('positive') else set()
    common=sorted(off&on)
    if not on:issues.append('actual same native request controlled launch proof missing; mechanism inconclusive')
    cold_common={}
    try:
        a,b=[json.loads((p/m/'result.json').read_text()) for m in ('off-cold','on-cold')]
        ca=set(a['acks'])&set(b['acks']);cr=set(a['raw'])&set(b['raw']);co=ca&cr
        cold_common={'rawCommon':len(cr),'ackCommon':len(ca),'rawAckCommon':len(co),'rawDiff':sorted(k for k in cr if a['raw'][k]!=b['raw'][k]),'ackDiff':sorted(k for k in ca if a['acks'][k]!=b['acks'][k])}
        req(len(co)>=9 and not cold_common['rawDiff'] and not cold_common['ackDiff'] and any(a['raw'][k][0]>0 for k in co),'exact paired cold common raw/ACK mismatch or absence')
    except Exception as e:issues.append('cold cross-arm raw/ACK: '+type(e).__name__+': '+str(e))
    try:resourceComparison=overhead(p)
    except Exception as e:
        resourceComparison={'error':type(e).__name__+': '+str(e)};issues.append('actual paired overhead report unavailable')
    report={'scope':'actual cloud native single controlled exact-identity mechanism only; paired exact core/adapter, mirror ON both, no Nexuz or release',
        'arms':arms,'positiveOffTargetAnchors':sorted(off),'positiveOnTargetAnchors':sorted(on),'commonPositiveExactTargetAnchors':common,
        'coldCrossArmRawAck':cold_common,'actualPairedResourceComparison':resourceComparison,'strictStage735bAdaptedExit':strict_exit,'strictPass':strict_exit==0,'issues':issues,'specificPositive':not issues,
        'productionAcceptance':False,'selected':False}
    (p/'stage756-controlled-witness.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print('P121_STAGE756_CONTROLLED_RESULT',json.dumps({**report,'arms':{m:{k:v for k,v in a.items() if k!='rows'} for m,a in arms.items()}},sort_keys=True))
    req(not issues,'actual paired exact anchor rank witness or durability red')
    req(strict_exit==0,'original strict native grounded gameplay red; not selected')
if __name__=='__main__':main()
