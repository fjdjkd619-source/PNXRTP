#!/usr/bin/env python3
"""Cloud-only exact Stage680/689 native headless owner workload. No network/API actions."""
from pathlib import Path
import argparse,gzip,hashlib,json,os,re,shutil,signal,struct,subprocess,sys,time

CORE="4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569"
OLD="0acba9210ef38084026b4785369de4c37e9425fb1cf6e75b9421dc4bc27ada74"
ADAPTER=os.environ["PNX_STAGE700_ADAPTER_SHA"];assert re.fullmatch("[a-f0-9]{64}",ADAPTER)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def policy(root):
    p=list((root/'plugins/PNX-Terra/journal').glob('*.wal.generation-policy'))
    assert len(p)==1 and p[0].is_file() and not p[0].is_symlink(),p
    return sha(p[0])
def require_cgroup(cg):
    assert cg.is_dir() and re.fullmatch(r'pnx-stage700-[A-Za-z0-9_-]+',cg.name) and cg.parent==Path('/sys/fs/cgroup')
    actual={n:(cg/n).read_text().strip() for n in ('memory.max','memory.swap.max','cpu.max')}
    assert actual=={'memory.max':'6442450944','memory.swap.max':'0','cpu.max':'300000 100000'},actual
    return actual
def run_args(cg,cpus,argv):
    # Move the child shell itself to the runner-owned exact cgroup before any
    # Java process starts; the exec taskset child inherits that cgroup.
    return ['bash','-c','set -euo pipefail; printf "%s\\n" "$$" | sudo tee "$1/cgroup.procs" >/dev/null; shift; exec "$@"',
            '_',str(cg),'taskset','-c',','.join(map(str,cpus)),*map(str,argv)]
def environment():
    env=dict(os.environ)
    for k in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS'):
        env.pop(k,None)
    return env
def exact_replace(p,a,b):
    s=p.read_text();assert s.count(a)==1,(p,a)
    p.write_text(s.replace(a,b))
def prepare(template,root,adapter,plugin,seed,java,cg,cpus,evidence):
    assert template.is_dir() and not root.exists() and root.parent.name=='cloud-stage715'
    assert sha(template/'powernukkitx.jar')==CORE and sha(template/'plugins/PNX-Terra-1.0.0.jar')==OLD and sha(adapter)==ADAPTER
    shutil.copytree(template,root)
    assert root.resolve()==root and all(not p.is_symlink() for p in root.rglob('*'))
    assert not (root/'engine').exists() and not (root/'worlds/world/db').exists() and not (root/'plugins/PNX-Terra/journal').exists()
    shutil.copyfile(adapter,root/'plugins/PNX-Terra-1.0.0.jar')
    shutil.copyfile(plugin,root/'plugins/Stage700CloseProbe.jar')
    for name in ('PNXRTP','R16StructureRegistry','NexuzBench','Stage700CloseProbe'):
        (root/'plugins'/name).mkdir(exist_ok=True)
    # The existing archived inputs were verified in the job. Admit exactly the
    # proven adapter replacement, and retain every other manifest line/hash.
    exact_replace(root/'ENGINE_SHA256SUMS',OLD+'  plugins/PNX-Terra-1.0.0.jar',ADAPTER+'  plugins/PNX-Terra-1.0.0.jar')
    subprocess.run(['sha256sum','-c','ENGINE_SHA256SUMS','--quiet'],cwd=root,check=True)
    exact_replace(root/'server.properties','server-ip=0.0.0.0','server-ip=127.0.0.1')
    exact_replace(root/'pnx.yml','ip: 0.0.0.0','ip: 127.0.0.1')
    exact_replace(root/'pnx.yml','  nethernet:\n    signalingPort: 27052\n    udpPort: 27052','  nethernet:\n    signalingMode: builtin\n    signalingPort: 27052\n    udpPort: 27052\n    ice-servers: []\n    stun-servers: []\n    advertise-addresses: ["127.0.0.1"]')
    p=root/'pnx.yml';s=p.read_text();s,n=re.subn(r'^([ \t]*levelThread:[ \t]*)(?:true|false)[ \t]*$',r'\g<1>false',s,flags=re.M);assert n==1;p.write_text(s)
    # Exact pre-boot literal fields from the disposable generated YAML. The
    # native typed getters, not this lexical input, prove the parsed live settings.
    network_lines=('  ip: 127.0.0.1','  enableQuery: false','    signalingMode: builtin','    signalingPort: 27052','    udpPort: 27052','    ice-servers: []','    stun-servers: []','    advertise-addresses: ["127.0.0.1"]','  levelThread: false')
    cfg_lines=(root/'pnx.yml').read_text().splitlines();assert all(cfg_lines.count(x)==1 for x in network_lines)
    (evidence/'network-preboot.json').write_text(json.dumps(list(network_lines),indent=2)+'\n')
    cfg=root/'worlds/world/config.json';j=json.loads(cfg.read_text())
    assert set(j['generators'])=={'0','1','2'}
    assert j['generators']['0']['preset']['generation-policy']=='immutable-base-v1'
    for g in j['generators'].values():g['seed']=seed
    cfg.write_text(json.dumps(j,indent=2)+'\n')
    (root/'.stage700-cloud-only').write_text('stage700-cloud-owner-v1\n'+str(root)+'\n')
    (root/'engine').mkdir(mode=0o700);shutil.copyfile(root/'powernukkitx.jar',root/'engine/powernukkitx.jar')
    assert sha(root/'engine/powernukkitx.jar')==CORE
    cmd=[java,'-Xmx384m','-XX:ActiveProcessorCount=2','-cp',str(root/'engine/powernukkitx.jar')+':'+str(root/'plugins/PNX-Terra-1.0.0.jar'),
         'org.powernukkitx.terra.crosschunk.identity.PrepareNewImmutableWorld','new-world-immutable-base-v1',str(root),str(seed)]
    log=evidence/'policy-prepare.log'
    with log.open('wb') as f:
        subprocess.run(run_args(cg,cpus,cmd),cwd=root,stdout=f,stderr=subprocess.STDOUT,env=environment(),check=True,timeout=180)
    assert 'IMMUTABLE_BASE_V1_NEW_WORLD_PREPARED' in log.read_text()
    assert not (root/'worlds/world/db').exists()
    return policy(root)
