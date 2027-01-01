#!/usr/bin/env python3
"""Actual Stage680-production-shaped native owner workload analysis. No movement claim."""
from pathlib import Path
import json,re,sys,statistics
root=Path(sys.argv[1])
COORDS={(x,z) for x in range(4,8) for z in range(11,14)}
ROUNDS=3
DIGEST=re.compile(r'[0-9a-f]{64}')
MARK=re.compile(r'P121_STAGE685 (ARMED|GEN_BEGIN|REQUEST|READY|GEN_DONE|JOURNAL|PROOF|MEASURE|DONE|ERROR) (.*)')
RAW=re.compile(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})')
PERSIST=re.compile(r'Cross-chunk target persisted chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]')
PREPARE=re.compile(r'Cross-chunk target prepared chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]')
SELECT=re.compile(r'P121_STAGE713_CONTROL shortReads=(\d+) longReads=(\d+) reentrantReads=(\d+)')
def coord(row):return int(row['x']),int(row['z'])
def ints(row,keys):return {k:int(row[k]) for k in keys}
def read(arm,phase,seed):
    path=root/arm/(phase+'-server.log')
    if not path.exists():return {'errors':['missing native log']}
    lines=path.read_text(errors='replace').splitlines()
    errors=[];events={};raw={};persist={};prepare={};select=set()
    for i,line in enumerate(lines):
        for bad in ('Permanent chunk generation failure','generation halted','Durable target persistence failed'):
            if bad.lower() in line.lower():errors.append('native durable error '+bad)
        m=MARK.search(line)
        if m:
            kind,body=m.groups()
            if kind=='ERROR':errors.append('native error '+body[:350]);continue
            fields=dict(re.findall(r'(\w+)=([^\s]+)',body))
            if fields.get('phase')!=phase:errors.append('marker phase mismatch '+kind)
            events.setdefault(kind,[]).append(fields)
        m=RAW.search(line)
        if m:
            x,z,c,d=m.groups();k=(int(x),int(z))
            if k in COORDS:raw.setdefault(k,[]).append((i,int(c),d))
        for pattern,dct in ((PREPARE,prepare),(PERSIST,persist)):
            m=pattern.search(line)
            if m:
                k=tuple(map(int,m.groups()))
                if k in COORDS:dct.setdefault(k,[]).append(i)
        if 'P121_STAGE713_CONTROL ' in line:
            m=SELECT.search(line)
            if not m:errors.append('malformed control scratch marker')
            else:select.add(tuple(map(int,m.groups())))
    def must(ok,name):
        if not ok:errors.append(name)
    def single(kind):
        v=events.get(kind,[])
        must(len(v)==1,'marker '+kind+' expected once')
        return v[0] if v else {}
    def keyed(kind,key,expected):
        a={}
        for row in events.get(kind,[]):
            try:k=key(row)
            except Exception:
                errors.append('malformed '+kind);continue
            if k in a:errors.append('duplicate '+kind+' '+str(k))
            a[k]=row
        must(set(a)==expected,'coordinate set '+kind)
        return a
    armed,begin,gen,journal,done=[single(k) for k in ('ARMED','GEN_BEGIN','GEN_DONE','JOURNAL','DONE')]
    try:
        must(int(armed['cpus'])==3 and 2400*1024*1024<=int(armed['heap'])<=2560*1024*1024,'native CPU/heap profile')
        must(begin['levelScheduler']=='true' and int(begin['workers']) in (1,2,3) and int(begin['targets'])==12,'native Level scheduler scope')
        must(journal['ownerTid']==begin['ownerTid'] and journal['store']=='legacy-sharded' and journal['scratch']==str(arm=='on').lower(),'native owner/index/flag')
        must(journal['worldKey']==f'world|{seed}|dimension=0' and int(journal['seed'])==seed,'exact logical world key')
        must(int(gen['targets'])==12 and all(int(gen[k])>0 for k in ('wallNs','ownerCpuNs','ownerAllocBytes','processCpuNs')),'native generation metrics')
        must(int(done['targets'])==12 and int(done['samples'])==12*ROUNDS,'native measured counts')
    except (KeyError,ValueError) as e:errors.append('malformed phase summary '+str(e))
    reqs=keyed('REQUEST',coord,COORDS);ready=keyed('READY',coord,COORDS);proof=keyed('PROOF',coord,COORDS)
    measured=keyed('MEASURE',lambda r:(coord(r),int(r['round'])),{(c,n) for c in COORDS for n in range(ROUNDS)})
    proof_out={};measure_out=[];quiet=True
    for c in sorted(COORDS):
        try:
            q,r,p=reqs[c],ready[c],proof[c]
            must(int(q['wave'])==int(r['wave'])==c[0]-4 and q['preReady']==r['preReady'] and q['preReady'] in ('true','false'),'request wave '+str(c))
            must(all(r[k]=='true' for k in ('exact','lighting','available')) and r['pending']=='false' and int(r['wallNs'])>0,'actual native completion '+str(c))
            must(all(DIGEST.fullmatch(p[k]) for k in ('digest','ack','raw','biome','blockEntities','extra')) and p['digest']==p['ack'] and int(p['sections'])>0 and int(p['records'])>=0,'native ACK/raw proof '+str(c))
            proof_out[str(c)]={**{k:p[k] for k in ('digest','ack','raw','biome','blockEntities','extra')},'records':int(p['records']),'sections':int(p['sections']),'requestWallNs':int(r['wallNs']),'preReady':q['preReady']}
            for i in range(ROUNDS):
                m=measured[c,i]
                must(m['digest']==p['digest'] and m['records']==p['records'] and m['ownerTid']==begin['ownerTid'],'owner round digest/thread '+str(c))
                v=ints(m,('wallNs','cpuNs','allocBytes','pending','suspended','inFlight'))
                must(v['wallNs']>0 and v['cpuNs']>0 and v['allocBytes']>0 and v['cpuNs']<=v['wallNs']+1000000,'owner measured metrics '+str(c))
                quiet=quiet and all(v[k]==0 for k in ('pending','suspended','inFlight'))
                measure_out.append({'target':str(c),'round':i,**v})
        except (KeyError,ValueError) as e:errors.append('malformed coordinate '+str(c)+' '+str(e))
    nRecords=sum(v['records'] for v in proof_out.values())
    must(nRecords>=100 and sum(v['records']>0 for v in proof_out.values())>=3,'nonempty native actual journal workload')
    try:must(int(done['records'])==nRecords,'actual record sum')
    except (KeyError,ValueError):errors.append('record sum malformed')
    native_raw={}
    if phase=='fresh':
        must(set(raw)==COORDS and set(persist)==COORDS,'fresh raw and native persisted target sets')
        for c,rr in raw.items():
            must(len(set((n,d) for _,n,d in rr))==1,'conflicting native prephysics proof '+str(c))
            must(c in persist and min(i for i,_,_ in rr)<min(persist[c]),'native raw before durable completion '+str(c))
            native_raw[str(c)]={'cells':rr[0][1],'sha256':rr[0][2],'observations':len(rr)}
    else:
        must(not raw and not persist and not prepare,'cold fixed targets must not be re-prepared/re-persisted')
    if arm=='off':must(not select,'OFF must not emit control scratch markers')
    else:must(any(r[0]>=(1024 if phase=='fresh' else 1) for r in select),'positive native control scratch marker (fresh repeated)')
    must(journal.get('quiet')==done.get('quiet'),'quiet marker consistent')
    comparable=quiet and journal.get('quiet')=='true'
    return {'errors':errors,'phase':phase,'arm':arm,'journal':journal,'generation':gen,'proof':proof_out,
            'nativePrephysics':native_raw,'nativeRawCount':len(raw),'nativePreparedCount':len(prepare),'nativePersistedCount':len(persist),
            'measures':measure_out,'sampleCount':len(measure_out),'quietMeasurement':comparable,
            'controlObservedUniqueMarkers':len(select),'actualShortControlReadsLowerBound':max((r[0] for r in select),default=0),
            'actualExpandedControlReadsLowerBound':max((r[1] for r in select),default=0)}
