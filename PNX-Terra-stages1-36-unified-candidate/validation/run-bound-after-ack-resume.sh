#!/usr/bin/env bash
# Resume the specifically archived actual Stage70 crash after East ACK.
# An archive contains only stopped diagnostic data; reconstruct inputs from verified CI.
{
set -Eeuo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
core=$(realpath "${PNX_JAR:?exact matching core}"); adapter=$(realpath "${ADAPTER_JAR:?exact matching adapter}")
src=$(realpath "${1:?verified extracted crash archive}"); out=$(realpath -m "${2:?fresh output directory}")
baseline=$(realpath "${3:?verified extracted trace baseline archive}")
pack=$(realpath "${CONFIG_PACK:?exact Stage70 pack directory}")
expected=b8f09081fb446af80a59b71c6081fed238937f352a6fde3baea7a8c50b334080
[[ ! -e "$out" && "$out/" != "$src/"* && "$out/" != "$baseline/"* ]]
[[ $(sha256sum "$src/SHA256SUMS.txt" | cut -d' ' -f1) == 5d85aa00bca8b5b74a6ccf6eac1c2a59cfa54edaa8a3d0977da4ceb14ec4ee05 ]]
(cd "$src"; sha256sum -c SHA256SUMS.txt >/dev/null)
[[ $(sha256sum "$baseline/SHA256SUMS.txt" | cut -d' ' -f1) == af8b7798a1e7205079f780209b46996f857f52efc3ffe31dd56346181bd71c27 ]]
(cd "$baseline"; sha256sum -c SHA256SUMS.txt >/dev/null)
grep -Fxq 'child_exit=137' "$src/evidence/smoke/runner-status.txt"
grep -Fxq 'boundary=after_east_ack_before_level_tick' "$src/evidence/crash-status.txt"
grep -Fq 'BOUND_AFTER_EAST_ACK_BEFORE_LEVEL_TICK 646dd0204933925edff2fe7808f6c889f2e028dc71bac5de9cdd4fd3d125cb5f' "$src/evidence/smoke/server.log"
[[ $(grep -c 'DURABLE_PREPHYSICS_PROJECTION_PASS' "$src/evidence/smoke/server.log") == 4 ]]
! grep -q 'NATIVE_GRAVEL_' "$src/evidence/smoke/server.log"
old=("$src"/journal/*.wal); [[ ${#old[@]} == 1 && -s "${old[0]}" && $(sha256sum "${old[0]}" | cut -d' ' -f1) == "$expected" ]]
receipt="${old[0]}.generation-policy"
[[ $(sha256sum "$receipt" | cut -d' ' -f1) == f9f6fd5e3729bc2e569a92fff567998c95919ead87012282ba4c53fb0368447a ]]
[[ $(sha256sum "$core" | cut -d' ' -f1) == 4608c8f474ba4c3e17fac610d5701ca6f03be3dbb6aa7b2e13a0c33c1bbe155d ]]
[[ $(sha256sum "$adapter" | cut -d' ' -f1) == fb175c3beb1013af1b58e1bf3e8b0cde477cc2943c0b5bcb9bfc2d99d4e379bd ]]
python3 - "$core" "$adapter" "$receipt" "$src/plugins/PNX-Terra/config.yml" <<'PY'
import hashlib,sys
from pathlib import Path
core,adapter,receipt,cfg=map(Path,sys.argv[1:]);lines=receipt.read_text().splitlines();digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert len(lines)==7 and lines[:2]==['pnxterra-generation-policy-v1','immutable-base-v1']
assert lines[2]==hashlib.sha256(b'world|20261228|dimension=0').hexdigest() and lines[3]=='74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8'
assert lines[5]==digest(cfg) and lines[6]==hashlib.sha256(('immutable-base-v1\0'+digest(core)+'\0'+digest(adapter)).encode('ascii')).hexdigest()
PY
[[ -z "${JAVA_TOOL_OPTIONS:-}" && -z "${JDK_JAVA_OPTIONS:-}" && -z "${_JAVA_OPTIONS:-}" ]]
port=${PNX_TERRA_RESTART_PORT:-19831};[[ "$port" =~ ^[0-9]{4,5}$ && "$port" -ge 1024 && "$port" -le 65534 ]]
cpus=${PNX_TERRA_ACTIVE_PROCESSORS:-3};[[ "$cpus" =~ ^[1-9][0-9]?$ ]]
# Filesystem quota is verified again by the real journal. No disk-budget override.
mkdir "$out";cd "$out";mkdir -p plugins/PNX-Terra/journal probe verify-classes before-db after-db
cp -a "$src/worlds" .;cp -a "$src/worlds/world/db/." before-db/
mkdir -p plugins/PNX-Terra/packs/OVERWORLD
cp -a "$pack/." plugins/PNX-Terra/packs/OVERWORLD/
python3 "$here/prepare-bound-fixture-addons.py" "$adapter" "$out/plugins/PNX-Terra"
cmp "$src/plugins/PNX-Terra/config.yml" plugins/PNX-Terra/config.yml
cp "$adapter" plugins/PNX-Terra-1.0.0.jar
cp "${old[0]}" "$receipt" plugins/PNX-Terra/journal/;wal="$out/plugins/PNX-Terra/journal/$(basename "${old[0]}")"
sed -E "s/^server-port=.*/server-port=$port/;s/^server-portv6=.*/server-portv6=$((port+1))/" "$src/server.properties" >server.properties
sed -E "s/^  port: .*/  port: $port/" "$src/pnx.yml" >pnx.yml
printf 'pnxterra-fresh-test-v1\n%s\n' "$(pwd -P)" >.pnxterra-fresh-world-diagnostic
printf 'pnxterra-grouped-native-derived-v1\n%s\n' "$(pwd -P)" >.pnxterra-grouped-native-derived-fixture
sha256sum "$core" "$adapter" "${old[0]}" "$receipt" >input.sha256
javac -proc:none --release 21 -cp "$core" -d probe "$here/SmokeRestartProbe.java"
javac -proc:none -cp "$core:$adapter" -d verify-classes "$here/VerifySmokePersistence.java" "$here/InspectCrashWalPrefix.java" "$here/CompareStoppedTerrainCells.java"
java -Xmx192m -XX:ActiveProcessorCount=1 -cp verify-classes InspectCrashWalPrefix "$wal" >input-wal-crc.txt
grep -Fxq 'acks=4' input-wal-crc.txt; grep -Fxq 'started=1365' input-wal-crc.txt; grep -Fxq 'completed=1365' input-wal-crc.txt; grep -Fxq 'torn_tail_bytes=0' input-wal-crc.txt
cat >probe/plugin.yml <<'YAML'
name: ResumeProbe
version: '1.0.0'
main: org.powernukkitx.terra.validation.SmokeRestartProbe
api: 3.0.0
load: POSTWORLD
depend: [PNX-Terra]
YAML
jar cf plugins/ResumeProbe.jar -C probe .
mkfifo console.in;exec 3<>console.in
start=$SECONDS
TRACE_ARGS=(-Dpnxterra.testOnly.traceNativeGravel=true)
java "${TRACE_ARGS[@]}" -Xms512m -Xmx2560m -XX:+UseG1GC -XX:ActiveProcessorCount="$cpus" \
 -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -Dpnxterra.testOnly.groupedNativeDerivedFixture=true \
 -Dpnxterra.testOnly.groupedNativeColdRecovery=true -Dpnxterra.testOnly.groupedNativeColdPlan=true \
 -Dpnxterra.testOnly.bufferedNativeColdRead=true -Dpnxterra.testOnly.groupedNativeColdBorrow=true \
 -Dpnxterra.testOnly.stableAnchorTerrain=true -Dpnxterra.testOnly.boundImmutablePolicy=true \
 -Dpnxterra.testOnly.boundImmutableOptimized=true -Dpnxterra.testOnly.groupedAnchorPlacement=true \
 -Dpnx.terra.captureGenerationIdentity=true -Dpnx.terra.smoke.generate-neighbors=true \
 -Dpnx.terra.smoke.target-chunk-x=0 -Dpnx.terra.smoke.target-chunk-z=0 -Dpnxterra.testOnly.verifyDurableProjection=true \
 -jar "$core" <console.in 3>&- >server.log 2>&1 &
pid=$!;echo "$pid" >server.pid
cleanup(){ rc=$?;trap - EXIT;if kill -0 "$pid" 2>/dev/null;then printf 'stop\n' >&3;for i in {1..20};do kill -0 "$pid" 2>/dev/null||break;sleep 1;done;if kill -0 "$pid" 2>/dev/null;then kill -TERM "$pid";fi;wait "$pid"||true;fi;exit "$rc";}
trap cleanup EXIT
until grep -Fq 'RESTART COMPLETE 5/5' server.log && grep -Fq 'Cross-chunk target persisted chunk=ChunkPos[x=0, z=1]' server.log;do
 kill -0 "$pid" && ((SECONDS-start<420)) || { tail -30 server.log;exit 1; }
 if grep -Eq 'RESTART FAILED|Cannot open durable|Failed to load chunk|Failed to generate structure at|Chunk generation task .* failed' server.log;then tail -25 server.log;exit 1;fi
 sleep 1
done
printf 'complete_seconds=%s\n' "$((SECONDS-start))" >runner-status.txt
# In a loaded-world restart all five may already be COMPLETE; explicitly verify
# actual bound journal recovery OPEN (not merely raw chunk load and cached state).
grep -Fq 'BOUND_IMMUTABLE_RUNTIME_OPEN' server.log || { echo 'Missing actual bound journal open' >&2;exit 1; }
grep -Fq 'GROUPED_NATIVE_COLD_RECOVERY_COMPLETE' server.log
# Match the uninterrupted trace's post-receipt observation window.
sleep 20
printf 'stop\n' >&3; for i in {1..45};do kill -0 "$pid" 2>/dev/null||break;sleep 1;done
! kill -0 "$pid" 2>/dev/null;wait "$pid";trap - EXIT; exec 3>&-
printf 'child_exit=0\n' >>runner-status.txt
! grep -Eq 'Anchor population durably completed|RESTART FAILED' server.log
cmp -n "$(stat -c%s "${old[0]}")" "${old[0]}" "$wal"
cmp "$receipt" "$wal.generation-policy";sha256sum -c input.sha256
java -Xmx192m -XX:ActiveProcessorCount=1 -cp verify-classes InspectCrashWalPrefix "$wal" >output-wal-crc.txt
grep -Fxq 'acks=5' output-wal-crc.txt
grep -Fxq 'frames=328145' output-wal-crc.txt
grep -Fxq 'placements=325410' output-wal-crc.txt
grep -Fxq 'completed=1365' output-wal-crc.txt
grep -Fxq 'torn_tail_bytes=0' output-wal-crc.txt
cp -a worlds/world/db/. after-db/
python3 "$here/compare-stopped-wal-projections.py" "$baseline/trace/source.wal" "$wal" --old-reach 256 --new-reach 256 --require-equal >semantic.json
cp="$out/verify-classes:$core:$adapter"
set +e
java -Xmx1800m -XX:ActiveProcessorCount=1 -Dpnx.verify.physicalBlocks=true -Dpnx.verify.verbosePhysicalFailures=true -Dpnx.verify.legacyWithoutProjection=false -cp "$cp" org.powernukkitx.terra.crosschunk.journal.VerifySmokePersistence "$wal" 'world|20261228|dimension=0' 0 0 256 "$out/after-db" >after-strict.txt 2>after-strict.err
strict=$?
java -Xmx1800m -XX:ActiveProcessorCount=1 -Dpnx.verify.physicalBlocks=false -Dpnx.verify.legacyWithoutProjection=false -cp "$cp" org.powernukkitx.terra.crosschunk.journal.VerifySmokePersistence "$wal" 'world|20261228|dimension=0' 0 0 256 "$baseline/cold/after-db" "$out/after-db" >settled-fingerprints.txt 2>settled-fingerprints.err
compare=$?
set -e
printf 'strict_exit=%s\nsettled_compare_exit=%s\n' "$strict" "$compare" >>runner-status.txt
grep '^PHYSICAL_MISMATCH ' after-strict.txt >after-strict-mismatches.txt || true
grep 'NATIVE_GRAVEL_' server.log >native-gravel-events.txt || true
java -Xmx1000m -XX:ActiveProcessorCount=1 -cp "$cp" org.powernukkitx.terra.crosschunk.journal.CompareStoppedTerrainCells "$out/after-db" "$baseline/cold/after-db" five >full-cell-delta.txt
java -Xmx1000m -XX:ActiveProcessorCount=1 -cp "$cp" org.powernukkitx.terra.crosschunk.journal.CompareStoppedTerrainCells "$out/before-db" "$out/after-db" east >east-before-after.txt
echo "BOUND_AFTER_ACK_RESUME_DIAGNOSTIC strict=$strict settled_compare=$compare" | tee final-result.txt
(( strict==0 && compare==0 ))
}
