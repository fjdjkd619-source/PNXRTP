#!/usr/bin/env python3
"""Real fresh PNX native actor write/cold restart from exact compiled Prism Colossus WAL."""
import hashlib,json,pathlib,subprocess,shutil,sys,time,socket
HERE=pathlib.Path(__file__).resolve().parent
REPO=HERE.parents[1]
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    core,adapter,jdk,pack,wal,out=map(lambda x:pathlib.Path(x).resolve(),sys.argv[1:])
    assert sha(core)=='5132d5dc0943216fc94325b3bf84b8c61657c85465b520c5a6987af2e92ddf45'
    assert sha(adapter)=='7c7651344e64a5a596a1f09430caf6df57923ddb68a57f6048924c354ddac5f1'
    assert not out.exists() and not out.is_relative_to(pack) and not pack.is_relative_to(out)
    out.mkdir();cl=out/'classes';cl.mkdir()
    (out/'plugins/PNX-Terra/packs').mkdir(parents=True);(out/'worlds/world').mkdir(parents=True);(out/'fixture').mkdir()
    shutil.copytree(pack,out/'plugins/PNX-Terra/packs/OVERWORLD')
    shutil.copy2(adapter,out/'plugins/PNX-Terra-1.0.0.jar')
    shutil.copy2(REPO/'PNX-Terra-stages1-36-unified-candidate/source/resources/terra_default_config.yml',out/'plugins/PNX-Terra/config.yml')
    shutil.copy2(wal,out/'fixture/actors.wal');expected=sha(wal)
    s=json.loads((REPO/'verification/core-textures/chunk-probe/normal-world-config.json').read_text())
    s['generators']['0']['name']='flat';s['generators']['0']['preset']={}
    (out/'worlds/world/config.json').write_text(json.dumps(s,indent=2))
    (out/'.pnxterra-boreal-fixture').write_text('boreal-actor-fixture-v1\n'+str(out)+'\n')
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
        sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    (out/'pnx.yml').write_text(f'settings:\n  ip: 127.0.0.1\n  port: {port}\n  defaultLevelName: world\n  language: eng\n  allowList: true\n  xboxAuth: true\n  maxPlayers: 2\n')
    subprocess.run([str(jdk/'bin/javac'),'-J-XX:ActiveProcessorCount=2','--release','21','-proc:none','-cp',f'{core}:{adapter}','-d',str(cl),str(HERE/'FlagshipNativeLootProbe.java')],check=True)
    (cl/'plugin.yml').write_text('name: RiftNativeLootProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.FlagshipNativeLootProbe\napi: 3.0.0\nload: POSTWORLD\ndepend: [PNX-Terra]\n')
    subprocess.run([str(jdk/'bin/jar'),'cf',str(out/'plugins/RiftNativeLootProbe.jar'),'-C',str(cl),'.'],check=True)
    for mode in ('write','restart'):
        log=out/(mode+'.log')
        with log.open('xb') as f:
            p=subprocess.Popen([str(jdk/'bin/java'),'-ea','-XX:ActiveProcessorCount=2','-Xms256m','-Xmx3g','-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true','-Drift.loot.colossus=true','-Drift.loot.spawners=2','-Drift.loot.wal.sha256='+expected,'-Drift.loot.write='+str(mode=='write').lower(),'-jar',str(core),'--disable-ansi'],cwd=out,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
            try:
                st=time.monotonic();marker='RIFT_NATIVE_LOOT_'+mode.upper()+'_PASS'
                while time.monotonic()-st<150:
                    raw=log.read_text(errors='replace')
                    if 'RIFT_LOOT_FAILURE' in raw:raise RuntimeError('Prism Colossus native actor failure '+str(log))
                    if marker in raw:break
                    if p.poll() is not None:raise RuntimeError('unexpected process exit')
                    time.sleep(.5)
                else:raise RuntimeError('Prism Colossus native actor timeout')
                p.stdin.write(b'stop\n');p.stdin.flush();assert p.wait(timeout=45)==0
                print(next(l for l in raw.splitlines() if marker in l),flush=True)
            finally:
                if p.poll() is None:p.terminate();p.wait(timeout=30)
    assert sha(out/'fixture/actors.wal')==expected
    print('PRISM_COLOSSUS_ACTOR_NATIVE_PASS exact WAL '+expected+'; no natural scheduling or player encounter')
if __name__=='__main__':main()
