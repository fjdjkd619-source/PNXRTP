#!/usr/bin/env python3
"""Stage768 exact same-runner balanced screen. Never a production acceptance."""
from pathlib import Path
import argparse,collections,json,math,re,statistics,sys

ANSI=re.compile(r'\x1b\[[0-?]*[ -/]*[@-~]')
WORK={
 'featureStages':r'Terra feature stages completed count=(\d+) chunk=\((-?\d+), (-?\d+)\) pack=overworld$',
 'anchorApplying':r'Anchor writes applying chunk=\((-?\d+), (-?\d+)\) stagedBlocks=(\d+)$',
 'anchorApplied':r'Anchor writes applied chunk=\((-?\d+), (-?\d+)\)$',
 'anchorDurable':r'Anchor population durably completed chunk=\((-?\d+), (-?\d+)\)$',
 'applyReady':r'Cross-chunk apply ready chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]$',
 'prepared':r'Cross-chunk target prepared chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]$',
 'persisted':r'Cross-chunk target persisted chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]$',
 'projection':r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=[0-9a-f]{64}$',
}
PROOF_KEYS=('digest','ack','raw','biome','blockEntities','extra','records','sections','water0','water1','waterColumns')
ORDER={999:['off','on','on','off'],20261228:['on','off','off','on']}

def work_window(path,phase):
    rows=[ANSI.sub('',l) for l in path.read_text(errors='replace').splitlines()]
    bounds={direction:[i for i,l in enumerate(rows) if re.fullmatch(r'P121_STAGE765_PROBE PHASE_WINDOW phase='+phase+r' boundary='+direction+r' wallMs=\d+',l)] for direction in ('start','end')}
    assert all(len(v)==1 for v in bounds.values()) and bounds['start'][0]<bounds['end'][0], 'phase boundaries absent'
    timed=rows[bounds['start'][0]:bounds['end'][0]+1]
    result={}
    for key,regex in WORK.items():
        matches=[tuple(map(int,m.groups())) for l in timed if (m:=re.search(regex,l))]
        coords=[(m[1],m[2]) if key=='featureStages' else m[:2] for m in matches]
        result[key+'Rows']=len(matches)
        result[key+'Unique']=len(set(coords))
        if key=='featureStages':result['featureStagesTotal']=sum(m[0] for m in matches)
        if key=='anchorApplying':result['anchorStagedBlocks']=sum(m[2] for m in matches)
        if key=='projection':result['projectionCells']=sum(m[2] for m in matches)
    # These are actual exhaustive emitted feature-stage/anchor application/durable rows,
    # not sampled "Terra terrain chunk count" progress lines or theoretical work.
    if phase=='fresh':
        assert result['featureStagesTotal']>0 and result['anchorDurableUnique']>0 and result['persistedUnique']>=12 and result['projectionUnique']>=12
    assert any(re.search(r'\[info\]\[gc\] Using G1$',l) for l in rows),'common GC log missing'
    pauses=[]
    full=[]
    for l in timed:
        if re.search(r'\[info\]\[gc\].*GC\(\d+\).*Pause',l):
            m=re.search(r'(\d+(?:\.\d+)?)ms$',l)
            assert m,'unparsed native GC pause'
            pauses.append(float(m[1]))
            if 'Pause Full' in l:full.append(l)
    return result,{'pauseMs':sum(pauses),'pauseCount':len(pauses),'pauseMaxMs':max(pauses,default=0),'fullGC':len(full)}

def host_metrics(bounds,phase):
    assert set(bounds)=={'start','end'}
    a,b=bounds['start'],bounds['end']
    assert all(v.get('phase')==phase and not v.get('error') and 0<=v['observedMs']-v['markerMs']<=2000 for v in (a,b)),'observer interval invalid'
    elapsed=(b['observedMs']-a['observedMs'])*1000
    assert elapsed>0 and b['markerMs']>a['markerMs']
    delta={k:b['cpuStat'][k]-a['cpuStat'][k] for k in ('usage_usec','nr_periods','nr_throttled','throttled_usec')}
    assert min(delta.values())>=0 and delta['nr_throttled']<=delta['nr_periods']
    assert a['nativeCpuTicks'].keys()==b['nativeCpuTicks'].keys() and len(a['nativeCpuTicks'])==3
    ticks=[y-x for k in a['nativeCpuTicks'] for x,y in zip(a['nativeCpuTicks'][k],b['nativeCpuTicks'][k],strict=True)]
    assert len(ticks)==24 and min(ticks)>=0 and sum(ticks)>0
    return {'cpuDelta':delta,'observerElapsedUs':elapsed,'observerLagMs':[a['observedMs']-a['markerMs'],b['observedMs']-b['markerMs']],
            'throttleFraction':delta['throttled_usec']/(3*elapsed),'irqStealFraction':sum(ticks[i] for i in range(24) if i%8 in (5,6,7))/sum(ticks)}

