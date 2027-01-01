#!/usr/bin/env python3
"""Actual Stage680-production-shaped native owner workload analysis. No movement claim."""
from pathlib import Path
import json,re,sys,statistics
root=Path(sys.argv[1])
COORDS={(x,z) for x in range(4,8) for z in range(11,14)}
ROUNDS=3
REPS=8
DIGEST=re.compile(r'[0-9a-f]{64}')
MARK=re.compile(r'P121_STAGE690 (ARMED|GEN_BEGIN|REQUEST|READY|GEN_DONE|JOURNAL|PROOF|MEASURE|SKIP|DONE|ERROR) (.*)')
RAW=re.compile(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})')
PERSIST=re.compile(r'Cross-chunk target persisted chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]')
PREPARE=re.compile(r'Cross-chunk target prepared chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]')
def coord(row):return int(row['x']),int(row['z'])
def ints(row,keys):return {k:int(row[k]) for k in keys}
def read(arm,phase,seed):
    path=root/arm/(phase+'-server.log')
    if not path.exists():return {'errors':['missing native log']}
    lines=path.read_text(errors='replace').splitlines()
    errors=[];events={};raw={};persist={};prepare={}
    for i,line in enumerate(lines):
        for bad in ('Permanent chunk generation failure','generation halted','Durable target persistence failed'):
            if bad.lower() in line.lower():errors.append('native durable error '+bad)
        m=MARK.search(line)
        if m:
            kind,body=m.groups()
            if kind=='ERROR':errors.append('native error '+body[:350]);continue
            fields=dict(re.findall(r'(\w+)=([^\s]+)',body));fields['_kind']=kind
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
        if any(mark in line for mark in ('P121_STAGE682_SELECTIVE ','P121_STAGE687_RAW ','P121_RAW_READBACK ')):
            errors.append('unexpected other optimization marker')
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
        must(journal['ownerTid']==begin['ownerTid'] and journal['store']=='legacy-sharded' and journal['headerReuse']==str(arm=='on').lower(),'native owner/index/header flag')
        must(journal['worldKey']==f'world|{seed}|dimension=0' and int(journal['seed'])==seed,'exact logical world key')
        must(int(gen['targets'])==12 and all(int(gen[k])>0 for k in ('wallNs','ownerCpuNs','ownerAllocBytes','processCpuNs')),'native generation metrics')
        must(int(done['targets'])==12 and int(done['samples'])==12*ROUNDS,'native measured counts')
    except (KeyError,ValueError) as e:errors.append('malformed phase summary '+str(e))
    reqs=keyed('REQUEST',coord,COORDS);ready=keyed('READY',coord,COORDS);proof=keyed('PROOF',coord,COORDS)
    events['MEASURE_OR_SKIP']=events.get('MEASURE',[])+events.get('SKIP',[])
    measured=keyed('MEASURE_OR_SKIP',lambda r:(coord(r),int(r['round'])),{(c,n) for c in COORDS for n in range(ROUNDS)})
    proof_out={};measure_out=[];skip_out=[];quiet=True
    for c in sorted(COORDS):
        try:
            q,r,p=reqs[c],ready[c],proof[c]
            must(int(q['wave'])==int(r['wave'])==c[0]-4 and q['preReady']==r['preReady'] and q['preReady'] in ('true','false'),'request wave '+str(c))
            must(all(r[k]=='true' for k in ('exact','lighting','available')) and r['pending']=='false' and int(r['wallNs'])>0,'actual native completion '+str(c))
            must(all(DIGEST.fullmatch(p[k]) for k in ('digest','ack','raw','biome','blockEntities','extra')) and p['digest']==p['ack'] and int(p['sections'])>0 and int(p['records'])>=0,'native ACK/raw proof '+str(c))
            cells=int(p['cells']);match=p['readbackMatch']
            must(DIGEST.fullmatch(p['projectionSha']) and cells>=0 and match in ('empty','exact','postphysics-different')
                 and (cells==0)==(match=='empty'),'actual native projection eligibility '+str(c))
            proof_out[str(c)]={**{k:p[k] for k in ('digest','ack','raw','biome','blockEntities','extra','projectionSha','readbackMatch')},
                'cells':cells,'records':int(p['records']),'sections':int(p['sections']),'requestWallNs':int(r['wallNs']),'preReady':q['preReady']}
            for i in range(ROUNDS):
                m=measured[c,i]
                must(all(m[k]==p[k] for k in ('digest','records','cells','projectionSha','readbackMatch')) and m['ownerTid']==begin['ownerTid'],'owner round native proof/thread '+str(c))
                qv=ints(m,('pending','suspended','inFlight'))
                quiet=quiet and all(v==0 for v in qv.values())
                if match!='exact':
                    must(m['_kind']=='SKIP','ineligible target measured '+str(c))
                    skip_out.append({'target':str(c),'round':i,'cells':cells,'reason':match,**qv})
                    continue
                must(m['_kind']=='MEASURE' and int(m['reps'])==REPS,'exact nonempty raw scope not measured '+str(c))
                v=ints(m,('captureWallNs','captureCpuNs','captureAllocBytes','verifyWallNs','verifyCpuNs','verifyAllocBytes','postPending','postSuspended','postInFlight'))
                must(all(v[k]>0 for k in ('captureWallNs','captureCpuNs','captureAllocBytes','verifyWallNs','verifyCpuNs','verifyAllocBytes'))
                     and v['captureCpuNs']<=v['captureWallNs']+1000000 and v['verifyCpuNs']<=v['verifyWallNs']+1000000,'native measured intervals '+str(c))
                quiet=quiet and all(v[k]==0 for k in ('postPending','postSuspended','postInFlight'))
                measure_out.append({'target':str(c),'round':i,'cells':cells,'reps':REPS,**v,**qv})
        except (KeyError,ValueError) as e:errors.append('malformed coordinate '+str(c)+' '+str(e))
    nRecords=sum(v['records'] for v in proof_out.values())
    must(nRecords>=100 and sum(v['records']>0 for v in proof_out.values())>=3,'nonempty native actual journal workload')
    try:must(int(done['records'])==nRecords and int(done['comparableSamples'])==len(measure_out) and len(measure_out)+len(skip_out)==12*ROUNDS,'actual record/sample sum')
    except (KeyError,ValueError):errors.append('record sum malformed')
    native_raw={}
    if phase=='fresh':
        must(set(raw)==COORDS and set(persist)==COORDS,'fresh raw and native persisted target sets')
        for c,rr in raw.items():
            must(len(set((n,d) for _,n,d in rr))==1,'conflicting native prephysics proof '+str(c))
            must(c in persist and min(i for i,_,_ in rr)<min(persist[c]),'native raw before durable completion '+str(c))
            native_raw[str(c)]={'cells':rr[0][1],'sha256':rr[0][2],'observations':len(rr)}
            p=proof_out.get(str(c),{})
            must(p.get('cells')==rr[0][1] and p.get('projectionSha')==rr[0][2],'actual journal proof must equal prephysics native raw marker '+str(c))
    else:
        must(not raw and not persist and not prepare,'cold fixed targets must not be re-prepared/re-persisted')
    eligible=sorted(c for c,p in proof_out.items() if p.get('readbackMatch')=='exact')
    eligibleCells=sum(proof_out[c]['cells'] for c in eligible)
    must(journal.get('quiet')==done.get('quiet'),'quiet marker consistent')
    comparable=quiet and journal.get('quiet')=='true' and len(eligible)>=3 and eligibleCells>=1000 and len(measure_out)==len(eligible)*ROUNDS
    return {'errors':errors,'phase':phase,'arm':arm,'journal':journal,'generation':gen,'proof':proof_out,
            'nativePrephysics':native_raw,'nativeRawCount':len(raw),'nativePreparedCount':len(prepare),'nativePersistedCount':len(persist),
            'measures':measure_out,'sampleCount':len(measure_out),'skips':skip_out,'eligibleTargets':eligible,'eligibleCells':eligibleCells,
            'quietMeasurement':comparable}
