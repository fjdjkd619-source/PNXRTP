#!/usr/bin/env python3
"""Independent read-only damage/death and slot attribution; never a release gate waiver."""
import json,re,sys
from pathlib import Path
from collections import defaultdict
PAT=r'P121_STAGE660_(DAMAGE|DEATH|SLOT) (.*)'
expected={'R16FixtureA':('minecraft:apple',3),'R16FixtureB':('minecraft:bread',5)}
def parse(log):
    records=defaultdict(list)
    for i,line in enumerate(log.splitlines()):
        if 'P121_STAGE660_' not in line: continue
        m=re.fullmatch(PAT,line.strip())
        if not m: raise ValueError(f'malformed Stage660 marker line={i+1}')
        kind,body=m.groups()
        row=dict(x.split('=',1) for x in body.split())
        required={'name','atMs','tid','slot','count','health','x','y','z'}
        if kind=='DEATH': required|={'cancelled','keepInventory','witnessDrops'}
        if kind=='DAMAGE': required|={'cancelled','cause','amount'}
        if required!=set(row) or row['name'] not in expected: raise ValueError(row)
        name=row.pop('name')
        row['atMs']=int(row['atMs']);row['tid']=int(row['tid']);row['count']=int(row['count'])
        for k in ('health','x','y','z'):row[k]=float(row[k])
        if kind=='DAMAGE':row['amount']=float(row['amount'])
        if kind=='DEATH':row['witnessDrops']=int(row['witnessDrops'])
        for k in ('cancelled','keepInventory'):
            if k in row:
                if row[k] not in ('true','false'): raise ValueError(row)
                row[k]=row[k]=='true'
        records[name].append({'line':i+1,'kind':kind,**row})
    return dict(records)
def summarize(records,names,fresh):
    out={}
    for n in names:
        rows=records.get(n,[])
        slots=[r for r in rows if r['kind']=='SLOT']
        if not slots: raise ValueError(f'missing native slot witness {n}')
        want=expected[n]
        equal=lambda r:(r['slot'],r['count'])==want
        initial=next((r for r in slots if equal(r)),None)
        losses=[];previous=None
        for r in slots:
            if previous and equal(previous) and not equal(r):
                # Native MONITOR events are positive evidence only if a real
                # death between the two native inventory samples records a lost
                # expected drop. A damage event alone or y anomaly isn't proof.
                interval=[q for q in rows if previous['line']<q['line']<r['line'] and q['kind']!='SLOT']
                death=[q for q in interval if q['kind']=='DEATH' and not q['cancelled'] and not q['keepInventory'] and q['witnessDrops']>=want[1]]
                losses.append({'before':previous,'after':r,'events':interval,'uncancelledDeathWithExpectedDrops':bool(death)})
            previous=r
        out[n]={'initialExpected':bool(initial),'initialExpectedSlot':initial,'lastSlot':slots[-1],'slotSamples':len(slots),'damageEvents':[q for q in rows if q['kind']=='DAMAGE'],'deathEvents':[q for q in rows if q['kind']=='DEATH'],'lossTransitions':losses}
        if fresh and not initial: raise ValueError(f'no actual initial fixture seed witness {n}')
    return out
def actual(path):
    out={}
    for mode in ('off','on'):
        root=path/mode
        r=json.loads((root/'result.json').read_text())
        names=sorted(r['players'])
        fresh=summarize(parse((root/'server.log').read_text(errors='replace')),names,True)
        cold=summarize(parse((root/'cold-server.log').read_text(errors='replace')),names,False)
        for n in names:
            for summary, expectedMap in ((fresh,r['firstInventory']),(cold,r['coldReconnect']['inventory'])):
                last=summary[n]['lastSlot']; assert [last['slot'],last['count']]==expectedMap[n], ('native Stage660 sample mismatch',n,last,expectedMap[n])
        out[mode]={'fresh':fresh,'cold':cold,'inventoryAcceptance':r['inventoryAcceptance'],'survivalMotionGate':r['survivalMotionGate'],'authorityIdentical':r['freshStoppedAudit']==r['coldReconnect']['stoppedAudit'],'ownedByteMapIdentical':r['coldReconnect']['ownedByteMapIdentical']}
    (path/'stage660-inventory-attribution.json').write_text(json.dumps(out,indent=2))
    print('P121_STAGE660_ACTUAL',json.dumps(out,sort_keys=True))
def test():
    base='name=R16FixtureA atMs=1 tid=3'
    loc='health=10.000000 x=1.000 y=20.000 z=1.000'
    pre=f'P121_STAGE660_SLOT {base} slot=minecraft:apple count=3 {loc}'
    post=f'P121_STAGE660_SLOT {base} slot=minecraft:air count=0 {loc}'
    death=f'P121_STAGE660_DEATH {base} cancelled=false keepInventory=false {loc} slot=minecraft:apple count=3 witnessDrops=3'
    d=summarize(parse('\n'.join((pre,death,post))),['R16FixtureA'],True)
    assert d['R16FixtureA']['lossTransitions'][0]['uncancelledDeathWithExpectedDrops']
    for bad in (death.replace('cancelled=false','cancelled=true'),death.replace('keepInventory=false','keepInventory=true'),death.replace('witnessDrops=3','witnessDrops=0')):
        d=summarize(parse('\n'.join((pre,bad,post))),['R16FixtureA'],True)
        assert not d['R16FixtureA']['lossTransitions'][0]['uncancelledDeathWithExpectedDrops']
    print('P121_STAGE660_ANALYZER_CONTRACT_PASS')
if __name__=='__main__':
    test() if sys.argv[1]=='--selftest' else actual(Path(sys.argv[1]))