def arm_data(arm,report,directory):
    r=report['arms'][arm];d=r['driver']
    assert d['arm']==arm and d['trace']=='false' and not d['failed'] and r['errors']==[]
    assert [p['phase'] for p in d['phases']]==['fresh','cold']
    data={'arm':arm,'seed':d['seed'],'artifactPins':d['artifactPins'],'policy':d['policy']['preparation'],'affinity':d['cpuAffinity'],
          'peakMemoryBytes':r['peakMemoryBytes']}
    assert 0<data['peakMemoryBytes']<=6442450944
    for phase in ('fresh','cold'):
        x=r[phase];g=x['generationDiagnosticOnly'];status=next(p for p in d['phases'] if p['phase']==phase)
        assert not x['errors'] and not x['nativeWorkerTrace'] and not x['nativeWorkerTraceInsideFixedWindow']
        assert len(x['proof'])==12 and set(x['nativeWorkerMetrics'])=={'ComputeThreadPool-thread-0','ComputeThreadPool-thread-1'}
        workers=x['nativeWorkerMetrics']
        assert len({v['id'] for v in workers.values()})==2 and all(v['id']>0 and v['cpuNs']>0 and v['allocationBytes']>0 for v in workers.values())
        assert len(x['independentWAL']['allAcks'])>=12 and len(x['independentRaw'])==12
        w,gc=work_window(directory/(phase+'-server.log'),phase)
        h=host_metrics(status['hostBoundaries'],phase)
        wall=int(g['wallNs']);cpu=int(g['processCpuNs']);tps=float(g['minLevelTps'])
        assert min(wall,cpu,tps)>0 and math.isfinite(tps)
        if phase=='fresh':
            assert not x['nativeWork']['preReadyFixed'] and len(x['nativePrephysics'])==12
            alloc=sum(v['allocationBytes'] for v in workers.values())/w['featureStagesTotal']
        else:
            assert not x['nativePrephysics'];alloc=None
        data[phase]={'wallNs':wall,'processCpuNs':cpu,'ownerCpuNs':int(g['ownerCpuNs']),'ownerAllocationBytes':int(g['ownerAllocBytes']),
                     'computeAllocationBytes':sum(v['allocationBytes'] for v in workers.values()),'computeCpuNs':sum(v['cpuNs'] for v in workers.values()),
                     'computeAllocationPerFeatureStage':alloc,'workers':workers,'minLevelTps':tps,
                     'readyP95Ns':sorted(v['requestWallNs'] for v in x['proof'].values())[math.ceil(.95*12)-1],
                     'nativeWorkWindow':w,'gc':gc,'host':h,
                     'fixedProof':{k:{key:v[key] for key in PROOF_KEYS} for k,v in x['proof'].items()},
                     'raw':x['independentRaw'],'prephysics':x['nativePrephysics'],'acks':x['independentWAL']['allAcks']}
    return data

def spread(v):
    assert len(v)==2 and min(v)>0
    return abs(v[0]-v[1])/statistics.median(v)

def lower_metric(arms,get):
    a=[get(r) for r in arms if r['arm']=='off'];b=[get(r) for r in arms if r['arm']=='on']
    assert len(a)==len(b)==2 and min(a+b)>0
    medA=statistics.median(a);medB=statistics.median(b);gain=1-medB/medA
    threshold=max(.10,spread(a)+.05)
    adjacent=[]
    for x,y in ((arms[0],arms[1]),(arms[2],arms[3])):
        old,new=(x,y) if x['arm']=='off' else (y,x)
        adjacent.append(1-get(new)/get(old))
    return {'off':a,'on':b,'medianOff':medA,'medianOn':medB,'offSpread':spread(a),'onSpread':spread(b),'relativeGain':gain,
            'requiredGain':threshold,'adjacentGain':adjacent,'pass':gain>=threshold and min(adjacent)>0}

def no_regression(arms,get,higher=False):
    a=[get(r) for r in arms if r['arm']=='off'];b=[get(r) for r in arms if r['arm']=='on']
    medA=statistics.median(a);medB=statistics.median(b)
    worsening=(1-medB/medA) if higher else (medB/medA-1)
    limit=max(.10,spread(a),spread(b))
    return {'off':a,'on':b,'medianOff':medA,'medianOn':medB,'worsening':worsening,'limit':limit,'pass':worsening<=limit}

