#!/usr/bin/env python3
"""Build a test-only physics plugin and launch new loopback normal-world fixture."""
import argparse,pathlib,shutil,socket,subprocess,time

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('core','jdk','output'):p.add_argument(n,type=pathlib.Path)
    a=p.parse_args();core,jdk,w=(getattr(a,n).resolve() for n in ('core','jdk','output'))
    here=pathlib.Path(__file__).resolve().parent
    normal=here.parents[1]/'verification/core-textures/chunk-probe/normal-world-config.json'
    w.mkdir(); (w/'plugins').mkdir(); (w/'classes').mkdir()
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-proc:none','-cp',str(core),'-d',str(w/'classes'),str(here/'NativeGravelPhysicsProbe.java')],check=True)
    (w/'classes/plugin.yml').write_text('name: GravelPhysicsProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativeGravelPhysicsProbe\napi: 3.0.0\nload: POSTWORLD\n')
    subprocess.run([str(jdk/'bin/jar'),'cf',str(w/'plugins/GravelPhysicsProbe.jar'),'-C',str(w/'classes'),'.'],check=True)
    (w/'worlds/world').mkdir(parents=True);shutil.copy2(normal,w/'worlds/world/config.json')
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
        sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    (w/'pnx.yml').write_text(f'settings:\n  ip: 127.0.0.1\n  port: {port}\n  defaultLevelName: world\n  language: eng\n  allowList: true\n  xboxAuth: true\n  maxPlayers: 2\n')
    log=w/'server.log'
    with log.open('wb') as out:
        proc=subprocess.Popen([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=3','-Xms512m','-Xmx2560m','-jar',str(core),'--disable-ansi'],cwd=w,stdin=subprocess.PIPE,stdout=out,stderr=subprocess.STDOUT)
        try:
            for _ in range(150):
                t=log.read_text(errors='replace')
                if 'NATIVE_PHYSICS_PASS' in t or 'PHYSICS_PROBE_FAILURE' in t or proc.poll() is not None:break
                time.sleep(1)
            else:raise RuntimeError('timeout')
            ok='NATIVE_PHYSICS_PASS' in t and 'PHYSICS_PROBE_FAILURE' not in t
            proc.stdin.write(b'stop\n');proc.stdin.flush()
            assert proc.wait(timeout=45)==0
            print('\n'.join(l for l in t.splitlines() if 'NATIVE_PHYSICS_' in l or 'PHYSICS_PROBE_FAILURE' in l))
            assert ok
        finally:
            if proc.poll() is None:proc.terminate();proc.wait(timeout=15)
if __name__=='__main__': main()