def text(p):return p.read_text(errors='replace') if p.exists() else ''
def collect(root,log):
    table=[]
    for i in range(256):
        c=i
        for _ in range(8):c=(c>>1)^(0x82f63b78 if c&1 else 0)
        table.append(c)
    def crc(data):
        c=0xffffffff
        for byte in data:c=table[(c^byte)&255]^(c>>8)
        return c^0xffffffff
    acks={};frames=0;ack_frames=0;wal_error=None
    try:
        wals=list((root/'plugins/PNX-Terra/journal').rglob('*.wal'))
        assert len(wals)==1,wals
        with wals[0].open('rb') as f:
            while h:=f.read(8):
                assert len(h)==8
                magic,size=struct.unpack('>II',h);assert magic==0x50584a31 and size>=14
                data=f.read(size);tail=f.read(4);assert len(data)==size and len(tail)==4
                assert crc(data)==struct.unpack('>I',tail)[0]
                ver,k,seq=struct.unpack_from('>BBq',data);frames+=1
                assert ver==4 and seq==frames
                if k!=4:continue
                ack_frames+=1
                worldlen=struct.unpack_from('>i',data,10)[0];assert worldlen>=0
                pos=14+worldlen;x,z,n=struct.unpack_from('>iii',data,pos)
                assert n>0 and pos+12+n==len(data)
                digest=data[pos+12:].decode();assert re.fullmatch('[a-f0-9]{64}',digest),digest
                coord=f'{x},{z}';assert coord not in acks or acks[coord]==digest
                acks[coord]=digest
    except Exception as exc:wal_error=type(exc).__name__+': '+str(exc)
    rawLog=log+'\n'+text(root/'logs/server.log');raw={};raw_error=None
    try:
        for x,z,n,digest in re.findall(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})',rawLog):
            coord=f'{x},{z}';row=[int(n),digest];assert coord not in raw or raw[coord]==row
            raw[coord]=row
    except Exception as exc:raw_error=str(exc)
    
    return {'acks':acks,'raw':raw,'walFrames':frames,'walAckFrames':ack_frames,'walError':wal_error,'rawError':raw_error}
