#!/bin/bash
set -euo pipefail
D=stage245-thin-placement-index
for i in $(seq 1 800);do
 [ -f stage243-native-structure-collision-v2/fresh-result.json ] && break
 sleep 2
done
[ -f stage243-native-structure-collision-v2/fresh-result.json ]
WAL=$(find stage237-selective-placement/payload/plugins/PNX-Terra/journal -name '*.wal' -type f)
CP="$D/classes:ci-stage214/author-expanded/PNX-Terra-1.0.0.jar:ci-stage214/pnx/powernukkitx.jar"
jdk25/bin/java -Xmx2560m -XX:ActiveProcessorCount=3 -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -cp "$CP" org.powernukkitx.terra.crosschunk.journal.RecoverNaturalThinIndex "$WAL" "$D/actual-copy"
