#!/usr/bin/env python3
"""Actual Stage703b legacy decoder quiet-owner pair: original Stage731 fixed12 gates plus physical WAL replay. No movement claim."""
from pathlib import Path
import gzip,hashlib,json,re,struct,sys,statistics
root=Path(sys.argv[1])
COORDS={(x,z) for x in range(4,8) for z in range(11,14)}
ROUNDS=3
DIGEST=re.compile(r'[0-9a-f]{64}')
MARK=re.compile(r'P121_STAGE685 (ARMED|GEN_BEGIN|REQUEST|READY|GEN_DONE|JOURNAL|PROOF|MEASURE|DONE|ERROR) (.*)')
RAW=re.compile(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})')
PERSIST=re.compile(r'Cross-chunk target persisted chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]')
PREPARE=re.compile(r'Cross-chunk target prepared chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]')
SELECT=re.compile(r'P121_STAGE745_KEY_DECODE path=(ascii|legacy) enabled=(true|false) tid=(\d+)')
def coord(row):return int(row['x']),int(row['z'])
def ints(row,keys):return {k:int(row[k]) for k in keys}
def read(arm,phase,seed):
    path=root/arm/(phase+'-server.log')
    if not path.exists():return {'errors':['missing native log']}
    lines=path.read_text(errors='replace').splitlines()
    errors=[];events={};raw={};persist={};prepare={};select=[]
    for i,line in enumerate(lines):
        for bad in ('Permanent chunk generation failure','generation halted','Durable target persistence failed','Exception while unloading/saving level','STUN message send failed','stun.cloudflare.com:3478','stun.l.google.com:19302'):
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
        if 'P121_STAGE745_KEY_DECODE ' in line:
            m=SELECT.fullmatch(line)
            if not m:errors.append('malformed exact ASCII decoder marker')
            else:select.append((m[1],m[2],int(m[3])))
        if any(marker in line for marker in ('P121_STAGE682_SELECTIVE ','P121_STAGE706_PROTO ','P121_STAGE731_CHECKED_ID ')):
            errors.append('unrelated candidate marker')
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
        want={'ip':'127.0.0.1','mode':'builtin','stun':'0','ice':'0','advertise':'127.0.0.1','query':'false','signaling':'27052','udp':'27052','levelThread':'false'}
        must(all(armed.get(k)==v for k,v in want.items()),'actual native local-only network')
        must(int(armed['cpus'])==3 and 2400*1024*1024<=int(armed['heap'])<=2560*1024*1024,'native CPU/heap profile')
        must(begin['levelScheduler']=='true' and int(begin['workers']) in (1,2,3) and int(begin['targets'])==12,'native Level scheduler scope')
        must(journal['ownerTid']==begin['ownerTid'] and journal['store']=='legacy-sharded' and journal['asciiKey']==str(arm=='on').lower(),'native owner/index/flag')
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
    paths=[v[0] for v in select]
    expectedPath='ascii' if arm=='on' else 'legacy'
    must(expectedPath in paths and len(paths)==len(set(paths))<=2 and (arm=='on' or paths==['legacy']) and all(mode==str(arm=='on').lower() and str(tid)==begin.get('ownerTid') for path,mode,tid in select),'bounded positive actual owner decoder path trace, branch and thread')
    must(journal.get('quiet')==done.get('quiet'),'quiet marker consistent')
    comparable=quiet and journal.get('quiet')=='true'
    return {'errors':errors,'phase':phase,'arm':arm,'journal':journal,'generation':gen,'proof':proof_out,
            'nativePrephysics':native_raw,'nativeRawCount':len(raw),'nativePreparedCount':len(prepare),'nativePersistedCount':len(persist),
            'measures':measure_out,'sampleCount':len(measure_out),'quietMeasurement':comparable,
            'decoderWitnesses':select,'decoderPaths':paths}
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def physical_wal(arm,phase,seed,driver):
    p=root/arm/(phase+'-stopped-native.wal.gz');pol=root/arm/(phase+'-stopped-native.generation-policy')
    report=driver['physicalWalArchive'];summary=driver['stoppedWal']
    assert p.is_file() and pol.is_file() and not p.is_symlink() and not pol.is_symlink()
    assert sha(p)==report['gzipSHA256'] and sha(pol)==report['policySHA256']
    limit=report['rawBytes'];assert 0<limit<=128*1024*1024
    # Replay the actual archived stopped bytes, not a reconstruction from
    # the original server log. Independent table construction and framing.
    crc_table=[]
    for n in range(256):
        c=n
        for bit in range(8):c=(c>>1)^(0x82f63b78 if c&1 else 0)
        crc_table.append(c)
    def crc(data):
        c=0xffffffff
        for byte in data:c=crc_table[(c^byte)&255]^(c>>8)
        return c^0xffffffff
    assert crc(b'123456789')==0xe3069283
    h=hashlib.sha256();total=frames=0;acks={}
    with gzip.open(p,'rb') as f:
        while head:=f.read(8):
            assert len(head)==8
            magic,length=struct.unpack('>II',head)
            assert magic==0x50584a31 and 14<=length<=limit-total-12
            payload=f.read(length);tail=f.read(4)
            assert len(payload)==length and len(tail)==4 and crc(payload)==struct.unpack('>I',tail)[0]
            h.update(head);h.update(payload);h.update(tail);total+=12+length
            version,kind,seq=struct.unpack_from('>BBq',payload)
            frames+=1;assert version==4 and seq==frames
            if kind!=4:continue
            n=struct.unpack_from('>i',payload,10)[0]
            assert n>=0 and 14+n+12<=length
            assert payload[14:14+n].decode('utf-8','strict')==f'world|{seed}|dimension=0'
            off=14+n;x,z,size=struct.unpack_from('>iii',payload,off)
            assert size==64 and off+12+size==length
            digest=payload[off+12:].decode('ascii','strict');assert DIGEST.fullmatch(digest)
            k=f'{x},{z}';assert k not in acks or acks[k]==digest
            acks[k]=digest
    assert total==limit and h.hexdigest()==report['rawSHA256'] and frames==summary['frames'] and len(acks)==summary['totalAcks']
    assert {k:acks.get(k) for k in summary['fixedAcks']}==summary['fixedAcks']
    return {'frames':frames,'rawBytes':total,'rawSHA256':h.hexdigest(),'allAcks':acks,'policySHA256':sha(pol)}
