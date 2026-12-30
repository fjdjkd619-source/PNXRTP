#!/usr/bin/env bash
# Kill only the known child of a new marked, test-only exact Study11 runtime.
# Intentionally produces a failed smoke, never a successful source receipt.
{
set -Eeuo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
core=$(realpath "${PNX_JAR:?core jar}");adapter=$(realpath "${ADAPTER_JAR:?V9 fixture jar}");pack=$(realpath "${PACK_DIR:?exact Study11 pack}")
out=$(realpath -m "${1:?fresh disposable output}")
[[ ! -e "$out" && $(sha256sum "$core"|cut -d' ' -f1) == ca4435d62cec3087fb92eb80e5312761349c8d91cbd7d03a0186e8916e94851d && $(sha256sum "$adapter"|cut -d' ' -f1) == 5aa4551f747b04b27299c4ce71dd6a799a98db71680d7d38d950d4040fc3b1b7 ]]
mkdir -p "$out/tmp"
export TMPDIR="$out/tmp" JAVA_TOOL_OPTIONS='-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -Dpnxterra.testOnly.verifyDurableProjection=true -Dpnx.verify.verbosePhysicalFailures=true'
export PNX_TERRA_ACTIVE_PROCESSORS=3 PNX_TERRA_SMOKE_PORT=19148
bash "$here/run-runtime-smoke.sh" --server-jar "$core" --adapter-jar "$adapter" --config-pack "$pack" --output "$out/smoke" --seed 20261228 --art-r16 --diagnostic-art-immutable-group-native > "$out/runner.log" 2>&1 & runner=$!
cleanup(){ rc=$?;trap - EXIT;if kill -0 "$runner" 2>/dev/null;then kill -TERM "$runner";wait "$runner"||true;fi;exit "$rc";}
trap cleanup EXIT
start=$SECONDS;while kill -0 "$runner" 2>/dev/null && ((SECONDS-start<240));do
 if [[ -s "$out/smoke/server.pid" && -s "$out/smoke/server.log" ]];then
   anchors=$(grep -c 'Anchor population durably completed' "$out/smoke/server.log"||true)
   if (( anchors>=350 && anchors<900 ));then
     pid=$(cat "$out/smoke/server.pid");work=$(realpath "$(cat "$out/smoke/runtime-workdir.txt")")
     [[ "$work/" == "$out/tmp/"* && "$pid" =~ ^[0-9]+$ && $(awk '/^PPid:/{print $2}' "/proc/$pid/status") == "$runner" ]]
     [[ $(readlink -f "/proc/$pid/cwd") == "$work" && $(cat "$work/.pnxterra-fresh-world-diagnostic") == "$(printf 'pnxterra-fresh-test-v1\n%s' "$work")" ]]
     [[ $(cat "$work/.pnxterra-grouped-native-derived-fixture") == "$(printf 'pnxterra-grouped-native-derived-v1\n%s' "$work")" ]]
     tr '\0' '\n' < "/proc/$pid/cmdline" | grep -Fx "$core" >/dev/null
     ! grep -Fq 'Cross-chunk target persisted chunk=' "$out/smoke/server.log"
     printf 'controlled_crash_before_ack=true\nobserved_completed_anchors=%s\nphase=cross_chunk_target_persistence\nchild_pid=%s\nutc=%s\n' "$anchors" "$pid" "$(date -u +%FT%TZ)" > "$out/controlled-crash.txt"
     kill -KILL "$pid";break
   fi
 fi
 sleep .1
done
[[ -s "$out/controlled-crash.txt" ]]
status=0;wait "$runner"||status=$?;trap - EXIT
[[ "$status" != 0 && $(cat "$out/smoke/server.exit") == 137 && ! -f "$out/smoke/runtime-smoke.json" ]]
wal=("$work"/plugins/PNX-Terra/journal/*.wal);[[ ${#wal[@]} == 1 && -s "${wal[0]}" ]]
printf 'runner_exit=%s\nchild_exit=137\n' "$status" >> "$out/controlled-crash.txt"
sha256sum "${wal[0]}" >> "$out/controlled-crash.txt";cat "$out/controlled-crash.txt"
}
