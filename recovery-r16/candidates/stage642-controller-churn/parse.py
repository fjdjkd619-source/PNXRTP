"""Stage642 independent paired diagnostic; never a release gate waiver."""
from pathlib import Path
import json,re
BASE=Path('pair-evidence')
FIELDS='n tid beginNs endNs runs passes activeGate pendingGate guarded otherGate polled launches dirty stable drive enqueue selfWake zeroLaunch zeroObserved productive aborted runNs schedule cas dirtyAdds dirtyDup'.split()
P=re.compile(r'P121_CONTROLLER_CHURN '+r' '.join(k+r'=(\d+)' for k in FIELDS)+r' origins=(\S+)')
COUNTERS=FIELDS[FIELDS.index('runs'):FIELDS.index('schedule')]
GLOBAL=FIELDS[FIELDS.index('schedule'):]
def rows(log):
    assert 'P121_CONTROLLER_CHURN_CAPPED' not in log, 'capped controller churn trace'
    raw=P.findall(log)
    assert len(raw)==log.count('P121_CONTROLLER_CHURN '),'malformed churn trace'
    out=[]
    for row in raw:
        d=dict(zip(FIELDS,map(int,row[:-1])))
        assert d['endNs']>=d['beginNs']
        d['origins']={} if row[-1]=='-' else {k:int(v) for k,v in (s.rsplit(':',1) for s in row[-1].split(','))}
        assert d['passes']==d['activeGate']+d['pendingGate']+d['guarded']+d['otherGate']
        assert d['passes']==d['zeroLaunch']+d['productive']
        assert d['zeroObserved']<=d['zeroLaunch'] and d['launches']>=d['productive']
        out.append(d)
    assert len({d['n'] for d in out})==len(out)
    return out
def metrics(data,motion=False):
    by={}
    for d in data:by.setdefault(d['tid'],[]).append(d)
    total={k:0 for k in COUNTERS};prefixes={}
    for tid,seq in by.items():
        seq.sort(key=lambda d:d['n'])
        for a,b in zip(seq,seq[1:]):
            assert all(a[k]<=b[k] for k in COUNTERS),('regressed per-worker cumulative',tid)
        first,last=seq[0],seq[-1]
        delta={k:last[k]-(first[k] if motion else 0) for k in COUNTERS}
        for k,v in delta.items():total[k]+=v
        prefixes[str(tid)]={'samples':len(seq),'firstN':first['n'],'lastN':last['n'],'delta':delta}
    # External call origins/dirty-center publications are concurrent global
    # snapshots, not atomic across fields. Max within the observed window is
    # a lower bound. Motion difference is only between first/last sampled
    # snapshot, and has possible boundary overlap.
    ordered=sorted(data,key=lambda d:d['n'])
    if ordered:
        first,last=ordered[0],ordered[-1]
        globalObserved={k:last[k]-(first[k] if motion else 0) for k in GLOBAL}
        origins={k:max(d['origins'].get(k,0) for d in data)-(first['origins'].get(k,0) if motion else 0) for k in sorted({k for d in data for k in d['origins']})}
    else:globalObserved={};origins={}
    assert total['passes']==total['activeGate']+total['pendingGate']+total['guarded']+total['otherGate']
    assert total['passes']==total['zeroLaunch']+total['productive']
    return {'samples':len(data),'workerPrefixes':prefixes,'cumulativeCompleted':total,
      'globalObservedApprox':globalObserved,'callsiteObservedApprox':origins,
      'zeroObservedFraction':total['zeroObserved']/total['passes'] if total['passes'] else None,
      'activeGateFraction':total['activeGate']/total['passes'] if total['passes'] else None,
      'pendingGateFraction':total['pendingGate']/total['passes'] if total['passes'] else None,
      'runWallMs':total['runNs']/1e6,
      'caveat':'Sampled per-thread cumulative prefix; motion only completed prefixes between first/last sample per worker. External schedule/dirty origin snapshots non-atomic and approximate. Wall time not CPU; zeroObserved means no instrumented poll, successful launch, dirty removal, stable check, drive, enqueue or self-wake, NOT a proven safe-to-skip event.'}
out={}; results={}
for arm in ('off','on'):
    root=BASE/arm; r=json.loads(root.joinpath('result.json').read_text()); results[arm]=r
    fresh=rows(root.joinpath('server.log').read_text(errors='replace'))
    cold=rows(root.joinpath('cold-server.log').read_text(errors='replace'))
    mot=rows('\n'.join(r['controllerChurnMotionLines']))
    assert all(x in fresh for x in mot),'motion row absent from fresh stream'
    out[arm]={'fresh':metrics(fresh),'motion':metrics(mot,True),'cold':metrics(cold),
      'strict':r['strictMotionGate'],'functional':r['functionalPass']}
out['independentEquality']={}
for key in ('fixedRawProof','fixedAckProof'):
    a,b=(results[arm][key] for arm in ('off','on'))
    common=sorted(set(a)&set(b));diff=[k for k in common if a[k]!=b[k]]
    out['independentEquality'][key]={'common':len(common),'differences':diff}
BASE.joinpath('controller-churn.json').write_text(json.dumps(out,indent=2))
print('P121_STAGE642_CONTROLLER_CHURN',json.dumps(out,indent=2))
for arm in ('off','on'):
    assert out[arm]['functional']
    for section in ('fresh','motion','cold'):
        sample=out[arm][section]
        assert sample['samples'] and sample['cumulativeCompleted']['runs']>0 and sample['cumulativeCompleted']['passes']>0,('missing actual native controller churn sample',arm,section)
        assert not sample['cumulativeCompleted']['aborted'],('aborted observational scope',arm,section)
for q in out['independentEquality'].values():assert q['common']>=9 and not q['differences']
