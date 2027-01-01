#!/usr/bin/env python3
"""Cloud-only exact Stage703b plus verified Stage711 addon headless parity. No Nexuz/API actions."""
from pathlib import Path
import argparse,hashlib,json,os,re,shutil,signal,struct,subprocess,sys,time

CORE="89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02"
OLD="fcca49d956185af70a9cb59494f2b94bb6f76868799a5821274cfca0c7445402"
BASE_ADAPTER="6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0"
ADAPTER=None
ADDON_PATH="plugins/PNX-Terra/addons/Terra-config-noise-function-1.2.0-BETA+016961c19-all.jar"
ADDON=None # set from readback-verified build output
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def policy(root):
    p=list((root/'plugins/PNX-Terra/journal').glob('*.wal.generation-policy'))
    assert len(p)==1 and p[0].is_file() and not p[0].is_symlink(),p
    return sha(p[0])
def require_cgroup(cg):
    assert cg.is_dir() and re.fullmatch(r'pnx-stage711-[A-Za-z0-9_-]+',cg.name) and cg.parent==Path('/sys/fs/cgroup')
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
def prepare(template,root,addon,adapter,plugin,seed,java,cg,cpus,evidence):
    assert template.is_dir() and not root.exists() and root.parent.name=='cloud-stage711'
    assert sha(template/'powernukkitx.jar')==CORE and sha(template/'plugins/PNX-Terra-1.0.0.jar')==BASE_ADAPTER and sha(adapter)==ADAPTER and sha(template/ADDON_PATH)==OLD and sha(addon)==ADDON
    shutil.copytree(template,root)
    assert root.resolve()==root and all(not p.is_symlink() for p in root.rglob('*'))
    assert not (root/'engine').exists() and not (root/'worlds/world/db').exists() and not (root/'plugins/PNX-Terra/journal').exists()
    shutil.copyfile(addon,root/ADDON_PATH)
    shutil.copyfile(adapter,root/'plugins/PNX-Terra-1.0.0.jar')
    shutil.copyfile(plugin,root/'plugins/Stage711NoiseBench.jar')
    for name in ('PNXRTP','R16StructureRegistry','NexuzBench','Stage711NoiseBench'):
        (root/'plugins'/name).mkdir(exist_ok=True)
    # The existing archived inputs were verified in the job. Admit exactly the
    # proven single addon replacement, and retain every other manifest line/hash.
    exact_replace(root/'ENGINE_SHA256SUMS',OLD+'  '+ADDON_PATH,ADDON+'  '+ADDON_PATH)
    exact_replace(root/'ENGINE_SHA256SUMS',BASE_ADAPTER+'  plugins/PNX-Terra-1.0.0.jar',ADAPTER+'  plugins/PNX-Terra-1.0.0.jar')
    subprocess.run(['sha256sum','-c','ENGINE_SHA256SUMS','--quiet'],cwd=root,check=True)
    # Exact Stage703b cloud kit is already loopback/builtin/no STUN, unlike Stage680.
    props=root/'server.properties';p=root/'pnx.yml'
    assert sha(props)=='14668cc1c68bc08c45235ace3072df23d96eda301104ec160cd86d81ce29c303'
    assert sha(p)=='133718a2d5d24bc30e10a3f0b14ba6526c35d09dd9feac6e7370d9a44f2a892a'
    assert props.read_text().splitlines().count('server-ip=127.0.0.1')==1 and props.read_text().splitlines().count('server-port=27052')==1
    # Retain exact archived values; only make the already-empty default ICE list explicit.
    exact_replace(p,'    stun-servers: []','    ice-servers: []\n    stun-servers: []')
    expected=('  ip: 127.0.0.1','  enableQuery: false','    signalingPort: 27052','    udpPort: 27052','    signalingMode: builtin','    ice-servers: []','    stun-servers: []','    advertise-addresses: ["127.0.0.1"]','  levelThread: false')
    lines=p.read_text().splitlines();assert all(lines.count(x)==1 for x in expected)
    assert sha(p)=='c24e3e0f8a9b0bf5d765690b13727cb9b09a1b0c0317159c2c9992d0426e244a'
    (evidence/'network-preboot.json').write_text(json.dumps({'archivedPnxSha':'133718a2d5d24bc30e10a3f0b14ba6526c35d09dd9feac6e7370d9a44f2a892a','archivedServerPropertiesSha':'14668cc1c68bc08c45235ace3072df23d96eda301104ec160cd86d81ce29c303','expectedLines':list(expected),'fixturePnxSha':sha(p)},indent=2)+'\n')
    cfg=root/'worlds/world/config.json';j=json.loads(cfg.read_text())
    assert set(j['generators'])=={'0','1','2'}
    assert j['generators']['0']['preset']['generation-policy']=='immutable-base-v1'
    for g in j['generators'].values():g['seed']=seed
    cfg.write_text(json.dumps(j,indent=2)+'\n')
    (root/'.stage711-cloud-only').write_text('stage711-cloud-terrain-v1\n'+str(root)+'\n')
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
class Watch:
    def __init__(self,path):
        self.path=path;self.offset=0;self.left=b'';self.native=False;self.armed=False;self.done=False;self.error=None
    def read(self):
        with self.path.open('rb') as f:
            f.seek(self.offset);new=f.read();self.offset=f.tell()
        lines=(self.left+new).split(b'\n');self.left=lines.pop()
        for line in lines:
            s=line.decode(errors='replace')
            if 'Done (' in s:self.native=True
            if 'P121_STAGE711_PROBE ARMED ' in s:self.armed=True
            if 'P121_STAGE711_PROBE DONE ' in s:self.done=True
            if 'P121_STAGE711_PROBE ERROR ' in s or 'Permanent chunk generation failure' in s or 'generation halted' in s.lower() or 'Durable target persistence failed' in s or 'Exception while unloading/saving level' in s:
                self.error=s[-1200:]
            if any(k in s for k in ('P121_STAGE711_PROBE GEN_BEGIN ','P121_STAGE711_PROBE GEN_DONE ','P121_STAGE711_PROBE JOURNAL ','P121_STAGE711_PROBE DONE ','P121_STAGE711_PROBE ERROR ')):
                print(s[s.index('P121_STAGE711_PROBE '):],flush=True)
