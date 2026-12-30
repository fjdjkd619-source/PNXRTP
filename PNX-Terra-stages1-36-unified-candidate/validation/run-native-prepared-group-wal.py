#!/usr/bin/env python3
"""Fresh real native PNX owners and actual prepared WAL closure; v3 PENDING only."""
import hashlib,pathlib,runpy,shutil,subprocess,sys,zipfile
HERE=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    core,adapter,pack,jdk,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:6])
    assert not out.exists();out.mkdir();cl=out/'adapter-classes';cl.mkdir()
    src=HERE.parent/'source/org/powernukkitx/terra/crosschunk'
    cp=f'{core}:{adapter}'
    sources=['runtime/PnxGenerationJournalRuntime.java','finalize/ChunkFinalizationCoordinator.java','physics/InitialPhysicsGroupReceipt.java','physics/ColdPendingNativePreflight.java','physics/NativeFrozenTickCheckpoint.java','physics/WalBoundColdPendingPreflight.java']
    # Existing deprecated upstream ChunkState compatibility is the sole
    # excluded lint category; all other source warnings are errors.
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all,-removal','-Werror','-proc:none','-cp',cp,'-d',str(cl),*(str(src/p) for p in sources)],check=True)
    patched=out/'PNX-Terra-1.0.0.jar';changed={p.relative_to(cl).as_posix():p.read_bytes() for p in cl.rglob('*.class')}
    with zipfile.ZipFile(adapter) as a,zipfile.ZipFile(patched,'w') as b:
        for i in a.infolist():b.writestr(i,changed.get(i.filename,a.read(i.filename)))
        old=set(a.namelist())
        for n,data in changed.items():
            if n not in old:b.writestr(n,data,zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(adapter) as a,zipfile.ZipFile(patched) as b:
        assert b.testzip() is None
        old=set(a.namelist());new=set(b.namelist());assert old<=new and new-old<=changed.keys()
        diffs={n for n in old if a.read(n)!=b.read(n)}|new-old
        assert diffs<=changed.keys();print('NATIVE_ADAPTER_OVERLAY',sha(patched),len(diffs),flush=True)
    test=out/'classes';test.mkdir()
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',f'{core}:{patched}','-d',str(test),str(HERE/'NativePreparedGroupWalProbe.java')],check=True)
    (test/'plugin.yml').write_text('name: NativePreparedGroupWalProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativePreparedGroupWalProbe\napi: 3.0.0\nload: POSTWORLD\ndepend: [PNX-Terra]\n')
    jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(test),'.'],check=True)
    h=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'));make,run=h['make'],h['run']
    def prepare(w,source=None):
        make(w,jar,source);shutil.copy2(patched,w/'plugins/PNX-Terra-1.0.0.jar')
        target=w/'plugins/PNX-Terra/packs/OVERWORLD';target.parent.mkdir(parents=True)
        shutil.copytree(pack,target);shutil.copy2(HERE.parent/'source/resources/terra_default_config.yml',target.parent.parent/'config.yml')
        with (w/'pnx.yml').open('a') as f:f.write('gameplay-settings:\n  enableEntitySpawning: false\n  enableBlockRandomTicking: false\n')
        if source:
            shutil.copytree(source/'fixture-wal',w/'fixture-wal')
            for n in ('independent-group.txt','independent-ticks.tsv'):shutil.copy2(source/n,w/n)
    # Native journal uses explicit test-only heap admission in this isolated
    # container; normal host policy and actual source remain unchanged.
    java=out/'java-test';java.write_text('#!/bin/sh\nexec '+str(jdk/'bin/java')+' -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true "$@"\n');java.chmod(0o700)
    seed=out/'seed';prepare(seed)
    run(seed,core,java,'prepared-wal-seed','PREPARED_WAL_NATIVE_PENDING',True)
    def hashes(w):
        return {p.relative_to(w):sha(p) for d in ('worlds','fixture-wal') for p in (w/d).rglob('*') if p.is_file()}
    before=hashes(seed);cold=out/'cold';prepare(cold,seed)
    run(cold,core,java,'prepared-wal-cold','PREPARED_WAL_NATIVE_COLD_PASS',True)
    assert hashes(seed)==before;print('PREPARED_WAL_NATIVE_SOURCE_UNCHANGED')
if __name__=='__main__':main()
