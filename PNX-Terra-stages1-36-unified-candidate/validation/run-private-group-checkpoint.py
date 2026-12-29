#!/usr/bin/env python3
"""Actual independent native 6-chunk private group crash fixture."""
import argparse,hashlib,os,pathlib,shutil,socket,subprocess,time
HERE=pathlib.Path(__file__).resolve().parent
CONFIG=HERE.parents[1]/'verification/core-textures/chunk-probe/normal-world-config.json'
CORE_SHA='15a0cbc9a96d65a95ca6f907a3db85e2f5c63cfc246392cda0a24ce8a004532b'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def mark(w):return 'private-group-fixture-v1\n'+str(w.resolve())+'\n'
def make(w,jar,source=None):
    w.mkdir();(w/'plugins').mkdir();shutil.copy2(jar,w/'plugins/NativePrivateGroupCheckpointProbe.jar')
    if source is None:
        (w/'worlds/world').mkdir(parents=True);shutil.copy2(CONFIG,w/'worlds/world/config.json')
    else:
        assert (source/'.pnxterra-private-group-fixture').read_text()==mark(source)
        shutil.copytree(source/'worlds',w/'worlds')
    (w/'.pnxterra-private-group-fixture').write_text(mark(w))
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
        sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    (w/'pnx.yml').write_text(f'settings:\n  ip: 127.0.0.1\n  port: {port}\n  defaultLevelName: world\n  language: eng\n  allowList: true\n  xboxAuth: true\n  maxPlayers: 2\n')
def run(w,core,java,mode,expected,kill=False):
    log=w/f'{mode}.log'
    with log.open('xb') as f:
        proc=subprocess.Popen([str(java),'-XX:ActiveProcessorCount=2','-Xms512m','-Xmx2560m',
            f'-Dpnxterra.privategroup.mode={mode}','-jar',str(core),'--disable-ansi'],
            cwd=w,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
        try:
            start=time.monotonic()
            while time.monotonic()-start<180:
                t=log.read_text(errors='replace')
                if 'PRIVATE_GROUP_PROBE_FAILURE' in t:raise RuntimeError('native probe failure; see '+str(log))
                if expected in t:break
                if proc.poll() is not None:raise RuntimeError(f'unexpected child exit {proc.returncode}')
                time.sleep(.25)
            else:raise RuntimeError('native group timeout')
            if kill:
                status=pathlib.Path(f'/proc/{proc.pid}/status').read_text()
                assert int(next(l.split()[1] for l in status.splitlines() if l.startswith('PPid:')))==os.getpid()
                assert pathlib.Path(f'/proc/{proc.pid}/cwd').resolve()==w.resolve()
                cmdline=pathlib.Path(f'/proc/{proc.pid}/cmdline').read_bytes().split(b'\0')
                assert str(core).encode() in cmdline and f'-Dpnxterra.privategroup.mode={mode}'.encode() in cmdline
                assert (w/'.pnxterra-private-group-fixture').read_text()==mark(w)
                proc.kill();assert proc.wait(timeout=20)==-9
            else:
                proc.stdin.write(b'stop\n');proc.stdin.flush();assert proc.wait(timeout=45)==0
            elapsed=time.monotonic()-start
        finally:
            if proc.poll() is None:proc.terminate();proc.wait(timeout=30)
    text=log.read_text(errors='replace');assert expected in text and 'PRIVATE_GROUP_PROBE_FAILURE' not in text
    report=f'{mode} child_exit={137 if kill else 0} seconds={elapsed:.2f}\n'
    (w/f'{mode}-result.txt').write_text(report);print(report.strip(),flush=True)
def offline(w,core,cl,java,phase):
    result=subprocess.run([str(java),'-XX:ActiveProcessorCount=1','-Xmx1000m','-cp',f'{cl}:{core}',
        'org.powernukkitx.terra.validation.InspectPrivateGroupCheckpoint',str(w/'worlds/world/db'),phase],
        check=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=60)
    (w/f'offline-{phase}.txt').write_text(result.stdout)
    assert 'PRIVATE_GROUP_RAW_OFFLINE_PASS' in result.stdout
    print(next(l for l in result.stdout.splitlines() if 'PRIVATE_GROUP_RAW_OFFLINE_PASS' in l),flush=True)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('core','jdk','output'):p.add_argument(n,type=pathlib.Path)
    a=p.parse_args();core,jdk,out=(getattr(a,n).resolve() for n in ('core','jdk','output'))
    assert sha(core)==CORE_SHA and not out.exists()
    out.mkdir();cl=out/'classes';cl.mkdir()
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',str(core),'-d',str(cl),
        str(HERE/'NativePrivateGroupCheckpointProbe.java'),str(HERE/'InspectPrivateGroupCheckpoint.java')],check=True)
    (cl/'plugin.yml').write_text('name: NativePrivateGroupCheckpointProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativePrivateGroupCheckpointProbe\napi: 3.0.0\nload: POSTWORLD\n')
    jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True)
    java=jdk/'bin/java'
    seed=out/'seed';make(seed,jar);run(seed,core,java,'seed','PRIVATE_GROUP_BASELINE_DURABLE')
    offline(seed,core,cl,java,'old')
    original={x.relative_to(seed):sha(x) for x in (seed/'worlds').rglob('*') if x.is_file()}
    pre=out/'precommit-killed';make(pre,jar,seed);run(pre,core,java,'precommit','PRIVATE_GROUP_PRECOMMIT_OLD_RAW_FENCED',kill=True)
    offline(pre,core,cl,java,'old')
    precold=out/'precommit-cold';make(precold,jar,pre);run(precold,core,java,'inspect-old','PRIVATE_GROUP_COLD_PASS phase=old')
    post=out/'postcommit-killed';make(post,jar,seed);run(post,core,java,'postcommit','PRIVATE_GROUP_POSTCOMMIT_NEW_RAW_FENCED',kill=True)
    offline(post,core,cl,java,'new')
    postcold=out/'postcommit-cold';make(postcold,jar,post);run(postcold,core,java,'inspect-new','PRIVATE_GROUP_COLD_PASS phase=new')
    neg=out/'negative-killed';make(neg,jar,seed);run(neg,core,java,'negative','PRIVATE_GROUP_NEGATIVE_REFUSED_THREE_OLD_RAW',kill=True)
    offline(neg,core,cl,java,'old')
    assert all(sha(seed/p)==s for p,s in original.items()),'stopped source modified'
    print('PRIVATE_GROUP_NATIVE_SCOPE_PASS six exact private chunks, actual cross-boundary atomic checkpoint and cold actor/storage readback; no production caller')
if __name__=='__main__':main()
