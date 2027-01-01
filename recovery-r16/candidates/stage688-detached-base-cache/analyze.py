#!/usr/bin/env python3
"""Stage688 headless native parity and exact cache witness. No performance/release claim."""
from pathlib import Path
import json,re,sys
root=Path(sys.argv[1])
COORDS={(x,z) for x in range(4,8) for z in range(11,14)}
SHA=re.compile(r'[0-9a-f]{64}')
MARK=re.compile(r'P121_STAGE688_PROBE (ARMED|GEN_BEGIN|REQUEST|READY|GEN_DONE|JOURNAL|PROOF|DONE|ERROR) (.*)')
RAW=re.compile(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})')
PERSIST=re.compile(r'Cross-chunk target persisted chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]')
PREPARE=re.compile(r'Cross-chunk target prepared chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]')
RLE=re.compile(r'P121_STAGE688_RLE phase=(\w+) hits=(\d+) captures=(\d+) refusals=(\d+) shadowCells=(\d+) shadowMismatches=(\d+) entries=(\d+) bytes=(\d+) evictions=(\d+)(?:\s|$)')
PROOF_KEYS=('digest','ack','raw','biome','blockEntities','extra','records','sections')
def read_phase(arm,phase,seed):
    errors=[];events={};raw={};persist={};prepare={};rle=[]
    path=root/arm/(phase+'-server.log')
    if not path.exists():return {'errors':['missing native log']}
    def must(ok,msg):
        if not ok:errors.append(msg)
    for i,line in enumerate(path.read_text(errors='replace').splitlines()):
        for bad in ('Permanent chunk generation failure','generation halted','Durable target persistence failed','Exception while unloading/saving level'):
            if bad.lower() in line.lower():errors.append('native durable error '+bad)
        m=MARK.search(line)
        if m:
            kind,body=m.groups()
            if kind=='ERROR':errors.append('native probe '+body[:350]);continue
            fields=dict(re.findall(r'(\w+)=([^\s]+)',body))
            must(fields.get('phase')==phase,'probe phase mismatch '+kind)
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
        if 'P121_STAGE688_RLE ' in line:
            m=RLE.search(line)
            if not m:errors.append('malformed RLE marker')
            else:
                rle.append(dict(phase=m[1],**dict(zip(('hits','captures','refusals','shadowCells','shadowMismatches','entries','bytes','evictions'),map(int,m.groups()[1:])))))
    def single(kind):
        a=events.get(kind,[])
        must(len(a)==1,'expected one '+kind)
        return a[0] if a else {}
    def keyed(kind):
        out={}
        for r in events.get(kind,[]):
            try:k=(int(r['x']),int(r['z']))
            except Exception:
                errors.append('bad coordinate '+kind);continue
            must(k not in out,'duplicate '+kind+' '+str(k));out[k]=r
        must(set(out)==COORDS,'fixed target set '+kind)
        return out
    armed,begin,gen,journal,done=[single(k) for k in ('ARMED','GEN_BEGIN','GEN_DONE','JOURNAL','DONE')]
    try:
        must(int(armed['cpus'])==3 and 2400*1024*1024<=int(armed['heap'])<=2560*1024*1024,'native CPU/heap')
        must(begin['levelScheduler']=='true' and int(begin['workers']) in (1,2,3) and int(begin['targets'])==12,'native Level scheduler')
        must(journal['ownerTid']==begin['ownerTid'] and journal['cache']=='detached-rle' and journal['enabled']==str(arm=='on').lower(),'actual loaded RLE setting')
        must(journal['worldKey']==f'world|{seed}|dimension=0' and int(journal['seed'])==seed,'exact world key')
        must(int(gen['targets'])==12 and all(int(gen[k])>0 for k in ('wallNs','ownerCpuNs','ownerAllocBytes','processCpuNs')),'native actual generation phase')
        must(int(done['targets'])==int(done['samples'])==12 and journal['quiet']==done['quiet'],'native summary')
    except (KeyError,ValueError) as e:errors.append('malformed summary '+str(e))
    reqs,ready,proof=map(keyed,('REQUEST','READY','PROOF'))
    proofs={};native_raw={}
    for c in sorted(COORDS):
        try:
            q,r,p=reqs[c],ready[c],proof[c]
            must(int(q['wave'])==int(r['wave'])==c[0]-4 and q['preReady']==r['preReady'] and q['preReady'] in ('true','false'),'request wave '+str(c))
            must(all(r[k]=='true' for k in ('exact','lighting','available')) and r['pending']=='false' and int(r['wallNs'])>0,'actual native completion '+str(c))
            must(all(SHA.fullmatch(p[k]) for k in PROOF_KEYS[:6]) and p['digest']==p['ack'] and int(p['sections'])>0 and int(p['records'])>=0,'native ACK/raw/biome '+str(c))
            proofs[str(c)]={**{k:p[k] for k in PROOF_KEYS[:6]},'records':int(p['records']),'sections':int(p['sections']),'requestWallNs':int(r['wallNs']),'preReady':q['preReady']}
        except (KeyError,ValueError) as e:errors.append('bad coordinate '+str(c)+' '+str(e))
    records=sum(v['records'] for v in proofs.values())
    must(records>=100 and sum(v['records']>0 for v in proofs.values())>=3,'nonempty actual placement workload')
    try:must(int(done['records'])==records,'record sum')
    except (KeyError,ValueError):errors.append('bad record sum')
    if phase=='fresh':
        must(set(raw)==COORDS and set(persist)==COORDS,'fresh raw and persisted target sets')
        for c,rr in raw.items():
            must(len(set((n,d) for _,n,d in rr))==1,'conflicting raw proof '+str(c))
            must(c in persist and min(i for i,_,_ in rr)<min(persist[c]),'native raw before persistence '+str(c))
            native_raw[str(c)]={'cells':rr[0][1],'sha256':rr[0][2],'observations':len(rr)}
        must(any(v['preReady']=='false' for v in proofs.values()),'no actual fresh generation')
    else:
        must(not raw and not persist and not prepare,'cold fixed targets unexpectedly regenerated/repersisted')
    if arm=='off':must(not rle,'OFF emitted cache activity')
    else:
        for v in rle:
            must(v['entries']<=2048 and v['bytes']<=64*1024*1024 and v['shadowMismatches']==0,'RLE bound/shadow mismatch')
        if phase=='fresh':
            must(any(v['phase']=='hit' and v['hits']>0 and v['captures']>0 for v in rle),'missing native positive cache hit')
            must(any(v['shadowCells']>=196608 for v in rle),'missing actual native full snapshot shadow')
        if rle:
            must(any(v['phase']=='close' and v['bytes']==0 and v['entries']==0 for v in rle),'cache not retired at Level close')
    return {'errors':errors,'phase':phase,'arm':arm,'journal':journal,'generationDiagnosticOnly':gen,'proof':proofs,
            'nativePrephysics':native_raw,'rleRows':rle,'nativeHitsLowerBound':max((r['hits'] for r in rle),default=0),
            'capturesLowerBound':max((r['captures'] for r in rle),default=0),'shadowCellsLowerBound':max((r['shadowCells'] for r in rle),default=0)}
