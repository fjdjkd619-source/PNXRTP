#!/usr/bin/env python3
"""Stage688 headless native parity and exact cache witness. No performance/release claim."""
from pathlib import Path
import json,re,sys
root=Path(sys.argv[1])
def coordinates(seed):
    bx,bz=(21736,-71800) if seed==7664610908521684819 else (4,11)
    return {(x,z) for x in range(bx,bx+4) for z in range(bz,bz+3)}
SHA=re.compile(r'[0-9a-f]{64}')
MARK=re.compile(r'P121_STAGE706_PROBE (ARMED|GEN_BEGIN|REQUEST|READY|GEN_DONE|JOURNAL|PROOF|CONTRACT|CONTRACT_DONE|DONE|ERROR) (.*)')
RAW=re.compile(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})')
PERSIST=re.compile(r'Cross-chunk target persisted chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]')
PREPARE=re.compile(r'Cross-chunk target prepared chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]')
RLE=re.compile(r'P121_STAGE688_RLE phase=(\w+) hits=(\d+) captures=(\d+) refusals=(\d+) shadowCells=(\d+) shadowMismatches=(\d+) entries=(\d+) bytes=(\d+) evictions=(\d+)(?:\s|$)')
PROOF_KEYS=('digest','ack','raw','biome','blockEntities','extra','records','sections','water0','water1','waterColumns')
TRACE=re.compile(r'P121_STAGE706_PROTO thread=(\S+) total=(\d+) eligible=(\d+) taken=(\d+) wet=(\d+) oldLayerWater=(\d+) intrinsic=(\d+) explicitTrue=(\d+)')
CONTRACTS={'dry-air','dry-solid-to-log','dry-explicit-false','secondary-nonwater','secondary-noncanonical-air','secondary-water-clear','old-base-fluid-retain','old-layer-fluid-retain','explicit-wrap-fluid','explicit-wrap-clear','explicit-wrap-default','intrinsic-kelp','intrinsic-kelp-retain','new-water-clears-secondary','dynamic-property-true','dynamic-property-false','dynamic-wrapper-overrides-true','dynamic-malformed-null-property','dynamic-invalid-null-identifier','block-entity-refused'}
def read_phase(arm,phase,seed):
    COORDS=coordinates(seed);bx=min(x for x,z in COORDS)
    errors=[];events={};raw={};persist={};prepare={};rle=[];trace={}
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
        if 'P121_STAGE706_PROTO ' in line:
            m=TRACE.search(line)
            if not m:errors.append('malformed native dry marker')
            else:
                thread=m[1];row=dict(zip(('total','eligible','taken','wet','oldLayerWater','intrinsic','explicitTrue'),map(int,m.groups()[1:])))
                must(row['total']%65536==0 and 0<=row['taken']<=row['eligible'] and row['eligible']+row['wet']<=row['total'],'native scope counts')
                must(all(row[k]>=0 and row[k]<=row['total'] for k in row),'native count bounds')
                must(row['taken']==(row['eligible'] if arm=='on' else 0),'actual enabled/disabled dry writer witness')
                if thread in trace:must(all(row[k]>=trace[thread][k] for k in row) and row['total']-trace[thread]['total']==65536,'native trace monotonic')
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
            must(int(q['wave'])==int(r['wave'])==c[0]-bx and q['preReady']==r['preReady'] and q['preReady'] in ('true','false'),'request wave '+str(c))
            must(all(r[k]=='true' for k in ('exact','lighting','available')) and r['pending']=='false' and int(r['wallNs'])>0,'actual native completion '+str(c))
            must(all(SHA.fullmatch(p[k]) for k in PROOF_KEYS[:6]) and p['digest']==p['ack'] and int(p['sections'])>0 and int(p['records'])>=0,'native ACK/raw/biome '+str(c))
            proofs[str(c)]={**{k:p[k] for k in PROOF_KEYS[:6]},'records':int(p['records']),'sections':int(p['sections']),**{k:int(p[k]) for k in ('water0','water1','waterColumns')},'requestWallNs':int(r['wallNs']),'preReady':q['preReady']}
        except (KeyError,ValueError) as e:errors.append('bad coordinate '+str(c)+' '+str(e))
    records=sum(v['records'] for v in proofs.values())
    if seed!=7664610908521684819:must(records>=100 and sum(v['records']>0 for v in proofs.values())>=3,'nonempty normal native placement workload')
    water=sum(v['water0']+v['water1'] for v in proofs.values());waterColumns=sum(v['waterColumns'] for v in proofs.values())
    must(all(0<=v['water0']<=98304 and 0<=v['water1']<=98304 and 0<=v['waterColumns']<=256 for v in proofs.values()),'native water coverage bounds')
    if seed==7664610908521684819:must(water>=1000 and waterColumns>=64,'actual water-rich fixed target coverage absent')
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
    if phase=='fresh':must(workers and sum(v['eligible'] for v in workers.values())>0 and sum(v['wet'] for v in workers.values())>0,'actual native worker dry and preserved wet paths absent')
    con=single('CONTRACT_DONE');must(con.get('cases')=='20' and con.get('flag')==str(arm=='on').lower() and con.get('trace')=='true','actual native contract mode/count')
    contracts={}
    for c in events.get('CONTRACT',[]):
        k=c.get('case');must(k not in contracts,'duplicate native contract '+str(k));contracts[k]={a:v for a,v in c.items() if a not in ('phase','case')}
    must(set(contracts)==CONTRACTS,'exact 20 native registry/explicit invalid contract cases')
    return {'errors':errors,'phase':phase,'arm':arm,'journal':journal,'generationDiagnosticOnly':gen,'proof':proofs,
            'nativePrephysics':native_raw,'workerTraceLowerBounds':workers,'allTraceLowerBounds':trace,'nativeContracts':contracts,
            'waterCoverage':{'waterCells':water,'waterColumns':waterColumns}}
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
        assert n['expectedLines']==['  ip: 127.0.0.1','  enableQuery: false','    signalingPort: 27052','    udpPort: 27052','    signalingMode: builtin','    ice-servers: []','    stun-servers: []','    advertise-addresses: ["127.0.0.1"]','  levelThread: false']
        assert n['fixturePnxSha']=='c24e3e0f8a9b0bf5d765690b13727cb9b09a1b0c0317159c2c9992d0426e244a'
        events=dict(l.split() for l in (root/arm/'cgroup-memory-events.txt').read_text().splitlines())
        peak=int((root/arm/'cgroup-memory-peak.txt').read_text())
        assert events.get('oom_kill')=='0' and events.get('oom')=='0' and peak<=6442450944
        assert driver['cgroup']=={'memory.max':'6442450944','memory.swap.max':'0','cpu.max':'300000 100000'} and len(driver['cpuAffinity'])==3
    except Exception:errors.append('actual cgroup/exit proof failed');peak=None
    phases={p:read_phase(arm,p,driver.get('seed')) for p in ('fresh','cold')}
    for name in ('fresh','cold'):
        d=next((v for v in driver.get('phases',[]) if v.get('phase')==name),{})
        stopped=d.get('stoppedWal',{});expected={f'{x},{z}':phases[name].get('proof',{}).get(str((x,z)),{}).get('ack') for x,z in coordinates(driver.get('seed'))}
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
for key in ('seed','core','adapter','cpuAffinity'):
    if arms['off']['driver'].get(key)!=arms['on']['driver'].get(key):issues.append('different exact paired input '+key)
