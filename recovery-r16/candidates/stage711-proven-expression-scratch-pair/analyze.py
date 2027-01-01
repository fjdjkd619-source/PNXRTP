#!/usr/bin/env python3
"""Stage688 headless native parity and exact cache witness. No performance/release claim."""
from pathlib import Path
import json,re,sys
root=Path(sys.argv[1])
COORDS={(x,z) for x in range(4,8) for z in range(11,14)}
SHA=re.compile(r'[0-9a-f]{64}')
MARK=re.compile(r'P121_STAGE711_PROBE (ARMED|GEN_BEGIN|REQUEST|READY|GEN_DONE|JOURNAL|PROOF|DONE|ERROR) (.*)')
RAW=re.compile(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})')
PERSIST=re.compile(r'Cross-chunk target persisted chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]')
PREPARE=re.compile(r'Cross-chunk target prepared chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]')
RLE=re.compile(r'P121_STAGE688_RLE phase=(\w+) hits=(\d+) captures=(\d+) refusals=(\d+) shadowCells=(\d+) shadowMismatches=(\d+) entries=(\d+) bytes=(\d+) evictions=(\d+)(?:\s|$)')
PROOF_KEYS=('digest','ack','raw','biome','blockEntities','extra','records','sections')
TRACE=re.compile(r'P121_STAGE711_SCRATCH thread=(\S+) calls=(\d+) eligible=(\d+) used=(\d+) frameAlloc=(\d+) overflow=(\d+) unknown=(\d+) maxDepth=(\d+) verified=(\d+) denied=(\d+) claimed=(\d+)')
VERIFY=re.compile(r'P121_STAGE711_VERIFY verified=(\d+) denied=(\d+) claimed=(\d+) pending=(\d+)')
def read_phase(arm,phase,seed):
    errors=[];events={};raw={};persist={};prepare={};rle=[];trace={};verify=[]
    path=root/arm/(phase+'-server.log')
    if not path.exists():return {'errors':['missing native log']}
    def must(ok,msg):
        if not ok:errors.append(msg)
    for i,line in enumerate(path.read_text(errors='replace').splitlines()):
        for bad in ('Permanent chunk generation failure','generation halted','Durable target persistence failed','Exception while unloading/saving level','STUN message send failed','stun.cloudflare.com:3478','stun.l.google.com:19302'):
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
        if 'P121_STAGE711_VERIFY ' in line:
            m=VERIFY.search(line)
            if not m:errors.append('malformed actual generated verifier marker')
            else:
                v=dict(zip(('verified','denied','claimed','pending'),map(int,m.groups())))
                must(v['claimed']<=v['verified'] and v['pending']<=4096,'bounded verified identity registry')
                verify.append(v)
        if 'P121_STAGE711_SCRATCH ' in line:
            m=TRACE.search(line)
            if not m:errors.append('malformed native expression scratch marker')
            else:
                thread=m[1];row=dict(zip(('calls','eligible','used','frameAlloc','overflow','unknown','maxDepth','verified','denied','claimed'),map(int,m.groups()[1:])))
                must(row['calls']%65536==0 and row['calls']==row['eligible']+row['unknown'] and 0<=row['claimed']<=row['verified'],'actual native scratch counts')
                if arm=='on':
                    must(row['eligible']==row['used']+row['overflow'] and row['frameAlloc']==row['maxDepth']<=64 and row['used']>=row['frameAlloc'],'bounded exact actual frame accounting')
                else:must(row['used']==row['frameAlloc']==row['overflow']==row['maxDepth']==0,'OFF used scratch')
                if thread in trace:must(all(row[k]>=trace[thread][k] for k in row) and row['calls']-trace[thread]['calls']==65536,'native trace monotonic')
                trace[thread]=row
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
        want={'ip':'127.0.0.1','mode':'builtin','stun':'0','ice':'0','advertise':'127.0.0.1','query':'false','signaling':'27052','udp':'27052','levelThread':'false'}
        must(all(armed.get(k)==v for k,v in want.items()),'actual native typed loopback/no STUN/ICE setting')
        must(int(armed['cpus'])==3 and 2400*1024*1024<=int(armed['heap'])<=2560*1024*1024,'native CPU/heap')
        must(begin['levelScheduler']=='true' and int(begin['workers']) in (1,2,3) and int(begin['targets'])==12,'native Level scheduler')
        must(journal['ownerTid']==begin['ownerTid'] and journal['cache']=='detached-rle' and journal['enabled']=='false','actual loaded RLE setting')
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
    must(not rle,'unrelated RLE cache unexpectedly active')
    workers={k:v for k,v in trace.items() if k.startswith('ComputeThreadPool-thread-')}
    if phase=='fresh':
        must(verify and any(v['verified']>0 for v in verify) and workers and sum(v['eligible'] for v in workers.values())>0 and any(v['claimed']>0 for v in workers.values()),'actual native verified expression evaluator unavailable')
        if arm=='on':must(sum(v['used']-v['frameAlloc'] for v in workers.values())>0 and max((v['maxDepth'] for v in workers.values()),default=0)>=2,'actual native nested scratch reuse absent')
    return {'errors':errors,'phase':phase,'arm':arm,'journal':journal,'generationDiagnosticOnly':gen,'proof':proofs,
            'nativePrephysics':native_raw,'workerTraceLowerBounds':workers,'allTraceLowerBounds':trace,'verifyMarkers':verify}
