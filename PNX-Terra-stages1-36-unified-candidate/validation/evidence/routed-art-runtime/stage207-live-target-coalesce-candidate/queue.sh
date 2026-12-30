#!/bin/bash
set -euo pipefail
for i in $(seq 1 800);do
 if grep -q '^COLD_RESULT' technical-runtime-205/run.log || grep -qE 'Traceback|AssertionError' technical-runtime-205/run.log;then break;fi
 sleep 2
done
grep -q '^COLD_RESULT' technical-runtime-205/run.log || { echo STAGE206_NOT_CLOSED;exit 2; }
python - <<'PY'
import pathlib,re,json
old=pathlib.Path('pnx-tech/PNX-Terra-stages1-36-unified-candidate/validation/evidence/routed-art-runtime/stage188-clean-ci-wide');new=pathlib.Path('technical-runtime-205')
assert sorted((old/'prephysics.tsv').read_text().splitlines())==sorted((new/'prephysics.tsv').read_text().splitlines())
rx=r'^PHYSICAL_MISMATCH x=(-?\d+) y=(-?\d+) z=(-?\d+) layer=(\d+) expected=(minecraft:[\w_]+) actual=(minecraft:[\w_]+)';a=sorted(re.findall(rx,(new/'fresh-strict.txt').read_text(),re.M));b=sorted(tuple(l.split('\t')) for l in (old/'strict-raw-red-signature.tsv').read_text().splitlines()[1:]);assert a==b
c=json.loads((new/'cold-result.json').read_text());assert c['matchingAll4915200CellsAnd100Meta'] and c['noNewAnchors']
print('STAGE206_EXACT_SEMANTIC_GATE_PASS')
PY
python technical-runtime-207/prepare.py stage207
# Exactly the same cloud-only JFR wrapper and profile settings as Stage206.
cp technical-runtime-205/cloud-java-probe technical-runtime-207/cloud-java-probe
# PNX deliberately halts the JVM; dump while alive, not only on exit.
sed -i 's/settings=profile,dumponexit=true,maxsize=100m/settings=profile,dumponexit=false,duration="+("180s" if name=="fresh" else "45s")+",maxsize=100m/' technical-runtime-207/cloud-java-probe
python technical-runtime-207/run.py
python - <<'PY'
import pathlib,re,json
old=pathlib.Path('technical-runtime-205');new=pathlib.Path('technical-runtime-207')
assert sorted((old/'prephysics.tsv').read_text().splitlines())==sorted((new/'prephysics.tsv').read_text().splitlines())
rx=r'^PHYSICAL_MISMATCH x=(-?\d+) y=(-?\d+) z=(-?\d+) layer=(\d+) expected=(minecraft:[\w_]+) actual=(minecraft:[\w_]+)';assert sorted(re.findall(rx,(new/'fresh-strict.txt').read_text(),re.M))==sorted(re.findall(rx,(old/'fresh-strict.txt').read_text(),re.M))
print('STAGE207_EXACT_SEMANTIC_COMPARISON_PASS')
PY