def stop(p):
    if p.poll() is not None:return p.returncode,False
    try:p.stdin.write('stop\n');p.stdin.flush()
    except BrokenPipeError:pass
    try:return p.wait(timeout=180),True
    except subprocess.TimeoutExpired:
        os.killpg(p.pid,signal.SIGTERM)
        try:p.wait(timeout=20)
        except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
        return p.returncode,False
def stopped_wal(root,seed):
    table=[]
    for i in range(256):
        c=i
        for _ in range(8):c=(c>>1)^(0x82f63b78 if c&1 else 0)
        table.append(c)
    def crc(data):
        c=0xffffffff
        for byte in data:c=table[(c^byte)&255]^(c>>8)
        return c^0xffffffff
    bx,bz=4,11
    fixed={f'{x},{z}' for x in range(bx,bx+4) for z in range(bz,bz+3)}
    acks={};frames=0
    wals=list((root/'plugins/PNX-Terra/journal').rglob('*.wal'));assert len(wals)==1,wals
    with wals[0].open('rb') as f:
        while h:=f.read(8):
            assert len(h)==8
            magic,size=struct.unpack('>II',h);assert magic==0x50584a31 and size>=14
            data=f.read(size);tail=f.read(4);assert len(data)==size and len(tail)==4
            assert crc(data)==struct.unpack('>I',tail)[0]
            ver,k,seq=struct.unpack_from('>BBq',data);frames+=1;assert ver==4 and seq==frames
            if k!=4:continue
            worldlen=struct.unpack_from('>i',data,10)[0];assert worldlen>=0
            assert data[14:14+worldlen].decode()==f'world|{seed}|dimension=0'
            pos=14+worldlen;x,z,n=struct.unpack_from('>iii',data,pos)
            assert n>0 and pos+12+n==len(data)
            digest=data[pos+12:].decode();assert re.fullmatch('[a-f0-9]{64}',digest),digest
            coord=f'{x},{z}';assert coord not in acks or acks[coord]==digest
            acks[coord]=digest
    assert fixed<=set(acks)
    return {'frames':frames,'totalAcks':len(acks),'fixedAcks':{k:acks[k] for k in sorted(fixed)}}
