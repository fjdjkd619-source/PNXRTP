#!/bin/bash
set -eu
S=stage191-buffered-checkpoint; OLD=stage189-compressed-checkpoint
for i in $(seq 1 800);do
 if grep -qE 'V2_ROTATION_RESIDUE_PASS|Exception in thread|Error:' stage190-rotation-residue/run.log;then break;fi
 sleep 2
done
if ! grep -qE 'V2_ROTATION_RESIDUE_PASS|Exception in thread|Error:' stage190-rotation-residue/run.log;then echo 'prior test not done';exit 2;fi
CP=ci-artifact/result/author-expanded/PNX-Terra-1.0.0.jar:ci-artifact/result/pnx/powernukkitx.jar
jdk25/bin/java -Xmx224m -XX:ActiveProcessorCount=2 -cp "$S/classes:$CP" org.powernukkitx.terra.crosschunk.journal.V2PayloadContracts "$S/payload-tests"
cpfile=$(find "$OLD/actual-copy" -maxdepth 1 -name '*.checkpoint' -type f -print -quit)
if [ -z "$cpfile" ]; then echo 'Actual checkpoint was not published; benchmark blocked';exit 2;fi
for impl in "$OLD" "$S" "$S" "$OLD"; do
 echo "BENCH_IMPL $impl"
 jdk25/bin/java -Xmx512m -XX:ActiveProcessorCount=2 -cp "$impl/classes:$CP" org.powernukkitx.terra.crosschunk.journal.CheckpointReadBenchmark "$cpfile" 376222
done
