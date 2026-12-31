from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime.java")
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage349 exact preimage mismatch: "+a[:100])
 s=s.replace(a,b)
once("        return activeTargetFinalizations.containsKey(target)\n                && pendingFinalizations.containsKey(target)","        return state != State.CLOSED && !persistingTargets.contains(target) && activeTargetFinalizations.containsKey(target)\n                && pendingFinalizations.containsKey(target)")
once("            boolean waitReported = false;\n            while (true) {","            boolean waitReported = false,scheduledWaitReported=false;\n            while (true) {")
once("                        if (persistingTargets.contains(entry.getKey())) continue;","""                        if (persistingTargets.contains(entry.getKey())) continue;
                        if (scheduledTargetPersistence.contains(entry.getKey())) {
                            if(!scheduledWaitReported){
                                scheduledWaitReported=true;
                                LOGGER.log(System.Logger.Level.INFO,"P121_CLOSE_SCHEDULED_TARGET_DEFER: queued owning callback retains exact prepared target");
                            }
                            continue;
                        }""")
once("            if (persistingTargets.contains(target)) return false;\n            pendingFinalizations.remove(target, prepared);","            if (persistingTargets.contains(target)||scheduledTargetPersistence.contains(target)) return false;\n            pendingFinalizations.remove(target, prepared);")
once("            if (!persistingTargets.add(target)) return false;\n            activePersistOperations++;","            if (scheduledTargetPersistence.contains(target)||!persistingTargets.add(target)) return false;\n            activePersistOperations++;")
p.write_text(s)
