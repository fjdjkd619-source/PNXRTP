#!/usr/bin/env python3
"""Actual marked native NORMAL terrain group with preexisting frozen ticks.

Private dry gravity pool is diagnostic; real native surrounding terrain and all
native pending tick queues are preserved. No production world or player.
"""
import hashlib,pathlib,runpy,shutil,subprocess,sys
HERE=pathlib.Path(__file__).resolve().parent

def main():
    core,jdk,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:4])
    assert not out.exists();out.mkdir();cl=out/'classes';cl.mkdir()
    h=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'));make,run=h['make'],h['run']
    src=HERE.parent/'source/org/powernukkitx/terra/crosschunk'
    paths=['physics/ColdPendingNativePreflight.java','physics/NativeFrozenTickCheckpoint.java','physics/InitialPhysicsGroupReceipt.java','physics/InitialPhysicsOwnerClosure.java','journal/ChunkPos.java','journal/PhysicsIntent.java','journal/pnx/PnxBlockStateCodec.java']
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',str(core),'-d',str(cl),*(str(src/p) for p in paths),str(HERE/'NativeFencedInitialPhysicsGroupProbe.java'),str(HERE/'NativeFrozenTickCheckpointProbe.java'),str(HERE/'NativeColdPendingAdmissionProbe.java')],check=True)
    def plugin(name):
        (cl/'plugin.yml').write_text(f'name: {name}\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.{name}\napi: 3.0.0\nload: POSTWORLD\n')
        jar=out/(name+'.jar');subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True);return jar
    seed=out/'seed';make(seed,plugin('NativeFrozenTickCheckpointProbe'))
    with (seed/'pnx.yml').open('a') as f:f.write('gameplay-settings:\n  enableEntitySpawning: false\n  enableBlockRandomTicking: false\n')
    run(seed,core,jdk/'bin/java','frozen-group-seed','FROZEN_TICK_SEED',True)
    def hashes(root):return {p.relative_to(root):hashlib.sha256(p.read_bytes()).hexdigest() for p in (root/'worlds').rglob('*') if p.is_file()}
    baseline=hashes(seed);probe=plugin('NativeColdPendingAdmissionProbe')
    def copy(dst,source):
        make(dst,probe,source)
        for n in ('independent-group.txt','independent-ticks.tsv','independent-raw-ticks.tsv'):shutil.copy2(seed/n,dst/n)
        # Same diagnostic no naturally spawned actors/random execution while held.
        with (dst/'pnx.yml').open('a') as f:f.write('gameplay-settings:\n  enableEntitySpawning: false\n  enableBlockRandomTicking: false\n')
    mutation=out/'mutation';copy(mutation,seed)
    run(mutation,core,jdk/'bin/java','cold-lease-mutate-frozen','COLD_FROZEN_LEASE_MUTATION_REFUSED',True)
    active=out/'active-mutation';copy(active,seed)
    run(active,core,jdk/'bin/java','cold-lease-active-mutate-frozen','COLD_FROZEN_ACTIVE_MUTATION_REFUSED',True)
    settled=out/'settled';copy(settled,seed)
    run(settled,core,jdk/'bin/java','cold-private-settle-frozen','COLD_PRIVATE_ATOMIC_SETTLED_PASS',True)
    cold=out/'settled-cold';copy(cold,settled)
    run(cold,core,jdk/'bin/java','cold-private-settled-frozen','COLD_PRIVATE_ATOMIC_SETTLED_COLD_PASS',True)
    for mode,marker,coldmode,coldmarker in [
        ('cold-private-precommit','COLD_PRIVATE_ATOMIC_PRECOMMIT','cold-running','COLD_PENDING_RUNNING_REFUSED'),
        ('cold-private-postsync','COLD_PRIVATE_ATOMIC_POSTSYNC_PREPUBLIC','cold-private-settled','COLD_PRIVATE_ATOMIC_SETTLED_COLD_PASS')]:
        fault=out/mode;copy(fault,seed);run(fault,core,jdk/'bin/java',mode+'-frozen',marker,True)
        reopen=out/(mode+'-cold');copy(reopen,fault);run(reopen,core,jdk/'bin/java',coldmode+'-frozen',coldmarker,True)
    assert hashes(seed)==baseline;print('COLD_FROZEN_GROUP_SOURCE_UNCHANGED')
if __name__=='__main__':main()
