#!/bin/bash
set -euo pipefail
for i in $(seq 1 800);do
 if grep -q '^STAGE207_EXACT_SEMANTIC_COMPARISON_PASS' technical-runtime-207/run.log || grep -qE 'Traceback|AssertionError|STAGE206_NOT_CLOSED' technical-runtime-207/run.log;then break;fi
 sleep 2
done
grep -q '^STAGE207_EXACT_SEMANTIC_COMPARISON_PASS' technical-runtime-207/run.log || { echo STAGE207_NOT_CLOSED;exit 2; }
P="$PWD";S="$P/stage209-air-biome-skip";B="$P/pnx-tech/PNX-Terra-stages1-36-unified-candidate/validation";J="$P/jdk25/bin/java";CP="$S/classes:$P/technical-runtime-205/stage205-adapter.jar:$P/ci-artifact/pnx/powernukkitx.jar"
# The modified addon must be loaded by Terra's addon class loader, not from parent CP.
# Put compiled witness classes in a separate directory.
mkdir -p "$S/witness/org/powernukkitx/terra"
cp "$S"/classes/org/powernukkitx/terra/Native*class "$S/witness/org/powernukkitx/terra/"
CP="$S/witness:$P/technical-runtime-205/stage205-adapter.jar:$P/ci-artifact/pnx/powernukkitx.jar"
for v in base candidate;do
 (cd "$S/$v"; /usr/bin/time -p "$J" -Xmx2560m -XX:ActiveProcessorCount=3 -cp "$CP" org.powernukkitx.terra.NativeBiomeChunkWitnesses "$B/evidence/exact-r16-biomes/sixty-natural-sites.tsv" "$S/$v.tsv") > "$S/$v.log" 2>&1
 grep -q 'NATIVE FULL NATURAL BASE PASS' "$S/$v.log"
done
cmp "$S/base.tsv" "$S/candidate.tsv"
echo STAGE209_EXACT_NATIVE_60_BASE_PASS
