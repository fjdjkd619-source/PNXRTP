#!/usr/bin/env python3
"""Disposable, local-only normal world test; never a player world."""
import argparse, pathlib, shutil, socket, subprocess, time

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('core','probe','jdk','output'): p.add_argument(n,type=pathlib.Path)
    a=p.parse_args(); core,probe,jdk,w=(getattr(a,n).resolve() for n in ('core','probe','jdk','output'))
    w.mkdir(); (w/'plugins').mkdir(); shutil.copy2(probe,w/'plugins'/'CoreChunkProbe.jar')
    (w/'worlds/world').mkdir(parents=True)
    shutil.copy2(pathlib.Path(__file__).with_name('normal-world-config.json'),w/'worlds/world/config.json')
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
        sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    (w/'pnx.yml').write_text(f'settings:\n  ip: 127.0.0.1\n  port: {port}\n  defaultLevelName: world\n  language: eng\n  allowList: true\n  xboxAuth: true\n  maxPlayers: 2\n')
    for phase,end in [('fresh','CORE_PROBE_PASS GENERATED'),('restart','CORE_PROBE_RESUMED')]:
        log=w/f'{phase}.log'
        with log.open('wb') as out:
            proc=subprocess.Popen([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=3','-Xms512m','-Xmx2560m','-jar',str(core),'--disable-ansi'],cwd=w,stdin=subprocess.PIPE,stdout=out,stderr=subprocess.STDOUT)
            try:
                for _ in range(150):
                    t=log.read_text(errors='replace')
                    if end in t or 'CORE_PROBE_FAILURE' in t or proc.poll() is not None:break
                    time.sleep(1)
                else: raise RuntimeError(f'{phase} timeout; see {log}')
                assert end in t and 'CORE_PROBE_FAILURE' not in t, f'{phase} failed; see {log}'
                proc.stdin.write(b'stop\n');proc.stdin.flush()
                assert proc.wait(timeout=45)==0, f'{phase} shutdown failed; see {log}'
            finally:
                if proc.poll() is None:proc.terminate();proc.wait(timeout=15)
    base=list(w.glob('chunk-fingerprints-*.bin'));assert len(base)==5
    for p in base:
        suffix=p.name.removeprefix('chunk-fingerprints-'); data=p.read_bytes()
        assert len(data)==786432 and data==(w/('cold-'+suffix)).read_bytes()==(w/('resumed-'+suffix)).read_bytes()
    print('NORMAL_DIFF_PASS: 5/5 fresh, cold and resumed; 983040 cells identical')
if __name__=='__main__':main()