def load_arm(arm):
    path=root/arm/'driver.json'
    if not path.exists():return {'driver':{},'errors':['driver missing']}
    driver=json.loads(path.read_text());errors=[]
    if driver.get('failed') or [p.get('phase') for p in driver.get('phases',[])]!=['fresh','cold'] or not all(p.get('success') and p.get('graceful') and p.get('exit')==0 for p in driver['phases']):errors.append('driver failure')
    if len(set(driver.get('policy',{}).values()))!=1 or set(driver.get('policy',{}))!={'preparation','fresh','cold'}:errors.append('policy changed')
    try:
        assert int((root/arm/'exit.txt').read_text())==0
        events=dict(l.split() for l in (root/arm/'cgroup-memory-events.txt').read_text().splitlines())
        peak=int((root/arm/'cgroup-memory-peak.txt').read_text())
        assert events.get('oom_kill')=='0' and events.get('oom')=='0' and peak<=6442450944
        assert driver['cgroup']=={'memory.max':'6442450944','memory.swap.max':'0','cpu.max':'300000 100000'} and len(driver['cpuAffinity'])==3
    except Exception:errors.append('actual cgroup/exit proof failed');peak=None
    return {'errors':errors,'driver':driver,'peakMemoryBytes':peak,**{p:read_phase(arm,p,driver.get('seed')) for p in ('fresh','cold')}}