def phase(root,phase_name,arm,seed,java,cg,cpus,evidence):
    (root/'.stage711-start').unlink(missing_ok=True)
    assert sha(root/'engine/powernukkitx.jar')==CORE and sha(root/'plugins/PNX-Terra-1.0.0.jar')==ADAPTER and sha(root/ADDON_PATH)==ADDON
    flag='true' if arm=='on' else 'false'
    cmd=[java,'-Xms512m','-Xmx2560m','-XX:+UseG1GC','-XX:ActiveProcessorCount=3','-Djava.awt.headless=true',
         '-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.nexuz.measure=true','-Dpnxterra.stable.hotPair=true','-Dpnxterra.stable.hotPairTrace=true',
         '-Dpnxterra.nearHoleFocus=true','-Dpnxterra.nexuz.fullInline=true','-Dpnxterra.nexuz.entityTrace=true',
         '-Dpnxterra.stage711.cloudOnly=true','-Dpnxterra.stage711.phase='+phase_name,'-Dpnxterra.stage711.seed='+str(seed),
         '-Dpnxterra.detachedRleCache=false','-Dpnxterra.detachedRleCache.shadow=false','-Dpnxterra.readback.stage689.headerReuse=false','-Dpnxterra.stage696.closeScheduled=true',
         '-Dpnxterra.stage711.expressionScratch='+flag,'-Dpnxterra.stage711.expressionScratch.trace=true','-jar',str(root/'engine/powernukkitx.jar')]
    if phase_name=='fresh':
        preboot=json.loads((evidence/'network-preboot.json').read_text())
        assert sha(root/'pnx.yml')==preboot['fixturePnxSha'] and sha(root/'server.properties')==preboot['archivedServerPropertiesSha']
    path=evidence/(phase_name+'-server.log');start=time.monotonic()
    status={'phase':phase_name,'mode':arm,'success':False,'exit':None,'graceful':False,'error':None}
    with path.open('wb') as log:
        proc=subprocess.Popen(run_args(cg,cpus,cmd),cwd=root,stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.PIPE,
                              text=True,env=environment(),start_new_session=True)
        watch=Watch(path)
        try:
            while not (watch.native and watch.armed):
                watch.read()
                if proc.poll() is not None or watch.error:raise RuntimeError('startup failed '+str(watch.error))
                if time.monotonic()-start>420:raise TimeoutError('native startup timeout')
                time.sleep(.5)
            (root/'.stage711-start').write_text('stage711-start '+phase_name+'\n')
            while not watch.done:
                watch.read()
                if proc.poll() is not None or watch.error:raise RuntimeError('native workload failed '+str(watch.error))
                if time.monotonic()-start> (1050 if phase_name=='fresh' else 540):raise TimeoutError('native owner phase timeout')
                time.sleep(.5)
            status['success']=True
        except Exception as e:
            status['error']=str(e)
        finally:
            status['exit'],status['graceful']=stop(proc)
            watch.read()
            if watch.error:status['error']=watch.error
            status['wallSeconds']=round(time.monotonic()-start,3)
            status['success']=status['success'] and status['exit']==0 and status['graceful'] and not status['error']
    assert sha(root/'engine/powernukkitx.jar')==CORE and sha(root/'plugins/PNX-Terra-1.0.0.jar')==ADAPTER and sha(root/ADDON_PATH)==ADDON
    try:status['stoppedWal']=stopped_wal(root,seed)
    except Exception as e:status['stoppedWalError']=type(e).__name__+': '+str(e);status['success']=False
    return status
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--template',type=Path,required=True);p.add_argument('--addon',type=Path,required=True)
    p.add_argument('--plugin',type=Path,required=True);p.add_argument('--seed',type=int,choices=(999,20261228),required=True)
    p.add_argument('--arm',choices=('off','on'),required=True);p.add_argument('--cgroup',type=Path,required=True)
    p.add_argument('--evidence',type=Path,required=True)
    p.add_argument('--addon-hash',required=True)
    p.add_argument('--adapter',type=Path,required=True);p.add_argument('--adapter-hash',required=True)
    a=p.parse_args()
    global ADDON,ADAPTER
    assert re.fullmatch(r'[0-9a-f]{64}',a.addon_hash)
    ADDON=a.addon_hash
    assert sha(a.addon)==ADDON=='e005aa8292ea7d1fa924494a0e236b842e5607cb0a59ba32fa0fd0676a3d6181'
    assert re.fullmatch(r'[0-9a-f]{64}',a.adapter_hash)
    ADAPTER=a.adapter_hash
    assert sha(a.adapter)==ADAPTER and ADAPTER!=BASE_ADAPTER
    evidence=a.evidence.resolve();evidence.mkdir(parents=True,exist_ok=False)
    root=Path('cloud-stage711').resolve()/('paired-'+a.arm)
    cpus=sorted(os.sched_getaffinity(0))[:3];assert len(cpus)==3,cpus
    java=Path(os.environ['JAVA_HOME'])/'bin/java'
    result={'scope':'cloud-only native fixed COMPLETE raw both layers/ACK/biome parity and actual proven expression scratch witness; no movement/Nexuz or speed claim',
            'seed':a.seed,'arm':a.arm,'cgroup':require_cgroup(a.cgroup),'cpuAffinity':cpus,'core':CORE,'adapter':ADAPTER,'noiseAddon':ADDON,
            'phases':[],'policy':{},'failed':False}
    try:
        result['policy']['preparation']=prepare(a.template.resolve(),root,a.addon.resolve(),a.adapter.resolve(),a.plugin.resolve(),a.seed,java,a.cgroup,cpus,evidence)
        for n in ('fresh','cold'):
            if n=='cold':assert (root/'worlds/world/db').is_dir() and policy(root)==result['policy']['preparation']
            status=phase(root,n,a.arm,a.seed,java,a.cgroup,cpus,evidence)
            result['phases'].append(status)
            result['policy'][n]=policy(root)
            if not status['success'] or result['policy'][n]!=result['policy']['preparation']:
                result['failed']=True;break
    except Exception as e:
        result['failed']=True;result['error']=str(e)
    finally:
        (evidence/'driver.json').write_text(json.dumps(result,indent=2)+'\n')
        print('P121_STAGE711_PROBE_DRIVER',json.dumps(result,sort_keys=True),flush=True)
    return 1 if result['failed'] or len(result['phases'])!=2 else 0
if __name__=='__main__':sys.exit(main())
