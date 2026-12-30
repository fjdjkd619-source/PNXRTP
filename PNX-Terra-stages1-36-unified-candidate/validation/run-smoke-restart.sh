#!/usr/bin/env bash
# Exercise the five fixed target requests against an isolated, stopped smoke fixture.
# Never launch on the original world or open the original LevelDB for writing.
{
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
: "${PNX_JAR:?supply the tested Core jar}"
: "${ADAPTER_JAR:?supply the tested adapter jar}"
core=$(realpath "$PNX_JAR")
adapter=$(realpath "$ADAPTER_JAR")
source_run=$(realpath "${1:?stopped smoke evidence directory}")
out=$(realpath -m "${2:?new output directory}")
mode=${3:-restart}
case "$mode" in restart|crash|missing-ack) ;; *) echo "Unknown restart mode" >&2; exit 2 ;; esac
active_processors="${PNX_TERRA_ACTIVE_PROCESSORS:-2}"
[[ "$active_processors" =~ ^[1-9][0-9]?$ ]] || { echo "Invalid PNX_TERRA_ACTIVE_PROCESSORS" >&2; exit 2; }
pid_before=$(cat "$source_run/server.pid")
[[ $pid_before =~ ^[0-9]+$ && ! -d /proc/$pid_before ]] || { echo "Source process may still be active"; exit 2; }
src=$(realpath "$(cat "$source_run/runtime-workdir.txt")")
[[ "$out/" != "$src/"* && ! -e "$out" && -d "$src/worlds/world/db" && -s "$core" && -s "$adapter" ]]
old_log=("$src"/plugins/PNX-Terra/journal/*.wal)
[[ ${#old_log[@]} == 1 && -s ${old_log[0]} && -d "$src/plugins/PNX-Terra/packs" ]]
old=${old_log[0]}
# Allow for the WAL, rebuilt indexes, scratch space, logs and the copied fixture in addition
# to the journal's mandatory headroom. The runtime enforces the physical quota independently.
bytes=$(stat -c%s "$old")
available=$(df --output=avail -B1 "$(dirname "$out")" | tail -1)
fixture=$(du -sb "$src/worlds" "$src/plugins/PNX-Terra/packs" "$adapter" | awk '{total+=$1}END{print total}')
db_bytes=$(du -sb "$src/worlds/world/db" | cut -f1)
(( available > 3758096384 + fixture + db_bytes + 5*bytes + 67108864 )) || { echo "Insufficient space for a separate replay" >&2; exit 1; }
V5_ARGS=()
if [[ "${PNX_TERRA_RESTART_NATIVE_V5:-false}" == true ]]; then
  [[ ( "$mode" == restart || "$mode" == crash ) && "${JAVA_TOOL_OPTIONS:-}" == *-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true* ]] || { echo "V5 restart is isolated test-only" >&2; exit 2; }
  source_proof="$source_run/runtime-smoke.json"
  if [[ ! -s "$source_proof" ]]; then
    # Only an isolated killed copy that already passed the independent full
    # physical readback may inherit the original fresh-run provenance.
    grep -Fxq 'isolated_crash_exit=137' "$source_run/runner-status.txt"
    grep -Fxq 'PASS 5/5 matching before/after LevelDB terrain fingerprints' "$source_run/offline-verify.txt"
    source_proof="$source_run/source-smoke.json"
  fi
  grep -Fq '"test_scope": "test-only-routed-art-immutable-group-native-v5-full-reach"' "$source_proof"
  grep -Fq '"result": "FUNCTIONAL_ONLY_PASS"' "$source_proof"
  [[ -f "$src/.pnxterra-grouped-native-derived-fixture" && ! -L "$src/.pnxterra-grouped-native-derived-fixture" ]]
  [[ "$(cat "$src/.pnxterra-grouped-native-derived-fixture")" == "$(printf 'pnxterra-grouped-native-derived-v1\n%s' "$src")" ]]
  unzip -Z1 "$adapter" | grep -Fx org/powernukkitx/terra/crosschunk/journal/FixtureGroupedLevelDbDerivedIndex.class >/dev/null
  V5_ARGS=(-Dpnxterra.testOnly.groupedNativeDerivedFixture=true)
  if [[ "${PNX_TERRA_RESTART_NATIVE_COLD_GROUP:-false}" == true ]]; then
    javap -p -classpath "$adapter" org.powernukkitx.terra.crosschunk.journal.FixtureGroupedLevelDbDerivedIndex | grep -F 'void beginColdRecovery()' >/dev/null || {
      echo "Separate V6 cold-replay diagnostic adapter required" >&2; exit 2;
    }
    V5_ARGS+=(-Dpnxterra.testOnly.groupedNativeColdRecovery=true)
    if [[ "${PNX_TERRA_RESTART_NATIVE_COLD_PLAN:-false}" == true ]]; then
      javap -p -classpath "$adapter" org.powernukkitx.terra.crosschunk.journal.PlacementJournal | grep -F 'void replayColdPlan(' >/dev/null || {
        echo "Separate V7 cold planning diagnostic adapter required" >&2; exit 2;
      }
      V5_ARGS+=(-Dpnxterra.testOnly.groupedNativeColdPlan=true)
      if [[ "${PNX_TERRA_RESTART_NATIVE_BUFFERED_READ:-false}" == true ]]; then
        javap -p -c -classpath "$adapter" org.powernukkitx.terra.crosschunk.journal.PlacementJournal | grep -F 'pnxterra.testOnly.bufferedNativeColdRead' >/dev/null || {
          echo "Separate V8 buffered replay diagnostic adapter required" >&2; exit 2;
        }
        V5_ARGS+=(-Dpnxterra.testOnly.bufferedNativeColdRead=true)
        if [[ "${PNX_TERRA_RESTART_NATIVE_BORROW_ENVELOPE:-false}" == true ]]; then
          javap -p -classpath "$adapter" org.powernukkitx.terra.crosschunk.journal.JournalHeapBudget | grep -F 'borrowRecoveryEnvelopeForTest(' >/dev/null || {
            echo "Separate V9 scoped envelope diagnostic adapter required" >&2; exit 2;
          }
          V5_ARGS+=(-Dpnxterra.testOnly.groupedNativeColdBorrow=true)
        fi
      elif [[ "${PNX_TERRA_RESTART_NATIVE_BORROW_ENVELOPE:-false}" == true ]]; then
        echo "V9 requires the explicit V8 buffered fixture" >&2;exit 2
      fi
    elif [[ "${PNX_TERRA_RESTART_NATIVE_BUFFERED_READ:-false}" == true ]]; then
      echo "V8 buffered read requires V7 cold planning" >&2; exit 2
    fi
  elif [[ "${PNX_TERRA_RESTART_NATIVE_COLD_PLAN:-false}" == true ]]; then
    echo "V7 cold planning requires V6 replay grouping" >&2; exit 2
  fi
elif [[ "${PNX_TERRA_RESTART_NATIVE_COLD_GROUP:-false}" == true ]]; then
  echo "Cold grouped replay requires the explicit native diagnostic" >&2; exit 2
fi
mkdir "$out"
cd "$out"
if (( ${#V5_ARGS[@]} )); then
  printf 'pnxterra-grouped-native-derived-v1\n%s\n' "$(pwd -P)" > .pnxterra-grouped-native-derived-fixture
  cp "$source_proof" source-smoke.json
fi
mkdir -p plugins/PNX-Terra/journal
cp -a "$src"/{pnx.yml,server.properties,worlds} .
cp -a "$src/plugins/PNX-Terra/"{packs,config.yml} plugins/PNX-Terra/
cp "$adapter" plugins/PNX-Terra-1.0.0.jar
wal="plugins/PNX-Terra/journal/$(basename "$old")"
if [[ $mode == missing-ack ]]; then
  # Model interruption between synchronous storage and final acknowledgement. Create a
  # separate, complete-frame WAL prefix, never truncate an existing file.
  python3 - "$old" "$wal" <<'PY'
from pathlib import Path
import struct, sys
with open(sys.argv[1],'rb') as src, open(sys.argv[2],'xb') as dst:
    previous = None
    while header := src.read(8):
        magic,n=struct.unpack('>II', header)
        if magic!=0x50584a31 or not 10<=n<=64*1024*1024: raise ValueError('invalid frame')
        data=src.read(n+4)
        if len(data)!=n+4 or data[0]!=4: raise ValueError('invalid frame')
        if previous: dst.write(previous)
        previous=header+data
    if previous is None or previous[9]!=4: raise ValueError('last frame must be ChunkApplied')
PY
else
  cp "$old" "$wal"
fi
mkdir probe offline-verify
verify_cp="$core:$adapter"
javac -proc:none -J-XX:ActiveProcessorCount=1 -d offline-verify -cp "$verify_cp" "$root/VerifySmokePersistence.java"
javac -proc:none -J-XX:ActiveProcessorCount=1 -d probe -cp "$core" "$root/SmokeRestartProbe.java"
cat >probe/plugin.yml <<'YML'
name: ResumeProbe
version: "1.0.0"
main: org.powernukkitx.terra.validation.SmokeRestartProbe
api: 3.0.0
load: POSTWORLD
depend: [PNX-Terra]
YML
jar cf plugins/ResumeProbe.jar -C probe .
sha256sum "$core" "$adapter" "$old" >input.sha256
pwd >runtime-workdir.txt
mkfifo console.in
exec 3<>console.in
start=$SECONDS
java "${V5_ARGS[@]}" -Xms512m -Xmx2560m -XX:+UseG1GC "-XX:ActiveProcessorCount=$active_processors" -Djava.awt.headless=true \
  -Dpnx.terra.smoke.target-chunk-x="${TARGET_X:-0}" -Dpnx.terra.smoke.target-chunk-z="${TARGET_Z:-0}" \
  "-Xlog:gc*,safepoint:file=gc.log:uptime,level,tags:filecount=2,filesize=8m" \
  -jar "$core" <console.in 3>&- >server.log 2>&1 &
pid=$!
echo "$pid" >server.pid
cleanup() {
  rc=$?
  trap - EXIT
  action=none
  if kill -0 "$pid" 2>/dev/null; then
    action=graceful_stop
    printf 'stop\n' >&3
    for i in {1..60};do kill -0 "$pid" 2>/dev/null || break; sleep 1;done
    if kill -0 "$pid" 2>/dev/null; then
      action=term_after_stop_timeout
      kill -TERM "$pid"
      for i in {1..10};do kill -0 "$pid" 2>/dev/null || break; sleep 1;done
      if kill -0 "$pid" 2>/dev/null;then action=kill_disposable_child_after_term;kill -KILL "$pid";fi
    fi
  fi
  child_status=0; wait "$pid" || child_status=$?
  printf 'runner_exit=%s\ncleanup_action=%s\nchild_exit=%s\n' "$rc" "$action" "$child_status" >>runner-status.txt
  exit "$rc"
}
trap cleanup EXIT
until grep -Fq 'RESTART COMPLETE 5/5' server.log; do
  kill -0 "$pid" && (( SECONDS - start < 420 )) || { echo "RESTART strict420 deadline or child exit without 5/5" >&2; tail -20 server.log;exit 1; }
  if grep -Eq 'RESTART FAILED|Cannot open durable|Failed to load chunk|Failed to generate structure at|Chunk generation task .* failed' server.log;then tail -25 server.log;exit 1;fi
  sleep 1
done
echo "complete_seconds=$((SECONDS-start))" >runner-status.txt
if [[ $mode == crash ]]; then
  # The pid is the child started above, on a new disposable copy and after all five requests.
  kill -KILL "$pid"
  rc=0;wait "$pid" || rc=$?
  [[ $rc == 137 ]]
  echo 'isolated_crash_exit=137' >>runner-status.txt
else
  printf 'status\n' >&3
  sleep 3
  stop=$SECONDS
  printf 'stop\n' >&3
  while kill -0 "$pid" 2>/dev/null; do
    (( SECONDS - stop < 60 )) || { echo "Shutdown timeout" >&2; exit 1; }
    sleep 1
  done
  wait "$pid"
  echo "stop_seconds=$((SECONDS-stop))" >>runner-status.txt
fi
trap - EXIT
if grep -Eq 'Anchor population durably completed|Terra population failed|Failed to generate structure at|Chunk generation task .* failed|Durable target persistence failed|Shutdown waiting.*Timed out|RESTART FAILED' server.log; then
  echo "Repeated population or runtime failure" >&2; exit 1
fi
cmp "$old" "$wal"
# Read the runtime's actual journal identity and pack reach, not a hard-coded
# seed or a best-case bound for a different version of Fantasy. Ambiguity fails.
mapfile -t world_keys < <(sed -n 's/.*Placement journal recovered world=\([^ ]*\) walBytes=.*/\1/p' server.log | sort -u)
mapfile -t reaches < <(sed -n 's/.*ConfigPack ready: id=overworld generationStages=[0-9][0-9]* dependencyReach=\([0-9][0-9]*\).*/\1/p' server.log | sort -u)
[[ ${#world_keys[@]} == 1 && ${#reaches[@]} == 1 ]] || { echo "Missing or ambiguous restart world key or dependency reach" >&2; exit 1; }
# iq80 can write even during recovery for a nominal read. VerifySmokePersistence
# opens one disposable copy at a time; keep temp space on the checked filesystem.
java -Xmx2560m "-XX:ActiveProcessorCount=$active_processors" "-Djava.io.tmpdir=$out/offline-verify" \
  -Dpnx.verify.physicalBlocks=true -Dpnx.verify.legacyWithoutProjection=false -cp "$out/offline-verify:$verify_cp" \
  org.powernukkitx.terra.crosschunk.journal.VerifySmokePersistence \
  "$wal" "${world_keys[0]}" "${TARGET_X:-0}" "${TARGET_Z:-0}" "${reaches[0]}" \
  "$src/worlds/world/db" "$out/worlds/world/db" >offline-verify.txt
test "$(grep -cE '^Physical WAL/LevelDB .* differences=0$' offline-verify.txt)" -eq 10 || { echo "Missing before/after five-target physical map evidence" >&2; exit 1; }
cat runner-status.txt
grep -E 'Placement journal recovered|RESUMED |RESTART COMPLETE|Cross-chunk target persisted' server.log
tail -1 offline-verify.txt
echo "PASS $mode: identical WAL, five matching on-disk targets, no repeat population"
}
