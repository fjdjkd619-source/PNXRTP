#!/usr/bin/env python3
"""Stage786: exact Stage762b source plus opt-in offline admission only."""
from pathlib import Path
import hashlib,json,sys,shutil
if len(sys.argv)!=2: raise SystemExit("usage: transform.py PNXRTP")
root=Path(sys.argv[1]);here=Path(__file__).resolve().parent
main=root/'src/main/java/ru/leshaxarisha/pnxrtp'
tests=root/'src/test/java/ru/leshaxarisha/pnxrtp'
def blob(b): return hashlib.sha1(("blob %d\0"%len(b)).encode()+b).hexdigest()
p=main/'PNXRTP.java'
before=p.read_bytes()
assert blob(before)=='32f68432a69472134e32dc6682064ffc9e8bd052'
changes=json.loads(r'''[["    private static final boolean STAGE762_OFFLINE_PERSISTED_BATCH_PIPELINE=Boolean.getBoolean(\"pnxrtp.stage762.offlinePersistedBatchPipeline\");","    private static final boolean STAGE762_OFFLINE_PERSISTED_BATCH_PIPELINE=Boolean.getBoolean(\"pnxrtp.stage762.offlinePersistedBatchPipeline\");\n    private static final boolean STAGE786_NIGHTLY=Boolean.getBoolean(\"pnxrtp.nightly.enabled\");\n    private final NightlyGuard786 stage786Nightly=STAGE786_NIGHTLY?NightlyGuard786.configured():null;"],["        reads.shutdownNow();","        reads.shutdownNow();\n        if(stage786Nightly!=null)stage786Nightly.close();"],["    private void startGenerator(CommandSender sender) {\n        if (generating) {","    private void startGenerator(CommandSender sender) {\n        if(stage786Nightly!=null&&(mode!=Mode.SPAWN||!getServer().getOnlinePlayers().isEmpty())){\n            sender.sendMessage(\"§cНочной режим: только SPAWN без игроков.\");return;\n        }\n        if (generating) {"],["        generating = true; paused = autoPaused = false; failures.reset();","        if(stage786Nightly!=null)stage786Nightly.reset();\n        generating = true; paused = autoPaused = false; failures.reset();"],["    private void stopGenerator(boolean automatic) {\n        generating = false;","    private void stopGenerator(boolean automatic) {\n        if(stage786Nightly!=null)stage786Nightly.reset();\n        generating = false;"],["    private void generatorTick() {","    /** Both producer and final owner call this same read-only gate. */\n    private String stage786Reason(boolean spawn){\n        if(stage786Nightly==null)return null;\n        try{return stage786Nightly.reason(spawn,getServer().getOnlinePlayers().isEmpty(),System.nanoTime());}\n        catch(RuntimeException ex){return \"nightly-state-error\";}\n    }\n\n    private void generatorTick() {"],["            if(!generating||paused&&!autoPaused||disabling)return;\n            Level level=generationLevel;","            if(!generating||paused&&!autoPaused||disabling)return;\n            if(stage786Nightly!=null){\n                // No scanner thread on the ordinary path. Do not spend disk IO while a player is online.\n                if(mode==Mode.SPAWN&&getServer().getOnlinePlayers().isEmpty())stage786Nightly.poll(System.nanoTime());\n                String nightlyReason=stage786Reason(mode==Mode.SPAWN);\n                if(nightlyReason!=null){tickets.clear();waitReason=nightlyReason;return;}\n            }\n            Level level=generationLevel;"],["                    flight.dispatch().set(3);","                    // Final owner admission: joins after the producer check, a failed\n                    // refresh, or expired disk evidence veto before native entry.\n                    // Already-entered work is never cancelled or marked persisted.\n                    String nightlyReason=stage786Nightly==null?null:\n                            (!generating||paused||disabling||epoch!=requestEpoch||generationLevel!=level||level.isClosing())\n                            ?\"nightly-state-changed\":stage786Reason(!ticket.travel());\n                    if(nightlyReason!=null){\n                        PrefetchAdmission.release(nativeOutstanding);\n                        deferBeforeNative(flight,target,wasTravel,nightlyReason);return;\n                    }\n                    flight.dispatch().set(3);"],["        sender.sendMessage(\"§eНезавершённые собственные запросы: \"+pending.size()+\"/\"+MAX_PENDING+\"; память \"+memoryPercent()+\"%; TPS \"+getServer().getTicksPerSecondAverage());","        sender.sendMessage(\"§eНезавершённые собственные запросы: \"+pending.size()+\"/\"+MAX_PENDING+\"; память \"+memoryPercent()+\"%; TPS \"+getServer().getTicksPerSecondAverage());\n        if(stage786Nightly!=null)sender.sendMessage(\"§eНочной диск: \"+stage786Nightly.status(System.nanoTime())+\"; \"+stage786Reason(mode==Mode.SPAWN));"]]''')
s=before.decode('utf-8')
for a,b in changes:
    assert s.count(a)==1,a
    s=s.replace(a,b)
assert blob(s.encode())=='c0b38664cecee3682bbc407f197f96c6e9407f86'
inverse=s
for a,b in reversed(changes):
    assert inverse.count(b)==1,a
    inverse=inverse.replace(b,a)
assert inverse.encode()==before
p.write_bytes(s.encode())
p=tests/'PrefetchContracts.java'
before=p.read_bytes()
assert blob(before)=='5ad3936f11ea73802a57f53b0a19ebbfadd3e35d'
s=before.decode()
a='        Stage762Contracts.verify();'
b=a+'\n        Stage786Contracts.verify();'
assert s.count(a)==1
s=s.replace(a,b)
assert blob(s.encode())=='c0a93576ea554276fcb162e716f3c95a67d149cd'
assert s.replace(b,a).encode()==before
p.write_bytes(s.encode())
for src,dest in [(here/'NightlyGuard786.java',main/'NightlyGuard786.java'),(here/'Stage786Contracts.java',tests/'Stage786Contracts.java')]:
    assert not dest.exists()
    shutil.copyfile(src,dest)
print("P121_STAGE786_EXACT_SOURCE Stage762b main/test inverse=true nativeCadenceUnchanged=true")
