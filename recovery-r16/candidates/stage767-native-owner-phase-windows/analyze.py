#!/usr/bin/env python3
"""Stage767 actual Stage763 owner phase windows; independent strict gates retained."""
import collections,ctypes,importlib.util,json,math,os,pathlib,re,sys

def import_path(name,path):
    spec=importlib.util.spec_from_file_location(name,pathlib.Path(path))
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
old=import_path("stage743_exact","recovery-r16/candidates/stage743-native-barrier-blockers/analyze.py")
ret=import_path("stage763_retained","recovery-r16/candidates/stage763-owner-cadence-phase-audit/replay.py")
req=old.req
ARMS=old.ARMS; NAMES=old.NAMES; MODES=old.PHASES
PHASES=("heartbeat","blockLight","timeWeather","mobSpawn","blockUpdates","entities","blockEntities","tickChunks","netSync","cleanup")
LEVEL_SHA='1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01'
METRICS_SHA='d3f1652ae33afd14b91f96b93480fdfe3c07552186480684e4b6fe4729424521'
READY="P121_STAGE763_PROFILE_READY nativeLevelSHA="+LEVEL_SHA+" noCoreOverlay=true"
ARM=re.compile(r'^P121_STAGE763_PROFILE_ARM atMs=(\d+) serverTick=(\d+)$')
WINDOW=re.compile(r'^P121_STAGE763_PROFILE_WINDOW n=(\d+) startAtMs=(\d+) endAtMs=(\d+) elapsedNs=(\d+) firstServerTick=(\d+) endServerTick=(\d+) ownerSamples=(\d+) lastOwnerTickNs=(\d+) rate=(\d+) phases=([A-Za-z,]+) avgNs=([\d,]+) maxNs=([\d,]+)$')
REFUSE=re.compile(r'^P121_STAGE763_PROFILE_REFUSE guard=([A-Za-z0-9_-]+)$')
def parse_window(line):
    m=WINDOW.fullmatch(line);req(m,'malformed exact phase window')
    n,a,b,elapsed,t0,t1,count,last,rate=map(int,m.groups()[:9])
    names=tuple(m[10].split(','));req(names==PHASES,'exact frozen ten-phase schema/order')
    avg=list(map(int,m[11].split(',')));maxs=list(map(int,m[12].split(',')))
    req(1<=n<=80 and 0<a<=b and 0<elapsed<=10_000_000_000 and 0<t1-t0<=200 and 0<count<=t1-t0 and 1<=rate<=20,'bounded phase sample/tick/time/rate')
    req(abs((b-a)*1_000_000-elapsed)<=250_000_000,'wall/monotonic elapsed drift')
    req(0<=last<=elapsed and len(avg)==len(maxs)==10 and all(0<=x<=y<=elapsed for x,y in zip(avg,maxs)),'exact array range or last owner tick')
    req(sum(avg)*count<=elapsed,'non-overlapping phase average total exceeds owner wall window')
    return {'n':n,'startAtMs':a,'endAtMs':b,'elapsedNs':elapsed,'firstServerTick':t0,'endServerTick':t1,
      'ownerSamples':count,'lastOwnerTickNs':last,'rate':rate,'avgNs':dict(zip(PHASES,avg)),'maxNs':dict(zip(PHASES,maxs))}
def profile_groups(lines):
    current=None;groups=[];ready=[];arms=[];refusals=[];windows=[]
    for i,line in enumerate(lines,1):
        if line.startswith("P121_TICK_SAMPLE "):
            if current is not None:groups.append(current)
            current={'tick':ret.fields(line),'line':i,'states':{},'near':{}}
        elif line.startswith("P121_STAGE763_PROFILE_"):
            if line==READY:ready.append(i)
            elif m:=ARM.fullmatch(line):
                req(current is not None and 'armed' not in current,'actual coarse arm must occur in existing callback')
                arm={'atMs':int(m[1]),'serverTick':int(m[2]),'line':i};arms.append(arm);current['armed']=arm
            elif line.startswith("P121_STAGE763_PROFILE_WINDOW "):
                req(current is not None and 'profile' not in current,'one owner phase window per existing coarse callback')
                row=parse_window(line);row['line']=i;windows.append(row);current['profile']=row
            elif m:=REFUSE.fullmatch(line):
                refusals.append({'guard':m[1],'line':i,'coarseAtMs':int(current['tick']['atMs']) if current is not None else None})
            else:raise AssertionError('unexpected/malformed Stage763 marker')
        elif current is not None:
            if line.startswith("P121_ACTUAL_LEVEL_CADENCE "):
                req('cadence' not in current,'duplicate native Level cadence row');current['cadence']=ret.fields(line)
            elif line.startswith("P121_SURVIVAL_STATE "):
                f=ret.fields(line);req(f['name'] in NAMES and f['name'] not in current['states'] and 'last' not in current,'duplicate/unpaired native owner state row')
                current['last']=f['name'];current['states'][f['name']]=f
            elif line.startswith("P121_NEAR_SAMPLE "):
                req('last' in current,'unpaired native near row');n=current.pop('last');req(n not in current['near'],'duplicate native near row');current['near'][n]=line
    if current is not None:groups.append(current)
    req(len(ready)<=1 and len(arms)<=1 and len(refusals)<=1 and len(windows)<=80,'bounded actual profile marker counts')
    if arms:req(len(ready)==1 and ready[0]<arms[0]['line'],'native activation before arm')
    if windows:
        req(len(arms)==1 and arms[0]['line']<windows[0]['line'],'actual native arm before owner windows')
        priorAt=arms[0]['atMs'];priorTick=arms[0]['serverTick']
        for n,row in enumerate(windows,1):
            req(row['n']==n and row['startAtMs']==priorAt and row['firstServerTick']==priorTick,'contiguous exact coarse owner windows')
            priorAt=row['endAtMs'];priorTick=row['endServerTick']
    if refusals:
        last=max(ready+ [r['line'] for r in arms+windows],default=0)
        req(refusals[0]['line']>last,'no diagnostic resume after guard refused')
    return ready,arms,refusals,groups,windows