if arms['off']['driver'].get('policy',{}).get('preparation')!=arms['on']['driver'].get('policy',{}).get('preparation'):issues.append('different generation receipt')
contractArms=[arms[a].get(p,{}).get('nativeContracts') for a in ('off','on') for p in ('fresh','cold')]
if not contractArms[0] or any(v!=contractArms[0] for v in contractArms):issues.append('native contract outputs differ across arms/cold')
witness={a:{p:{'workerTraceLowerBounds':arms[a].get(p,{}).get('workerTraceLowerBounds',{}),'waterCoverage':arms[a].get(p,{}).get('waterCoverage',{})} for p in ('fresh','cold')} for a in ('off','on')}
report={'scope':'cloud-only exact Stage703b core + same Stage706 native PNXProtoChunk dry candidate adapter, old reads/property/explicit decisions preserved; trace ON in both. No movement, general performance, Nexuz or release claim','productionAcceptance':False,'functionalPaired':not issues,'issues':issues,'fixedEquivalence':equivalence,'actualWitness':witness,'nativeRegistryContractsExact':bool(contractArms[0]) and all(v==contractArms[0] for v in contractArms),'arms':arms}
(root/'stage706-paired-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print('P121_STAGE706_RESULT',json.dumps({k:v for k,v in report.items() if k!='arms'},sort_keys=True))
assert not issues,'native paired functional/identity/durable proof failed'
