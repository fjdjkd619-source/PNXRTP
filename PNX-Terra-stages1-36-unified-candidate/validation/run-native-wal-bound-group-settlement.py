#!/usr/bin/env python3
"""Actual marked normal-world native dry group, v3 WAL-bound two-store settlement.
Never calls production generation or deployment; all input worlds are copied.
"""
import hashlib,pathlib,runpy,shutil,subprocess,sys,zipfile
HERE=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    assert len(sys.argv)==6 or len(sys.argv)==7 and sys.argv[6] in ('--warm-checkpoint','--warm-shutdown','--warm-effects')
    warm=len(sys.argv)==7;shutdown=warm and sys.argv[6]=='--warm-shutdown';effects=warm and sys.argv[6]=='--warm-effects'
    core,adapter,pack,jdk,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:6])
    assert not out.exists();out.mkdir();cl=out/'adapter-classes';cl.mkdir()
    src=HERE.parent/'source/org/powernukkitx/terra/crosschunk'
    sources=['journal/PlacementJournal.java','physics/ColdPendingNativePreflight.java','physics/WalBoundColdPendingPreflight.java']
    if warm:sources+=['runtime/PnxGenerationJournalRuntime.java','physics/WarmPreparedNativeCheckpoint.java']
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all,-removal','-Werror','-proc:none','-cp',f'{core}:{adapter}','-d',str(cl),*(str(src/p) for p in sources)],check=True)
    patched=out/'PNX-Terra-1.0.0.jar';changed={p.relative_to(cl).as_posix():p.read_bytes() for p in cl.rglob('*.class')}
    with zipfile.ZipFile(adapter) as a,zipfile.ZipFile(patched,'w') as b:
        for i in a.infolist():b.writestr(i,changed.get(i.filename,a.read(i.filename)))
        for n in changed.keys()-set(a.namelist()):b.writestr(n,changed[n],zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(adapter) as a,zipfile.ZipFile(patched) as b:
        assert b.testzip() is None
        old=set(a.namelist());new=set(b.namelist());assert old<=new and new-old<=changed.keys()
        diffs={n for n in old if a.read(n)!=b.read(n)}|new-old
        assert diffs<=changed.keys();print('WAL_BOUND_ADAPTER_OVERLAY',sha(patched),len(diffs),flush=True)
    classes=out/'classes';classes.mkdir()
    names=['NativeFencedInitialPhysicsGroupProbe','NativeFrozenTickCheckpointProbe','NativeColdPendingAdmissionProbe','NativeWalBoundFrozenSeedProbe','NativeWalBoundFrozenSettlementProbe']
    if warm:names+=['NativeWarmPreparedCheckpointProbe']
    if effects:names+=['NativeWarmEffectsProbe']
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all,-removal','-Werror','-proc:none','-cp',f'{core}:{patched}','-d',str(classes),*(str(HERE/(n+'.java')) for n in names)],check=True)
    def plugin(name):
        (classes/'plugin.yml').write_text(f'name: {name}\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.{name}\napi: 3.0.0\nload: POSTWORLD\ndepend: [PNX-Terra]\n')
        jar=out/(name+'.jar');subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(classes),'.'],check=True);return jar
    h=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'));make,run=h['make'],h['run']
    def prepare(w,jar,source=None):
        make(w,jar,source);shutil.copy2(patched,w/'plugins/PNX-Terra-1.0.0.jar')
        target=w/'plugins/PNX-Terra/packs/OVERWORLD';target.parent.mkdir(parents=True)
        shutil.copytree(pack,target);shutil.copy2(HERE.parent/'source/resources/terra_default_config.yml',target.parent.parent/'config.yml')
        with (w/'pnx.yml').open('a') as f:f.write('gameplay-settings:\n  enableEntitySpawning: false\n  enableBlockRandomTicking: false\n')
        if source:
            shutil.copytree(source/'fixture-wal',w/'fixture-wal')
            for n in ('independent-group.txt','independent-ticks.tsv','independent-raw-ticks.tsv'):shutil.copy2(source/n,w/n)
    def java(name,option=''):
        exe=out/name;exe.write_text('#!/bin/sh\nexec '+str(jdk/'bin/java')+' -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true '+option+' "$@"\n');exe.chmod(0o700);return exe
    normal=java('java-test','-Dpnxterra.privategroup.warmCleanShutdown=true' if shutdown else '');fault=java('java-fail-ack','-Dpnxterra.privategroup.failAck=true')
    postforce=java('java-fail-postforce','-Dpnxterra.privategroup.failAfterAckForce=true')
    seed=out/'seed';prepare(seed,plugin('NativeWarmEffectsProbe' if effects else 'NativeWarmPreparedCheckpointProbe' if warm else 'NativeWalBoundFrozenSeedProbe'))
    run(seed,core,normal,'frozen-group-seed','WARM_NATIVE_EFFECTS_CORE_CONFIRM_PASS' if effects else 'FROZEN_TICK_SEED',not shutdown)
    if warm and not effects:assert 'WARM_PREPARED_NATIVE_CHECKPOINT_PASS' in (seed/'frozen-group-seed.log').read_text(errors='replace')
    if shutdown:
        log=(seed/'frozen-group-seed.log').read_text(errors='replace')
        assert 'Verified durable PENDING group handed off for cold recovery, owners=4' in log
        assert 'Timed out draining target finalizations' not in log and 'Level close aborted' not in log
    def hashes(w):return {p.relative_to(w):sha(p) for d in ('worlds','fixture-wal') for p in (w/d).rglob('*') if p.is_file()}
    before=hashes(seed);probe=plugin('NativeWalBoundFrozenSettlementProbe')
    if effects:
        cold=out/'settled-cold';prepare(cold,probe,seed)
        run(cold,core,normal,'cold-private-settled-frozen','COLD_PRIVATE_ATOMIC_SETTLED_COLD_PASS',True)
        assert hashes(seed)==before
        mid=out/'warm-mid-crash';prepare(mid,plugin('NativeWarmEffectsProbe'))
        crash=java('java-warm-mid-crash','-Dpnxterra.privategroup.warmMidCrash=true')
        run(mid,core,crash,'frozen-group-seed','WARM_NATIVE_EFFECTS_MID_CRASH',True)
        midBefore=hashes(mid);midCold=out/'warm-mid-cold';prepare(midCold,probe,mid)
        run(midCold,core,normal,'cold-running-frozen','COLD_PENDING_RUNNING_REFUSED',True)
        assert hashes(mid)==midBefore
        unsupported=out/'warm-unsupported';prepare(unsupported,plugin('NativeWarmEffectsProbe'))
        reject=java('java-warm-unsupported','-Dpnxterra.privategroup.warmUnsupported=true')
        run(unsupported,core,reject,'frozen-group-seed','FROZEN_TICK_SEED',True)
        assert 'WARM_NATIVE_UNSUPPORTED_MATERIAL_REFUSED' in (unsupported/'frozen-group-seed.log').read_text(errors='replace')
        print('WARM_NATIVE_EFFECTS_SOURCES_UNCHANGED');return
    settled=out/'settled';prepare(settled,probe,seed)
    run(settled,core,normal,'cold-private-settle-frozen','COLD_PRIVATE_ATOMIC_SETTLED_PASS',True)
    cold=out/'settled-cold';prepare(cold,probe,settled)
    run(cold,core,normal,'cold-private-settled-frozen','COLD_PRIVATE_ATOMIC_SETTLED_COLD_PASS',True)
    if warm:
        assert hashes(seed)==before;print('WARM_PREPARED_NATIVE_SOURCE_UNCHANGED');return
    fail=out/'failed-ack';prepare(fail,probe,seed)
    run(fail,core,fault,'cold-private-settle-frozen','WAL_BOUND_HELD_SETTLED_ACK_REFUSAL_PASS',True)
    ref=out/'failed-ack-cold';prepare(ref,probe,fail)
    run(ref,core,normal,'cold-wal-held-settled-frozen','WAL_BOUND_HELD_SETTLED_COLD_PASS',True)
    after=out/'failed-postforce';prepare(after,probe,seed)
    run(after,core,postforce,'cold-private-settle-frozen','WAL_BOUND_HELD_SETTLED_POSTFORCE_REFUSAL_PASS',True)
    acked=out/'failed-postforce-cold';prepare(acked,probe,after)
    run(acked,core,normal,'cold-wal-held-settled-acked-frozen','WAL_BOUND_HELD_SETTLED_ACKED_COLD_PASS',True)
    assert hashes(seed)==before;print('WAL_BOUND_NATIVE_SOURCE_UNCHANGED')
if __name__=='__main__':main()
