"""Stage744 native diagnostic: current live bounds only, original loop never skipped.
Original Stage735 strict native analyzer runs independently and exit remains authoritative."""
import collections,json,pathlib,re,sys
ROW=re.compile(r'^P121_STAGE744_RANGE thread=(ComputeThreadPool-thread-[01]) stage=(startup|moving) sample=(\d+) ord=(\d+) atMs=(\d+) y=(-?\d+) count=(\d+) active=(\d+) min=(-?\d+) max=(-?\d+) bounds=([-0-9,;]+) same=(true|false)$')
REF=re.compile(r'^P121_STAGE744_REFUSE thread=(ComputeThreadPool-thread-[01]) stage=(startup|moving) sample=(\d+) ord=(\d+) reason=([a-z-]+)$')
def parse(log):
    rows=[];refused=[];issues=[];observed=collections.defaultdict(list)
    for line in log.splitlines():
        if line.startswith('P121_STAGE744_RANGE '):
            m=ROW.fullmatch(line)
            if not m:issues.append('malformed range row');continue
            t,stage,idx,ordn,ms,y,count,active,lo,hi,shape,same=m.groups()
            idx,ordn,ms,y,count,active,lo,hi=map(int,(idx,ordn,ms,y,count,active,lo,hi))
            try:
                bounds=[tuple(map(int,b.split(','))) for b in shape.split(';')]
                assert len(bounds)==count and 1<=count<=64 and all(len(b)==2 for b in bounds)
                assert active==sum(a<=y<b for a,b in bounds)
                assert lo==min(a for a,b in bounds) and hi==max(b for a,b in bounds)
            except Exception:
                issues.append('inconsistent live range row');continue
            observed[t].append((stage,idx,ordn,ms))
            if active==0 and same!='true':issues.append('all sampled current ranges inactive but original changed identity')
            rows.append({'thread':t,'stage':stage,'sample':idx,'ordinal':ordn,'atMs':ms,'y':y,'count':count,'active':active,'min':lo,'max':hi,'bounds':bounds,'same':same=='true'})
        elif line.startswith('P121_STAGE744_REFUSE '):
            m=REF.fullmatch(line)
            if not m:issues.append('malformed refusal row');continue
            t,stage,idx,ordn,why=m.groups();idx,ordn=map(int,(idx,ordn));observed[t].append((stage,idx,ordn,None));refused.append({'thread':t,'stage':stage,'sample':idx,'ordinal':ordn,'reason':why})
    for t,seq in observed.items():
        ords=[o for _,_,o,_ in seq]
        stages=[stage for stage,_,_,_ in seq]
        if ords!=sorted(set(ords)) or any(o<1 or (o-1)%4096 for o in ords) or stages!=sorted(stages,reverse=True):
            issues.append('global sample ordinal/stage order mismatch '+t)
        for stage,cap in (('startup',8),('moving',512)):
            selected=[(i,o) for st,i,o,_ in seq if st==stage]
            if len(selected)>cap or [i for i,_ in selected]!=list(range(1,len(selected)+1)):
                issues.append('sample stage cap/index mismatch '+t+' '+stage)
            if stage=='startup' and any(o!=1+(i-1)*4096 for i,o in selected):
                issues.append('startup sample cadence mismatch '+t)
        ts=[x for _,_,_,x in seq if x is not None]
        if ts!=sorted(ts):issues.append('clock order mismatch '+t)
    return rows,refused,issues
def stats(rows):
    n=len(rows)
    skip=sum(r['active']==0 and r['same'] for r in rows)
    outside=sum((r['y']<r['min'] or r['y']>=r['max']) and r['active']==0 and r['same'] for r in rows)
    return {'samples':n,'allCurrentRangesInactiveAndOriginalSame':skip,'outsideCurrentUnionAndOriginalSame':outside,
            'fractionOfObservedSamplesOutsideUnion':None if not n else outside/n,
            'someActive':sum(r['active']>0 for r in rows),'yMin':min((r['y'] for r in rows),default=None),'yMax':max((r['y'] for r in rows),default=None)}