def load_arm(arm):
    path=root/arm/'driver.json'
    if not path.exists():return {'driver':{},'errors':['driver missing']}
    driver=json.loads(path.read_text());errors=[]
    if driver.get('core')!='4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569' or driver.get('adapter')!='34e2079527806924dcfef8b0ec9ed5415daa20571bc3cf326ec581add9145f65' or driver.get('arm')!=arm:errors.append('exact core/adapter/arm identity')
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
fields=('digest','ack','raw','biome','blockEntities','extra','records','sections','cells','projectionSha','readbackMatch')
for p in ('fresh','cold'):compare('fixedCrossArm_'+p,proof('off',p),proof('on',p),fields)
for a in ('off','on'):compare('fixedCold_'+a,proof(a,'fresh'),proof(a,'cold'),fields)
compare('nativePrephysicsCrossArm',arms['off'].get('fresh',{}).get('nativePrephysics',{}),arms['on'].get('fresh',{}).get('nativePrephysics',{}),('cells','sha256'))
if arms['off']['driver'].get('seed')!=arms['on']['driver'].get('seed') or arms['off']['driver'].get('policy',{}).get('preparation')!=arms['on']['driver'].get('policy',{}).get('preparation'):
    issues.append('cross-arm same seed/generation identity not proven')
if arms['off']['driver'].get('cpuAffinity')!=arms['on']['driver'].get('cpuAffinity'):
    issues.append('paired actual CPU affinity differs')
