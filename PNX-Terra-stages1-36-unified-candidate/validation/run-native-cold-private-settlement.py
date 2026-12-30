#!/usr/bin/env python3
"""Actual marked cold PENDING->RUNNING->atomic SETTLED->public ordinary init->cold restart."""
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
    if len(sys.argv)==6 and sys.argv[5]=="--postsync-red":
        dest=out/"postsync-red";make(dest,jar,pending);run(dest,core,jdk/'bin/java',"cold-private-postsync-red","COLD_PRIVATE_ATOMIC_POSTSYNC_RED",True)
        assert original=={p.relative_to(pending):hashlib.sha256(p.read_bytes()).hexdigest() for p in (pending/'worlds').rglob('*') if p.is_file()}
        return
    dest=out/'settled-killed';make(dest,jar,pending);run(dest,core,jdk/'bin/java','cold-private-settle','COLD_PRIVATE_ATOMIC_SETTLED_PASS',True)
    log=(dest/'cold-private-settle.log').read_text(errors='replace')
    assert all(t in log for t in ('COLD_PRIVATE_PREMATURE_SETTLEMENT_REFUSED','COLD_PRIVATE_WRONG_FINAL_TERRAIN_REFUSED','COLD_PRIVATE_LATE_ACTOR_CASCADE_PASS'))
    cold=out/'settled-cold';make(cold,jar,dest);run(cold,core,jdk/'bin/java','cold-private-settled','COLD_PRIVATE_ATOMIC_SETTLED_COLD_PASS')
    for mode,marker,coldmode,coldmarker,kill in [
            ("cold-private-precommit","COLD_PRIVATE_ATOMIC_PRECOMMIT","cold-running","COLD_PENDING_RUNNING_REFUSED",True),
            ("cold-private-postsync","COLD_PRIVATE_ATOMIC_POSTSYNC_PREPUBLIC","cold-private-settled","COLD_PRIVATE_ATOMIC_SETTLED_COLD_PASS",False)]:
        fault=out/mode;make(fault,jar,pending);run(fault,core,jdk/'bin/java',mode,marker,True)
        reopen=out/(mode+"-cold");make(reopen,jar,fault);run(reopen,core,jdk/'bin/java',coldmode,coldmarker,kill)
    assert original=={p.relative_to(pending):hashlib.sha256(p.read_bytes()).hexdigest() for p in (pending/'worlds').rglob('*') if p.is_file()}
    print('COLD_PRIVATE_SETTLEMENT_SOURCE_UNCHANGED')
if __name__=='__main__':main()