def preserve_stopped_wal(root,evidence):
    # The server process has been reaped. Copy only its disposable native WAL,
    # before any parser or policy assertion, so even a failed parser leaves bytes.
    result={'stoppedWalSha256':None,'stoppedWalBytes':None,'stoppedWalGzipSha256':None,
            'stoppedWalGzipBytes':None,'stoppedWalArchiveError':None}
    try:
        wals=list((root/'plugins/PNX-Terra/journal').rglob('*.wal'))
        assert len(wals)==1 and wals[0].is_file() and not wals[0].is_symlink(),wals
        wal=wals[0];target=evidence/'stopped-native.wal.gz'
        result['stoppedWalBytes']=wal.stat().st_size
        result['stoppedWalSha256']=sha(wal)
        with wal.open('rb') as src,target.open('xb') as dst:
            with gzip.GzipFile(filename='',mode='wb',fileobj=dst,mtime=0,compresslevel=6) as archive:
                shutil.copyfileobj(src,archive,1024*1024)
        result['stoppedWalGzipBytes']=target.stat().st_size
        result['stoppedWalGzipSha256']=sha(target)
        digest=hashlib.sha256();size=0
        with gzip.open(target,'rb') as check:
            while block:=check.read(1024*1024):
                digest.update(block);size+=len(block)
        assert size==result['stoppedWalBytes'] and digest.hexdigest()==result['stoppedWalSha256']
        assert wal.stat().st_size==size and sha(wal)==digest.hexdigest(),'stopped native WAL changed during archive'
    except Exception as exc:result['stoppedWalArchiveError']=type(exc).__name__+': '+str(exc)
    return result
def preserve_raw_dumps(root,phase,evidence):
    # Copy exact diagnostic files after JVM exit, before parser assertions.
    result={'rawDumpArchiveError':None,'rawDumpInventory':{}}
    if phase=='capture':return result
    try:
        source=root/'.stage715-raw'/phase;assert source.is_dir() and not source.is_symlink(),'native dump folder absent'
        dest=evidence/'raw-v9';dest.mkdir()
        entries=sorted(source.iterdir());assert len(entries)<=256
        for p in entries:
            assert p.is_file() and not p.is_symlink() and re.fullmatch(r'-?\d+_-?\d+\.bin\.gz',p.name),p
            assert 0<p.stat().st_size<=64*1024*1024
            shutil.copyfile(p,dest/p.name)
            digest=sha(p);assert sha(dest/p.name)==digest and (dest/p.name).stat().st_size==p.stat().st_size
            result['rawDumpInventory'][p.name]={'bytes':p.stat().st_size,'sha256':digest}
    except Exception as exc:result['rawDumpArchiveError']=type(exc).__name__+': '+str(exc)
    return result
def stop(proc):
    if proc.poll() is not None:return proc.returncode
    try:proc.stdin.write('stop\n');proc.stdin.flush()
    except BrokenPipeError:pass
    try:return proc.wait(timeout=180)
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid,signal.SIGTERM)
        try:proc.wait(timeout=20)
        except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);proc.wait()
        return proc.returncode
