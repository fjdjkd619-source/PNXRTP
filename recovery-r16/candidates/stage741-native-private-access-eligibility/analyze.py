#!/usr/bin/env python3
"""Stage741 first-bypass/first-attempt eligibility ONLY (no motion speed selection)."""
import collections,json,os,pathlib,re,sys
LABELS=('startup','before-motion','walk-start','walk-end','sprint-start','sprint-end','post-motion')
CORE='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
ACTUAL='P121_STAGE741_ACTUAL_CORE classSHA=b2be4048fb7bf2ef39494ce82cfbed426dd12ec8567b3652c6993cc5bb3f9559 enabled=true trace=true world=world'
TRACE=re.compile(r'^P121_STAGE740_PRIVATE_ACCESS levelIdentity=(-?\d+) entry=(true|false) atMs=(\d+) tid=(\d+)$')
END=re.compile(r'^P121_STAGE741_ENDPOINT phase=(fresh|cold) label=([a-z-]+) requestMs=(\d+) boundaryMs=(\d+) atMs=(\d+) levelIdentity=(-?\d+) initialized=(true|false) marked=(true|false) bypass=(true|false) entry=(true|false) connected=(\d+) wrongLevels=(\d+) owner=(true|false)$')
def need(yes,msg):
    if not yes:raise AssertionError(msg)
def audit(label,phase,d,request_lines,log,fixture_sha):
    need(d['frozenCoreSha']==CORE and d['localFixtureCoreSha']==fixture_sha,'wrong actual root/fixture core')
    need(d['cold']==(phase=='cold') and d['arm']==label.split('-')[0] and d['seed'] in (999,20261228),'wrong arm/phase/seed')
    need(d['cloudPathMarkerBound'] and d['localLoopbackOnly'] and d['names']==['R16FixtureA','R16FixtureB'],'not actual disposable co-travel fixture')
    need(d['state']=='CLIENT_MOTION_COMPLETE' and not d['error'] and d['armed'] and d['serverExit']==0,'native clients/close did not finish')
    need(d['clientExit']=={n:0 for n in d['names']} and not(d['durableError'] or d['rawError'] or d['walError']),'native durable/client failures')
    need(d['policyBefore'] and d['policyBefore']==d['policyAfter'],'native identity changed')
    need(log.count(ACTUAL)==1 and sum('P121_STAGE741_ACTUAL_CORE ' in l for l in log)==1,'missing or duplicate actual core witness')
    need(not any('P121_STAGE741_ENDPOINT_ERROR ' in l for l in log),'native owner observation failed')
    requests={}
    for line in request_lines:
        m=re.fullmatch(r'([a-z-]+) (\d+) (\d+)',line);need(m is not None,'malformed request')
        k,a,b=m[1],int(m[2]),int(m[3]);need(k in LABELS and k not in requests and 0<=b<=a,'bad request label/time')
        requests[k]=(a,b)
    need(tuple(requests)==LABELS,'missing or out-of-order endpoint requests')
    need(all(a[0]<=b[0] for a,b in zip(requests.values(),list(requests.values())[1:])), 'request clock moved backwards')
    boundaries={}
    for n in d['names']:
        rows=d['phases'][n];need([x['mode'] for x in rows]==['survival-walk','survival-sprint'],'missing actual native motion phase')
        boundaries[n]={x['mode']:(x['wallStartMs'],x['wallEndMs']) for x in rows}
        need(all(0<a<b for a,b in boundaries[n].values()),'bad actual motion timestamps')
    expected={'startup':0,'before-motion':0}
    for mode,short in [('survival-walk','walk'),('survival-sprint','sprint')]:
        values=[boundaries[n][mode] for n in d['names']]
        start=max(x[0] for x in values);end=min(x[1] for x in values)
        need(start<end,'no actual co-travel overlap')
        expected[short+'-start']=start;expected[short+'-end']=end
    expected['post-motion']=max(expected['walk-end'],expected['sprint-end'])
    need({k:v[1] for k,v in requests.items()}==expected,'request boundary differs from actual client logs')
    begin=min(boundaries[n]['survival-walk'][0] for n in d['names'])
    finish=max(boundaries[n]['survival-sprint'][1] for n in d['names'])
    ends={};traces=collections.defaultdict(list)
    for i,line in enumerate(log):
        if 'P121_STAGE740_PRIVATE_ACCESS ' in line:
            m=TRACE.fullmatch(line);need(m is not None,'malformed actual fast/entry trace')
            traces[int(m[1])].append({'entry':m[2]=='true','atMs':int(m[3]),'tid':int(m[4]),'line':i})
        if 'P121_STAGE741_ENDPOINT ' in line:
            m=END.fullmatch(line);need(m is not None,'malformed owner endpoint')
            k=m[2];need(k in LABELS and k not in ends and m[1]==phase,'duplicate/foreign endpoint')
            row={'requestMs':int(m[3]),'boundaryMs':int(m[4]),'atMs':int(m[5]),'levelIdentity':int(m[6]),
                 'initialized':m[7]=='true','marked':m[8]=='true','bypass':m[9]=='true','entry':m[10]=='true',
                 'connected':int(m[11]),'wrongLevels':int(m[12]),'owner':m[13]=='true','line':i}
            need((row['requestMs'],row['boundaryMs'])==requests[k],'endpoint not bound to exact request')
            need(0<=row['atMs']-row['requestMs']<=(180000 if k=='startup' else 12000),'owner endpoint too late or reversed')
            if k in ('walk-start','walk-end','sprint-start','sprint-end'):
                need(0<=row['requestMs']-row['boundaryMs']<=12000,'client endpoint request too late')
            need(row['initialized'] and row['owner'] and row['wrongLevels']==0 and row['connected']<=2,'actual Level/owner/player scope mismatch')
            if k in ('before-motion','walk-start','sprint-start'):need(row['connected']==2,'both actual native players not on observed Level')
            ends[k]=row
    need(tuple(ends)==LABELS,'missing/out-of-order actual owner endpoint')
    need(len({r['levelIdentity'] for r in ends.values()})==1,'actual Level identity changed')
    identity=ends['startup']['levelIdentity']
    need(ends['startup']['atMs']<=begin and ends['before-motion']['atMs']<=begin,'no actual pre-motion owner observation')
    need(ends['post-motion']['atMs']>=finish and ends['post-motion']['requestMs']>=finish,'no actual post-motion owner bound')
    need(all(a['atMs']<=b['atMs'] for a,b in zip(ends.values(),list(ends.values())[1:])),'owner observation clock reversed')
    events=traces.get(identity,[])
    for id,rows in traces.items():
        need(len(rows)<=2 and len({r['entry'] for r in rows})==len(rows),'unbounded/duplicate native diagnostic trace')
    fast=[r for r in events if not r['entry']];entry=[r for r in events if r['entry']]
    need(len(fast)==1,'no actual positive bypass on observed Level')
    need(fast[0]['atMs']<=begin and ends['before-motion']['bypass'],'no actual pre-motion fast branch witness')
    need(not entry or fast[0]['line']<entry[0]['line'],'actual bypass after monotonic attempted entry')
    for k,row in ends.items():
        prior=[x for x in events if x['line']<row['line']]
        need(row['bypass']==any(not x['entry'] for x in prior),'actual bypass field / native log mismatch '+k)
        need(row['marked']==row['entry']==any(x['entry'] for x in prior),'actual monotonic marker / native entry log mismatch '+k)
    need(not ends['before-motion']['marked'],'private scope attempted before motion; no comparator')
    need(not ends['post-motion']['marked'],'private scope attempted by post-motion endpoint; no comparator')
    need(not entry or entry[0]['atMs']>ends['post-motion']['atMs'],'actual entry precedes or overlaps the observed eligibility window')
    return {'eligibleDuringObservedMotion':True,'actualLevelIdentity':identity,'nativeFirstBypass':fast[0],'nativeFirstEntryAttempt':entry[0] if entry else None,'actualMotionStartMs':begin,'actualMotionEndMs':finish,
            'requests':requests,'ownerEndpoints':ends,'otherLevelTraceCount':sum(len(v) for k,v in traces.items() if k!=identity),'strictSelection':False}

