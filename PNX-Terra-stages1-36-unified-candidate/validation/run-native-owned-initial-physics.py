#!/usr/bin/env python3
"""Native future-boundary diagnostic exact trace+owned-queue Core; no production."""
import argparse,importlib.util,pathlib,subprocess
HERE=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('ticket_runner',HERE/'run-native-initial-physics-ticket.py')
runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
OWNED_SHA='fdebfed524d6e2eb32bb5f57b62d26460cacbd4e3b3202d0c236d7a8245afada'
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('core','jdk','output'):p.add_argument(n,type=pathlib.Path)
    a=p.parse_args();core,jdk,out=(getattr(a,n).resolve() for n in ('core','jdk','output'))
    assert runner.sha(core)==OWNED_SHA and not out.exists()
    out.mkdir();cl=out/'classes';cl.mkdir()
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',str(core),'-d',str(cl),
        *(str(runner.SOURCE/n) for n in ('physics/InitialPhysicsTicket.java','journal/ChunkPos.java','journal/PhysicsIntent.java','journal/pnx/PnxBlockStateCodec.java')),
        str(HERE/'NativeInitialPhysicsTicketProbe.java'),str(HERE/'NativeOwnedInitialPhysicsProbe.java')],check=True)
    (cl/'plugin.yml').write_text('name: NativeOwnedInitialPhysicsProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativeOwnedInitialPhysicsProbe\napi: 3.0.0\nload: POSTWORLD\n')
    jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True)
    java=jdk/'bin/java'
    stopped=out/'pending-queued-killed';runner.make(stopped,jar)
    runner.run(stopped,core,java,'pending-owned','TICKET_PENDING_QUEUED_DURABLE',kill=True)
    original={x.relative_to(stopped):runner.sha(x) for x in (stopped/'worlds').rglob('*') if x.is_file()}
    resumed=out/'resumed';runner.make(resumed,jar,stopped);runner.run(resumed,core,java,'resume-owned','TICKET_SETTLED_DURABLE')
    log=(resumed/'resume-owned.log').read_text(errors='replace')
    assert log.index('TICKET_OWNED_RUNNING_BEFORE_FIRST_EFFECT')<log.index('NATIVE_GRAVEL_SOURCE')<log.index('TICKET_OWNED_DIRECT_DRAIN')<log.index('TICKET_SETTLED_DURABLE')
    cold=out/'settled-cold';runner.make(cold,jar,resumed);runner.run(cold,core,java,'inspect','TICKET_SETTLED_COLD_PASS')
    scope=out/'scope-negative';runner.make(scope,jar,stopped);runner.run(scope,core,java,'scope-negative','TICKET_OWNED_SCOPE_REFUSED')
    failed=out/'before-negative';runner.make(failed,jar,stopped);runner.run(failed,core,java,'before-failure','TICKET_OWNED_BEFORE_FAILURE_REFUSED')
    cancel=out/'cancel-negative';runner.make(cancel,jar,stopped);runner.run(cancel,core,java,'cancel-queued','TICKET_OWNED_QUEUED_CANCELLED')
    mid=out/'mid-effect-killed';runner.make(mid,jar,stopped);runner.run(mid,core,java,'mid-effect-owned','TICKET_MID_EFFECT_NATIVE_ACTIVE',kill=True)
    uncertain=out/'mid-effect-cold';runner.make(uncertain,jar,mid);runner.run(uncertain,core,java,'uncertain','TICKET_RUNNING_RECOVERY_REFUSED')
    assert all(runner.sha(stopped/p)==s for p,s in original.items())
    print('OWNED_NORMAL_UPDATE_NATIVE_SCOPE_PASS queued-before-tick, exact retained subjects, failed durability and uncertain boundary; direct drain is not settlement')
if __name__=='__main__':main()