def evaluate(seed,arms):
    issues=[]
    def gate(ok,msg):
        if not ok:issues.append(msg)
    gate([r['arm'] for r in arms]==ORDER[seed],'balanced order mismatch')
    for r in arms:
        gate(r['seed']==seed and r['artifactPins']==arms[0]['artifactPins'] and r['policy']==arms[0]['policy'] and r['affinity']==arms[0]['affinity'],'paired exact input mismatch')
        for p in ('fresh','cold'):
            z=r[p];base=arms[0][p]
            gate(z['fixedProof']==base['fixedProof'] and z['raw']==base['raw'],'all-four exact fixed durable raw mismatch '+p)
            # Prephysics observations count may vary; actual fixed projection cells and SHA must match.
            def projection(x):return {k:(v['cells'],v['sha256']) for k,v in x['prephysics'].items()}
            gate(projection(z)==projection(base),'all-four prephysics mismatch '+p)
            for other in arms:
                aa=z['acks'];bb=other[p]['acks']
                gate(bool(aa and bb) and all(aa[k]==bb[k] for k in aa.keys()&bb.keys()),'all-four independent common ACK mismatch '+p)
            gate(z['host']['throttleFraction']<=.10 and z['host']['irqStealFraction']<=.05 and z['gc']['fullGC']==0 and z['gc']['pauseMs']/(z['wallNs']/1e6)<=.10,'abnormal host throttle/IRQ/steal/GC '+p)
    counts={}
    for p in ('fresh','cold'):
        counts[p]={}
        for k in arms[0][p]['nativeWorkWindow']:
            vals=[r[p]['nativeWorkWindow'][k] for r in arms]
            relative=(max(vals)-min(vals))/min(vals) if min(vals)>0 else (0 if max(vals)==0 else None)
            counts[p][k]={'values':vals,'relativeRange':relative}
            gate(relative is not None and relative<=.05,'actual non-target stage work differs >5% '+p+'/'+k)
    gains={
        'freshWallNs':lower_metric(arms,lambda r:r['fresh']['wallNs']),
        'freshProcessCpuNs':lower_metric(arms,lambda r:r['fresh']['processCpuNs']),
        'freshComputeAllocationPerFeatureStage':lower_metric(arms,lambda r:r['fresh']['computeAllocationPerFeatureStage']),
    }
    for k,v in gains.items():gate(v['pass'],'material balanced gain not established '+k)
    regressions={'peakMemoryBytes':no_regression(arms,lambda r:r['peakMemoryBytes'])}
    for p in ('fresh','cold'):
        for k in ('readyP95Ns','minLevelTps'):
            regressions[p+k]=no_regression(arms,lambda r:r[p][k],k=='minLevelTps')
    for k in ('wallNs','processCpuNs'):
        regressions['cold'+k]=no_regression(arms,lambda r:r['cold'][k])
    for k,v in regressions.items():gate(v['pass'],'material regression '+k)
    return {'scope':'balanced fixed12 native performance screen only; no grounded movement, Nexuz, or release',
            'seed':seed,'order':ORDER[seed],'sameWorkCounts':counts,'gains':gains,'regressions':regressions,
            'issues':sorted(set(issues)),'specificMaterialScreenPositive':not issues,'productionAcceptance':False}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);ap.add_argument('seed',type=int,choices=tuple(ORDER));a=ap.parse_args()
    arms=[];issues=[]
    for i,repeat in enumerate(('first','second')):
        directory=a.root/repeat
        try:
            report=json.loads((directory/'stage765-paired-proof.json').read_text())
            assert report['functionalPaired'] and not report['issues'] and not report['productionAcceptance']
            assert not report['specificFreshProcessPositive'] and not report['specificFixedWindowPositive'], 'candidate trace in timed proof'
            for arm in ORDER[a.seed][2*i:2*i+2]:arms.append(arm_data(arm,report,directory/arm))
        except Exception as e:issues.append(repeat+': '+type(e).__name__+': '+str(e))
    try:
        assert len(arms)==4 and not issues
        order=(a.root/'order.txt').read_text().splitlines()
        assert order==ORDER[a.seed],'actual workflow order mismatch'
        result=evaluate(a.seed,arms)
    except Exception as e:
        result={'scope':'incomplete native performance screen','seed':a.seed,'issues':issues+[type(e).__name__+': '+str(e)],
                'specificMaterialScreenPositive':False,'productionAcceptance':False}
    result['arms']=arms
    (a.root/'stage768-balanced-proof.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print('P121_STAGE768_RESULT',json.dumps({k:v for k,v in result.items() if k!='arms'},sort_keys=True,allow_nan=False))
    assert result['specificMaterialScreenPositive'],'not a selected native performance candidate'

if __name__=='__main__':main()
