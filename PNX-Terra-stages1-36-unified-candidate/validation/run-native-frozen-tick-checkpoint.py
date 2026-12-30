#!/usr/bin/env python3
"""Actual NORMAL terrain held queue, independent warm receipt, exact cold hydration."""
import hashlib,pathlib,runpy,shutil,subprocess,sys
HERE=pathlib.Path(__file__).resolve().parent
def sha_tree(source):
    return {p.relative_to(source):hashlib.sha256(p.read_bytes()).hexdigest() for p in (source/'worlds').rglob('*') if p.is_file()}
def main():
    core,adapter,jdk,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:5])
    assert not out.exists();out.mkdir();cl=out/'classes';cl.mkdir()
    h=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'));make,run=h['make'],h['run']
    src=HERE.parent/'source/org/powernukkitx/terra/crosschunk/physics'
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',f'{core}:{adapter}',
        '-d',str(cl),*[str(src/f'{n}.java') for n in ('NativeFrozenTickCheckpoint','InitialPhysicsGroupReceipt','ColdPendingNativePreflight','InitialPhysicsOwnerClosure')],str(HERE/'NativeFencedInitialPhysicsGroupProbe.java'),str(HERE/'NativeFrozenTickCheckpointProbe.java')],check=True)
    # Include the exact used adapter classes in this isolated test plugin only.
    import zipfile
    with zipfile.ZipFile(adapter) as z:
        names=[n for n in z.namelist() if n.endswith('.class') and (n.startswith('org/powernukkitx/terra/crosschunk/journal/ChunkPos') or n.startswith('org/powernukkitx/terra/crosschunk/journal/pnx/PnxBlockStateCodec') or n.startswith('org/powernukkitx/terra/crosschunk/journal/PhysicsIntent') or n.startswith('org/powernukkitx/terra/crosschunk/physics/InitialPhysicsOwnerClosure'))]
        for n in names:
            d=cl/n;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(z.read(n))
    (cl/'plugin.yml').write_text('name: NativeFrozenTickCheckpointProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativeFrozenTickCheckpointProbe\napi: 3.0.0\nload: POSTWORLD\n')
    jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True)
    seed=out/'seed';make(seed,jar)
    with (seed/'pnx.yml').open('a') as f:f.write('gameplay-settings:\n  enableEntitySpawning: false\n  enableBlockRandomTicking: false\n')
    run(seed,core,jdk/'bin/java','frozen-seed','FROZEN_TICK_SEED',True)
    baseline=sha_tree(seed);cold=out/'cold';make(cold,jar,seed)
    shutil.copy2(seed/'independent-ticks.tsv',cold/'independent-ticks.tsv')
    shutil.copy2(seed/'independent-group.txt',cold/'independent-group.txt')
    run(cold,core,jdk/'bin/java','frozen-cold','FROZEN_TICK_COLD_PASS',True)
    assert sha_tree(seed)==baseline
if __name__=='__main__':main()