def correlate(groups,shared):
    rows=[]
    for g in groups:
        if 'profile' not in g:continue
        row=dict(g['profile'])
        row['sharedPhase']=None
        if 'cadence' not in g or set(g['states'])!=NAMES or set(g['near'])!=NAMES:
            row['correlationDecline']='same callback two owner/cadence rows absent'
            rows.append(row);continue
        t=g['tick'];c=g['cadence'];s=g['states']
        ts=[int(t['atMs']),row['endAtMs'],int(c['atMs'])]+[int(x['atMs']) for x in s.values()]
        req(int(c['serverTick'])==row['endServerTick'] and int(c['rate'])==row['rate'] and c['auto']=='true' and c['threaded']=='false' and c['base']=='1' and c['limit']=='20' and t['compute']=='2','exact same native main-thread cadence')
        # Native cadence text rounded from same immutable prior completed Level.tickRateTimeNanos.
        req(abs(float(c['lastMs'])*1_000_000-row['lastOwnerTickNs'])<=501,'same completed owner tick mismatch')
        req(all(x['survival']=='true' and x['flying']=='false' for x in s.values()),'native movement owner mode')
        row['sampleSpanMs']=max(ts)-min(ts)
        try:near={n:ret.near(g['near'][n],s[n]) for n in sorted(NAMES)}
        except AssertionError:
            row['correlationDecline']='exact native near row or rounded center disagreed'
            rows.append(row);continue
        row['physicalNear']=min(int(x['nearReady']) for x in s.values())
        row['serverUsedNear']=min(int(x['nearUsed']) for x in s.values())
        row['bothGrounded']=all(x['grounded']=='true' for x in s.values())
        row['globalTPS']=float(t['tps']);row['levelTPS']=float(c['levelTps'])
        row['computeActive']=int(t['active']);row['queuedSubmissions']=int(t['queued'])
        exact=[]
        for n,hs in near.items():
            for h in hs:
                m=re.fullmatch(r'(-?\d+),(-?\d+)@5/8',h['wait'])
                if h['nativeState']=='NEEDS_LIGHTING' and h['ceiling']==11 and m:
                    nx,nz=map(int,m.groups())
                    req(abs(nx-h['root'][0])<=1 and abs(nz-h['root'][1])<=1,'physical first blocker adjacency')
                    exact.append({'player':n,'root':h['root'],'neighbor':[nx,nz]})
        row['state5NeighborPlayerRoots']=len(exact)
        row['state5Neighbor']=exact
        row['sharedPhase']=next((m for m,(lo,hi) in shared.items() if lo<=row['startAtMs']<=row['endAtMs']<=hi and lo<=min(ts)<=max(ts)<=hi
          and all((x['sprint']=='true')==(m=='survival-sprint') for x in s.values()) and row['sampleSpanMs']<=200),None)
        rows.append(row)
    return rows
