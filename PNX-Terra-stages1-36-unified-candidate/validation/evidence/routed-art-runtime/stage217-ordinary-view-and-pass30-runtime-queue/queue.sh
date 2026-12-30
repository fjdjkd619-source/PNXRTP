#!/bin/bash
set -euo pipefail
for i in $(seq 1 800);do
 if grep -q '^STAGE215_COLD_CONSERVATIVE_PASS' stage215-ordinary-view/cold-run.log || grep -qE 'Traceback|AssertionError|RuntimeError' stage215-ordinary-view/{run,cold-run}.log;then break;fi
 sleep 2
done
grep -q '^STAGE215_COLD_CONSERVATIVE_PASS' stage215-ordinary-view/cold-run.log || { echo STAGE215_NOT_CLOSED;exit 2; }
cp technical-runtime-207/cloud-java-probe technical-runtime-pass30/cloud-java-probe
python technical-runtime-pass30/run.py