def load_arm(arm):
    path=root/arm/'driver.json'
    if not path.exists():return {'driver':{},'errors':['driver missing']}
    driver=json.loads(path.read_text());errors=[]
    if driver.get('core')!='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02' or not DIGEST.fullmatch(driver.get('adapter','')):errors.append('exact core/adapter input absent')
    if driver.get('failed') or [p.get('phase') for p in driver.get('phases',[])]!=['fresh','cold'] or not all(p.get('success') and p.get('graceful') and p.get('exit')==0 for p in driver['phases']):errors.append('driver failure')
    if len(set(driver.get('policy',{}).values()))!=1 or set(driver.get('policy',{}))!={'preparation','fresh','cold'}:errors.append('policy changed or missing')
    try:
        assert int((root/arm/'exit.txt').read_text())==0
        events=dict(l.split() for l in (root/arm/'cgroup-memory-events.txt').read_text().splitlines())
        peak=int((root/arm/'cgroup-memory-peak.txt').read_text())
        assert events.get('oom_kill')=='0' and events.get('oom')=='0' and peak<=6442450944
        assert driver['cgroup']=={'memory.max':'6442450944','memory.swap.max':'0','cpu.max':'300000 100000'} and len(driver['cpuAffinity'])==3
    except Exception:errors.append('actual cgroup/exit proof failed');peak=None
    phases={p:read(arm,p,driver.get('seed')) for p in ('fresh','cold')}
    return {'driver':driver,'errors':errors,'peakMemoryBytes':peak,**phases}