def aggregate(rows):
    counts=sum(r['ownerSamples'] for r in rows)
    # avg is a native integral average; avg*count undercounts actual sum by <count ns/phase/window.
    weighted={p:sum(r['avgNs'][p]*r['ownerSamples'] for r in rows) for p in PHASES}
    den=sum(weighted.values())
    return {'windows':len(rows),'ownerSamples':counts,'phaseTotalLowerBoundNs':weighted,'phaseMaxNs':{p:max((r['maxNs'][p] for r in rows),default=0) for p in PHASES},
      'phaseAverageSharePct':{p:(100*weighted[p]/den if den else 0) for p in PHASES},
      'rateGt1':sum(r['rate']>1 for r in rows),'actualNearMissing':sum(r['physicalNear']<9 for r in rows),
      'levelLt18':sum(r['levelTPS']<18 for r in rows),'bothGrounded':sum(r['bothGrounded'] for r in rows),
      'lastOwnerAtLeast50ms':sum(r['lastOwnerTickNs']>=50_000_000 for r in rows),
      'anyPhaseMaxAtLeast50ms':sum(max(r['maxNs'].values())>=50_000_000 for r in rows),
      'maxSampleSpanMs':max((r['sampleSpanMs'] for r in rows),default=0)}
def arm(p,mode,crc,expected_core,expected_adapter):
    state=json.loads((p/'result.json').read_text());on=mode.startswith('on')
    req(state['stage767ConfiguredFlags']=={'ownerPhaseProfile':on,'verifyMirror':True,'nativeCoreOrAdapterBehaviorChanged':False},'exact observer flag contrast')
    req(state['stage767MetricsSHA']==METRICS_SHA and state['localFixtureCoreSha']==expected_core and state['adapterSha']==expected_adapter,'exact fixture classes/metrics in stopped result')
    req(state['frozenCoreSha']=='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02','untouched root core')
    req(state['cold']==mode.endswith('-cold') and state['arm']==mode.split('-')[0] and set(state['names'])==NAMES and state['seed']==20261228,'exact native representative')
    wal=old.physical_wal(p,state,crc)
    lines=old.ANSI.sub('',(p/'server.log').read_text(errors='replace')).splitlines()
    req(not any('P121_STAGE760_EVENT' in l for l in lines),'earlier overlay absent')
    windows={n:old.phase_windows((p/(n+'.log')).read_text(errors='replace')) for n in NAMES}
    shared={q:(max(v[q][0] for v in windows.values())+100,min(v[q][1] for v in windows.values())-100)
            for q in MODES if all(q in v for v in windows.values())}
    ready,arms,refusals,groups,rawrows=profile_groups(lines)
    issues=[]
    if state['state']!='CLIENT_MOTION_COMPLETE' or state['serverExit']!=0 or state['durableError'] or state['rawError'] or state['walError'] or (p/'driver-exit.txt').read_text().strip()!='0':
        issues.append('actual native route/stop/durable red')
    result={'issues':issues,'actualFixtureCoreSHA':expected_core,'actualAdapterSHA':expected_adapter,'metricsSHA':METRICS_SHA,'physicalWAL':wal,
            'nativeState':state['state'],'sharedWindows':shared,'readyCount':len(ready),'arm':arms,'refusals':refusals,'profileRows':[],'sharedWindowsByMode':{},'slowOwnerWindows':{}}
    if not on:
        if ready or arms or refusals or rawrows:issues.append('default-off native profiler marker unexpectedly present')
        return result
    if len(ready)!=1 or len(arms)!=1 or not rawrows:
        issues.append('native profiler not armed or no windows; inconclusive');return result
    if set(shared)!=set(MODES):
        issues.append('actual shared client phase windows absent');return result
    if refusals:
        f=refusals[0]
        if f['guard']!='owner-or-player-ended' or f['coarseAtMs'] is None or f['coarseAtMs']<max(v[1] for v in shared.values()):
            issues.append('native profiler refused before actual shared motion finished or guard unexpected')
    rows=correlate(groups,shared);req(len(rows)==len(rawrows),'exact all native profile rows in a coarse group')
    selected=[r for r in rows if r['sharedPhase'] is not None]
    result['profileRows']=rows
    result['correlationDeclines']=dict(collections.Counter(r['correlationDecline'] for r in rows if 'correlationDecline' in r))
    result['sharedWindowsByMode']={q:aggregate([r for r in selected if r['sharedPhase']==q]) for q in MODES}
    slow=[r for r in selected if r['lastOwnerTickNs']>=50_000_000 or max(r['maxNs'].values())>=50_000_000]
    result['slowOwnerWindows']=aggregate(slow)
    if any(v['windows']<8 or v['ownerSamples']<8 for v in result['sharedWindowsByMode'].values()):issues.append('insufficient whole bounded profile windows in each shared actual motion phase')
    if not slow:issues.append('no actual slow owner phase window witness; inconclusive')
    return result
