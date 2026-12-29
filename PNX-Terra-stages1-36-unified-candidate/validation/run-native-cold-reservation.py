#!/usr/bin/env python3
"""Actual marked cold group owner reservation red and green, no replay or publication."""
import hashlib,pathlib,runpy,subprocess,sys
HERE=pathlib.Path(__file__).resolve().parent
def main():
    old,core,jdk,pending,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:6])
    assert not out.exists();out.mkdir();cl=out/'classes';cl.mkdir()
    h=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'));make,run=h['make'],h['run']
    src=HERE.parent/'source/org/powernukkitx/terra/crosschunk'
    paths=['physics/ColdPendingNativePreflight.java','physics/NativeFrozenTickCheckpoint.java','physics/InitialPhysicsGroupReceipt.java','physics/InitialPhysicsOwnerClosure.java','journal/ChunkPos.java','journal/PhysicsIntent.java','journal/pnx/PnxBlockStateCodec.java']
    common=[str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none']
    subprocess.run([*common,'-cp',str(core),'-d',str(cl),*(str(src/p) for p in paths),str(HERE/'NativeFencedInitialPhysicsGroupProbe.java'),str(HERE/'NativeColdPendingAdmissionProbe.java')],check=True)
    (cl/'plugin.yml').write_text('name: NativeColdPendingAdmissionProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativeColdPendingAdmissionProbe\napi: 3.0.0\nload: POSTWORLD\n')
    jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True)
    original={p.relative_to(pending):hashlib.sha256(p.read_bytes()).hexdigest() for p in (pending/'worlds').rglob('*') if p.is_file()}
    # Old server uses only the prior observation path; new API not invoked.
    dest=out/'red';make(dest,jar,pending);run(dest,old,jdk/'bin/java','cold-eviction-red','COLD_RESERVATION_RED',True)
    dest=out/'green';make(dest,jar,pending);run(dest,core,jdk/'bin/java','cold-reservation-green','COLD_RESERVATION_GREEN',True)
    assert original=={p.relative_to(pending):hashlib.sha256(p.read_bytes()).hexdigest() for p in (pending/'worlds').rglob('*') if p.is_file()}
    print('COLD_RESERVATION_SOURCE_UNCHANGED')
if __name__=='__main__':main()
