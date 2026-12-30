#!/usr/bin/env python3
"""Real cold PENDING activation, durable RUNNING, actual vertical gravel effects, no hold release."""
import hashlib,pathlib,runpy,subprocess,sys
HERE=pathlib.Path(__file__).resolve().parent
def main():
    core,jdk,pending,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:5])
    assert not out.exists();out.mkdir();cl=out/'classes';cl.mkdir()
    h=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'));make,run=h['make'],h['run']
    src=HERE.parent/'source/org/powernukkitx/terra/crosschunk'
    paths=['physics/ColdPendingNativePreflight.java','physics/NativeFrozenTickCheckpoint.java','physics/InitialPhysicsGroupReceipt.java','physics/InitialPhysicsOwnerClosure.java','journal/ChunkPos.java','journal/PhysicsIntent.java','journal/pnx/PnxBlockStateCodec.java']
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',str(core),'-d',str(cl),*(str(src/p) for p in paths),str(HERE/'NativeFencedInitialPhysicsGroupProbe.java'),str(HERE/'NativeColdPendingAdmissionProbe.java')],check=True)
    (cl/'plugin.yml').write_text('name: NativeColdPendingAdmissionProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativeColdPendingAdmissionProbe\napi: 3.0.0\nload: POSTWORLD\n')
    jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True)
    original={p.relative_to(pending):hashlib.sha256(p.read_bytes()).hexdigest() for p in (pending/'worlds').rglob('*') if p.is_file()}
    actor_lane=len(sys.argv)==6 and sys.argv[5]=="--actor-cascade"
    resume="cold-private-actor-cascade" if actor_lane else "cold-private-resume"
    for mode,expect in [(resume,"COLD_PRIVATE_NATURAL_EFFECTS_PASS"),("cold-private-mid","COLD_PRIVATE_MID_NATIVE_EFFECT")]:
        dest=out/mode;make(dest,jar,pending);run(dest,core,jdk/'bin/java',mode,expect,True)
        cold=out/(mode+'-cold');make(cold,jar,dest);run(cold,core,jdk/'bin/java','cold-running','COLD_PENDING_RUNNING_REFUSED',True)
    if actor_lane:assert "COLD_PRIVATE_LATE_ACTOR_CASCADE_PASS" in (out/resume/(resume+".log")).read_text(errors="replace")
    assert original=={p.relative_to(pending):hashlib.sha256(p.read_bytes()).hexdigest() for p in (pending/'worlds').rglob('*') if p.is_file()}
    print('COLD_PRIVATE_RUNTIME_SOURCE_UNCHANGED')
if __name__=='__main__':main()
