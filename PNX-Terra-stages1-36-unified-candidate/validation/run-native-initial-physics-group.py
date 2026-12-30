#!/usr/bin/env python3
"""Actual native 4-owner dry gravity checkpoint against the pre-hold Core.
This intentionally demonstrates the cold publication gap, not production acceptance.
"""
import pathlib,runpy,subprocess,sys
HERE=pathlib.Path(__file__).resolve().parent
CORE='fb31257c6754ce837e4f287517490376318cb6bf50102f403b35ce3eca568c6c'
def main():
    core,jdk,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:])
    helper=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'))
    make,run,sha=helper['make'],helper['run'],helper['sha']
    assert sha(core)==CORE and not out.exists()
    out.mkdir();cl=out/'classes';cl.mkdir()
    src=HERE.parent/'source/org/powernukkitx/terra/crosschunk'
    paths=['physics/InitialPhysicsGroupReceipt.java','physics/InitialPhysicsOwnerClosure.java',
        'journal/ChunkPos.java','journal/PhysicsIntent.java','journal/pnx/PnxBlockStateCodec.java']
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',str(core),'-d',str(cl),*(str(src/p) for p in paths),str(HERE/'NativeInitialPhysicsGroupProbe.java')],check=True)
    (cl/'plugin.yml').write_text('name: NativeInitialPhysicsGroupProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativeInitialPhysicsGroupProbe\napi: 3.0.0\nload: POSTWORLD\n')
    jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True)
    java=jdk/'bin/java'
    seed=out/'pending-killed';make(seed,jar);run(seed,core,java,'group-pending','GROUP_PHYSICS_PENDING_DURABLE',True)
    resume=out/'resumed';make(resume,jar,seed);run(resume,core,java,'group-resume','GROUP_PHYSICS_SETTLED_DURABLE')
    cold=out/'settled-cold';make(cold,jar,resume);run(cold,core,java,'group-inspect','GROUP_PHYSICS_SETTLED_COLD_PASS')
    running=out/'running-only-killed';make(running,jar,seed);run(running,core,java,'group-running-only','GROUP_PHYSICS_RUNNING_BEFORE_DISPATCH',True)
    cold=out/'running-cold';make(cold,jar,running);run(cold,core,java,'group-uncertain','GROUP_PHYSICS_RUNNING_COLD_BASELINE_REFUSED')
    mid=out/'mid-effect-killed';make(mid,jar,seed);run(mid,core,java,'group-mid-effect','GROUP_PHYSICS_MID_EFFECT_NATIVE_ACTIVE',True)
    cold=out/'mid-effect-cold';make(cold,jar,mid);run(cold,core,java,'group-uncertain','GROUP_PHYSICS_RUNNING_COLD_BASELINE_REFUSED')
    print('GROUP_PHYSICS_SCOPE_PASS native gravity and durable receipt; COLD PUBLICATION GAP OPEN')
if __name__=='__main__':main()