arms={a:load_arm(a) for a in ('off','on')};issues=[];equivalence={}
for a,r in arms.items():
    issues += [a+': '+e for e in r['errors']]
    for p in ('fresh','cold'):issues += [a+'/'+p+': '+e for e in r.get(p,{'errors':['missing']})['errors']]
def proof(a,p):return arms[a].get(p,{}).get('proof',{})
def compare(label,a,b,keys):
    mismatches=[]
    if len(a)!=12 or len(b)!=12 or set(a)!=set(b):mismatches.append('missing fixed coordinates')
    for c in sorted(set(a)&set(b)):
        for k in keys:
            if a[c].get(k)!=b[c].get(k):mismatches.append([c,k,a[c].get(k),b[c].get(k)])
    equivalence[label]={'common':len(set(a)&set(b)),'mismatches':mismatches}
    if mismatches:issues.append(label+' mismatch')
for p in ('fresh','cold'):compare('fixedCrossArm_'+p,proof('off',p),proof('on',p),PROOF_KEYS)
for a in ('off','on'):compare('fixedCold_'+a,proof(a,'fresh'),proof(a,'cold'),PROOF_KEYS)
compare('nativePrephysicsCrossArm',arms['off'].get('fresh',{}).get('nativePrephysics',{}),arms['on'].get('fresh',{}).get('nativePrephysics',{}),('cells','sha256'))
for key in ('seed','core','adapter','cpuAffinity'):
    if arms['off']['driver'].get(key)!=arms['on']['driver'].get(key):issues.append('different exact paired input '+key)
if arms['off']['driver'].get('policy',{}).get('preparation')!=arms['on']['driver'].get('policy',{}).get('preparation'):issues.append('different generation receipt')
cacheWitness={a:{p:{'hitsLowerBound':arms[a].get(p,{}).get('nativeHitsLowerBound',0),'capturesLowerBound':arms[a].get(p,{}).get('capturesLowerBound',0),'shadowCellsLowerBound':arms[a].get(p,{}).get('shadowCellsLowerBound',0),'observedMarkers':len(arms[a].get(p,{}).get('rleRows',[])),'maxObservedBytes':max((r['bytes'] for r in arms[a].get(p,{}).get('rleRows',[])),default=0),'maxObservedEntries':max((r['entries'] for r in arms[a].get(p,{}).get('rleRows',[])),default=0),'closeCleared':any(r['phase']=='close' and r['entries']==r['bytes']==0 for r in arms[a].get(p,{}).get('rleRows',[]))} for p in ('fresh','cold')} for a in ('off','on')}
report={'scope':'cloud-only exact Stage680 core + identical Stage688 detached cache adapter; ON full shadow enabled. No player movement, Nexuz, speed or release claim','productionAcceptance':False,'functionalPaired':not issues,'issues':issues,'fixedEquivalence':equivalence,'cacheWitness':cacheWitness,'arms':arms}
(root/'stage688-paired-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print('P121_STAGE688_RESULT',json.dumps({k:v for k,v in report.items() if k!='arms'},sort_keys=True))
assert not issues,'native paired functional/identity/durable proof failed'
