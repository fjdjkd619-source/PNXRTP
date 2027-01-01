#!/usr/bin/env python3
"""Cloud-only Stage724b same center addon with exact two-identity reach certificate. No Nexuz/API."""
from pathlib import Path
import argparse,hashlib,json,os,re,shutil,signal,subprocess,sys,time

CORE="89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02"
OLD="6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0"
ADAPTER=os.environ['PNX_STAGE724B_ADAPTER_SHA'];assert re.fullmatch('[a-f0-9]{64}',ADAPTER) and ADAPTER!=OLD
ADDON_PATH='plugins/PNX-Terra/addons/Terra-chunk-generator-noise-3d-1.2.1-BETA+016961c19-all.jar'
ADDON_OLD='da2e27d591c0bbfd7edd27aee42a15e1ef244f6034c36c600041bc61974faadd'
ADDON='099d78028c03b593c031c281812f397336ecd68f5653d6bcdbdd2fa02ac21a06'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def policy(root):
    p=list((root/'plugins/PNX-Terra/journal').glob('*.wal.generation-policy'))
    assert len(p)==1 and p[0].is_file() and not p[0].is_symlink(),p
    return sha(p[0])
def require_cgroup(cg):
    assert cg.is_dir() and re.fullmatch(r'pnx-stage685-[A-Za-z0-9_-]+',cg.name) and cg.parent==Path('/sys/fs/cgroup')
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
    assert template.is_dir() and not root.exists() and root.parent.name=='cloud-stage685'
    assert sha(template/'powernukkitx.jar')==CORE and sha(template/'plugins/PNX-Terra-1.0.0.jar')==OLD and sha(template/ADDON_PATH)==ADDON_OLD and sha(addon)==ADDON and sha(adapter)==ADAPTER
    shutil.copytree(template,root)
    assert root.resolve()==root and all(not p.is_symlink() for p in root.rglob('*'))
    assert not (root/'engine').exists() and not (root/'worlds/world/db').exists() and not (root/'plugins/PNX-Terra/journal').exists()
    shutil.copyfile(addon,root/ADDON_PATH)
    shutil.copyfile(adapter,root/'plugins/PNX-Terra-1.0.0.jar')
    shutil.copyfile(plugin,root/'plugins/Stage685OwnerBench.jar')
    for name in ('PNXRTP','R16StructureRegistry','NexuzBench','Stage685OwnerBench'):
        (root/'plugins'/name).mkdir(exist_ok=True)
    # The existing archived inputs were verified in the job. Admit exactly the
    # exact one-addon and one-certificate replacement, and retain every other manifest line/hash.
    exact_replace(root/'ENGINE_SHA256SUMS',ADDON_OLD+'  '+ADDON_PATH,ADDON+'  '+ADDON_PATH)
    exact_replace(root/'ENGINE_SHA256SUMS',OLD+'  plugins/PNX-Terra-1.0.0.jar',ADAPTER+'  plugins/PNX-Terra-1.0.0.jar')
    subprocess.run(['sha256sum','-c','ENGINE_SHA256SUMS','--quiet'],cwd=root,check=True)
    assert 'server-ip=127.0.0.1' in (root/'server.properties').read_text() and 'ip: 127.0.0.1' in (root/'pnx.yml').read_text()
    (root/'.pnxterra-stage695-cloud-test').write_text('PNXRTP-STAGE695-CLOUD-TEST-v1\n'+str(root)+'\n')
    assert not (root/'start.sh').exists()
    cfg=root/'worlds/world/config.json';j=json.loads(cfg.read_text())
    assert set(j['generators'])=={'0','1','2'}
    assert j['generators']['0']['preset']['generation-policy']=='immutable-base-v1'
    for g in j['generators'].values():g['seed']=seed
    cfg.write_text(json.dumps(j,indent=2)+'\n')
    (root/'.stage685-cloud-only').write_text('stage685-cloud-owner-v1\n'+str(root)+'\n')
    (root/'.stage724-cloud-only').write_text('stage724-local-center-v1\n'+str(root)+'\n')
    (root/'engine').mkdir(mode=0o700);shutil.copyfile(root/'powernukkitx.jar',root/'engine/powernukkitx.jar')
    assert sha(root/'engine/powernukkitx.jar')==CORE
    cmd=[java,'-Xmx384m','-XX:ActiveProcessorCount=2','-cp',str(root/'engine/powernukkitx.jar')+':'+str(root/'plugins/PNX-Terra-1.0.0.jar'),
         'org.powernukkitx.terra.crosschunk.identity.PrepareNewImmutableWorld','new-world-immutable-base-v1',str(root),str(seed)]
    log=evidence/'policy-prepare.log'
    with log.open('wb') as f:
        subprocess.run(run_args(cg,cpus,cmd),cwd=root,stdout=f,stderr=subprocess.STDOUT,env=environment(),check=True,timeout=180)
    assert 'IMMUTABLE_BASE_V1_NEW_WORLD_PREPARED' in log.read_text()
    assert 'pack=08801fd46d99a554dcaa07d09dfb874010b915490cbb566f66963675be84d6ed addons=d891f7cfab51febc3d45531dd4f5884f5d6293c94d30663a3378c747a01be04b config=c0e458789be1b2ce7a960e82b7936b18cd19bda503068a18831df118cd8044d0' in log.read_text(),'exact receipt input tree differs'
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
            if 'P121_STAGE685 ARMED ' in s:self.armed=True
            if 'P121_STAGE685 DONE ' in s:self.done=True
            if 'P121_STAGE685 ERROR ' in s or 'Permanent chunk generation failure' in s or 'generation halted' in s.lower() or 'Durable target persistence failed' in s:
                self.error=s[-1200:]
            if any(k in s for k in ('P121_STAGE685 GEN_BEGIN ','P121_STAGE685 GEN_DONE ','P121_STAGE685 JOURNAL ','P121_STAGE685 DONE ','P121_STAGE685 ERROR ')):
                print(s[s.index('P121_STAGE685 '):],flush=True)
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
def phase(root,phase_name,arm,seed,java,cg,cpus,evidence):
    (root/'.stage685-start').unlink(missing_ok=True)
    assert sha(root/'engine/powernukkitx.jar')==CORE and sha(root/'plugins/PNX-Terra-1.0.0.jar')==ADAPTER and sha(root/ADDON_PATH)==ADDON
    flag='true' if arm in ('on','shadow') else 'false'
    shadow='true' if arm=='shadow' else 'false'
    cmd=[java,'-Xms512m','-Xmx2560m','-XX:+UseG1GC','-XX:ActiveProcessorCount=3','-Djava.awt.headless=true',
         '-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.nexuz.measure=true','-Dpnxterra.stable.hotPair=true','-Dpnxterra.stable.hotPairTrace=true',
         '-Dpnxterra.nearHoleFocus=true','-Dpnxterra.nexuz.fullInline=true','-Dpnxterra.nexuz.entityTrace=true',
         '-Dpnxterra.stage685.cloudOnly=true','-Dpnxterra.stage685.phase='+phase_name,'-Dpnxterra.stage685.seed='+str(seed),
         '-Dpnxterra.stage724.cloudOnly=true','-Dpnxterra.stage724.seed='+str(seed),'-Dpnxterra.stage724.centerReuse='+flag,'-Dpnxterra.stage724.centerShadow='+shadow,'-Dpnxterra.detachedRleCache=true','-Dpnxterra.detachedRleCache.shadow=false','-Dpnxterra.readback.stage689.headerReuse=true','-Dpnxterra.stage696.closeScheduled=true','-jar',str(root/'engine/powernukkitx.jar')]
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
            (root/'.stage685-start').write_text('stage685-start '+phase_name+'\n')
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
    return status
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--template',type=Path,required=True);p.add_argument('--addon',type=Path,required=True);p.add_argument('--adapter',type=Path,required=True)
    p.add_argument('--plugin',type=Path,required=True);p.add_argument('--seed',type=int,choices=(999,20261228),required=True)
    p.add_argument('--arm',choices=('off','on','shadow'),required=True);p.add_argument('--cgroup',type=Path,required=True)
    p.add_argument('--evidence',type=Path,required=True)
    a=p.parse_args()
    evidence=a.evidence.resolve();evidence.mkdir(parents=True,exist_ok=False)
    root=Path('cloud-stage685').resolve()/('paired-'+a.arm)
    cpus=sorted(os.sched_getaffinity(0))[:3];assert len(cpus)==3,cpus
    java=Path(os.environ['JAVA_HOME'])/'bin/java'
    result={'scope':'cloud-only native headless explicit COMPLETE plus real owner read workload; Stage724b exact local center read comparison; no movement or Nexuz',
            'seed':a.seed,'arm':a.arm,'cgroup':require_cgroup(a.cgroup),'cpuAffinity':cpus,'core':CORE,'adapter':ADAPTER,'addon':ADDON,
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
        print('P121_STAGE685_DRIVER',json.dumps(result,sort_keys=True),flush=True)
    return 1 if result['failed'] or len(result['phases'])!=2 else 0
if __name__=='__main__':sys.exit(main())