def audit(root,arm):
    issues=[]
    p=root/arm
    if not (p/'result.json').is_file():return {'issues':['missing actual native result'],'rows':[]}
    result=json.loads((p/'result.json').read_text())
    rows,refused,bad=parse((p/'server.log').read_text(errors='replace'));issues.extend(bad)
    if result.get('diagnosticAddonSha')!='112e1e4b569ba473a673739c5e01aff893047398741d5eddc8c5944eebf18eec':issues.append('actual addon identity missing')
    if result.get('serverExit')!=0 or result.get('state')!='CLIENT_MOTION_COMPLETE' or result.get('durableError') or result.get('rawError') or result.get('walError'):issues.append('original native motion/close/durable red')
    if refused:issues.append('unknown or changed range/list/pin observations')
    shapes=sorted(set(tuple(tuple(b) for b in r['bounds']) for r in rows))
    if len(shapes)!=1:issues.append('actual sampled ordered ranges not uniquely stable')
    if any((r['count'],r['min'],r['max'])!=(12,-64,62) for r in rows):issues.append('actual range envelope differs from static pack')
    byphase={}
    for mode in ('survival-walk','survival-sprint'):
        try:
            a=[]
            for n in ('R16FixtureA','R16FixtureB'):
                p0=[r for r in result['phases'][n] if r['mode']==mode]
                assert len(p0)==1
                a.append((p0[0]['wallStartMs'],p0[0]['wallEndMs']))
            # Coarse same-host wall; only retain strictly inside the overlap with 100ms margin.
            t0=max(x[0] for x in a)+100;t1=min(x[1] for x in a)-100
            assert t0<t1
            byphase[mode]=stats([r for r in rows if r['stage']=='moving' and t0<=r['atMs']<=t1])
        except Exception:issues.append('actual phase wall overlap absent '+mode)
    if len(byphase)!=2 or any(x['samples']<4 for x in byphase.values()):issues.append('insufficient bounded moving observations')
    if not any(x['outsideCurrentUnionAndOriginalSame']>0 for x in byphase.values()):issues.append('no positive actual moving outside-union observation')
    if not any(r['active']>0 for r in rows):issues.append('no contrast in-range observation')
    return {'issues':issues,'allObserved':stats(rows),'startupObserved':stats([r for r in rows if r['stage']=='startup']),'movingObserved':stats([r for r in rows if r['stage']=='moving']),'moving':byphase,'orderedBoundsObserved':shapes,'refused':refused,'rows':rows,
            'diagnosticPositive':not issues,'speedAccepted':False}
def contract():
    base='P121_STAGE744_RANGE thread=ComputeThreadPool-thread-0 stage=startup sample=1 ord=1 atMs=1000 y=100 count=2 active=0 min=-64 max=42 bounds=-64,20;-20,42 same=true'
    a,b,c=parse(base);assert not b and not c and stats(a)['outsideCurrentUnionAndOriginalSame']==1
    for m in (base.replace('active=0','active=1'),base.replace('same=true','same=false'),
              base.replace('ord=1 ','ord=2 '),base+'\n'+base,base.replace('min=-64','min=-63'),
              base.replace(' count=2',' count=3'),base.replace('bounds=-64,20','bounds=bad')):
        assert parse(m)[2],m
    moving=base.replace('stage=startup','stage=moving').replace('ord=1 ','ord=65537 ').replace('atMs=1000','atMs=2000')
    a,b,c=parse(base+'\n'+moving);assert len(a)==2 and not b and not c
    second=moving.replace('sample=1','sample=2').replace('ord=65537','ord=69633').replace('atMs=2000','atMs=2500')
    assert not parse(base+'\n'+moving+'\n'+second)[2]
    for m in (moving+'\n'+base,base+'\n'+moving+'\n'+moving,base+'\n'+second,
              base+'\n'+moving.replace('ord=65537','ord=65538')):
        assert parse(m)[2],m
    print('P121_STAGE744_PARSER_CONTRACT_PASS 11 strict negative cases and separate movement budget reset')
if __name__=='__main__':
    if len(sys.argv)==2 and sys.argv[1]=='--self-test':contract();sys.exit()
    root=pathlib.Path(sys.argv[1]);original=int((root/'original-stage735-exit.txt').read_text())
    scopes={a:audit(root,a) for a in ('off','on','off-cold','on-cold')}
    passed=all(not v['issues'] for v in scopes.values())
    report={'scope':'actual local native diagnostic only; no speed selection; bounded live range snapshots, no stale-state proof; original loop unchanged',
            'originalStrictStage735Exit':original,'diagnosticAllArmsPositive':passed,'productionAcceptance':False,'selected':False,'arms':scopes}
    (root/'stage744-range-observations.json').write_text(json.dumps(report,indent=2))
    print('P121_STAGE744_RANGE_RESULT '+json.dumps({k:v if k!='arms' else {a:{p:q for p,q in x.items() if p!='rows'} for a,x in v.items()} for k,v in report.items()},sort_keys=True))
    assert passed,'native range diagnostic incomplete/red'
    assert original==0,'original native strict gates remain red'
