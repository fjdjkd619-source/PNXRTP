#!/bin/bash
set -euo pipefail
for i in $(seq 1 2700);do
 if grep -q '^V2_DISK_QUOTA_CONTRACTS_PASS' technical-candidate/quota-run.log || grep -qE 'Exception in thread|Error:|Prior stage not closed' technical-candidate/quota-run.log;then break;fi
 sleep 2
done
if ! grep -q '^COMBINED_ACTUAL_INDEX_AND_V2_PASS' technical-candidate/large-run.log || ! grep -q '^V2_DISK_QUOTA_CONTRACTS_PASS' technical-candidate/quota-run.log;then echo 'Storage safety gate not complete: actual runtime held';exit 2;fi
if grep -q '^STAGE194_ACTUAL_COMPRESSED_DERIVED_INDEX_PASS' stage194-placement-value/run.log;then variant=stage194;else variant=stage193;fi
python technical-runtime/prepare.py "$variant"
python technical-runtime/run.py
python - <<'PY'
import pathlib,re
old=pathlib.Path('pnx-tech/PNX-Terra-stages1-36-unified-candidate/validation/evidence/routed-art-runtime/stage188-clean-ci-wide');new=pathlib.Path('technical-runtime');assert sorted((old/'prephysics.tsv').read_text().splitlines())==sorted((new/'prephysics.tsv').read_text().splitlines())
rx=r'^PHYSICAL_MISMATCH x=(-?\d+) y=(-?\d+) z=(-?\d+) layer=(\d+) expected=(minecraft:[\w_]+) actual=(minecraft:[\w_]+)';a=sorted(re.findall(rx,(new/'fresh-strict.txt').read_text(),re.M));b=sorted(tuple(l.split('\t')) for l in (old/'strict-raw-red-signature.tsv').read_text().splitlines()[1:]);assert a==b
print('STORAGE_RUNTIME_SAME25_PREPHYSICS_AND_STRICT_SIGNATURE')
PY
