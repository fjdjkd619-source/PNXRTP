#!/bin/bash
set -eu
S=stage192-shard-buffer
for i in $(seq 1 1600);do
 if [ -f stage191-buffered-checkpoint/finished ];then break;fi
 sleep 2
done
# A terminal flag is written by the supervising wrapper; never overlap the previous benchmark.
if [ ! -f stage191-buffered-checkpoint/finished ];then echo 'prior benchmark not closed';exit 2;fi
CP=ci-artifact/result/author-expanded/PNX-Terra-1.0.0.jar:ci-artifact/result/pnx/powernukkitx.jar
JAVA=(jdk25/bin/java -Xmx2560m -XX:ActiveProcessorCount=3 -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true)
"${JAVA[@]}" -cp "$S/classes:$CP" org.powernukkitx.terra.crosschunk.journal.JournalShardedIndexTest
WAL=$(find stage189-compressed-checkpoint/input -name '*.wal')
for impl in baseline-classes classes;do
 "${JAVA[@]}" -cp "$S/$impl:$CP" org.powernukkitx.terra.crosschunk.journal.ReplayWideIndexBenchmark "$WAL" "$WAL.generation-policy" "$S/$impl-replay" > "$S/$impl-replay.txt" 2>&1
 cat "$S/$impl-replay.txt"
done
# All target digests and complete persistent derived index tree must be identical.
diff <(grep -E '^TARGET |^ACTUAL_WIDE_INDEX_TREE' "$S/baseline-classes-replay.txt") <(grep -E '^TARGET |^ACTUAL_WIDE_INDEX_TREE' "$S/classes-replay.txt")
echo 'SHARD_BUFFER_ACTUAL_WIDE_EQUIVALENCE_PASS'
