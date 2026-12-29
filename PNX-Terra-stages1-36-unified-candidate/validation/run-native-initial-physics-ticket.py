#!/usr/bin/env python3
"""Actual isolated normal-world receipt boundary witness, not production mode.
The controller kills only its verified direct JVM child in a new marked fixture.
Never imports or modifies a user world. Test both unstarted and uncertain phases.
"""
import argparse, hashlib, os, pathlib, shutil, socket, subprocess, time

HERE=pathlib.Path(__file__).resolve().parent
SOURCE=HERE.parent/'source/org/powernukkitx/terra/crosschunk'
CONFIG=HERE.parents[1]/'verification/core-textures/chunk-probe/normal-world-config.json'
TRACE_CORE='4608c8f474ba4c3e17fac610d5701ca6f03be3dbb6aa7b2e13a0c33c1bbe155d'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def marker(w):return 'ticket-fixture-v1\n'+str(w.resolve())+'\n'
def make(w,jar,source=None):
    w.mkdir();(w/'plugins').mkdir();shutil.copy2(jar,w/'plugins/NativeInitialPhysicsTicketProbe.jar')
    if source is None:
        (w/'worlds/world').mkdir(parents=True);shutil.copy2(CONFIG,w/'worlds/world/config.json')
    else:
        assert (source/'.pnxterra-ticket-fixture').read_text()==marker(source)
        shutil.copytree(source/'worlds',w/'worlds')
    (w/'.pnxterra-ticket-fixture').write_text(marker(w))
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
        sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    (w/'pnx.yml').write_text(f'settings:\n  ip: 127.0.0.1\n  port: {port}\n  defaultLevelName: world\n  language: eng\n  allowList: true\n  xboxAuth: true\n  maxPlayers: 2\n')
def run(w,core,java,mode,expected,kill=False):
    log=w/f'{mode}.log'
    with log.open('xb') as f:
        proc=subprocess.Popen([str(java),'-XX:ActiveProcessorCount=2','-Xms512m','-Xmx2560m',
            '-Dpnxterra.testOnly.traceNativeGravel=true',f'-Dpnxterra.ticket.mode={mode}',
            '-jar',str(core),'--disable-ansi'],cwd=w,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
        try:
            start=time.monotonic()
            while time.monotonic()-start<180:
                t=log.read_text(errors='replace')
                if 'PHYSICS_PROBE_FAILURE' in t:raise RuntimeError('native probe failure')
                if expected in t:break
                if proc.poll() is not None:raise RuntimeError(f'unexpected child exit {proc.returncode}')
                time.sleep(.25)
            else:raise RuntimeError('native ticket timeout')
            if kill:
                status=pathlib.Path(f'/proc/{proc.pid}/status').read_text()
                assert int(next(l.split()[1] for l in status.splitlines() if l.startswith('PPid:')))==os.getpid()
                assert pathlib.Path(f'/proc/{proc.pid}/cwd').resolve()==w.resolve()
                cmdline=pathlib.Path(f'/proc/{proc.pid}/cmdline').read_bytes().split(b'\0')
                assert str(core).encode() in cmdline and f'-Dpnxterra.ticket.mode={mode}'.encode() in cmdline
                assert (w/'.pnxterra-ticket-fixture').read_text()==marker(w)
                if mode in ('mid-effect','mid-effect-owned'):
                    assert 'NATIVE_GRAVEL_SOURCE' in t and 'TICKET_SETTLED_DURABLE' not in t
                else:
                    assert 'NATIVE_GRAVEL_SOURCE' not in t and 'NATIVE_GRAVEL_LANDING' not in t
                proc.kill();assert proc.wait(timeout=20)==-9
            else:
                proc.stdin.write(b'stop\n');proc.stdin.flush();assert proc.wait(timeout=45)==0
            elapsed=time.monotonic()-start
        finally:
            if proc.poll() is None:
                proc.terminate();proc.wait(timeout=30)
    text=log.read_text(errors='replace');assert expected in text and 'PHYSICS_PROBE_FAILURE' not in text
    sources=text.count('NATIVE_GRAVEL_SOURCE ');landings=text.count('NATIVE_GRAVEL_LANDING ')
    if mode in ('resume','resume-owned'):assert sources==landings==10,(sources,landings)
    elif mode in ('mid-effect','mid-effect-owned'):assert sources>landings and sources<=10,(sources,landings)
    else:assert sources==landings==0,(mode,sources,landings)
    report=f'{mode} child_exit={137 if kill else 0} seconds={elapsed:.2f} sources={sources} landings={landings}\n'
    (w/f'{mode}-result.txt').write_text(report)
    print(report.strip(),flush=True)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('core','jdk','output'):p.add_argument(n,type=pathlib.Path)
    a=p.parse_args();core,jdk,out=(getattr(a,n).resolve() for n in ('core','jdk','output'))
    assert sha(core)==TRACE_CORE and not out.exists()
    out.mkdir();cl=out/'classes';cl.mkdir()
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',str(core),'-d',str(cl),
        *(str(SOURCE/n) for n in ('physics/InitialPhysicsTicket.java','journal/ChunkPos.java','journal/PhysicsIntent.java','journal/pnx/PnxBlockStateCodec.java')),
        str(HERE/'NativeInitialPhysicsTicketProbe.java')],check=True)
    (cl/'plugin.yml').write_text('name: NativeInitialPhysicsTicketProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativeInitialPhysicsTicketProbe\napi: 3.0.0\nload: POSTWORLD\n')
    jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True)
    java=jdk/'bin/java'
    stopped=out/'pending-killed';make(stopped,jar);run(stopped,core,java,'pending','TICKET_PENDING_DURABLE',kill=True)
    original={x.relative_to(stopped):sha(x) for x in (stopped/'worlds').rglob('*') if x.is_file()}
    resumed=out/'resumed';make(resumed,jar,stopped);run(resumed,core,java,'resume','TICKET_SETTLED_DURABLE')
    cold=out/'settled-cold';make(cold,jar,resumed);run(cold,core,java,'inspect','TICKET_SETTLED_COLD_PASS')
    running=out/'running-killed';make(running,jar,stopped);run(running,core,java,'running-only','TICKET_RUNNING_DURABLE',kill=True)
    uncertain=out/'uncertain-cold';make(uncertain,jar,running);run(uncertain,core,java,'uncertain','TICKET_RUNNING_RECOVERY_REFUSED')
    mid=out/'mid-effect-killed';make(mid,jar,stopped);run(mid,core,java,'mid-effect','TICKET_MID_EFFECT_NATIVE_ACTIVE',kill=True)
    midcold=out/'mid-effect-cold';make(midcold,jar,mid);run(midcold,core,java,'uncertain','TICKET_RUNNING_RECOVERY_REFUSED')
    assert all(sha(stopped/p)==s for p,s in original.items()),'stopped source modified'
    print('NATIVE_INITIAL_PHYSICS_TICKET_SCOPE_PASS isolated one-chunk native gravel pool; RUNNING intentionally refuses')
if __name__=='__main__':main()
