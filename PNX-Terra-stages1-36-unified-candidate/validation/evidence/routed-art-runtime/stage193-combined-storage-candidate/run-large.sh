#!/bin/bash
set -euo pipefail
S=technical-candidate
CP=ci-artifact/author-expanded/PNX-Terra-1.0.0.jar:ci-artifact/pnx/powernukkitx.jar
J=(jdk25/bin/java -Xmx2560m -XX:ActiveProcessorCount=3 -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true)
C=org.powernukkitx.terra.crosschunk.journal
WAL=$(find "$S/input181" -name '*.wal'); RECEIPT="$WAL.generation-policy"
{ time "${J[@]}" -cp "$S/baseline-classes:$CP" "$C.ReplayWideIndexBenchmark" "$WAL" "$RECEIPT" "$S/baseline-copy"; } > "$S/baseline.txt" 2>&1
cat "$S/baseline.txt"
{ time "${J[@]}" -cp "$S/classes:$CP" "$C.RealWideCompaction" "$WAL" "$RECEIPT" "$S/candidate-copy"; } > "$S/candidate.txt" 2>&1
cat "$S/candidate.txt"
diff <(grep -E '^TARGET |^ACTUAL_WIDE_INDEX_TREE' "$S/baseline.txt"|sort) <(grep -E '^TARGET |^ACTUAL_WIDE_INDEX_TREE' "$S/candidate.txt"|sort)
echo 'COMBINED_ACTUAL_INDEX_AND_V2_PASS'
