#!/usr/bin/env python3
"""Actual native cold read-only proof; normal source is a negative, true flat test fixtures also generated."""
import hashlib,json,pathlib,runpy,subprocess,sys
HERE=pathlib.Path(__file__).resolve().parent
def main():
    core,jdk,normal_pending,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:5])
    h=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'));make,run=h['make'],h['run']
    assert not out.exists();out.mkdir();cl=out/'classes';cl.mkdir()
    src=HERE.parent/'source/org/powernukkitx/terra/crosschunk'
    paths=['physics/ColdPendingNativePreflight.java','physics/NativeFrozenTickCheckpoint.java','physics/InitialPhysicsGroupReceipt.java','physics/InitialPhysicsOwnerClosure.java','journal/ChunkPos.java','journal/PhysicsIntent.java','journal/pnx/PnxBlockStateCodec.java']
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',str(core),'-d',str(cl),*(str(src/p) for p in paths),str(HERE/'NativeFencedInitialPhysicsGroupProbe.java'),str(HERE/'NativeColdPendingAdmissionProbe.java')],check=True)
    def plugin(name):
        (cl/'plugin.yml').write_text(f'name: {name}\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.{name}\napi: 3.0.0\nload: POSTWORLD\n')
        jar=out/(name+'.jar');subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True);return jar
    def source_hashes(root):
        return {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (root/'worlds').rglob('*') if p.is_file()}
    normal_before=source_hashes(normal_pending)
    probe=plugin('NativeColdPendingAdmissionProbe')
    dest=out/'normal-pending-refused';make(dest,probe,normal_pending);run(dest,core,jdk/'bin/java','cold-normal-ticks','COLD_PENDING_NORMAL_TICKS_REFUSED',True)
    seeder=plugin('NativeFencedInitialPhysicsGroupProbe')
    def fresh_flat(path,mode,marker):
        make(path,seeder)
        config=path/'worlds/world/config.json';j=json.loads(config.read_text());assert j['generators']['0']['name']=='normal';j['generators']['0']['name']='flat';config.write_text(json.dumps(j))
        with (path/'pnx.yml').open('a') as f:f.write('gameplay-settings:\n  enableEntitySpawning: false\n  enableBlockRandomTicking: false\n')
        run(path,core,jdk/'bin/java',mode,marker,True)
    pending=out/'flat-pending-killed';fresh_flat(pending,'group-fenced-pending','GROUP_FENCED_PENDING_DURABLE')
    running=out/'flat-running-killed';fresh_flat(running,'group-mid-effect','GROUP_FENCED_MID_EFFECT_NATIVE_ACTIVE')
    pending_before=source_hashes(pending);running_before=source_hashes(running)
    for mode,source,marker in [('cold-pending',pending,'COLD_PENDING_PREFLIGHT_PASS'),('cold-running',running,'COLD_PENDING_RUNNING_REFUSED'),('cold-generation-queue',pending,'COLD_PENDING_GENERATION_QUEUE_REFUSED'),('cold-live-limbo',pending,'COLD_PENDING_LIVE_LIMBO_REFUSED')]:
        dest=out/mode;make(dest,probe,source);run(dest,core,jdk/'bin/java',mode,marker,True)
    assert source_hashes(normal_pending)==normal_before and source_hashes(pending)==pending_before and source_hashes(running)==running_before
    print("COLD_PENDING_SOURCE_TREES_UNCHANGED")
if __name__=='__main__':main()
