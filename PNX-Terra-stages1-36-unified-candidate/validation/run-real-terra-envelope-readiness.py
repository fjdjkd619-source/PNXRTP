#!/usr/bin/env python3
"""Bounded real Terra storage COMPLETE readiness only on disposable seeded world."""
import pathlib,subprocess,sys,zipfile,shutil,hashlib,time,socket,os,json,argparse
HERE=pathlib.Path(__file__).resolve().parent

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 for n in ('core','adapter','pack','jdk','lombok','output'):parser.add_argument(n,type=pathlib.Path)
 modes=parser.add_mutually_exclusive_group()
 modes.add_argument('--native-derived',action='store_true',help='separate marked native derived index experiment; ordinary terrain and per-placement WAL unchanged')
 modes.add_argument('--immutable-native',action='store_true',help='separate marked receipt-bound stable detached Terra terrain and grouped native WAL diagnostic; not ordinary semantics')
 parser.add_argument('--native-hold',action='store_true',help='after real immutable readiness, exact marked native PENDING checkpoint only; no effects or ACK')
 parser.add_argument('--exterior-beehive',action='store_true',help='one verified frozen exterior Beehive NBT only, no actor dispatch')
 parser.add_argument('--mixed-capture',action='store_true',help='marked actual native mixed RUNNING capture only, no ACK')
 parser.add_argument('--mixed-settle',action='store_true',help='distinct marked held actual native SETTLED using exact independent pinned terrain and ordered callback evidence; no ACK or release')
 parser.add_argument('--durable-members',action='store_true',help='additional marked actual member receipt commitment, no ACK')
 parser.add_argument('--resource-packs',type=pathlib.Path,help='optional owner-private exact three resource packs for actual server stack load witness')
 args=parser.parse_args();assert not args.native_hold or args.immutable_native;assert not args.exterior_beehive or args.native_hold;assert not args.mixed_capture or args.exterior_beehive;assert not args.mixed_settle or args.mixed_capture;assert not args.durable_members or args.mixed_settle;use_native=args.native_derived or args.immutable_native;
 for key in ('JDK_JAVA_OPTIONS','JAVA_TOOL_OPTIONS','_JAVA_OPTIONS'):
  if 'pnxterra.' in os.environ.get(key,'') or 'pnx.terra.' in os.environ.get(key,''):raise ValueError('Conflicting inherited diagnostic property in '+key)
 core,adapter,pack,jdk,lombok,out=(getattr(args,n).resolve() for n in ('core','adapter','pack','jdk','lombok','output'));assert not out.exists();out.mkdir();cl=out/'adapter-classes';cl.mkdir()
 # Generation attestation includes the immediate parent inode/ctime.
 # Isolate the exact Core JAR from unrelated workspace artifact creations;
 # do not weaken the real loaded-source revalidation.
 isolated=out/'core-identity';isolated.mkdir();copied=isolated/core.name;shutil.copy2(core,copied)
 assert hashlib.sha256(core.read_bytes()).digest()==hashlib.sha256(copied.read_bytes()).digest();core=copied
 src=HERE.parent/'source/org/powernukkitx/terra'
 names=['TerraGenerator.java','crosschunk/runtime/PnxGenerationJournalRuntime.java','crosschunk/finalize/PnxCrossChunkFinalizer.java','crosschunk/finalize/RealTerraEnvelopeReadinessDiagnostic.java','crosschunk/physics/NativeFrontierCheckpoint.java','crosschunk/physics/NativeEnvelopeDurableMemberProof.java','crosschunk/physics/NativeEnvelopeDurableRecoveryProof.java','crosschunk/physics/NativeEnvelopeDurableStartupRecovery.java','crosschunk/physics/ColdPendingNativePreflight.java','crosschunk/physics/InitialPhysicsNativeFrontierReceipt.java','crosschunk/journal/pnx/PnxBlockEntityIntentApplier.java']
 sources=[str(src/p) for p in names]
 if use_native:
  # Reapply only the older journal-only diagnostic, to reviewed exact current sources.
  # Never copy its old TerraGenerator or replace current grouped ACK implementation.
  selected={'PlacementJournal':'2e17abaa23beb516ad95b6caf74ed3a6ae3cd080d1d34bb22e8474d7463058e3','JournalShardedIndex':'a8914ae198ecbd1490d0bc9342874a3a9b27cbfe2922522514b1b9d47fd081ab','JournalEventSpool':'1c532f8b4e782e963d6aa3c14a755c0485d8f2dd91619c1f5395644944bc1485','FixtureGroupedLevelDbDerivedIndex':'58020d464a5a02cb31aa7b685640f1c5b93ae9131e8b0a06b578516aa8341716'}
  native=out/'native-derived-source';pkg=native/'org/powernukkitx/terra/crosschunk/journal';pkg.mkdir(parents=True)
  for n,digest in selected.items():
   source=(HERE if n.startswith('Fixture') else src/'crosschunk/journal')/(n+'.java')
   assert hashlib.sha256(source.read_bytes()).hexdigest()==digest,n
   target=pkg/source.name;shutil.copy2(source,target);sources.append(str(target))
  patch=(HERE/'fixture-bound-native-derived.patch').read_text();patch=patch.split('--- a/org/powernukkitx/terra/TerraGenerator.java')[0]
  old='                     appendFrameGroupForTest(frames,frameBytes,transferred);'
  assert patch.count(old)==1;patch=patch.replace(old,'                     appendBoundedFrameGroup(frames,frameBytes,transferred);')
  patchfile=native/'native-adapted.patch';patchfile.write_text(patch)
  subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(patchfile)],cwd=native,check=True)
  subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(HERE/'fixture-native-owned-warm-read-bound.patch')],cwd=native,check=True)
 subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all,-removal','-cp',f'{core}:{adapter}:{lombok}','-processorpath',str(lombok),'-d',str(cl),*sources],check=True)
 patched=out/'PNX-Terra-1.0.0.jar';changed={p.relative_to(cl).as_posix():p.read_bytes() for p in cl.rglob('*.class')}
 with zipfile.ZipFile(adapter) as a,zipfile.ZipFile(patched,'w') as b:
  for i in a.infolist():b.writestr(i,changed.get(i.filename,a.read(i.filename)))
  for n in changed.keys()-set(a.namelist()):b.writestr(n,changed[n],zipfile.ZIP_DEFLATED)
 with zipfile.ZipFile(adapter) as a,zipfile.ZipFile(patched) as b:
  assert b.testzip() is None;old=set(a.namelist());new=set(b.namelist());assert old<=new and new-old<=changed.keys()
  diffs={n for n in old if a.read(n)!=b.read(n)}|new-old;assert diffs<=changed.keys()
 print('REAL_TERRA_READINESS_ADAPTER_OVERLAY',hashlib.sha256(patched.read_bytes()).hexdigest(),len(diffs),flush=True)
 work=out/'world-fixture';work.mkdir();data=work/'plugins/PNX-Terra';data.mkdir(parents=True);shutil.copy2(patched,work/'plugins/PNX-Terra-1.0.0.jar');shutil.copytree(pack,data/'packs/OVERWORLD')
 if args.mixed_settle:
  evidence=HERE/'evidence/routed-art-runtime'
  for src,target,digest in ((evidence/'stage124-actual-mixed-capture/predicted-terrain.tsv','actual-mixed-expected-terrain.tsv','1ff14de7613e742928f0e630232b1acc6ee614179c13c49072d566dc3603afc4'),(evidence/'stage126-actual-mixed-callback-trace/expected-actual-schedules.tsv','actual-mixed-expected-schedules.tsv','67c792edd2f7f30af078a5a19e83f322088d25931e256b9baf46069ea9e49fae'),(evidence/'stage124-actual-mixed-capture/predicted-diff.tsv','actual-mixed-expected-diff.tsv','00cb7a18c33bd82e09591173551cab78d870841f139f73816c6a80e6783d6b8a')):
   assert hashlib.sha256(src.read_bytes()).hexdigest()==digest;shutil.copy2(src,work/target)
 if args.resource_packs:
  resources=work/'resource_packs';resources.mkdir()
  packs=[('PastelCuteWorld.mcpack','00-PastelCuteWorld.mcpack','8a744ea9fd8c403e52be7fcd4457d2b7e593cf606083b10548d49fb5891910b4'),('PNXRTP-Luminara-Atelier-1.0.0.mcpack','10-PNXRTP-Luminara-Atelier.mcpack','123be282ee002af3fe758fc3e4a650a60ab474a0e5ad5963a617189f0d79be61'),('PNXRTP-Hearthglass-1.0.0-original-overlay.mcpack','20-PNXRTP-Hearthglass.mcpack','418084fc25c1df2b3f55f2f834aa4a171ad653d26a2ac88973c691a6d2944f23')]
  # Copy in reverse order to make enumeration-order dependence observable.
  for name,target,sha in reversed(packs):
   source=args.resource_packs/name;assert hashlib.sha256(source.read_bytes()).hexdigest()==sha
   with zipfile.ZipFile(source) as z:assert z.testzip() is None
   shutil.copy2(source,resources/target)
 (work/'.pnxterra-fresh-world-diagnostic').write_text('pnxterra-fresh-test-v1\n'+str(work)+'\n')
 (work/'.pnxterra-real-envelope-diagnostic').write_text('real-envelope-readiness-v1\n'+str(work)+'\n')
 if args.native_hold:(work/'.pnxterra-private-group-fixture').write_text('private-group-fixture-v1\n'+str(work)+'\n')
 if use_native:(work/'.pnxterra-grouped-native-derived-fixture').write_text('pnxterra-grouped-native-derived-v1\n'+str(work)+'\n')
 subprocess.run(['bash',str(HERE.parent/'deployment/configure-terra-world.sh'),'--server-root',str(work),'--world','world','--seed','20261228'],check=True)
 subprocess.run([sys.executable,str(HERE/'prepare-bound-fixture-addons.py'),str(work/'plugins/PNX-Terra-1.0.0.jar'),str(data)],check=True)
 provision=out/'provision-classes';provision.mkdir();cp=f'{core}:{patched}'
 subprocess.run([str(jdk/'bin/javac'),'--release','21','-proc:none','-cp',cp,'-d',str(provision),str(HERE/'PrepareBoundImmutableFixture.java')],check=True)
 subprocess.run([str(jdk/'bin/java'),'-cp',f'{provision}:{cp}','org.powernukkitx.terra.crosschunk.identity.PrepareBoundImmutableFixture',str(work),str(core),'20261228'],check=True,stdout=(out/'policy-provision.log').open('w'))
 with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
 (work/'pnx.yml').write_text(f'settings:\n  ip: 127.0.0.1\n  port: {port}\n  defaultLevelName: world\n  language: eng\n  allowList: true\n  xboxAuth: true\n  maxPlayers: 2\nplayer-settings:\n  spawnRadius: 2\ngameplay-settings:\n  enableEntitySpawning: false\n  enableBlockRandomTicking: false\n  viewDistance: 6\nlevel-settings:\n  levelThread: false\nchunk-settings:\n  tickRadius: 4\n')
 log=out/'server.log';start=time.monotonic();verdict='PROCESS_TIMEOUT';proc=None
 with log.open('wb') as f:
  native_flags=['-Dpnxterra.testOnly.groupedNativeDerivedFixture=true','-Dpnxterra.testOnly.realEnvelopeNativeDerived=true'] if use_native else []
  if args.immutable_native:native_flags+=['-Dpnxterra.testOnly.realEnvelopeImmutableNative=true','-Dpnxterra.testOnly.stableAnchorTerrain=true','-Dpnxterra.testOnly.boundImmutablePolicy=true','-Dpnxterra.testOnly.groupedAnchorPlacement=true','-Dpnx.terra.smoke.generate-neighbors=true']
  if args.native_hold:native_flags+=['-Dpnxterra.testOnly.realEnvelopeHold=true','-Dpnxterra.privategroup.nativeHookTest=true','-Dpnxterra.privategroup.boundaryReceiptOnlyTest=true','-Dpnxterra.privategroup.nativeEnvelopeOnlyTest=true']
  if args.exterior_beehive:native_flags+=['-Dpnxterra.testOnly.realEnvelopeExteriorBeehive=true']
  if args.mixed_capture:native_flags+=['-Dpnxterra.testOnly.realEnvelopeMixedCapture=true','-Dpnxterra.privategroup.nativeEnvelopeWarmTest=true','-Dpnxterra.privategroup.nativeEnvelopeRunningTest=true','-Dpnxterra.privategroup.nativeEnvelopeDispatchTest=true']
  if args.mixed_settle:native_flags+=['-Dpnxterra.testOnly.realEnvelopeMixedSeal=true','-Dpnxterra.privategroup.nativeEnvelopeSettledTest=true']
  if args.durable_members:native_flags+=['-Dpnxterra.testOnly.realEnvelopeDurableMemberSeal=true']
  proc=subprocess.Popen([str(jdk/'bin/java'),*native_flags,'-XX:ActiveProcessorCount=3','-Xms512m','-Xmx2560m','-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true','-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.testOnly.realEnvelopeReadiness=true','-jar',str(core),'--disable-ansi'],cwd=work,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
  try:
   # Capture actual process resource counters every ten seconds from the runner's
   # own PID namespace; no host/cgroup performance inference from these.
   sampled=-10;status=pathlib.Path(f'/proc/{proc.pid}/status');offset=0;carry=''
   while time.monotonic()-start<500:
    with log.open('rb') as current:
     current.seek(offset);data=carry+current.read().decode(errors='replace');offset=current.tell()
    if args.mixed_settle and 'ACTUAL_REAL_TERRA_MIXED_SETTLED ' in data:verdict='SETTLED';break
    if args.mixed_capture and not args.mixed_settle and 'ACTUAL_REAL_TERRA_MIXED_CAPTURED ' in data:verdict='CAPTURED';break
    if args.mixed_capture and 'ACTUAL_REAL_TERRA_MIXED_BLOCKED ' in data:verdict='MIXED_REFUSAL';break
    if args.native_hold and not args.mixed_capture and 'ACTUAL_REAL_TERRA_ENVELOPE_HELD ' in data:verdict='HELD';break
    if not args.native_hold and 'ACTUAL_REAL_TERRA_ENVELOPE_READY ' in data:verdict='READY';break
    if 'ACTUAL_REAL_TERRA_ENVELOPE_BLOCKED ' in data:verdict='BOUNDED_REFUSAL';break
    carry=data[-80:]
    if proc.poll() is not None:verdict='UNEXPECTED_EXIT';break
    elapsed=time.monotonic()-start
    if elapsed-sampled>=10:
     try:
      sample={'seconds':round(elapsed,2),'status':[l for l in status.read_text().splitlines() if l.startswith(('VmHWM:','VmRSS:','Threads:'))],'io':(status.parent/'io').read_text().splitlines(),'stat':(status.parent/'stat').read_text().split(') ',1)[1].split()[:16]}
      with (out/'process-samples.jsonl').open('a') as samples:samples.write(json.dumps(sample)+'\n')
     except (FileNotFoundError,PermissionError,ProcessLookupError):pass
     sampled=elapsed
    time.sleep(1)
   status=pathlib.Path(f'/proc/{proc.pid}/status')
   if proc.poll() is None:
    try:
     (out/'process-memory.txt').write_text('\n'.join(l for l in status.read_text().splitlines() if l.startswith(('VmHWM:','VmRSS:','Threads:')))+'\n')
     assert pathlib.Path(f'/proc/{proc.pid}/cwd').resolve()==work and str(core).encode() in pathlib.Path(f'/proc/{proc.pid}/cmdline').read_bytes().split(b'\0')
    finally:proc.kill();proc.wait(timeout=30)
   result={'verdict':verdict,'seconds':round(time.monotonic()-start,2),'child_exit':proc.returncode,'scope':'disposable actual full-reach held SETTLED only; no ACK, release or host' if args.mixed_settle else 'disposable actual full-reach mixed RUNNING capture only; no settlement, ACK, release or host' if args.mixed_capture else 'disposable full-reach Terra readiness only, no host or native effects','mixed_capture':args.mixed_capture,'mixed_settle':args.mixed_settle,'durable_members':args.durable_members,'native_hold':args.native_hold,'exterior_beehive':args.exterior_beehive,'mode':'immutable-group-native' if args.immutable_native else 'ordinary-native-derived' if args.native_derived else 'ordinary-canonical'};(out/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
  finally:
   if proc.poll() is None:proc.kill();proc.wait(timeout=30)
 assert verdict==('SETTLED' if args.mixed_settle else 'CAPTURED' if args.mixed_capture else 'HELD' if args.native_hold else 'READY'), 'real Terra readiness not accepted; inspect exact diagnostic result'
if __name__=='__main__':main()
