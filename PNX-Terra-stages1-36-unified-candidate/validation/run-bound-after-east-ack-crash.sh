#!/usr/bin/env bash
# External SIGKILL only for a separately started, marked disposable Java child
# paused after East's durable ACK and before returning to the Level tick.
{
set -Eeuo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
core=$(realpath "${PNX_JAR:?trace Core}"); adapter=$(realpath "${ADAPTER_JAR:?after-ACK diagnostic adapter}"); pack=$(realpath "${R16_PACK:?exact routed-art folder}")
out=$(realpath -m "${1:?new output directory}"); expected_adapter=${2:?exact after-ACK adapter SHA};[[ ! -e "$out" && "$expected_adapter" =~ ^[0-9a-f]{64}$ && $(sha256sum "$adapter"|cut -d' ' -f1) == "$expected_adapter" ]]
[[ $(sha256sum "$core"|cut -d' ' -f1) == 4608c8f474ba4c3e17fac610d5701ca6f03be3dbb6aa7b2e13a0c33c1bbe155d ]]
javap -p -classpath "$adapter" org.powernukkitx.terra.crosschunk.finalize.ChunkFinalizationCoordinator | grep -q 'pauseAfterEastAckDiagnostic'
mkdir "$out" "$out/tmp";export TMPDIR="$out/tmp" PNX_TERRA_ACTIVE_PROCESSORS=3 PNX_TERRA_SMOKE_PORT=19835 PNX_TERRA_SMOKE_TARGET_CHUNK_X=0 PNX_TERRA_SMOKE_TARGET_CHUNK_Z=0
export JAVA_TOOL_OPTIONS='-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -Dpnxterra.testOnly.verifyDurableProjection=true -Dpnxterra.testOnly.traceNativeGravel=true -Dpnxterra.testOnly.pauseAfterEastAck=true'
bash "$here/run-runtime-smoke.sh" --server-jar "$core" --adapter-jar "$adapter" --config-pack "$pack" --output "$out/smoke" --seed 20261228 --art-r16 --diagnostic-art-bound-immutable-group-native >"$out/runner.log" 2>&1 & runner=$!
cleanup(){ rc=$?;trap - EXIT;if kill -0 "$runner" 2>/dev/null;then kill -TERM "$runner";wait "$runner"||true;fi;exit "$rc";};trap cleanup EXIT
start=$SECONDS; until [[ -s "$out/smoke/runtime-workdir.txt" ]];do kill -0 "$runner" && ((SECONDS-start<60))||exit 1;sleep 1;done
work=$(realpath "$(cat "$out/smoke/runtime-workdir.txt")");[[ "$work/" == "$out/tmp/"* && -d "$work" && ! -L "$work/.pnxterra-fresh-world-diagnostic" ]]
[[ "$(cat "$work/.pnxterra-fresh-world-diagnostic")" == "$(printf 'pnxterra-fresh-test-v1\n%s' "$work")" ]]
printf 'pnxterra-after-east-ack-v1\n%s\n' "$work" > "$work/.pnxterra-after-east-ack-fixture"
# Do not send any signal unless the exact new fixture entered the durable boundary.
until [[ -s "$work/.pnxterra-after-east-ack-reached" && ! -L "$work/.pnxterra-after-east-ack-reached" ]];do
 kill -0 "$runner" && ((SECONDS-start<480))||{ echo 'No after-ACK marker, no crash injection';exit 1; };sleep 1
done
pid=$(cat "$out/smoke/server.pid");[[ "$pid" =~ ^[0-9]+$ && -d /proc/$pid && $(realpath /proc/$pid/cwd) == "$work" ]]
[[ $(awk '/^PPid:/{print $2}' /proc/$pid/status) == "$runner" ]]
tr '\0' '\n' </proc/$pid/cmdline | grep -Fxq "$core"
grep -Fxq 'world=world|20261228|dimension=0' "$work/.pnxterra-after-east-ack-reached"; grep -Fxq 'target=1,0' "$work/.pnxterra-after-east-ack-reached"
kill -KILL "$pid"
rc=0;wait "$runner"||rc=$?;trap - EXIT
[[ "$rc" != 0 ]];grep -Fxq 'child_exit=137' "$out/smoke/runner-status.txt"
cp "$work/.pnxterra-after-east-ack-reached" "$out/boundary.txt"
wal=("$work"/plugins/PNX-Terra/journal/*.wal);[[ ${#wal[@]} == 1 && -s "${wal[0]}" ]]
mkdir "$out/inspect";javac -proc:none -d "$out/inspect" "$here/InspectCrashWalPrefix.java"
java -Xmx192m -XX:ActiveProcessorCount=1 -cp "$out/inspect" InspectCrashWalPrefix "${wal[0]}" >"$out/crash-prefix.txt"
grep -Fxq 'torn_tail_bytes=0' "$out/crash-prefix.txt"
python3 - "$here/compare-stopped-wal-projections.py" "${wal[0]}" "$out/boundary.txt" <<'PY'
import importlib.util,sys,pathlib
s=importlib.util.spec_from_file_location('wal_projection',sys.argv[1]);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
world,counts,hist,ack,unfinished=m.scan(sys.argv[2],256);digest=pathlib.Path(sys.argv[3]).read_text().split('digest=')[1].strip().encode()
assert world==b'world|20261228|dimension=0' and ack.get((1,0))==digest, 'East actual durable ACK missing'
print('BOUND_EAST_AFTER_ACK_CRASH_PREFIX', 'ack_count',len(ack),'completed',len(hist),'unfinished',unfinished)
PY
printf 'isolated_crash_exit=137\nboundary=after_east_ack_before_level_tick\nseconds=%s\n' "$((SECONDS-start))" >"$out/crash-status.txt"
cat "$out/crash-status.txt"
}