for a in ('off','on'):
    if not any(v.get('preReady')=='false' for v in proof(a,'fresh').values()):
        issues.append(a+' fresh fixed route was entirely ready before request')
stats={}
def percent(off,on):
    return round(100*(off-on)/off,3) if off else None
for p in ('fresh','cold'):
    a0=arms['off'].get(p,{});a1=arms['on'].get(p,{})
    off=a0.get('measures',[]);on=a1.get('measures',[])
    sameSet={(v['target'],v['round'],v['cells']) for v in off}=={(v['target'],v['round'],v['cells']) for v in on}
    st={'quietComparable':all(arms[a].get(p,{}).get('quietMeasurement',False) for a in ('off','on')) and sameSet,
        'sameMeasuredSet':sameSet,'samplesOff':len(off),'samplesOn':len(on),
        'eligibleTargetsOff':a0.get('eligibleTargets',[]),'eligibleTargetsOn':a1.get('eligibleTargets',[]),
        'eligibleCellsOff':a0.get('eligibleCells',0),'eligibleCellsOn':a1.get('eligibleCells',0),'repsPerSample':REPS}
    if st['quietComparable'] and off and on:
        for k in ('captureWallNs','captureCpuNs','captureAllocBytes','verifyWallNs','verifyCpuNs','verifyAllocBytes'):
            before=[v[k]/REPS for v in off];after=[v[k]/REPS for v in on]
            st[k]={'offMeanPerOperation':statistics.mean(before),'onMeanPerOperation':statistics.mean(after),
                   'meanReductionPct':percent(statistics.mean(before),statistics.mean(after)),
                   'offMedianPerOperation':statistics.median(before),'onMedianPerOperation':statistics.median(after),
                   'medianReductionPct':percent(statistics.median(before),statistics.median(after))}
        st['generationInclusive']={a:arms[a][p]['generation'] for a in ('off','on')}
    stats[p]=st
comparable=all(s['quietComparable'] and s['samplesOff']==s['samplesOn'] and s['samplesOff']>=3*ROUNDS for s in stats.values()) and (
    stats['fresh']['eligibleTargetsOff']==stats['cold']['eligibleTargetsOff'] and
    stats['fresh']['eligibleTargetsOn']==stats['cold']['eligibleTargetsOn'])
report={'scope':'cloud-only exact Stage680 core + identical Stage689 adapter OFF/ON, owner-level capture and strict verification over actual checksummed stored raw snapshots that match unchanged native journal proof; no movement or Nexuz or release',
        'functionalPaired':not issues,'quietOwnerMeasurementComparable':comparable,'issues':issues,'fixedEquivalence':equivalence,'statistics':stats,'arms':arms}
(root/'stage690-paired-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print('P121_STAGE690_RESULT',json.dumps({k:v for k,v in report.items() if k!='arms'},sort_keys=True))
assert not issues,'native paired functional/identity/durable proof failed'
assert comparable,'native owner actual raw measurement did not reach comparable quiet scope'
