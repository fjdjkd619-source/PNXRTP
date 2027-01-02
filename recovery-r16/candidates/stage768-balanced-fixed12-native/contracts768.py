#!/usr/bin/env python3
"""In-memory sensitivity tests for pre-registered balanced decision."""
import copy
from analyze768 import evaluate,lower_metric,no_regression,ORDER

def fixture(seed):
    rows=[]
    for arm,m in zip(ORDER[seed],(1.0,.74,.72,1.02) if seed==999 else (.74,1.0,1.02,.72)):
        p={'wallNs':100*m,'processCpuNs':200*m,'computeAllocationPerFeatureStage':300*m,
           'readyP95Ns':50*m,'minLevelTps':18.5,'nativeWorkWindow':{'featureStagesTotal':2301,'anchorDurableRows':177,'persistedRows':12},
           'raw':{'a':'fixed'},'fixedProof':{'a':'fixed'},'prephysics':{'a':{'cells':5,'sha256':'aaa'}},'acks':{'a':'aaa'},
           'gc':{'pauseMs':0,'fullGC':0},'host':{'throttleFraction':0,'irqStealFraction':0}}
        c=copy.deepcopy(p);c['prephysics']={};c['nativeWorkWindow']={'featureStagesTotal':0,'anchorDurableRows':0,'persistedRows':0}
        rows.append({'seed':seed,'arm':arm,'artifactPins':{'x':'z'},'policy':'exact','affinity':[0,1,2],'peakMemoryBytes':1000*m,'fresh':p,'cold':c})
    return rows

for seed in ORDER:
    original=fixture(seed)
    assert evaluate(seed,original)['specificMaterialScreenPositive']
    negatives=[]
    def altered(change):
        q=copy.deepcopy(original);change(q);negatives.append(q)
    altered(lambda x:x[0].update(arm='on' if x[0]['arm']=='off' else 'off'))
    altered(lambda x:x[0]['fresh']['nativeWorkWindow'].update(featureStagesTotal=3000))
    altered(lambda x:x[0]['cold']['nativeWorkWindow'].update(anchorDurableRows=1))
    altered(lambda x:x[0]['fresh']['raw'].update(a='changed'))
    altered(lambda x:x[0]['fresh']['acks'].update(a='changed'))
    altered(lambda x:x[0]['fresh']['prephysics']['a'].update(cells=6))
    altered(lambda x:x[0]['fresh']['host'].update(throttleFraction=.11))
    altered(lambda x:x[0]['fresh']['host'].update(irqStealFraction=.06))
    altered(lambda x:x[0]['fresh']['gc'].update(fullGC=1))
    altered(lambda x:[r['fresh'].update(wallNs=101) for r in x if r['arm']=='on'])
    altered(lambda x:[r['fresh'].update(processCpuNs=195) for r in x if r['arm']=='on'])
    altered(lambda x:[r['fresh'].update(computeAllocationPerFeatureStage=290) for r in x if r['arm']=='on'])
    altered(lambda x:[r['cold'].update(wallNs=150) for r in x if r['arm']=='on'])
    altered(lambda x:[r['fresh'].update(readyP95Ns=70) for r in x if r['arm']=='on'])
    altered(lambda x:[r['fresh'].update(minLevelTps=12) for r in x if r['arm']=='on'])
    altered(lambda x:[r.update(peakMemoryBytes=1300) for r in x if r['arm']=='on'])
    for q in negatives:
        try: result=evaluate(seed,q)
        except AssertionError: continue # main converts incomplete/invalid evidence into red
        assert not result['specificMaterialScreenPositive'],q
    # A/A spread+5pp independently increases threshold above 10%.
    q=copy.deepcopy(original);off=[r for r in q if r['arm']=='off'];on=[r for r in q if r['arm']=='on']
    off[0]['fresh']['wallNs']=100;off[1]['fresh']['wallNs']=130
    on[0]['fresh']['wallNs']=90;on[1]['fresh']['wallNs']=90
    z=lower_metric(q,lambda r:r['fresh']['wallNs'])
    assert z['relativeGain']>.10 and min(z['adjacentGain'])>0 and z['requiredGain']>.30 and not z['pass']
    # Favorable median cannot hide one adjacent direction regression.
    off[0]['fresh']['wallNs']=100;off[1]['fresh']['wallNs']=100
    on[0]['fresh']['wallNs']=101;on[1]['fresh']['wallNs']=50
    z=lower_metric(q,lambda r:r['fresh']['wallNs'])
    assert z['relativeGain']>.10 and min(z['adjacentGain'])<0 and not z['pass']
print('P121_STAGE768_CONTRACTS_PASS both orders positive, 36 pre-registered negatives, no runtime')