arms={a:load_arm(a) for a in ('off','on')}
issues=[]
try:
    micro=json.loads((root/'actual-thread-alloc-proof.json').read_text());assert micro['savedBytesOffToOn']>0 and micro['on']['bytes']<micro['frozen']['bytes']
except Exception:micro={};issues.append('actual 10000-read thread allocation reduction absent')
for a,r in arms.items():
    issues += [a+': '+e for e in r['errors']]
    for p in ('fresh','cold'):issues += [a+'/'+p+': '+e for e in r.get(p,{'errors':['missing']})['errors']]
def proof(a,p):return arms[a].get(p,{}).get('proof',{})
equivalence={}
def compare(label,a,b,keys):
    mismatches=[]
    if len(a)!=12 or len(b)!=12 or set(a)!=set(b):mismatches.append('missing fixed coordinates')
    for c in sorted(set(a)&set(b)):
        for k in keys:
            if a[c].get(k)!=b[c].get(k):mismatches.append([c,k,a[c].get(k),b[c].get(k)])
    equivalence[label]={'common':len(set(a)&set(b)),'mismatches':mismatches}
    if mismatches:issues.append(label+' mismatch')
fields=('digest','ack','raw','biome','blockEntities','extra','records','sections')
for p in ('fresh','cold'):compare('fixedCrossArm_'+p,proof('off',p),proof('on',p),fields)
for a in ('off','on'):compare('fixedCold_'+a,proof(a,'fresh'),proof(a,'cold'),fields)
compare('nativePrephysicsCrossArm',arms['off'].get('fresh',{}).get('nativePrephysics',{}),arms['on'].get('fresh',{}).get('nativePrephysics',{}),('cells','sha256'))
if arms['off']['driver'].get('seed')!=arms['on']['driver'].get('seed') or arms['off']['driver'].get('policy',{}).get('preparation')!=arms['on']['driver'].get('policy',{}).get('preparation'):
    issues.append('cross-arm same seed/generation identity not proven')
if arms['off']['driver'].get('adapter')!=arms['on']['driver'].get('adapter'):issues.append('different candidate jar in paired arms')
if arms['off']['driver'].get('cpuAffinity')!=arms['on']['driver'].get('cpuAffinity'):
    issues.append('paired actual CPU affinity differs')
for a in ('off','on'):
    if not any(v.get('preReady')=='false' for v in proof(a,'fresh').values()):
        issues.append(a+' fresh fixed route was entirely ready before request')
stats={}
def percent(off,on):
    return round(100*(off-on)/off,3) if off else None
for p in ('fresh','cold'):
    off=arms['off'].get(p,{}).get('measures',[]);on=arms['on'].get(p,{}).get('measures',[])
    st={'quietComparable':all(arms[a].get(p,{}).get('quietMeasurement',False) for a in ('off','on')),'samplesOff':len(off),'samplesOn':len(on)}
    if len(off)==len(on)==36:
        for k in ('wallNs','cpuNs','allocBytes'):
            before=[v[k] for v in off];after=[v[k] for v in on]
            st[k]={'offTotal':sum(before),'onTotal':sum(after),'totalReductionPct':percent(sum(before),sum(after)),
                   'offMedian':statistics.median(before),'onMedian':statistics.median(after),
                   'medianReductionPct':percent(statistics.median(before),statistics.median(after))}
        st['generationInclusive']={a:arms[a][p]['generation'] for a in ('off','on')}
        st['controlExactLowerBounds']={a:{'shortReads':arms[a][p]['actualShortControlReadsLowerBound'],'expandedReads':arms[a][p]['actualExpandedControlReadsLowerBound']} for a in ('off','on')}
    stats[p]=st
comparable=all(s['quietComparable'] and s['samplesOff']==s['samplesOn']==36 for s in stats.values())
report={'productionAcceptance':False,'scope':'cloud-only exact production-shaped Stage703 core + identical Stage713 scratch adapter OFF/ON; no player movement, no Nexuz, no release claim',
        'actualControlAllocationProof':micro,'functionalPaired':not issues,'quietOwnerMeasurementComparable':comparable,'issues':issues,'fixedEquivalence':equivalence,'statistics':stats,'arms':arms}
(root/'stage713-paired-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print('P121_STAGE713_RESULT',json.dumps({k:v for k,v in report.items() if k!='arms'},sort_keys=True))
assert not issues,'native paired functional/identity/durable proof failed'
assert comparable,'native owner measurement did not reach comparable quiet scope'