def run(root,arm,java,cg,cpus,evidence):
    assert arm in ('capture','cold','control')
    flag='true'
    cmd=[java,'-Xms512m','-Xmx2560m','-XX:+UseG1GC','-XX:ActiveProcessorCount=3','-Djava.awt.headless=true',
         '-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.nexuz.measure=true','-Dpnxterra.stable.hotPair=true','-Dpnxterra.stable.hotPairTrace=true',
         '-Dpnxterra.nearHoleFocus=true','-Dpnxterra.nexuz.fullInline=true','-Dpnxterra.nexuz.entityTrace=true',
         '-Dpnxterra.stage700.cloudOnly=true','-Dpnxterra.detachedRleCache=false','-Dpnxterra.detachedRleCache.shadow=false',
         '-Dpnxterra.stage696.closeScheduled='+flag,'-Dpnxterra.stage710.phase='+arm,'-Dpnx.terra.traceAnchorRequests=true','-jar',str(root/'engine/powernukkitx.jar')]
    expected_network=json.loads((evidence/'network-preboot.json').read_text());before=(root/'pnx.yml').read_text().splitlines();assert all(before.count(x)==1 for x in expected_network)
    path=evidence/'server.log';start=time.monotonic()
    status={'mode':arm,'exit':None,'nativeExit':False,'error':None}
    with path.open('wb') as log:
        proc=subprocess.Popen(run_args(cg,cpus,cmd),cwd=root,stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.PIPE,
                              text=True,env=environment(),start_new_session=True)
        try:
            while True:
                lines=text(path)
                if 'Done (' in lines and 'P121_STAGE700 ARMED ' in lines:break
                if proc.poll() is not None or 'P121_STAGE700 ERROR ' in lines:raise RuntimeError('startup failure')
                if time.monotonic()-start>420:raise TimeoutError('native startup timeout')
                time.sleep(.5)
            (root/'.stage700-start').write_text('stage700-start\n')
            waitStart=time.monotonic()
            while proc.poll() is None:
                if time.monotonic()-waitStart>660:raise TimeoutError('native condition/close timeout')
                time.sleep(.5)
            status['nativeExit']=True
        except Exception as e:status['error']=str(e)
        finally:
            status['exit']=stop(proc)
            status['wallSeconds']=round(time.monotonic()-start,3)
    log=text(path)
    status.update(preserve_stopped_wal(root,evidence))
    status.update(preserve_raw_dumps(root,arm,evidence))
    status.update(collect(root,log))
    status['policyAfter']=policy(root)
    status['adapterAfter']=sha(root/'plugins/PNX-Terra-1.0.0.jar')
    status['coreAfter']=sha(root/'engine/powernukkitx.jar')
    status['nativeError']=any(s in log for s in ('P121_STAGE700 ERROR ','P121_STAGE710 ERROR ','Permanent chunk generation failure','Durable prephysics projected-cell hash mismatch','generation halted','GENERATION_IDENTITY_REFUSED','Exception while unloading/saving level','keeps its provider open','Timed out draining target finalizations'))
    status['nativeRleMarkers']=log.count('P121_STAGE688_RLE ')
    status['closeOwnerFlag']=flag
    status['closeMode']='global'
    status['phase']=arm
    status['nativeDurableError']=any(s in log for s in ('Durable target persistence failed','Missing prepared cross-chunk finalization','WAL left open','Dependency scheduler did not drain'))
    status['nativeError']=status['nativeError'] or status['nativeDurableError']
    status['nativeFailureLines']=[l[-1000:] for l in log.splitlines() if 'P121_STAGE700 ERROR ' in l][:20]
    status['runtimeOpenRows']=re.findall(r'P121_STAGE700 RUNTIME_OPEN waitMs=(\d+)',log)
    status['networkProofRows']=re.findall(r'P121_STAGE700 NETWORK_CONFIG ([^\r\n]+)',log)
    status['externalStunMarkers']=sum(log.count(s) for s in ('STUN message send failed','stun.cloudflare.com:3478','stun.l.google.com:19302'))
    return status
def origin_events(archive):
    # Stored copy was independently hash/CRC checked by preserve_stopped_wal and analyzer.
    records={}
    with gzip.open(archive,'rb') as f:
        while h:=f.read(8):
            assert len(h)==8
            magic,n=struct.unpack('>II',h);assert magic==0x50584a31 and n>=14
            data=f.read(n);tail=f.read(4);assert len(data)==n and len(tail)==4
            ver,kind,seq,wl=struct.unpack_from('>BBqi',data)
            assert ver==4 and kind in (1,2,3,4) and 0<=wl<=len(data)-22
            assert data[14:14+wl].decode()=='world|20261228|dimension=0'
            if kind==1:
                seed,x,z=struct.unpack_from('>qii',data,14+wl);assert seed==20261228
            else:
                x,z=struct.unpack_from('>ii',data,14+wl)
                if kind in (2,3):assert len(data)==22+wl
            key=f'{x},{z}'
            d=records.setdefault(key,{str(i):0 for i in range(1,5)})
            d[str(kind)]+=1
    return records
def committed_cells(archive,watch):
    # Union of actual committed v4 block write positions in watched target chunks.
    # This is not reconstructed winner identity, no material/state mutation.
    out={k:set() for k in watch}
    with gzip.open(archive,'rb') as f:
        while h:=f.read(8):
            assert len(h)==8
            magic,n=struct.unpack('>II',h);assert magic==0x50584a31 and n>=14
            data=f.read(n);tail=f.read(4);assert len(data)==n and len(tail)==4
            ver,kind,seq,wl=struct.unpack_from('>BBqi',data)
            assert ver==4 and kind in (1,2,3,4) and 0<=wl<=len(data)-22
            if kind!=1:continue
            pos=14+wl+16 # seed, origin x,z
            for _ in range(2):
                size=struct.unpack_from('>i',data,pos)[0];assert 0<=size<=len(data)-pos-4
                pos+=4+size
            pos+=24 # 4 ints + long, PlacementKey root and ordinal
            count=struct.unpack_from('>i',data,pos)[0];pos+=4;assert 0<=count<=2000000
            for _ in range(count):
                x,y,z,layer,size=struct.unpack_from('>iiiBi',data,pos);pos+=17
                assert size>0 and size<=65536 and pos+size<=len(data)
                pos+=size
                key=f'{x//16},{z//16}'
                if key not in out:continue
                assert -64<=y<=319 and layer in (0,1)
                out[key].add((((y+64)*256+(x&15)*16+(z&15))*2)+layer)
    assert 0<sum(map(len,out.values()))<=200000,'bounded nonempty committed write coordinate union'
    return {k:sorted(v) for k,v in sorted(out.items())}
