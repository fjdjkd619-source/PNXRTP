#!/bin/bash
set -eu
S=stage189-compressed-checkpoint
CP="$S/classes:ci-artifact/result/author-expanded/PNX-Terra-1.0.0.jar:ci-artifact/result/pnx/powernukkitx.jar"
J=(jdk25/bin/java -Xmx2560m -XX:ActiveProcessorCount=2 -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -cp "$CP")
for win in checkpoint-only after-marker after-truncate; do
  set +e
  "${J[@]}" org.powernukkitx.terra.crosschunk.journal.V2CrashContracts crash "$S/crash-tests-target-heap" "$win"
  status=$?
  set -e
  test "$status" = 47
  "${J[@]}" org.powernukkitx.terra.crosschunk.journal.V2CrashContracts recover "$S/crash-tests-target-heap" "$win"
done
for test in JournalCheckpointTest PlacementJournalCompactionTest JournalEventExternalCompactorDiskAdmissionTest; do
  "${J[@]}" "org.powernukkitx.terra.crosschunk.journal.$test"
done
