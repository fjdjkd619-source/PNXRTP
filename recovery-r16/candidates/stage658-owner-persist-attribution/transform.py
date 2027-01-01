from pathlib import Path
from hashlib import sha256
import subprocess,sys
BASE=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk")
P=Path("recovery-r16/candidates/stage636-combined-persist-preflight/PersistPreflightTrace.java")
TARGET=Path("recovery-r16/candidates/stage658-owner-persist-attribution")
PRE="org.powernukkitx.terra.crosschunk.journal.OwnerPersistTrace."
def once(s,a,b):
 assert s.count(a)==1,("Stage658 exact source anchor",s.count(a),a)
 return s.replace(a,b)
def change(p,pairs):
 s=p.read_text();before=sha256(s.encode()).hexdigest()
 for a,b in pairs:s=once(s,a,b)
 p.write_text(s);print("P121_STAGE658_SOURCE",p,before,sha256(s.encode()).hexdigest())
def pin(p,expected):
 got=subprocess.check_output(["git","hash-object",str(p)],text=True).strip()
 assert got==expected,(p,got,expected)
if "--pins" in sys.argv:
 pin(BASE/"finalize/ChunkFinalizationCoordinator.java","658bdb69e40b9e3c2944db39d2c097b7e6abd89b")
 pin(BASE/"journal/PlacementJournal.java","eb02198f1c46933a9561bc710f9e398052304d29")
 pin(P,"330d7c87bd4805eb2e516b112157276d57082c75")
 pin(Path("recovery-r16/candidates/stage654-native-survival-gate/NativeTerraOfflineSpawnProbe.java"),"77ed6f16ec645018e7cae42db858b84635131bba")
 pin(Path("recovery-r16/candidates/stage654-native-survival-gate/R16NetworkReadinessProbe.java"),"f20564d2e9a1d23b19630331623b5570ef5960e2")
 pin(Path("recovery-r16/candidates/stage654-native-survival-gate/run.py"),"1093ceba20603cc9c521114c66ba801b73f4daf7")
 print("P121_STAGE658_PINS exact=6")
elif "--fixture" in sys.argv:
 p=Path("network-exp/NativeTerraOfflineSpawnProbe.java")
 change(p,[('System.out.printf(Locale.ROOT,"LOCAL_MOTION_PHASE_START mode=%s coords=%d x=%.3f z=%.3f startNanos=%d%n",label,before,pos.getX(),pos.getZ(),began);',
  'System.out.println(String.format(Locale.ROOT,"LOCAL_MOTION_PHASE_START mode=%s coords=%d x=%.3f z=%.3f startNanos=%d wallMs=%d",label,before,pos.getX(),pos.getZ(),began,System.currentTimeMillis()));'),
 ('System.out.printf(Locale.ROOT,"LOCAL_MOTION_PHASE_END mode=%s before=%d after=%d seconds=%.3f x=%.3f z=%.3f corrections=%d endNanos=%d%n",label,before,exactChunkCount.get(),elapsed,pos.getX(),pos.getZ(),corrections.get()-correctionsBefore,ended);',
  'System.out.println(String.format(Locale.ROOT,"LOCAL_MOTION_PHASE_END mode=%s before=%d after=%d seconds=%.3f x=%.3f z=%.3f corrections=%d endNanos=%d wallMs=%d",label,before,exactChunkCount.get(),elapsed,pos.getX(),pos.getZ(),corrections.get()-correctionsBefore,ended,System.currentTimeMillis()));')])
 p=Path("network-exp/R16NetworkReadinessProbe.java")
 a='double interval=(now-lastSampleNanos)/1e6;'
 change(p,[(a,a+'\n   System.out.println("P121_OWNER_HEARTBEAT tid="+Thread.currentThread().threadId()+" wallMs="+System.currentTimeMillis()+" intervalNs="+(now-lastSampleNanos));')])
 p=Path("network-exp/run.py")
 a="'-Dpnxterra.fixture.persistTiming=true',"
 s=p.read_text();assert s.count(a)==2,s.count(a)
 p.write_text(s.replace(a,a+"'-Dpnxterra.fixture.ownerPersistTrace=true',"))
