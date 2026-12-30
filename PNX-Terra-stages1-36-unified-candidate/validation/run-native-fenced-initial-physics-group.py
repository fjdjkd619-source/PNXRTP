#!/usr/bin/env python3
"""Real native 4-owner group protocol plus new durable hold. Disposable worlds."""
import pathlib,runpy,subprocess,sys
HERE=pathlib.Path(__file__).resolve().parent
def main():
    assert len(sys.argv) in (4,5)
    core,jdk,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:4])
    expected=sys.argv[4] if len(sys.argv)==5 else '3d0f64b689c315845e44fb9ca307f2e8dc527a476acf56a1f9964466c8ab39a4'
    helper=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'))
    make,run,sha=helper['make'],helper['run'],helper['sha']
    assert len(expected)==64 and all(c in '0123456789abcdef' for c in expected) and sha(core)==expected and not out.exists()
    out.mkdir();cl=out/'classes';cl.mkdir()
    src=HERE.parent/'source/org/powernukkitx/terra/crosschunk'
    paths=['physics/InitialPhysicsGroupReceipt.java','physics/InitialPhysicsOwnerClosure.java','journal/ChunkPos.java','journal/PhysicsIntent.java','journal/pnx/PnxBlockStateCodec.java']
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',str(core),'-d',str(cl),*(str(src/p) for p in paths),str(HERE/'NativeFencedInitialPhysicsGroupProbe.java')],check=True)
    (cl/'plugin.yml').write_text('name: NativeFencedInitialPhysicsGroupProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativeFencedInitialPhysicsGroupProbe\napi: 3.0.0\nload: POSTWORLD\n')
    jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True)
    java=jdk/'bin/java'
    seed=out/'pending-killed';make(seed,jar);run(seed,core,java,'group-fenced-pending','GROUP_FENCED_PENDING_DURABLE',True)
    cold=out/'pending-cold';make(cold,jar,seed);run(cold,core,java,'group-fenced-inspect-held','GROUP_FENCED_COLD_HELD phase=DISPATCH_NOT_STARTED')
    mid=out/'mid-effect-killed';make(mid,jar);run(mid,core,java,'group-mid-effect','GROUP_FENCED_MID_EFFECT_NATIVE_ACTIVE',True)
    cold=out/'mid-effect-cold';make(cold,jar,mid);run(cold,core,java,'group-fenced-inspect-held','GROUP_FENCED_COLD_HELD phase=EFFECT_RECOVERY_REQUIRED')
    settled=out/'settled-killed';make(settled,jar);run(settled,core,java,'group-fenced-continuous','GROUP_FENCED_SETTLED_DURABLE',True)
    cold=out/'settled-cold';make(cold,jar,settled);run(cold,core,java,'group-inspect','GROUP_FENCED_COLD_SETTLED')
    print('GROUP_FENCED_SCOPE_PASS actual group effects, atomic hold, cold visibility; no production caller')
if __name__=='__main__':main()
