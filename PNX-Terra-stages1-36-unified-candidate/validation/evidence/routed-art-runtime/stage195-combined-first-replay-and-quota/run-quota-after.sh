#!/bin/bash
set -eu
for i in $(seq 1 1800); do
 if grep -q '^STAGE194_ACTUAL_COMPRESSED_DERIVED_INDEX_PASS' stage194-placement-value/run.log || grep -qE 'Exception in thread|Error:|Stage193.*held' stage194-placement-value/run.log;then break;fi
 sleep 2
done
if ! grep -qE '^STAGE194_ACTUAL_COMPRESSED_DERIVED_INDEX_PASS|Exception in thread|Error:|Stage193.*held' stage194-placement-value/run.log;then echo 'Prior stage not closed';exit 2;fi
CP=technical-candidate/classes:ci-artifact/author-expanded/PNX-Terra-1.0.0.jar:ci-artifact/pnx/powernukkitx.jar
jdk25/bin/java -Xmx2560m -XX:ActiveProcessorCount=3 -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -cp "$CP" org.powernukkitx.terra.crosschunk.journal.V2DiskQuotaContracts technical-candidate/quota-tests
