#!/bin/bash
set -euo pipefail
S=stage194-placement-value
for i in $(seq 1 1800); do
 if grep -q '^COMBINED_ACTUAL_INDEX_AND_V2_PASS' technical-candidate/large-run.log || grep -qE 'Exception in thread|Error:' technical-candidate/candidate.txt 2>/dev/null; then break; fi
 sleep 2
done
if ! grep -qE '^COMBINED_ACTUAL_INDEX_AND_V2_PASS' technical-candidate/large-run.log;then echo 'Stage193 combined actual gate not passed; Stage194 held';exit 2;fi
CP="$S/classes:technical-candidate/classes:ci-artifact/author-expanded/PNX-Terra-1.0.0.jar:ci-artifact/pnx/powernukkitx.jar"
J=(jdk25/bin/java -Xmx2560m -XX:ActiveProcessorCount=3 -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -cp "$CP")
C=org.powernukkitx.terra.crosschunk.journal
jdk25/bin/java -Xmx224m -XX:ActiveProcessorCount=2 -cp "$CP" "$C.PlacementValueCodecContracts"
"${J[@]}" "$C.CompressedDerivedIndexContracts" "$S/direct-index"
"${J[@]}" "$C.TinyV2JournalContracts" "$S/tiny-tests"
for test in PolicyBoundJournalTest BoundImmutableGroupingRecoveryTest WalRebuildableLiveIndexTest PlacementJournalTargetIndexPublicationTest PlacementJournalShardQuotaPreflightTest;do "${J[@]}" "$C.$test";done
WAL=$(find technical-candidate/input181 -name '*.wal');RECEIPT="$WAL.generation-policy"
{ time "${J[@]}" "$C.RealWideCompressedIndex" "$WAL" "$RECEIPT" "$S/actual-copy"; } > "$S/actual.txt" 2>&1
cat "$S/actual.txt"
diff <(grep '^TARGET ' technical-candidate/baseline.txt |sort) <(grep '^TARGET ' "$S/actual.txt" |sort)
echo 'STAGE194_ACTUAL_COMPRESSED_DERIVED_INDEX_PASS'
