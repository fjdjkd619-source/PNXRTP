#!/bin/bash
set -euo pipefail
S=stage204-target-recovery
CP="$S/classes:technical-candidate/baseline-classes:technical-runtime/stage193-adapter.jar:ci-artifact/pnx/powernukkitx.jar"
J=(jdk25/bin/java -Xmx2560m -XX:ActiveProcessorCount=3 -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true)
C=org.powernukkitx.terra.crosschunk.journal
W=$(find technical-candidate/input181 -name '*.wal')
"${J[@]}" -cp "$CP" "$C.BoundImmutableGroupingRecoveryTest"
"${J[@]}" -cp "$CP" "$C.TinyV2JournalContracts" "$S/small"
"${J[@]}" -cp "$CP" "$C.GroupedRecoveryPublicationTest"
"${J[@]}" -cp "$CP" "$C.WalRebuildableLiveIndexTest"
"${J[@]}" -XX:StartFlightRecording=filename="$S/replay.jfr",settings=profile,dumponexit=true,maxsize=100m -cp "$CP" "$C.ReplayWideIndexBenchmark" "$W" "$W.generation-policy" "$S/actual-copy"
diff <(grep -E '^TARGET |^ACTUAL_WIDE_INDEX_TREE' stage203-profile/replay.log|sort) <(grep -E '^TARGET |^ACTUAL_WIDE_INDEX_TREE' "$S/actual.log"|sort)
echo STAGE204_ACTUAL_EXACT_REPLAY_PASS
