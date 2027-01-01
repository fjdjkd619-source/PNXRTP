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
    assert template.is_dir() and not root.exists() and root.parent.name=='cloud-stage708'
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
    assert arm in ('explicit','global')
    flag='true'
    cmd=[java,'-Xms512m','-Xmx2560m','-XX:+UseG1GC','-XX:ActiveProcessorCount=3','-Djava.awt.headless=true',
         '-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.nexuz.measure=true','-Dpnxterra.stable.hotPair=true','-Dpnxterra.stable.hotPairTrace=true',
         '-Dpnxterra.nearHoleFocus=true','-Dpnxterra.nexuz.fullInline=true','-Dpnxterra.nexuz.entityTrace=true',
         '-Dpnxterra.stage700.cloudOnly=true','-Dpnxterra.detachedRleCache=false','-Dpnxterra.detachedRleCache.shadow=false',
         '-Dpnxterra.stage696.closeScheduled='+flag,'-Dpnxterra.stage708.closeMode='+arm,'-jar',str(root/'engine/powernukkitx.jar')]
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
                if time.monotonic()-waitStart>540:raise TimeoutError('native condition/close timeout')
                time.sleep(.5)
            status['nativeExit']=True
        except Exception as e:status['error']=str(e)
        finally:
            status['exit']=stop(proc)
            status['wallSeconds']=round(time.monotonic()-start,3)
    log=text(path)
    status.update(preserve_stopped_wal(root,evidence))
    status.update(collect(root,log))
    status['policyAfter']=policy(root)
    status['adapterAfter']=sha(root/'plugins/PNX-Terra-1.0.0.jar')
    status['coreAfter']=sha(root/'engine/powernukkitx.jar')
    status['nativeError']=any(s in log for s in ('P121_STAGE700 ERROR ','Permanent chunk generation failure','Durable prephysics projected-cell hash mismatch','generation halted','GENERATION_IDENTITY_REFUSED','Exception while unloading/saving level','keeps its provider open','Timed out draining target finalizations'))
    status['nativeRleMarkers']=log.count('P121_STAGE688_RLE ')
    status['closeOwnerFlag']=flag
    status['closeMode']=arm
    status['nativeDurableError']=any(s in log for s in ('Durable target persistence failed','Missing prepared cross-chunk finalization','WAL left open','Dependency scheduler did not drain'))
    status['nativeError']=status['nativeError'] or status['nativeDurableError']
    status['nativeFailureLines']=[l[-1000:] for l in log.splitlines() if 'P121_STAGE700 ERROR ' in l][:20]
    status['runtimeOpenRows']=re.findall(r'P121_STAGE700 RUNTIME_OPEN waitMs=(\d+)',log)
    status['networkProofRows']=re.findall(r'P121_STAGE700 NETWORK_CONFIG ([^\r\n]+)',log)
    status['externalStunMarkers']=sum(log.count(s) for s in ('STUN message send failed','stun.cloudflare.com:3478','stun.l.google.com:19302'))
    return status
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--template',type=Path,required=True);p.add_argument('--adapter',type=Path,required=True)
    p.add_argument('--plugin',type=Path,required=True);p.add_argument('--arm',choices=('explicit','global'),required=True)
    p.add_argument('--cgroup',type=Path,required=True);p.add_argument('--evidence',type=Path,required=True)
    a=p.parse_args();seed=20261228
    evidence=a.evidence.resolve();evidence.mkdir(parents=True,exist_ok=False)
    root=Path('cloud-stage708').resolve()/('paired-'+a.arm)
    cpus=sorted(os.sched_getaffinity(0))[:3];assert len(cpus)==3,cpus
    java=Path(os.environ['JAVA_HOME'])/'bin/java'
    result={'scope':'native loopback headless explicit level unload vs ordinary global shutdown; Stage696 owner ON fixed; diagnostic only; not Nexuz',
            'seed':seed,'arm':a.arm,'cgroup':require_cgroup(a.cgroup),'cpuAffinity':cpus,'core':CORE,'adapter':ADAPTER}
    try:
        result['policyBefore']=prepare(a.template.resolve(),root,a.adapter.resolve(),a.plugin.resolve(),seed,java,a.cgroup,cpus,evidence)
        result.update(run(root,a.arm,java,a.cgroup,cpus,evidence))
    except Exception as e:result['error']=str(e)
    finally:
        (evidence/'driver.json').write_text(json.dumps(result,indent=2)+'\n')
        print('P121_STAGE700_DRIVER',json.dumps({k:v for k,v in result.items() if k not in ('raw','acks')},sort_keys=True),flush=True)
    return 0
if __name__=='__main__':sys.exit(main())