def main():
    root=pathlib.Path(sys.argv[1]);fixture_sha=os.environ['PNX_STAGE741_FIXTURE_SHA'];need(re.fullmatch('[a-f0-9]{64}',fixture_sha),'missing exact local fixture SHA')
    original_exit=int((root/'original-stage735-exit.txt').read_text())
    original=None
    try:original=json.loads((root/'paired-stage735.json').read_text())
    except Exception:pass
    arms={};issues=[]
    for arm in ('off','on'):
        for phase in ('fresh','cold'):
            label=arm if phase=='fresh' else arm+'-cold';p=root/label
            try:
                need((p/'driver-exit.txt').read_text().strip()=='0','original native driver exit red')
                d=json.loads((p/'result.json').read_text())
                need(json.loads((p/'stage741-request-errors.json').read_text())==[],'driver endpoint request observer failed')
                request_lines=(p/'stage741-requests.txt').read_text().splitlines()
                log=(p/'server.log').read_text(errors='replace').splitlines()
                arms[label]=audit(label,phase,d,request_lines,log,fixture_sha)
            except Exception as exc:
                # Keep actual failed run inputs; no missing/red eligibility waived.
                traces=[];endpoints=[]
                if (p/'server.log').exists():
                    for x in (p/'server.log').read_text(errors='replace').splitlines():
                        if x.startswith('P121_STAGE740_PRIVATE_ACCESS '):traces.append(x)
                        if x.startswith('P121_STAGE741_ENDPOINT '):endpoints.append(x)
                arms[label]={'eligibleDuringObservedMotion':False,'error':str(exc),'actualTraceRows':traces,'actualEndpointRows':endpoints,'strictSelection':False}
                issues.append(label+': '+str(exc))
    strict=original_exit==0 and original is not None and not original.get('issues') and not original.get('motionIssues') and not original.get('productionAcceptance')
    result={'scope':'Stage741 actual native hosted loopback eligibility diagnostic only; Stage740 fast guard and bounded trace enabled in both original Stage735 arms; no comparative speed claim, no Nexuz or release',
        'originalStrictStage735Exit':original_exit,'originalStrictPass':strict,'originalStrictIssues':None if original is None else original.get('issues'),'originalStrictMotionIssues':None if original is None else original.get('motionIssues'),
        'eligibilityIssues':issues,'actualPerLevelEligibility':arms,'allActualEligibilityProven':not issues and len(arms)==4,
        'mayProceedToTraceOffComparator':bool(strict and not issues and len(arms)==4),'selected':False,'productionAcceptance':False}
    (root/'stage741-eligibility.json').write_text(json.dumps(result,indent=2)+'\n')
    print('P121_STAGE741_ELIGIBILITY '+json.dumps(result,indent=2))
    need(not issues and len(arms)==4,'strict actual per-Level eligibility diagnostic remains red')
    need(strict,'original strict native Stage735 gates remain red; no selection')
if __name__=='__main__':main()