def load_arm(arm):
    path=root/arm/'driver.json'
    if not path.exists():return {'driver':{},'errors':['driver missing']}
    driver=json.loads(path.read_text());errors=[]
    if driver.get('failed') or [p.get('phase') for p in driver.get('phases',[])]!=['fresh','cold'] or not all(p.get('success') and p.get('graceful') and p.get('exit')==0 for p in driver['phases']):errors.append('driver failure')
    if len(set(driver.get('policy',{}).values()))!=1 or set(driver.get('policy',{}))!={'preparation','fresh','cold'}:errors.append('policy changed')
    try:
        assert int((root/arm/'exit.txt').read_text())==0
        n=json.loads((root/arm/'network-preboot.json').read_text())
        assert n['archivedPnxSha']=='133718a2d5d24bc30e10a3f0b14ba6526c35d09dd9feac6e7370d9a44f2a892a' and n['archivedServerPropertiesSha']=='14668cc1c68bc08c45235ace3072df23d96eda301104ec160cd86d81ce29c303'
        assert n['fixturePnxSha']=='c24e3e0f8a9b0bf5d765690b13727cb9b09a1b0c0317159c2c9992d0426e244a'
        events=dict(l.split() for l in (root/arm/'cgroup-memory-events.txt').read_text().splitlines())
        peak=int((root/arm/'cgroup-memory-peak.txt').read_text())
        assert events.get('oom_kill')=='0' and events.get('oom')=='0' and peak<=6442450944
        assert driver['cgroup']=={'memory.max':'6442450944','memory.swap.max':'0','cpu.max':'300000 100000'} and len(driver['cpuAffinity'])==3
    except Exception:errors.append('actual cgroup/exit proof failed');peak=None
    phases={p:read_phase(arm,p,driver.get('seed')) for p in ('fresh','cold')}
    for name in ('fresh','cold'):
        d=next((v for v in driver.get('phases',[]) if v.get('phase')==name),{})
        stopped=d.get('stoppedWal',{});expected={f'{x},{z}':phases[name].get('proof',{}).get(str((x,z)),{}).get('ack') for x,z in COORDS}
        if d.get('stoppedWalError') or not stopped.get('frames') or stopped.get('fixedAcks')!=expected or any(v is None for v in expected.values()):errors.append(name+' stopped CRC WAL ACK mismatch')
        phases[name]['stoppedWal']=stopped
    return {'errors':errors,'driver':driver,'peakMemoryBytes':peak,**phases}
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
for key in ('seed','core','adapter','noiseAddon','cpuAffinity'):
    if arms['off']['driver'].get(key)!=arms['on']['driver'].get(key):issues.append('different exact paired input '+key)
if arms['off']['driver'].get('policy',{}).get('preparation')!=arms['on']['driver'].get('policy',{}).get('preparation'):issues.append('different generation receipt')
contracts={}
for arm in ('off','on'):
    path=root/f'contract-{arm}.log'
    if not path.exists():issues.append('actual native expression contract missing '+arm);continue
    log=path.read_text()
    bits=re.findall(r'P121_STAGE711_CONTRACT_BITS sha256=([a-f0-9]{64}) nestedConcurrent=20000 rawSpecial=50 seedContexts=7 exception=true depthCap64=true',log)
    gate=re.findall(r'P121_STAGE711_CONTRACT_GATE positive=true negatives=6 exactIdentityFallback=true',log)
    trace=re.findall(r'P121_STAGE711_CONTRACT_TRACE mode=(true|false) depth=(\d+) maxDepth=(\d+) used=(\d+) allocated=(\d+) overflow=(\d+) unknown=(\d+)',log)
    if len(bits)!=1 or len(gate)!=1 or len(trace)!=1:issues.append('actual nested/concurrent/negative contract witness absent '+arm);continue
    flag,depth,maxDepth,used,allocated,overflow,unknown=trace[0]
    if flag!=str(arm=='on').lower() or depth!='0' or (arm=='on' and not (maxDepth=='64' and allocated=='64' and int(used)>0 and int(overflow)>0)) or (arm=='off' and any(v!='0' for v in (maxDepth,used,allocated,overflow))):issues.append('actual contract bounded/exception path '+arm)
    contracts[arm]={'bitDigest':bits[0],'maxDepth':int(maxDepth),'used':int(used),'allocated':int(allocated),'overflow':int(overflow),'unknown':int(unknown)}
if set(contracts)!={'off','on'} or contracts['off']['bitDigest']!=contracts['on']['bitDigest']:issues.append('actual bit-exact contract digest mismatch')
witness={a:{p:{'workerTraceLowerBounds':arms[a].get(p,{}).get('workerTraceLowerBounds',{}),'verifyMarkers':len(arms[a].get(p,{}).get('verifyMarkers',[]))} for p in ('fresh','cold')} for a in ('off','on')}
report={'scope':'cloud-only exact Stage703b core+adapter and identical Stage711 noise addon; actual generated input nonescape proof, nested scratch only; no movement/general performance/Nexuz/release claim','productionAcceptance':False,'functionalPaired':not issues,'issues':issues,'fixedEquivalence':equivalence,'actualWitness':witness,'nativeExpressionContracts':contracts,'arms':arms}
(root/'stage711-paired-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print('P121_STAGE711_RESULT',json.dumps({k:v for k,v in report.items() if k!='arms'},sort_keys=True))
assert not issues,'native paired functional/identity/durable proof failed'
