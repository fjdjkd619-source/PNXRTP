#!/usr/bin/env python3
"""Actual registered Normal generator and real storage-COMPLETE callback.
Narrow marked diagnostic only; not active Terra scheduling or real client."""
import hashlib,json,pathlib,runpy,shutil,struct,subprocess,sys,zipfile
HERE=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 assert len(sys.argv)>=6 and len(set(sys.argv[6:]))==len(sys.argv[6:]) and set(sys.argv[6:])<={'--graceful','--boundary','--boundary-mutation','--boundary-receipt','--boundary-receipt-mutation','--native-envelope','--native-envelope-mutation','--native-envelope-running','--native-envelope-activation','--native-envelope-dispatch','--native-envelope-dispatch-mutation','--native-envelope-settled','--native-envelope-settled-mutation','--native-envelope-settled-source-mutation','--native-envelope-ack','--native-envelope-ack-prefix','--native-envelope-ack-mutation','--native-envelope-release','--native-envelope-release-crash','--native-envelope-release-prefix','--native-envelope-release-mutation','--native-envelope-release-physical-mutation','--native-envelope-warm','--native-envelope-liquid-capture','--native-envelope-liquid-refused','--native-envelope-liquid-seal','--native-envelope-liquid-release','--native-envelope-liquid-recovered-release','--native-envelope-liquid-mutation','--native-envelope-liquid-recovered-prefix','--native-envelope-liquid-flow','--native-envelope-liquid-flow-after-restart','--native-envelope-waterlogged-release'}
 liquidFlowCold='--native-envelope-liquid-flow-after-restart' in sys.argv[6:];liquidFlow=liquidFlowCold or '--native-envelope-liquid-flow' in sys.argv[6:];waterlogged='--native-envelope-waterlogged-release' in sys.argv[6:];liquidRelease=waterlogged or liquidFlow or '--native-envelope-liquid-release' in sys.argv[6:];liquidMutation='--native-envelope-liquid-mutation' in sys.argv[6:];liquidPrefix='--native-envelope-liquid-recovered-prefix' in sys.argv[6:];liquidRecovered=liquidMutation or liquidPrefix or '--native-envelope-liquid-recovered-release' in sys.argv[6:];liquidSeal=liquidRelease or liquidRecovered or '--native-envelope-liquid-seal' in sys.argv[6:];liquidCapture=liquidSeal or '--native-envelope-liquid-capture' in sys.argv[6:];liquidRefused='--native-envelope-liquid-refused' in sys.argv[6:];liquidMaterial=liquidCapture or liquidRefused;envelopeWarm=liquidMaterial or '--native-envelope-warm' in sys.argv[6:];envelopeReleasePhysicalMutation='--native-envelope-release-physical-mutation' in sys.argv[6:];envelopeReleaseMutation='--native-envelope-release-mutation' in sys.argv[6:];envelopeReleasePrefix='--native-envelope-release-prefix' in sys.argv[6:];envelopeReleaseCrash='--native-envelope-release-crash' in sys.argv[6:];envelopeRelease=liquidRelease or liquidRecovered or (envelopeWarm and not liquidMaterial) or envelopeReleasePhysicalMutation or envelopeReleaseMutation or envelopeReleasePrefix or envelopeReleaseCrash or '--native-envelope-release' in sys.argv[6:];envelopeAckPrefix=envelopeReleasePrefix or '--native-envelope-ack-prefix' in sys.argv[6:];envelopeAckMutation='--native-envelope-ack-mutation' in sys.argv[6:];envelopeAck=envelopeRelease or envelopeAckPrefix or envelopeAckMutation or '--native-envelope-ack' in sys.argv[6:];envelopeSettledSourceMutation='--native-envelope-settled-source-mutation' in sys.argv[6:];envelopeSettledMutation='--native-envelope-settled-mutation' in sys.argv[6:];envelopeSettled=liquidSeal or envelopeAck or envelopeSettledSourceMutation or envelopeSettledMutation or '--native-envelope-settled' in sys.argv[6:];envelopeDispatchMutation='--native-envelope-dispatch-mutation' in sys.argv[6:];envelopeDispatch=liquidMaterial or envelopeSettled or envelopeDispatchMutation or '--native-envelope-dispatch' in sys.argv[6:];envelopeActivation='--native-envelope-activation' in sys.argv[6:];envelopeRunning=envelopeDispatch or envelopeActivation or '--native-envelope-running' in sys.argv[6:];envelopeMutation='--native-envelope-mutation' in sys.argv[6:];envelope=envelopeRunning or envelopeMutation or '--native-envelope' in sys.argv[6:];graceful='--graceful' in sys.argv[6:];boundary=envelope or '--boundary' in sys.argv[6:] or '--boundary-mutation' in sys.argv[6:] or '--boundary-receipt' in sys.argv[6:] or '--boundary-receipt-mutation' in sys.argv[6:];receiptMutation='--boundary-receipt-mutation' in sys.argv[6:];receipt=envelope or '--boundary-receipt' in sys.argv[6:] or receiptMutation;mutation='--boundary-mutation' in sys.argv[6:]
 assert not (receipt and mutation) and not (receipt and graceful) and not (envelopeRunning and envelopeMutation), 'receipt-only diagnostics require controlled termination'
 core,adapter,pack,jdk,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:6])
 assert not out.exists();out.mkdir();cl=out/'adapter-classes';cl.mkdir()
 src=HERE.parent/'source/org/powernukkitx/terra/crosschunk'
 names=['journal/PlacementJournal.java','runtime/PnxGenerationJournalRuntime.java','finalize/PnxCrossChunkFinalizer.java','finalize/FixtureWarmGroupPublication.java','physics/WarmPreparedNativeCheckpoint.java','physics/InitialPhysicsGroupReceipt.java','physics/ColdPendingNativePreflight.java','physics/WalBoundColdPendingPreflight.java','physics/ColdBoundaryWalEvidence.java','physics/InitialPhysicsNativeFrontierReceipt.java','physics/NativeFrozenTickCheckpoint.java','physics/NativeFrontierCheckpoint.java']
 subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all,-removal','-Werror','-proc:none','-cp',f'{core}:{adapter}','-d',str(cl),*(str(src/p) for p in names)],check=True)
 patched=out/'PNX-Terra-1.0.0.jar';changed={p.relative_to(cl).as_posix():p.read_bytes() for p in cl.rglob('*.class')}
 with zipfile.ZipFile(adapter) as a,zipfile.ZipFile(patched,'w') as b:
  for i in a.infolist():b.writestr(i,changed.get(i.filename,a.read(i.filename)))
  for n in changed.keys()-set(a.namelist()):b.writestr(n,changed[n],zipfile.ZIP_DEFLATED)
 with zipfile.ZipFile(adapter) as a,zipfile.ZipFile(patched) as b:
  assert b.testzip() is None
  old=set(a.namelist());new=set(b.namelist());assert old<=new and new-old<=changed.keys()
  diffs={n for n in old if a.read(n)!=b.read(n)}|new-old
  assert diffs<=changed.keys();print('ACTUAL_HOOK_ADAPTER_OVERLAY',sha(patched),len(diffs),flush=True)
 classes=out/'classes';classes.mkdir()
 subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all,-removal','-Werror','-proc:none','-cp',f'{core}:{patched}','-d',str(classes),str(HERE/'NativeFencedInitialPhysicsGroupProbe.java'),str(HERE/'NativeActualStorageGroupHookProbe.java')],check=True)
 (classes/'plugin.yml').write_text('name: NativeActualStorageGroupHookProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativeActualStorageGroupHookProbe\napi: 3.0.0\nload: STARTUP\ndepend: [PNX-Terra]\n')
 jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(classes),'.'],check=True)
 h=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'));make,run=h['make'],h['run']
 def prepare(w,source=None):
  make(w,jar,source);shutil.copy2(patched,w/'plugins/PNX-Terra-1.0.0.jar')
  target=w/'plugins/PNX-Terra/packs/OVERWORLD';target.parent.mkdir(parents=True)
  shutil.copytree(pack,target);shutil.copy2(HERE.parent/'source/resources/terra_default_config.yml',target.parent.parent/'config.yml')
  with (w/'pnx.yml').open('a') as f:f.write('gameplay-settings:\n  enableEntitySpawning: false\n  enableBlockRandomTicking: false\n')
  path=w/'worlds/world/config.json';conf=json.loads(path.read_text());conf['generators']['0']['name']='warmgroupfixture';path.write_text(json.dumps(conf,indent=2))
  if source:
   shutil.copytree(source/'fixture-wal',w/'fixture-wal');shutil.copy2(source/'independent-final.tsv',w/'independent-final.tsv')
   if envelope:shutil.copy2(source/'native-envelope-pending.tsv',w/'native-envelope-pending.tsv')
   elif receipt:shutil.copy2(source/'boundary-pending-proof.tsv',w/'boundary-pending-proof.tsv')
 java=out/'java-test';java.write_text('#!/bin/sh\nexec '+str(jdk/'bin/java')+' -Dpnxterra.privategroup.nativeHookTest=true '+('-Dpnxterra.privategroup.boundaryHookTest=true ' if boundary else '')+('-Dpnxterra.privategroup.boundaryMutationTest=true ' if mutation else '')+('-Dpnxterra.privategroup.boundaryReceiptOnlyTest=true ' if receipt else '')+('-Dpnxterra.privategroup.nativeEnvelopeOnlyTest=true ' if envelope else '')+('-Dpnxterra.privategroup.nativeEnvelopeWarmTest=true ' if envelopeWarm else '')+('-Dpnxterra.privategroup.nativeEnvelopeLiquidCaptureTest=true ' if liquidCapture else '')+('-Dpnxterra.privategroup.nativeEnvelopeWaterloggedCaptureTest=true ' if waterlogged else '')+('-Dpnxterra.privategroup.nativeEnvelopeLiquidSealTest=true ' if liquidSeal else '')+('-Dpnxterra.privategroup.nativeEnvelopeLiquidReleaseTest=true ' if liquidRelease else '')+('-Dpnxterra.privategroup.nativeEnvelopeLiquidFlowTest=true ' if liquidFlow else '')+('-Dpnxterra.privategroup.nativeEnvelopeLiquidFlowAfterRestartTest=true ' if liquidFlowCold else '')+('-Dpnxterra.privategroup.nativeEnvelopeLiquidRecoveredReleaseTest=true ' if liquidRecovered else '')+('-Dpnxterra.privategroup.nativeEnvelopeLiquidMutationTest=true ' if liquidMutation else '')+('-Dpnxterra.privategroup.nativeEnvelopeLiquidPrefixTest=true ' if liquidPrefix else '')+('-Dpnxterra.privategroup.nativeEnvelopeLiquidRefusedTest=true ' if liquidRefused else '')+('-Dpnxterra.privategroup.nativeEnvelopeMutationTest=true ' if envelopeMutation else '')+('-Dpnxterra.privategroup.nativeEnvelopeRunningTest=true ' if envelopeRunning else '')+('-Dpnxterra.privategroup.nativeEnvelopeActivationTest=true ' if envelopeActivation else '')+('-Dpnxterra.privategroup.nativeEnvelopeDispatchTest=true ' if envelopeDispatch else '')+('-Dpnxterra.privategroup.nativeEnvelopeDispatchMutationTest=true ' if envelopeDispatchMutation else '')+('-Dpnxterra.privategroup.nativeEnvelopeSettledTest=true ' if envelopeSettled else '')+('-Dpnxterra.privategroup.nativeEnvelopeAckTest=true ' if envelopeAck else '')+('-Dpnxterra.privategroup.nativeEnvelopeReleaseTest=true ' if envelopeRelease else '')+('-Dpnxterra.privategroup.nativeEnvelopeReleaseCrashTest=true ' if envelopeReleaseCrash else '')+('-Dpnxterra.privategroup.nativeEnvelopeReleaseMutationTest=true ' if envelopeReleaseMutation else '')+('-Dpnxterra.privategroup.nativeEnvelopeAckPrefixTest=true ' if envelopeAckPrefix else '')+('-Dpnxterra.privategroup.nativeEnvelopeAckMutationTest=true ' if envelopeAckMutation else '')+('-Dpnxterra.privategroup.nativeEnvelopeSettledSourceMutationTest=true ' if envelopeSettledSourceMutation else '')+('-Dpnxterra.privategroup.boundaryReceiptMutationTest=true ' if receiptMutation else '')+'-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true "$@"\n');java.chmod(0o700)
 seed=out/'seed';prepare(seed)
 if mutation:
  run(seed,core,java,'actual-hook','ACTUAL_GROUP_HOOK_BOUNDARY_MUTATION_REFUSED',True);return
 run(seed,core,java,'actual-hook','ACTUAL_NATIVE_LIQUID_DRY_SCOPE_REFUSED' if liquidRefused else 'ACTUAL_NATIVE_LIQUID_FLOW_DURABLE_PASS' if liquidFlow and not liquidFlowCold else 'ACTUAL_NATIVE_LIQUID_PUBLIC_RELEASE_PASS' if liquidRelease else 'FIXTURE_WARM_NATIVE_LIQUID_SETTLED_PASS' if liquidSeal else 'FIXTURE_WARM_NATIVE_LIQUID_CAPTURE_PASS' if liquidCapture else 'ACTUAL_NATIVE_ENVELOPE_PUBLIC_RELEASE_PASS' if envelopeWarm else 'FIXTURE_NATIVE_ENVELOPE_PENDING_DURABLE' if envelope else 'FIXTURE_V4_BOUNDARY_PENDING_DURABLE' if receipt else 'ACTUAL_GROUP_HOOK_CORE_PUBLICATION_PASS',False if liquidFlow and not liquidFlowCold else True if receipt else not graceful)
 def hashes(w):return {p.relative_to(w):sha(p) for d in ('worlds','fixture-wal') for p in (w/d).rglob('*') if p.is_file()}
 before=hashes(seed);cold=out/'cold';prepare(cold,seed)
 if liquidMaterial:
  if liquidCapture:assert (seed/'native-liquid-expected.tsv').read_bytes()==(seed/'native-liquid-captured.tsv').read_bytes()
  if not liquidRelease:(cold/'.native-envelope-running-reopen').write_text('marked read-only liquid capture recovery\n')
  if liquidSeal:shutil.copy2(seed/'native-liquid-sealed.tsv',cold/'native-liquid-sealed.tsv')
  if liquidFlow and not liquidFlowCold:
   for name in ('native-postflow-terrain.tsv','native-postflow-queues.tsv','native-postflow-roots.tsv'):shutil.copy2(seed/name,cold/name)
  if liquidMutation:
   rawcl=out/'liquid-mutation-classes';rawcl.mkdir()
   subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all,-removal','-Werror','-proc:none','-cp',f'{core}:{patched}','-d',str(rawcl),str(HERE/'VerifyNativeEnvelopePhaseStorage.java'),str(HERE/'MutateNativeLiquidSealedTick.java')],check=True)
   original=cold/'worlds/world/db';changed=cold/'worlds/world/db-mutated'
   subprocess.run([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=2','-Xmx512m','-cp',f'{rawcl}:{core}:{patched}','org.powernukkitx.terra.crosschunk.journal.MutateNativeLiquidSealedTick',str(original),str(changed)],check=True)
   original.rename(cold/'worlds/world/db-before-mutation');changed.rename(original)
  if liquidPrefix:(cold/'.native-liquid-ack-only').write_text('marked ACK source remains held\n')
  run(cold,core,java,'actual-hook-cold','ACTUAL_NATIVE_LIQUID_MUTATED_SCOPE_REFUSED' if liquidMutation else 'ACTUAL_NATIVE_LIQUID_FLOW_DURABLE_PASS' if liquidFlowCold else 'ACTUAL_NATIVE_LIQUID_FLOW_COLD_PASS' if liquidFlow else 'ACTUAL_NATIVE_LIQUID_RELEASED_COLD_PASS' if liquidRelease else 'ACTUAL_NATIVE_LIQUID_ACK_HELD_PASS' if liquidPrefix else 'ACTUAL_NATIVE_LIQUID_PUBLIC_RELEASE_PASS' if liquidRecovered else 'ACTUAL_NATIVE_LIQUID_SETTLED_COLD_PASS' if liquidSeal else 'ACTUAL_NATIVE_ENVELOPE_RUNNING_REOPEN_REFUSED',not liquidFlowCold)
  assert hashes(seed)==before
  seedWal=next((seed/'fixture-wal').glob('*.wal')).read_bytes();coldWal=next((cold/'fixture-wal').glob('*.wal')).read_bytes()
  if liquidRecovered and not liquidMutation:
   assert coldWal.startswith(seedWal) and len(coldWal)>len(seedWal)
   releaseSource=cold;check=hashes(cold)
   if liquidPrefix:
    prefix=out/'ack-prefix-recovery';prepare(prefix,cold);shutil.copy2(cold/'native-liquid-sealed.tsv',prefix/'native-liquid-sealed.tsv')
    (prefix/'.native-envelope-running-reopen').write_text('marked torn liquid ACK prefix recovery\n');cut=len(seedWal)
    for _ in range(5):cut+=12+struct.unpack_from('>I',coldWal,cut+4)[0]
    assert cut+5<len(coldWal);target=next((prefix/'fixture-wal').glob('*.wal'));assert target.read_bytes()==coldWal;target.write_bytes(coldWal[:cut+5])
    print('ACTUAL_LIQUID_WAL_PREFIX_CUT completeBytes='+str(len(coldWal))+' completeFrames=5 tornHeaderBytes=5',flush=True)
    run(prefix,core,java,'actual-hook-cold','ACTUAL_NATIVE_LIQUID_PUBLIC_RELEASE_PASS',True)
    assert hashes(cold)==check and next((prefix/'fixture-wal').glob('*.wal')).read_bytes()==coldWal
    print('ACTUAL_LIQUID_WAL_ACK_PREFIX_RECOVERED_BYTE_IDENTICAL',flush=True);releaseSource=prefix
   releaseCheck=hashes(releaseSource);released=out/'released-reopen';prepare(released,releaseSource)
   shutil.copy2(releaseSource/'native-liquid-sealed.tsv',released/'native-liquid-sealed.tsv');(released/'.native-envelope-released-reopen').write_text('marked released public liquid cold recovery\n')
   run(released,core,java,'actual-hook-cold','ACTUAL_NATIVE_LIQUID_RELEASED_COLD_PASS',True)
   assert hashes(releaseSource)==releaseCheck and next((released/'fixture-wal').glob('*.wal')).read_bytes()==coldWal
  else:assert coldWal==seedWal
  if liquidFlowCold:
   coldCheck=hashes(cold);post=out/'postflow-reopen';prepare(post,cold)
   for name in ('native-liquid-sealed.tsv','native-postflow-terrain.tsv','native-postflow-queues.tsv','native-postflow-roots.tsv'):shutil.copy2(cold/name,post/name)
   (post/'.native-postflow-reopen').write_text('marked ordinary flow already saved\n')
   run(post,core,java,'actual-hook-cold','ACTUAL_NATIVE_LIQUID_FLOW_COLD_PASS',True)
   assert hashes(cold)==coldCheck and next((post/'fixture-wal').glob('*.wal')).read_bytes()==coldWal
  print('ACTUAL_WARM_LIQUID_CAPTURE_COLD_SOURCE_UNCHANGED',flush=True)
  return
 if envelopeMutation:
  rawcl=out/'raw-classes';rawcl.mkdir()
  subprocess.run([str(jdk/'bin/javac'),'--release','21','-proc:none','-cp',f'{core}:{patched}','-d',str(rawcl),str(HERE/'VerifySmokePersistence.java'),str(HERE/'VerifyNativeFrontierRawTerrain.java')],check=True)
  original=cold/'worlds/world/db';changed=cold/'worlds/world/db-mutated';beforeMutation=hashes(seed)
  subprocess.run([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=2','-Xmx512m','-cp',f'{rawcl}:{core}:{patched}','org.powernukkitx.terra.crosschunk.journal.VerifyNativeFrontierRawTerrain','mutate-frontier',str(original),str(changed),str(cold/'independent-final.tsv'),str(cold/'native-envelope-pending.tsv')],check=True)
  original.rename(cold/'worlds/world/db-before-mutation');changed.rename(original)
  assert hashes(seed)==beforeMutation

 run(cold,core,java,'actual-hook-cold','ACTUAL_NATIVE_ENVELOPE_RELEASED_COLD_PASS' if envelopeWarm else 'ACTUAL_NATIVE_ENVELOPE_FRONTIER_CHANGED_REFUSED' if envelopeMutation else 'ACTUAL_NATIVE_ENVELOPE_SETTLED_SOURCE_MUTATION_REFUSED' if envelopeSettledSourceMutation else 'ACTUAL_NATIVE_ENVELOPE_ACK_SOURCE_MUTATION_REFUSED' if envelopeAckMutation else 'ACTUAL_NATIVE_ENVELOPE_ACK_HELD_PASS' if envelopeAck else 'ACTUAL_NATIVE_ENVELOPE_SETTLED_HELD_PASS' if envelopeSettled else 'ACTUAL_NATIVE_ENVELOPE_DISPATCH_LATE_SOURCE_REFUSED' if envelopeDispatchMutation else 'ACTUAL_NATIVE_ENVELOPE_DISPATCH_PASS' if envelopeDispatch else 'ACTUAL_NATIVE_ENVELOPE_EFFECT_ROLE_INSPECTION_PASS' if envelopeActivation else 'ACTUAL_NATIVE_ENVELOPE_RUNNING_DURABLE' if envelopeRunning else 'ACTUAL_NATIVE_ENVELOPE_PENDING_COLD_PASS' if envelope else 'ACTUAL_V4_BOUNDARY_CHANGED_REFUSED' if receiptMutation else 'ACTUAL_V4_BOUNDARY_PENDING_COLD_PASS' if receipt else 'ACTUAL_GROUP_HOOK_COLD_PASS',True)
 if envelopeRunning and not envelopeWarm and not envelopeDispatchMutation and not envelopeSettledSourceMutation and not envelopeAckMutation:
  beforeRunning=hashes(cold);reopen=out/'running-reopen';prepare(reopen,cold)
  (reopen/'.native-envelope-running-reopen').write_text('marked read-only phase recovery\n')
  if envelopeAckPrefix:
   baseline=next((seed/'fixture-wal').glob('*.wal')).read_bytes()
   complete=next((cold/'fixture-wal').glob('*.wal')).read_bytes()
   assert complete.startswith(baseline)
   cut=len(baseline)
   for _ in range(5):cut+=12+struct.unpack_from('>I',complete,cut+4)[0]
   assert cut+5<len(complete)
   target=next((reopen/'fixture-wal').glob('*.wal'))
   assert target.read_bytes()==complete
   target.write_bytes(complete[:cut+5])
   print('ACTUAL_WAL_ACK_PREFIX_CUT completeBytes='+str(len(complete))+' completeFrames=5 tornHeaderBytes=5',flush=True)
  if envelopeSettledMutation or envelopeReleasePhysicalMutation:
   rawcl=out/'settled-mutation-classes';rawcl.mkdir()
   subprocess.run([str(jdk/'bin/javac'),'--release','21','-proc:none','-cp',f'{core}:{patched}','-d',str(rawcl),str(HERE/'VerifySmokePersistence.java'),str(HERE/'VerifyNativeFrontierRawTerrain.java')],check=True)
   original=reopen/'worlds/world/db';changed=reopen/'worlds/world/db-mutated'
   subprocess.run([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=2','-Xmx512m','-cp',f'{rawcl}:{core}:{patched}','org.powernukkitx.terra.crosschunk.journal.VerifyNativeFrontierRawTerrain','mutate-frontier',str(original),str(changed),str(reopen/'independent-final.tsv'),str(reopen/'native-envelope-pending.tsv')],check=True)
   original.rename(reopen/'worlds/world/db-before-mutation');changed.rename(original)
   (reopen/('.native-envelope-release-physical-mutation' if envelopeReleasePhysicalMutation else '.native-envelope-settled-mutation')).write_text('marked SETTLED physical mutation\n')
  run(reopen,core,java,'actual-hook-cold','ACTUAL_NATIVE_ENVELOPE_SETTLED_MUTATION_REFUSED' if envelopeSettledMutation else 'ACTUAL_NATIVE_ENVELOPE_RELEASE_PHYSICAL_MUTATION_REFUSED' if envelopeReleasePhysicalMutation else 'ACTUAL_NATIVE_ENVELOPE_RELEASE_SOURCE_MUTATION_REFUSED' if envelopeReleaseMutation else 'ACTUAL_NATIVE_ENVELOPE_RELEASE_FENCED_CRASH_POINT' if envelopeReleaseCrash else 'ACTUAL_NATIVE_ENVELOPE_PUBLIC_RELEASE_PASS' if envelopeRelease else 'ACTUAL_NATIVE_ENVELOPE_ACK_COLD_PASS' if envelopeAck else 'ACTUAL_NATIVE_ENVELOPE_SETTLED_COLD_OBSERVATION_PASS' if envelopeSettled else 'ACTUAL_NATIVE_ENVELOPE_RUNNING_REOPEN_REFUSED',True)
  if envelopeAck and not envelopeReleaseMutation:
   assert next((reopen/'fixture-wal').glob('*.wal')).read_bytes()==next((cold/'fixture-wal').glob('*.wal')).read_bytes()
   print('ACTUAL_WAL_ACK_COLD_BYTE_IDENTICAL',flush=True)
  assert hashes(cold)==beforeRunning;print('ACTUAL_NATIVE_ENVELOPE_RUNNING_SOURCE_UNCHANGED')
  if envelopeRelease and not envelopeReleaseMutation and not envelopeReleasePhysicalMutation:
   beforeRelease=hashes(reopen)
   released=out/'released-reopen';prepare(released,reopen)
   (released/'.native-envelope-released-reopen').write_text('marked released public cold recovery\n')
   run(released,core,java,'actual-hook-cold','ACTUAL_NATIVE_ENVELOPE_RELEASED_COLD_PASS',True)
   assert next((released/'fixture-wal').glob('*.wal')).read_bytes()==next((reopen/'fixture-wal').glob('*.wal')).read_bytes()
   assert hashes(reopen)==beforeRelease;print('ACTUAL_NATIVE_ENVELOPE_RELEASED_SOURCE_UNCHANGED')
 assert hashes(seed)==before;print('ACTUAL_STORAGE_GROUP_HOOK_SOURCE_UNCHANGED')
if __name__=='__main__':main()
