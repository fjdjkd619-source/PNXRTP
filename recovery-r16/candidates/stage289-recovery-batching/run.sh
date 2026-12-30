#!/bin/bash
set -euo pipefail
D=p121-recovery-batch
CP="p121-kit/plugins/PNX-Terra-1.0.0.jar:p121-kit/powernukkitx.jar"
WAL=$(find p121-collision-probe/payload/plugins/PNX-Terra/journal -name '*.wal')
mode="$1"
extra=""
[[ "$mode" != candidate ]] || extra="$D/candidate-classes:"
time jdk25/bin/java -Xmx2560m -XX:ActiveProcessorCount=3 -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -cp "$extra$D/classes:$CP" org.powernukkitx.terra.crosschunk.journal.RecoverP121 "$WAL" "$D/$mode"