def load_arm(arm):
    path=root/arm/'driver.json'
    if not path.exists():return {'driver':{},'errors':['driver missing']}
    driver=json.loads(path.read_text());errors=[]
    if driver.get('failed') or [p.get('phase') for p in driver.get('phases',[])]!=['fresh','cold'] or not all(p.get('success') and p.get('graceful') and p.get('exit')==0 for p in driver['phases']):errors.append('driver failure')
    if len(set(driver.get('policy',{}).values()))!=1 or set(driver.get('policy',{}))!={'preparation','fresh','cold'}:errors.append('policy changed or missing')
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
    phases={p:read(arm,p,driver.get('seed')) for p in ('fresh','cold')}
    for name in ('fresh','cold'):
        d=next((v for v in driver.get('phases',[]) if v.get('phase')==name),{})
        stopped=d.get('stoppedWal',{});expected={f'{x},{z}':phases[name].get('proof',{}).get(str((x,z)),{}).get('ack') for x,z in COORDS}
        if d.get('stoppedWalError') or not stopped.get('frames') or stopped.get('fixedAcks')!=expected or any(v is None for v in expected.values()):errors.append(name+' stopped CRC WAL ACK mismatch')
        phases[name]['stoppedWal']=stopped
        try:
            pp=physical_wal(arm,name,driver.get('seed'),d)
            assert pp['policySHA256']==driver['policy'][name]
            phases[name]['physicalWal']=pp
        except Exception as e:errors.append(name+' actual physical WAL replay failed '+repr(e))
    try:
        f=phases['fresh']['physicalWal'];c=phases['cold']['physicalWal']
        assert all(c['allAcks'].get(k)==v for k,v in f['allAcks'].items())
    except Exception:errors.append('actual physical cold prior ACK preservation failed')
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
fields=('digest','ack','raw','biome','blockEntities','extra','records','sections')
for p in ('fresh','cold'):compare('fixedCrossArm_'+p,proof('off',p),proof('on',p),fields)
for a in ('off','on'):compare('fixedCold_'+a,proof(a,'fresh'),proof(a,'cold'),fields)
compare('nativePrephysicsCrossArm',arms['off'].get('fresh',{}).get('nativePrephysics',{}),arms['on'].get('fresh',{}).get('nativePrephysics',{}),('cells','sha256'))
if arms['off']['driver'].get('seed')!=arms['on']['driver'].get('seed') or arms['off']['driver'].get('policy',{}).get('preparation')!=arms['on']['driver'].get('policy',{}).get('preparation'):
    issues.append('cross-arm same seed/generation identity not proven')
coreProof=json.loads((root/'core-proof.json').read_text())
assert coreProof['oldAdapter']=='6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0' and coreProof['newClassSHA']=='7011a7159d0d96ef2f36dbd727aecc44827b5b4be4b0b4fd3f690607d65c380e' and coreProof['helperSHA']=='d30aa3311f3adaa99b0c265fe3864228d9c5433ccd6a4881366ec6270fcc5645' and coreProof['productionAcceptance'] is False
for a in ('off','on'):
    if arms[a]['driver'].get('core')!='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02' or arms[a]['driver'].get('adapter')!=coreProof['adapter']:issues.append(a+' exact combined fixture core/adapter drift')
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
        st['boundedActualDecoderPaths']={a:arms[a][p]['decoderPaths'] for a in ('off','on')}
    stats[p]=st
comparable=all(s['quietComparable'] and s['samplesOff']==s['samplesOn']==36 for s in stats.values())
report={'scope':'cloud-only exact Stage703b core+same Stage745 adapter OFF/ON; actual fixed12 owner read workload, bounded witness (not allocation census), no movement/Nexuz/release claim','productionAcceptance':False,'selected':False,
        'functionalPaired':not issues,'quietOwnerMeasurementComparable':comparable,'issues':issues,'fixedEquivalence':equivalence,'statistics':stats,'arms':arms}
(root/'stage745-paired-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print('P121_STAGE745_RESULT',json.dumps({k:v for k,v in report.items() if k!='arms'},sort_keys=True))
assert not issues,'native paired functional/identity/durable proof failed'
assert comparable,'native owner measurement did not reach comparable quiet scope'