def plan_capture(root,evidence,driver):
    raw=(evidence/'server.log').read_text(errors='replace')
    plans=re.findall(r'P121_STAGE710 CAPTURE_PLAN original=([\d,;\-]+) targets=([\d,;\-]+) watch=([\d,;\-]+) accepted=([\d,;\-]+) indirect=([\d,;\-]+)',raw)
    assert len(plans)==1,'native capture condition absent'
    def ids(s):
        v=s.split(';');assert all(re.fullmatch(r'-?\d+,-?\d+',x) for x in v) and len(v)==len(set(v));return set(v)
    original,targets,watch,accepted,indirect=map(ids,plans[0])
    edges={}
    for t,aa in re.findall(r'P121_STAGE710 CAPTURE_EDGE target=(-?\d+,-?\d+) missing=([\d,;\-]+)',raw):
        assert t not in edges;edges[t]=ids(aa)
    assert edges and original|watch|set(edges)==targets and len(targets)<=256
    assert indirect==set().union(*edges.values())-targets and indirect<=accepted and indirect
    assert all(v<=accepted for v in edges.values())
    assert driver['nativeExit'] and not driver['nativeError'] and not driver['error'] and driver['exit']==0,'capture global close not clean'
    assert driver['walFrames']>0 and not driver['walError'] and not driver['rawError'] and not driver['stoppedWalArchiveError']
    trig=re.findall(r'P121_STAGE700 TRIGGER arm=true fifo=([0-9a-f,;:\-]+) pending=(\d+) queue=(\d+) scheduled=(\d+) prefix4=true scanMustSteal=true ownerPrimary=true storageComplete=true publicationPending=true',raw)
    assert len(trig)==1
    ordered={}
    for row in trig[0][0].split(';'):
        key,h=row.split(':');assert key not in ordered and re.fullmatch('[a-f0-9]{64}',h);ordered[key]=h
    assert set(ordered)==watch and len(watch)==int(trig[0][3])>=5 and all(driver['acks'].get(k)==h and k in driver['raw'] for k,h in ordered.items())
    origins=origin_events(evidence/'stopped-native.wal.gz')
    # No already-started/completed placement origin or target ACK: do not call this WAL replay.
    witness={a for a in indirect if not any(origins.get(a,{}).values())}
    assert witness,'no natural pre-population/no-WAL witness remained after global close'
    assert not targets&witness
    plan={'original':sorted(original),'targets':sorted(targets),'watch':sorted(watch),'accepted':sorted(accepted),'indirect':sorted(indirect),'witness':sorted(witness),'edges':{k:sorted(v) for k,v in edges.items()},'watchedFreshAck':ordered,'freshOriginCountsForIndirect':{k:origins.get(k,{str(i):0 for i in range(1,5)}) for k in sorted(indirect)},'protectedCellUnion':committed_cells(evidence/'stopped-native.wal.gz',watch),'scope':'actual capture from native scheduler; no direct force of indirect witness'}
    return plan
def write_plan(root,plan):
    text='stage710-native-reissue-v1\n'+'\n'.join(';'.join(plan[k]) for k in ('targets','witness','watch'))+'\n'
    path=root/'.stage710-plan';assert not path.exists();path.write_text(text)
    protected=root/'.stage710-protected';assert not protected.exists()
    protected.write_text('stage710-committed-cell-union-v1\n'+'\n'.join(k+'='+((';'.join(map(str,v))) if v else '-') for k,v in plan['protectedCellUnion'].items())+'\n')
    return (sha(path),sha(protected))
def world_inventory(root):
    # Record entire stopped disposable world without transferring it off the runner.
    world=root/'worlds/world';assert world.is_dir() and (world/'db').is_dir()
    rows={}
    for p in sorted(world.rglob('*')):
        assert not p.is_symlink()
        if p.is_file():rows[str(p.relative_to(world))]={'bytes':p.stat().st_size,'sha256':sha(p)}
    assert rows and any(k.startswith('db/') for k in rows)
    return rows
