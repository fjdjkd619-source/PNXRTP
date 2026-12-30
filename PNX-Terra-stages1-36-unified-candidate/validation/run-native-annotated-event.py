#!/usr/bin/env python3
"""Actual PNX plugin registration with Java25 module closed; compare exact old/new Core
and actual annotated cold settled ChunkLoadEvent listener."""
import hashlib,pathlib,runpy,subprocess,sys
HERE=pathlib.Path(__file__).resolve().parent
def sha_tree(source):
    return {p.relative_to(source):hashlib.sha256(p.read_bytes()).hexdigest() for p in (source/'worlds').rglob('*') if p.is_file()}
def main():
    old,core,jdk,settled,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:6])
    assert not out.exists();out.mkdir();cl=out/'classes';cl.mkdir()
    h=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'));make,run=h['make'],h['run']
    common=[str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',str(core)]
    subprocess.run([*common,'-d',str(cl),str(HERE/'NativeAnnotatedEventProbe.java')],check=True)
    (cl/'plugin.yml').write_text('name: NativeAnnotatedEventProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativeAnnotatedEventProbe\napi: 3.0.0\nload: POSTWORLD\n')
    jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True)
    for name,c in [('red',old),('green',core)]:
        w=out/name;make(w,jar);run(w,c,jdk/'bin/java','event-module-'+name,'EVENT_MODULE_'+name.upper(),False)
    cl=out/'cold-classes';cl.mkdir();src=HERE.parent/'source/org/powernukkitx/terra/crosschunk'
    paths=['physics/ColdPendingNativePreflight.java','physics/NativeFrozenTickCheckpoint.java','physics/InitialPhysicsGroupReceipt.java','physics/InitialPhysicsOwnerClosure.java','journal/ChunkPos.java','journal/PhysicsIntent.java','journal/pnx/PnxBlockStateCodec.java']
    subprocess.run([*common,'-d',str(cl),*(str(src/p) for p in paths),str(HERE/'NativeFencedInitialPhysicsGroupProbe.java'),str(HERE/'NativeColdPendingAdmissionProbe.java')],check=True)
    (cl/'plugin.yml').write_text('name: NativeColdPendingAdmissionProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativeColdPendingAdmissionProbe\napi: 3.0.0\nload: POSTWORLD\n')
    jar=out/'cold-probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True)
    before=sha_tree(settled)
    w=out/'cold-settled-annotated';make(w,jar,settled)
    run(w,core,jdk/'bin/java','cold-private-settled-annotated','COLD_PRIVATE_ATOMIC_SETTLED_COLD_PASS',False)
    assert sha_tree(settled)==before
if __name__=='__main__':main()
