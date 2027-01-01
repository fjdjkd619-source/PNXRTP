#!/usr/bin/env python3
"""Exact Stage703 native fixed fresh/cold and Stage724 center operation identity proof. No motion/production claim."""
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
SELECT=re.compile(r'P121_STAGE724_CENTER enabled=(true|false) shadow=(true|false) certified=(true|false) seed=(-?\d+) reuse=(\d+) shadows=(\d+) skipped=(\d+)')
def coord(row):return int(row['x']),int(row['z'])
def ints(row,keys):return {k:int(row[k]) for k in keys}
def read(arm,phase,seed):
    path=root/arm/(phase+'-server.log')
    if not path.exists():return {'errors':['missing native log']}
    lines=path.read_text(errors='replace').splitlines()
    errors=[];events={};raw={};persist={};prepare={};select=[]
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
        if 'P121_STAGE724_CENTER ' in line:
            m=SELECT.fullmatch(line)
            if not m:errors.append('malformed atomic center marker')
            else:
                enabled,shadow,certified,ss,reuse,shadows,skipped=m.groups()
                select.append({'enabled':enabled,'shadow':shadow,'certified':certified,'seed':int(ss),'reuse':int(reuse),'shadows':int(shadows),'skipped':int(skipped)})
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
        must(journal['ownerTid']==begin['ownerTid'] and journal['store']=='legacy-sharded' and journal['center']==str(arm!='off').lower() and journal['centerShadow']==str(arm=='shadow').lower() and journal['providerExact']=='true' and journal['interpolatorExact']=='true' and journal['reachCertExact']=='true','native owner/index/flag')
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
    for marker in select:
        must(marker['enabled']==str(arm!='off').lower() and marker['shadow']==str(arm=='shadow').lower(),'actual addon loaded mode')
        must(marker['reuse']==marker['shadows']+marker['skipped'],'actual operation conservation')
        must(marker['certified']=='true' and marker['seed']==seed or marker['reuse']==0,'unsupported provider/seed served result')
        if arm=='off':must(marker['reuse']==0 and marker['certified']=='false','OFF reused center')
        elif arm=='on':must(marker['shadows']==0,'ON must actually skip not shadow')
        else:must(marker['skipped']==0,'SHADOW must recheck every center')
    if phase=='fresh':
        must(bool(select),'actual native addon constructor witness absent')
        if arm=='on':must(sum(m['skipped'] for m in select)>0,'actual native positive skipped read witness absent')
        elif arm=='shadow':must(sum(m['shadows'] for m in select)>0,'actual native every-hit identity witness absent')
    must(journal.get('quiet')==done.get('quiet'),'quiet marker consistent')
    comparable=quiet and journal.get('quiet')=='true'
    return {'errors':errors,'phase':phase,'arm':arm,'journal':journal,'generation':gen,'proof':proof_out,
            'nativePrephysics':native_raw,'nativeRawCount':len(raw),'nativePreparedCount':len(prepare),'nativePersistedCount':len(persist),
            'measures':measure_out,'sampleCount':len(measure_out),'quietMeasurement':comparable,
            'centerMarkers':len(select),'centerReuses':sum(m['reuse'] for m in select),
            'actualSkippedReads':sum(m['skipped'] for m in select),'exactShadowReads':sum(m['shadows'] for m in select)}
def load_arm(arm):
    path=root/arm/'driver.json'
    if not path.exists():return {'driver':{},'errors':['driver missing']}
    driver=json.loads(path.read_text());errors=[]
    if driver.get('core')!='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02' or driver.get('adapter')!=identity.get('newAdapter') or driver.get('addon')!='099d78028c03b593c031c281812f397336ecd68f5653d6bcdbdd2fa02ac21a06':errors.append('exact core/adapter input absent')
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
issues=[]
try:
    identity=json.loads((root/'stage724b-identity-proof.json').read_text())
    assert identity['oldAddonTree']=='2c776e2ab8c34f9e705e8647a50122aec8bd31da0b991e726b1deda62480a57e'
    assert identity['newAddonTree']=='d891f7cfab51febc3d45531dd4f5884f5d6293c94d30663a3378c747a01be04b'
    assert identity['repackedTree']=='15915e38a4987207cd44290c9c87e2cede4b34b2830753ae32cc955c9a1bfb87'
    assert identity['oldCert']=='1d9394a6e269b7df9380aaa1143a03eb4e34fc7869dd5a9a20f6252c6a53adfa'
    assert identity['newCert']=='0701570af6523702f03fc464a7b662e1fa6fa3e022e6c954af1ed1bc9d422518'
    assert identity['certificateInverseExact'] is True and DIGEST.fullmatch(identity['newAdapter'])
    assert (root/'stage724b-contract.log').read_text().splitlines().count('P121_STAGE724B_CERTIFICATE_CONTRACT old=true new=true repacked=false unknown=false')==1
except Exception as e:
    identity={};issues.append('exact reach certificate extension proof absent '+str(e))
arms={a:load_arm(a) for a in ('off','on','shadow')}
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
for p in ('fresh','cold'):
    for arm in ('on','shadow'):
        compare('fixedCrossArm_'+arm+'_'+p,proof('off',p),proof(arm,p),fields)
for arm in ('off','on','shadow'):
    compare('fixedCold_'+arm,proof(arm,'fresh'),proof(arm,'cold'),fields)
    if not any(v.get('preReady')=='false' for v in proof(arm,'fresh').values()):
        issues.append(arm+' fresh fixed route was entirely ready before request')
for arm in ('on','shadow'):
    compare('nativePrephysicsCrossArm_'+arm,arms['off'].get('fresh',{}).get('nativePrephysics',{}),arms[arm].get('fresh',{}).get('nativePrephysics',{}),('cells','sha256'))
    for key in ('seed','core','adapter','addon','cpuAffinity'):
        if arms['off']['driver'].get(key)!=arms[arm]['driver'].get(key):issues.append('different exact paired input '+arm+' '+key)
    if arms['off']['driver'].get('policy',{}).get('preparation')!=arms[arm]['driver'].get('policy',{}).get('preparation'):
        issues.append('different generation receipt '+arm)
report={'productionAcceptance':False,'scope':'cloud-only exact Stage703 core + isolated exact two-tree reach certificate and identical Stage724b canonical addon OFF/ON/SHADOW; no movement or Nexuz or release claim','certificateProof':identity,'functionalPaired':not issues,'issues':issues,'fixedEquivalence':equivalence,
        'actualCenterWitness':{a:{p:{k:arms[a].get(p,{}).get(k,0) for k in ('centerMarkers','centerReuses','actualSkippedReads','exactShadowReads')} for p in ('fresh','cold')} for a in arms},'arms':arms}
(root/'stage724b-paired-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print('P121_STAGE724B_RESULT',json.dumps({k:v for k,v in report.items() if k!='arms'},sort_keys=True))
assert not issues,'native paired functional/identity/durable proof failed'
