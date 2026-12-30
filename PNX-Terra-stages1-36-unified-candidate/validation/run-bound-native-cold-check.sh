#!/usr/bin/env bash
# Cold restart of a separately stopped, receipt-bound full-reach diagnostic.
# Retains the exact receipt and WAL, never binds an old world or changes an original.
# A strict prephysics-WAL-vs-stopped-DB mismatch remains a nonzero strict result;
# if same-run exact native physics trace exists, independently explain only that set.
{
set -Eeuo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
core=$(realpath "${PNX_JAR:?exact matching core}"); adapter=$(realpath "${ADAPTER_JAR:?exact matching adapter}")
source_run=$(realpath "${1:?stopped smoke evidence directory}"); out=$(realpath -m "${2:?fresh output directory}"); expected=${3:?exact source WAL SHA256}
[[ "$expected" =~ ^[0-9a-f]{64}$ && ! -e "$out" && -s "$source_run/server.pid" ]]
pid_before=$(cat "$source_run/server.pid"); [[ "$pid_before" =~ ^[0-9]+$ && ! -d /proc/$pid_before ]]
grep -Fxq 'child_exit=0' "$source_run/runner-status.txt"
[[ $(grep -c 'Cross-chunk target persisted chunk=' "$source_run/server.log") == 5 ]]
# A separate opt-in accepts an independently strict stopped PASS, not a
# missing prephysics witness masquerading as one. Exact new raw verification
# below is mandatory before booting the copy. Default still requires all five
# original prephysics witnesses (including known strict postphysics failures).
if [[ "${PNX_TERRA_COLD_VERIFIED_STOPPED_SOURCE:-false}" == true ]]; then
  python3 - "$source_run/runtime-smoke.json" <<'PY2'
import json,sys
j=json.load(open(sys.argv[1]))
assert j['result']=='FUNCTIONAL_ONLY_PASS'
assert j['test_scope']=='test-only-receipt-bound-immutable-group-native-full-reach'
assert j['cross_chunk_targets_durably_persisted']==5 and j['offline_wal_leveldb_checked'] is True
assert j['actual_wal_winner_block_states_checked'] is True and j['persistence_deadline_missed'] is False
PY2
  grep -Fq 'PASS 5/5 complete LevelDB targets and matching WAL projection acknowledgements' "$source_run/offline-persistence.txt"
else
  [[ $(grep -c 'DURABLE_PREPHYSICS_PROJECTION_PASS' "$source_run/server.log") == 5 ]]
fi
BOUND_OPEN=BOUND_IMMUTABLE_RUNTIME_OPEN
RESUME_ARGS=()
EXPECTED_PACK=74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8
if [[ "${PNX_TERRA_COLD_EXPECT_AUTHOR95:-false}" == true || "${PNX_TERRA_COLD_EXPECT_AUTHOR117:-false}" == true ]]; then
 [[ "${PNX_TERRA_COLD_EXACT_RESUME:-false}" == true ]]
 if [[ "${PNX_TERRA_COLD_EXPECT_AUTHOR117:-false}" == true ]]; then
  [[ "${PNX_TERRA_COLD_EXPECT_AUTHOR95:-false}" != true ]]
  EXPECTED_PACK=86542d4e4ee1546dca3f51d147151b724866c5e8519127b93e863e7534f08f53
 else
  EXPECTED_PACK=a68ed4fcb36eeba06fb8acf530f639710d57c0b747f7172b9f4fbd153ebe7d6a
 fi
 python3 - "$source_run/runtime-smoke.json" <<'PY3'
import json,sys
j=json.load(open(sys.argv[1]))
assert j['result']=='FUNCTIONAL_ONLY_PASS' and j['test_scope']=='test-only-exact-bound-native-fresh-ordinary-full-reach'
assert j['seed']==20261228 and j['input_profile']=='routed-art'
assert j['cross_chunk_targets_durably_persisted']==5 and j['offline_wal_leveldb_checked'] is True
assert j['actual_wal_winner_block_states_checked'] is True and j['persistence_deadline_missed'] is False
PY3
fi
if [[ "${PNX_TERRA_COLD_EXACT_RESUME:-false}" == true ]]; then
 BOUND_OPEN=BOUND_IMMUTABLE_RESUME_RUNTIME_OPEN
 RESUME_ARGS=(-Dpnxterra.testOnly.realEnvelopeResume=true -Dpnxterra.testOnly.realEnvelopeImmutableNative=true -Dpnxterra.testOnly.realEnvelopeNativeDerived=true)
 grep -Fq 'PASS 5/5 complete LevelDB targets and matching WAL projection acknowledgements' "$source_run/offline-persistence.txt"
fi
grep -Fq "$BOUND_OPEN world=world|20261228|dimension=0" "$source_run/server.log"
src=$(realpath "$(cat "$source_run/runtime-workdir.txt")"); [[ "$out/" != "$src/"* && -d "$src/worlds/world/db" ]]
for marker in .pnxterra-fresh-world-diagnostic .pnxterra-grouped-native-derived-fixture; do [[ -f "$src/$marker" && ! -L "$src/$marker" ]]; done
[[ "$(cat "$src/.pnxterra-fresh-world-diagnostic")" == "$(printf 'pnxterra-fresh-test-v1\n%s' "$src")" ]]
[[ "$(cat "$src/.pnxterra-grouped-native-derived-fixture")" == "$(printf 'pnxterra-grouped-native-derived-v1\n%s' "$src")" ]]
if [[ "${PNX_TERRA_COLD_EXACT_RESUME:-false}" == true ]]; then
 [[ -f "$src/.pnxterra-bound-resume-diagnostic" && ! -L "$src/.pnxterra-bound-resume-diagnostic" ]]
 [[ "$(cat "$src/.pnxterra-bound-resume-diagnostic")" == "$(printf 'pnxterra-bound-resume-v1\n%s' "$src")" ]]
fi
old=("$src"/plugins/PNX-Terra/journal/*.wal); [[ ${#old[@]} == 1 && -s "${old[0]}" && $(sha256sum "${old[0]}" | cut -d' ' -f1) == "$expected" ]]
receipt="${old[0]}.generation-policy"; [[ -f "$receipt" && ! -L "$receipt" && -s "$receipt" ]]
cmp "$adapter" "$src/plugins/PNX-Terra-1.0.0.jar"
python3 - "$core" "$adapter" "$receipt" "$src/plugins/PNX-Terra/config.yml" "$EXPECTED_PACK" <<'PY'
import hashlib,sys
from pathlib import Path
core,adapter,receipt,cfg=map(Path,sys.argv[1:5]);expected_pack=sys.argv[5];lines=receipt.read_text().splitlines();digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert len(lines)==7 and lines[:2]==['pnxterra-generation-policy-v1','immutable-base-v1']
assert lines[2]==hashlib.sha256(b'world|20261228|dimension=0').hexdigest() and lines[3]==expected_pack
assert lines[5]==digest(cfg) and lines[6]==hashlib.sha256(('immutable-base-v1\0'+digest(core)+'\0'+digest(adapter)).encode('ascii')).hexdigest()
PY
[[ "${JAVA_TOOL_OPTIONS:-}" != *boundImmutablePolicy* && "${JAVA_TOOL_OPTIONS:-}" != *boundImmutableOptimized* ]]
port=${PNX_TERRA_RESTART_PORT:-19831};[[ "$port" =~ ^[0-9]{4,5}$ && "$port" -ge 1024 && "$port" -le 65534 ]]
cpus=${PNX_TERRA_ACTIVE_PROCESSORS:-3};[[ "$cpus" =~ ^[1-9][0-9]?$ ]]
# Filesystem quota is verified again by the real journal. No disk-budget override.
mkdir "$out";cd "$out";mkdir -p plugins/PNX-Terra/journal probe verify-classes before-db after-db
cp -a "$src/worlds" .;cp -a "$src/worlds/world/db/." before-db/
cp -a "$src/plugins/PNX-Terra/"{packs,addons,config.yml} plugins/PNX-Terra/
cp "$adapter" plugins/PNX-Terra-1.0.0.jar
cp "${old[0]}" "$receipt" plugins/PNX-Terra/journal/;wal="$out/plugins/PNX-Terra/journal/$(basename "${old[0]}")"
sed -E "s/^server-port=.*/server-port=$port/;s/^server-portv6=.*/server-portv6=$((port+1))/" "$src/server.properties" >server.properties
sed -E "s/^  port: .*/  port: $port/" "$src/pnx.yml" >pnx.yml
printf 'pnxterra-fresh-test-v1\n%s\n' "$(pwd -P)" >.pnxterra-fresh-world-diagnostic
printf 'pnxterra-grouped-native-derived-v1\n%s\n' "$(pwd -P)" >.pnxterra-grouped-native-derived-fixture
if [[ "${PNX_TERRA_COLD_EXACT_RESUME:-false}" == true ]]; then
 printf 'pnxterra-bound-resume-v1\n%s\n' "$(pwd -P)" >.pnxterra-bound-resume-diagnostic
fi
sha256sum "$core" "$adapter" "${old[0]}" "$receipt" >input.sha256
javac -proc:none --release 21 -cp "$core" -d probe "$here/SmokeRestartProbe.java"
javac -proc:none -cp "$core:$adapter" -d verify-classes "$here/VerifySmokePersistence.java" "$here/InspectCrashWalPrefix.java"
java -Xmx192m -XX:ActiveProcessorCount=1 -cp verify-classes InspectCrashWalPrefix "$wal" >input-wal-crc.txt
grep -Fxq 'acks=5' input-wal-crc.txt; grep -Fxq 'started=1365' input-wal-crc.txt; grep -Fxq 'completed=1365' input-wal-crc.txt; grep -Fxq 'torn_tail_bytes=0' input-wal-crc.txt
if [[ "${PNX_TERRA_COLD_VERIFIED_STOPPED_SOURCE:-false}" == true ]]; then
  java -Xmx1800m -XX:ActiveProcessorCount=1 -Dpnx.verify.physicalBlocks=true -Dpnx.verify.verbosePhysicalFailures=true -Dpnx.verify.legacyWithoutProjection=false -cp "$out/verify-classes:$core:$adapter" org.powernukkitx.terra.crosschunk.journal.VerifySmokePersistence "$wal" 'world|20261228|dimension=0' 0 0 256 "$out/before-db" >strict-source-before-boot.txt
  grep -Fq 'PASS 5/5 complete LevelDB targets and matching WAL projection acknowledgements' strict-source-before-boot.txt
fi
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
TRACE_ARGS=()
if grep -Fq -- '-Dpnxterra.testOnly.traceNativeGravel=true' "$source_run/server.log";then TRACE_ARGS+=(-Dpnxterra.testOnly.traceNativeGravel=true);fi
java "${TRACE_ARGS[@]}" "${RESUME_ARGS[@]}" -Xms512m -Xmx2560m -XX:+UseG1GC -XX:ActiveProcessorCount="$cpus" \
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
until grep -Fq 'RESTART COMPLETE 5/5' server.log;do
 kill -0 "$pid" && ((SECONDS-start<420)) || { tail -30 server.log;exit 1; }
 if grep -Eq 'RESTART FAILED|Cannot open durable|Failed to load chunk|Failed to generate structure at|Chunk generation task .* failed' server.log;then tail -25 server.log;exit 1;fi
 sleep 1
done
printf 'complete_seconds=%s\n' "$((SECONDS-start))" >runner-status.txt
# In a loaded-world restart all five may already be COMPLETE; explicitly verify
# actual bound journal recovery OPEN (not merely raw chunk load and cached state).
grep -Fq "$BOUND_OPEN" server.log || { echo 'Missing actual bound journal open' >&2;exit 1; }
grep -Fq 'GROUPED_NATIVE_COLD_RECOVERY_COMPLETE' server.log
printf 'stop\n' >&3; for i in {1..45};do kill -0 "$pid" 2>/dev/null||break;sleep 1;done
! kill -0 "$pid" 2>/dev/null;wait "$pid";trap - EXIT; exec 3>&-
printf 'child_exit=0\n' >>runner-status.txt
! grep -Eq 'Anchor population durably completed|RESTART FAILED' server.log
cmp "${old[0]}" "$wal";cmp "$receipt" "$wal.generation-policy";sha256sum -c input.sha256
cp -a worlds/world/db/. after-db/
cp="$out/verify-classes:$core:$adapter"
# Independent verifier uses copied stopped DBs only. Preserve both strict verdicts.
for mode in before after;do
 set +e;java -Xmx1800m -XX:ActiveProcessorCount=1 -Dpnx.verify.physicalBlocks=true -Dpnx.verify.verbosePhysicalFailures=true -Dpnx.verify.legacyWithoutProjection=false -cp "$cp" org.powernukkitx.terra.crosschunk.journal.VerifySmokePersistence "$wal" 'world|20261228|dimension=0' 0 0 256 "$out/$mode-db" >"$mode-strict.txt" 2>"$mode-strict.err";rc=$?;set -e
 printf '%s_strict_exit=%s\n' "$mode" "$rc" >>runner-status.txt
 if ((rc!=0));then grep -q 'physical WAL winner mismatch' "$mode-strict.err";grep '^PHYSICAL_MISMATCH ' "$mode-strict.txt" >"$mode-strict-mismatches.txt";else : >"$mode-strict-mismatches.txt";fi
done
cmp before-strict-mismatches.txt after-strict-mismatches.txt
java -Xmx1800m -XX:ActiveProcessorCount=1 -Dpnx.verify.physicalBlocks=false -Dpnx.verify.legacyWithoutProjection=false -cp "$cp" org.powernukkitx.terra.crosschunk.journal.VerifySmokePersistence "$wal" 'world|20261228|dimension=0' 0 0 256 "$out/before-db" "$out/after-db" >fingerprints.txt
grep -Fq 'PASS 5/5 matching before/after LevelDB terrain fingerprints' fingerprints.txt
if [[ -s before-strict-mismatches.txt ]]; then
 # If the source has actual native trace proof, explain exactly the observed set;
 # do not weaken the strict verdict or allow unexplained changes.
 if grep -q 'NATIVE_GRAVEL_' "$source_run/server.log";then
   python3 "$here/explain-native-gravel-trace.py" "$source_run/server.log" before-strict-mismatches.txt --world world >physics-explanation.txt
 fi
 echo 'BOUND_NATIVE_COLD_FINGERPRINTS_MATCH strict physical winner comparison remains FAIL' | tee final-result.txt
 exit 1
fi
echo 'BOUND_NATIVE_COLD_STRICT_PASS exact WAL/receipt, five raw terrain hashes, no repeat' | tee final-result.txt
}
