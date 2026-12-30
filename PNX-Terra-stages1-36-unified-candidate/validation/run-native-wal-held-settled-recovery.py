#!/usr/bin/env python3
"""Real no-replay recovery of copied Stage98 native held SETTLED checkpoints.
Requires preserved real seed/failed-ack/failed-postforce fixtures, never live data.
"""
import hashlib,pathlib,runpy,shutil,struct,subprocess,sys,zipfile
HERE=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    core,adapter,pack,jdk,fixtures,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:7])
    assert not out.exists();out.mkdir();cl=out/'adapter-classes';cl.mkdir()
    src=HERE.parent/'source/org/powernukkitx/terra/crosschunk/physics'
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all,-removal','-Werror','-proc:none','-cp',f'{core}:{adapter}','-d',str(cl),str(src/'ColdPendingNativePreflight.java'),str(src/'WalBoundColdPendingPreflight.java')],check=True)
    patched=out/'PNX-Terra-1.0.0.jar';changed={p.relative_to(cl).as_posix():p.read_bytes() for p in cl.rglob('*.class')}
    with zipfile.ZipFile(adapter) as a,zipfile.ZipFile(patched,'w') as b:
        for i in a.infolist():b.writestr(i,changed.get(i.filename,a.read(i.filename)))
        for n in changed.keys()-set(a.namelist()):b.writestr(n,changed[n],zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(adapter) as a,zipfile.ZipFile(patched) as b:
        assert b.testzip() is None
        old=set(a.namelist());new=set(b.namelist());assert old<=new and new-old<=changed.keys()
        diffs={n for n in old if a.read(n)!=b.read(n)}|new-old
        assert diffs<=changed.keys();print('HELD_RECOVERY_ADAPTER_OVERLAY',sha(patched),len(diffs),flush=True)
    classes=out/'classes';classes.mkdir()
    names=['NativeFencedInitialPhysicsGroupProbe','NativeColdPendingAdmissionProbe','NativeWalBoundFrozenSettlementProbe']
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all,-removal','-Werror','-proc:none','-cp',f'{core}:{patched}','-d',str(classes),*(str(HERE/(n+'.java')) for n in names)],check=True)
    (classes/'plugin.yml').write_text('name: NativeWalBoundFrozenSettlementProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativeWalBoundFrozenSettlementProbe\napi: 3.0.0\nload: POSTWORLD\ndepend: [PNX-Terra]\n')
    jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(classes),'.'],check=True)
    h=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'));make,run=h['make'],h['run']
    def prepare(w,source):
        make(w,jar,source);shutil.copy2(patched,w/'plugins/PNX-Terra-1.0.0.jar')
        target=w/'plugins/PNX-Terra/packs/OVERWORLD';target.parent.mkdir(parents=True)
        shutil.copytree(pack,target);shutil.copy2(HERE.parent/'source/resources/terra_default_config.yml',target.parent.parent/'config.yml')
        with (w/'pnx.yml').open('a') as f:f.write('gameplay-settings:\n  enableEntitySpawning: false\n  enableBlockRandomTicking: false\n')
        shutil.copytree(source/'fixture-wal',w/'fixture-wal')
        for n in ('independent-group.txt','independent-ticks.tsv','independent-raw-ticks.tsv'):shutil.copy2(source/n,w/n)
    def wal(w):
        p=list((w/'fixture-wal').glob('*.wal'));assert len(p)==1;return p[0]
    def hashes(w):return {p.relative_to(w):sha(p) for d in ('worlds','fixture-wal') for p in (w/d).rglob('*') if p.is_file()}
    bases=[fixtures/n for n in ('seed','failed-ack','failed-postforce')]
    original={w:hashes(w) for w in bases};old=wal(bases[0]).read_bytes();full=wal(bases[2]).read_bytes()
    assert full.startswith(old) and wal(bases[1]).read_bytes()==old and len(full)>len(old)
    assert hashlib.sha256(old).hexdigest()=='87874697164c2e59a52d3e26a1443794a2addd8d8a4f8bd4258c9f3586585df7'
    assert hashlib.sha256(full).hexdigest()=='efe043bb05d15889e40ceff34e8d834191f7460526b8927437f20b03df52c1f4'
    java=out/'java-test';java.write_text('#!/bin/sh\nexec '+str(jdk/'bin/java')+' -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true "$@"\n');java.chmod(0o700)
    for count,source in ((0,bases[1]),(1,bases[2]),(4,bases[2])):
        work=out/f'recover-{count}';prepare(work,source)
        if count==1:
            # Valid prefix of actual durable ACK frames plus torn next header;
            # only this disposable copy is truncated. Authoritative cold replay
            # must recover first ACK and discard only torn header.
            end=len(old)+12+struct.unpack_from('>i',full,len(old)+4)[0]
            wal(work).write_bytes(full[:end+5])
        run(work,core,java,'cold-wal-held-recover-frozen',f'WAL_BOUND_HELD_RECOVERY_PASS initialACK={count} finalACK=4 nativeEffectsReplayed=0',True)
        assert wal(work).read_bytes()==full
        cold=out/f'recover-{count}-cold';prepare(cold,work)
        run(cold,core,java,'cold-private-settled-frozen','COLD_PRIVATE_ATOMIC_SETTLED_COLD_PASS',True)
        assert wal(cold).read_bytes()==full
    pending=out/'pending-refusal';prepare(pending,bases[0])
    run(pending,core,java,'cold-wal-pending-recovery-refusal-frozen','WAL_BOUND_PENDING_SETTLEMENT_RECOVERY_REFUSED',True)
    assert wal(pending).read_bytes()==old
    altered=out/'altered-wal-refusal';prepare(altered,bases[1])
    run(altered,core,java,'cold-wal-held-wrong-wal-frozen','WAL_BOUND_HELD_WRONG_WAL_RECOVERY_REFUSED',True)
    assert all(hashes(w)==h for w,h in original.items())
    print('HELD_RECOVERY_ORIGINAL_FIXTURES_UNCHANGED')
if __name__=='__main__':main()
