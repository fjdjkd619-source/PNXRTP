from pathlib import Path
import subprocess
S=Path('PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime.java')
P=Path('recovery-r16/candidates/stage291-sparse-runtime/sparse-closure.patch')
def git_hash(p):return subprocess.check_output(['git','hash-object',str(p)],text=True).strip()
assert git_hash(S)=='40bef4aeab2d9ed93c47e9190a152904fd1c0230'
assert git_hash(P)=='044a4403408bb3c91133b1fdb068461d84d3ea49'
subprocess.run(['git','apply','--include='+str(S),str(P)],check=True)
original=S.read_text();s=original
def replace(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
replace('    private static final System.Logger LOGGER = System.getLogger(PnxGenerationJournalRuntime.class.getName());',
'''    private static final System.Logger LOGGER = System.getLogger(PnxGenerationJournalRuntime.class.getName());
    private static final boolean CLOSE_SCHEDULED_696=Boolean.getBoolean("pnxterra.stage696.closeScheduled");''')
replace('''                && pendingFinalizations.containsKey(target)
                && !preparedGroupTargets.contains(target)''','''                && pendingFinalizations.containsKey(target)
                && (!CLOSE_SCHEDULED_696 || !persistingTargets.contains(target))
                && !preparedGroupTargets.contains(target)''')
replace('''                        if (persistingTargets.contains(entry.getKey())) continue;''','''                        if (persistingTargets.contains(entry.getKey())) continue;
                        if (CLOSE_SCHEDULED_696 && scheduledTargetPersistence.contains(entry.getKey())) {
                            LOGGER.log(System.Logger.Level.INFO, "[PNX-Terra] P121_STAGE696_SCHEDULED_CLOSE_OWNER chunk={0}", entry.getKey());
                            continue;
                        }''')
replace('''            if (persistingTargets.contains(target)) return false;
            pendingFinalizations.remove(target, prepared);''','''            if (persistingTargets.contains(target) || CLOSE_SCHEDULED_696 && scheduledTargetPersistence.contains(target)) return false;
            pendingFinalizations.remove(target, prepared);''')
replace('''            if (!persistingTargets.add(target)) return false;
            activePersistOperations++;
        }
        ChunkFinalizationCoordinator.Prepared<ChunkFinalizationCoordinator.ChunkHandle> typed''','''            if (CLOSE_SCHEDULED_696 && scheduledTargetPersistence.contains(target)) return false;
            if (!persistingTargets.add(target)) return false;
            activePersistOperations++;
        }
        ChunkFinalizationCoordinator.Prepared<ChunkFinalizationCoordinator.ChunkHandle> typed''')
for arm,value in (('baseline',original),('candidate',s)):
 p=Path('stage696-src')/arm/S.name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(value)