def selftest():
    s='P121_STAGE763_PROFILE_WINDOW n=1 startAtMs=1000 endAtMs=2000 elapsedNs=1000000000 firstServerTick=100 endServerTick=120 ownerSamples=15 lastOwnerTickNs=80000000 rate=2 phases='+','.join(PHASES)+' avgNs='+','.join(['2000000']*10)+' maxNs='+','.join(['12000000']*10)
    r=parse_window(s);req(r['ownerSamples']==15 and r['avgNs']['heartbeat']==2000000,'synthetic valid owner window')
    lines=[READY,'P121_TICK_SAMPLE atMs=1000','P121_STAGE763_PROFILE_ARM atMs=1000 serverTick=100','P121_TICK_SAMPLE atMs=2000',s]
    req(len(profile_groups(lines)[4])==1,'one bounded synthetic callback window')
    for bad in (s.replace('n=1','n=81'),s.replace('endAtMs=2000','endAtMs=999'),s.replace('elapsedNs=1000000000','elapsedNs=10000000001'),
      s.replace('endServerTick=120','endServerTick=99'),s.replace('ownerSamples=15','ownerSamples=21'),s.replace('rate=2','rate=21'),
      s.replace('heartbeat,blockLight','blockLight,heartbeat'),s.replace('lastOwnerTickNs=80000000','lastOwnerTickNs=1000000001'),
      s.replace('avgNs=2000000','avgNs=13000000'),
      s.replace('maxNs=12000000','maxNs=1000000001'),s.replace('ownerSamples=15','ownerSamples=0'),
      s.replace('endAtMs=2000','endAtMs=2501')):
        try:parse_window(bad)
        except AssertionError:pass
        else:raise AssertionError('malformed owner phase window accepted')
    for bad in ([*lines,s],[READY,'P121_TICK_SAMPLE atMs=2000',s],[*lines[:-1],s.replace('n=1','n=2')]):
        try:profile_groups(bad)
        except AssertionError:pass
        else:raise AssertionError('malformed owner phase continuity accepted')
    print('P121_STAGE767_PROFILE_CONTRACT 15 malformed synthetic rows/groups and two valid synthetic-only checks')
def main():
    if len(sys.argv)==2 and sys.argv[1]=='--self-test':selftest();return
    p=pathlib.Path(sys.argv[1]);lib=ctypes.CDLL(str(pathlib.Path(sys.argv[2]).resolve()))
    crc=lib.crc32c;crc.argtypes=[ctypes.c_char_p,ctypes.c_size_t];crc.restype=ctypes.c_uint32
    req(crc(b'123456789',9)==0xe3069283,'hardware CRC vector')
    expected_core=os.environ['PNX_STAGE767_FIXTURE_CORE_SHA'];expected_adapter=os.environ['PNX_STAGE712_ADAPTER_SHA']
    req(os.environ['PNX_STAGE767_METRICS_SHA']==METRICS_SHA,'exact retained Stage763 metrics output only')
    strict_exit=int((p/'strict-stage767-exit.txt').read_text().strip())
    arms={};issues=[]
    for mode in ARMS:
        try:arms[mode]=arm(p/mode,mode,crc,expected_core,expected_adapter)
        except Exception as e:arms[mode]={'issues':[type(e).__name__+': '+str(e)],'profileRows':[]}
        issues.extend(f'{mode}: {x}' for x in arms[mode]['issues'])
    cold_common={}
    try:
        a,b=[json.loads((p/m/'result.json').read_text()) for m in ('off-cold','on-cold')]
        ca=set(a['acks'])&set(b['acks']);cr=set(a['raw'])&set(b['raw']);co=ca&cr
        cold_common={'rawCommon':len(cr),'ackCommon':len(ca),'rawAckCommon':len(co),'rawDiff':sorted(k for k in cr if a['raw'][k]!=b['raw'][k]),'ackDiff':sorted(k for k in ca if a['acks'][k]!=b['acks'][k])}
        req(len(co)>=9 and not cold_common['rawDiff'] and not cold_common['ackDiff'] and any(a['raw'][k][0]>0 for k in co),'exact paired cold common raw/ACK mismatch or absence')
    except Exception as e:issues.append('cold cross-arm raw/ACK: '+type(e).__name__+': '+str(e))
    report={'scope':'actual cloud native existing Level profiler, no behavior or cadence change; bounded window attribution only and strict native movement preserved; no performance/phone/Nexuz/release claim',
      'arms':arms,'coldCrossArmRawAck':cold_common,'strictStage735bAdaptedExit':strict_exit,'strictPass':strict_exit==0,'issues':issues,'specificDiagnosticPositive':not issues,'productionAcceptance':False,'selected':False}
    (p/'stage767-owner-phase-witness.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print('P121_STAGE767_PROFILE_RESULT',json.dumps({**report,'arms':{m:{k:v for k,v in a.items() if k!='profileRows'} for m,a in arms.items()}},sort_keys=True))
    req(not issues,'actual owner phase attribution or durability red')
    req(strict_exit==0,'original strict native grounded gameplay red; not selected')
if __name__=='__main__':main()