def stage(root,phase,a,cg,cpus,java,evidence,receipt):
    evidence.mkdir(parents=True,exist_ok=False)
    result={'scope':'native loopback headless recovery fixture; no injected queue/state; not Nexuz','seed':20261228,'arm':phase,'cgroup':require_cgroup(cg),'cpuAffinity':cpus,'core':CORE,'adapter':ADAPTER}
    try:
        if phase=='cold':
            result['policyBefore']=policy(root);assert result['policyBefore']==receipt
            # Restore exact original local config bytes only; same on-disk world, journals and plugin tree.
            (root/'pnx.yml').write_bytes((a.evidence/'capture'/'network-config-input.yml').read_bytes())
            assert sha(root/'engine/powernukkitx.jar')==CORE and sha(root/'plugins/PNX-Terra-1.0.0.jar')==ADAPTER
            shutil.copyfile(a.evidence/'capture'/'network-preboot.json',evidence/'network-preboot.json')
            result['worldBefore']=world_inventory(root)
            pre=json.loads((a.evidence/'capture'/'world-stopped.json').read_text());assert result['worldBefore']==pre,'stopped disposable world changed before cold start'
            assert not (root/'.stage700-start').exists()
        else:
            result['policyBefore']=prepare(a.template.resolve(),root,a.adapter.resolve(),a.plugin.resolve(),20261228,java,cg,cpus,evidence)
            (evidence/'network-config-input.yml').write_bytes((root/'pnx.yml').read_bytes())
        result.update(run(root,phase,java,cg,cpus,evidence))
        if phase=='capture':
            inventory=world_inventory(root)
            (evidence/'world-stopped.json').write_text(json.dumps(inventory,sort_keys=True,indent=2)+'\n')
        result['worldSamePath']=str(root)
    except Exception as e:result['error']=type(e).__name__+': '+str(e)
    finally:
        (evidence/'driver.json').write_text(json.dumps(result,indent=2)+'\n')
        print('P121_STAGE710_DRIVER',json.dumps({k:v for k,v in result.items() if k not in ('raw','acks','worldBefore')},sort_keys=True),flush=True)
    return result
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--template',type=Path,required=True);p.add_argument('--adapter',type=Path,required=True)
    p.add_argument('--plugin',type=Path,required=True);p.add_argument('--cgroup',type=Path,required=True);p.add_argument('--evidence',type=Path,required=True)
    a=p.parse_args();a.evidence=a.evidence.resolve();a.evidence.mkdir(parents=True,exist_ok=True)
    root=Path('cloud-stage715').resolve()/'paired-recovery';control=Path('cloud-stage715').resolve()/'paired-control'
    cpus=sorted(os.sched_getaffinity(0))[:3];assert len(cpus)==3
    java=Path(os.environ['JAVA_HOME'])/'bin/java'
    capture=stage(root,'capture',a,a.cgroup,cpus,java,a.evidence/'capture',None)
    try:
        plan=plan_capture(root,a.evidence/'capture',capture)
        (a.evidence/'plan.json').write_text(json.dumps(plan,indent=2)+'\n')
        assert (root/'.stage700-start').is_file();(root/'.stage700-start').unlink()
        plan_hash=write_plan(root,plan)
        # Reused exact same stopped disposable root, no world/DB replacement.
        cold=stage(root,'cold',a,a.cgroup,cpus,java,a.evidence/'cold',capture['policyAfter'])
        # Fresh uninterrupted control: exact same plan, no pre-close interruption.
        evidence=a.evidence/'control';evidence.mkdir(parents=True,exist_ok=False)
        result={'scope':'native loopback fresh uninterrupted control; no direct anchor forcing','seed':20261228,'arm':'control','cgroup':require_cgroup(a.cgroup),'cpuAffinity':cpus,'core':CORE,'adapter':ADAPTER}
        try:
            result['policyBefore']=prepare(a.template.resolve(),control,a.adapter.resolve(),a.plugin.resolve(),20261228,java,a.cgroup,cpus,evidence)
            assert write_plan(control,plan)==plan_hash
            result.update(run(control,'control',java,a.cgroup,cpus,evidence))
            result['worldSamePath']=str(control)
        except Exception as e:result['error']=type(e).__name__+': '+str(e)
        finally:(evidence/'driver.json').write_text(json.dumps(result,indent=2)+'\n')
    except Exception as e:
        (a.evidence/'plan-error.txt').write_text(type(e).__name__+': '+str(e)+'\n')
        print('P121_STAGE710_PLAN_ERROR',e,flush=True)
    return 0
if __name__=='__main__':sys.exit(main())