else:
 # Run AFTER existing Stage636/637/644 isolated source overlays. Read-only instrumentation.
 c=BASE/"finalize/ChunkFinalizationCoordinator.java"
 change(c,[
  ("        long timingBegin=System.nanoTime();","        try(var ownerTrace="+PRE+"begin(prepared.target.x(),prepared.target.z())){\n        long timingBegin=System.nanoTime();"),
  ('                if(trace!=null)trace.result("stale");','                if(trace!=null)trace.result("stale");\n                '+PRE+'phase(0);'+PRE+'outcome("stale");'),
  ('                if(trace!=null)trace.result("applied");','                if(trace!=null)trace.result("applied");\n                '+PRE+'phase(0);'+PRE+'outcome("applied");'),
  ("        long timingPreEnd=System.nanoTime();","        long timingPreEnd=System.nanoTime();\n        "+PRE+"phase(0);"),
  ("            current.saveDurably();","            current.saveDurably();\n            "+PRE+"phase(1);"),
  ("            long timingNativeEnd=System.nanoTime();","            long timingNativeEnd=System.nanoTime();\n            "+PRE+"phase(2);"),
  ("            journalOperation(journal, () -> journal.appendChunkApplied(worldKey, prepared.target, prepared.digest));","            journalOperation(journal, () -> journal.appendChunkApplied(worldKey, prepared.target, prepared.digest));\n            "+PRE+'phase(3);'+PRE+'outcome("saved");'),
  ('            throw new IOException("Target finalization failed; applied acknowledgement withheld for " + prepared.target, failure);\n        }\n    }','            throw new IOException("Target finalization failed; applied acknowledgement withheld for " + prepared.target, failure);\n        }\n        }\n    }')
 ])
 change(P,[("        s.locks++;s.wait+=wait;s.hold+=hold;","        s.locks++;s.wait+=wait;s.hold+=hold;\n        OwnerPersistTrace.preLock(wait,hold);")])
 # Scope replacements to the unique public ACK method. Keep all original operations.
 p=BASE/"journal/PlacementJournal.java";s=p.read_text();before=sha256(s.encode()).hexdigest()
 start=s.index("    public long appendChunkApplied(String worldKey, ChunkPos target, String digest) throws IOException {")
 end=s.index("    /** Bounded WAL half",start)
 body=s[start:end]
 anchors=[
  ("        lock.lock();\n        try {","        OwnerPersistTrace.ack(0);\n        lock.lock();\n        try {\n            OwnerPersistTrace.ack(1);"),
  ("            String current = placementDigestForUnsafe(target);","            String current = placementDigestForUnsafe(target);\n            OwnerPersistTrace.ack(2);"),
  ("            AppliedChunkState existing = readAppliedChunkState(id);","            AppliedChunkState existing = readAppliedChunkState(id);\n            OwnerPersistTrace.ack(3);"),
  ('            byte[] payload = encodeCurrentEvent(new JournalEvent.ChunkApplied(sequence, worldKey, target, digest));','            OwnerPersistTrace.ack(4);\n            byte[] payload = encodeCurrentEvent(new JournalEvent.ChunkApplied(sequence, worldKey, target, digest));'),
  ("            appendEncodedToHistory(payload);","            appendEncodedToHistory(payload);\n            OwnerPersistTrace.ack(5);"),
  ("        } finally { lock.unlock(); }","        } finally { OwnerPersistTrace.ack(6); lock.unlock(); }"),
 ]
 for a,b in anchors:body=once(body,a,b)
 s=s[:start]+body+s[end:];p.write_text(s)
 print("P121_STAGE658_ACK_SOURCE",before,sha256(s.encode()).hexdigest(),"anchors",len(anchors))
