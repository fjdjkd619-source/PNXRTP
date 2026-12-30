#!/bin/bash
set -euo pipefail
D=stage250-native-reservations
for i in $(seq 1 800);do
 [ -f "$D/resume-result.json" ] && break
 sleep 2
done
[ -f "$D/resume-result.json" ]
[ "$(python -c 'import json;print(json.load(open("stage250-native-reservations/resume-result.json"))["childExit"])')" = 0 ]
WAL=$(find "$D/payload/plugins/PNX-Terra/journal" -name '*.wal' -type f)
jdk25/bin/java -Xmx1500m -XX:ActiveProcessorCount=2 -cp "$D/readback-classes:$D/core-candidate.jar:$D/adapter-candidate.jar" org.powernukkitx.terra.crosschunk.journal.VerifyNaturalProtectedFootprint "$WAL" "$D/payload/worlds/world/db" > "$D/protected-footprint-restart-readback.txt" 2>&1
python - <<'PY'
import pathlib
p=pathlib.Path('stage250-native-reservations');a=(p/'protected-footprint-readback.txt').read_text().splitlines();b=(p/'protected-footprint-restart-readback.txt').read_text().splitlines();
for prefix in ('NATURAL_ROOT_COMMITTED','NATURAL_ROOT_FOOTPRINT_ACK','NATURAL_CHEST_STORED'):
    assert sorted(x for x in a if x.startswith(prefix))==sorted(x for x in b if x.startswith(prefix)),prefix
assert any(x.startswith('NATURAL_FULL_FOOTPRINT_DB_READBACK_PASS') for x in b)
print('NATURAL_RESTART_ROOT_AND_ALL3_CHEST_INTENTS_EXACT')
PY
bash stage255-owner-pack-protocol/run-after-natural.sh > stage255-owner-pack-protocol/run.log 2>&1
