#!/usr/bin/env bash
# Continue an intentionally killed exact fresh-generation fixture on a separate copy.
# Full restored runtime still must pass all five physical-WAL checks, unchanged strict gate.
{
set -Eeuo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
run=$(realpath "${1:?controlled failed crash runner}");out=$(realpath -m "${2:?fresh resume copy output}")
src=$(realpath "$(cat "$run/smoke/runtime-workdir.txt")");core=$(realpath "${PNX_JAR:?core}");adapter=$(realpath "${ADAPTER_JAR:?V9}")
[[ ! -e "$out" && "$out/" != "$src/"* && "$src/" != "$out/"* && ! -d /proc/$(cat "$run/smoke/server.pid") ]]
[[ $(sha256sum "$core"|cut -d' ' -f1) == ca4435d62cec3087fb92eb80e5312761349c8d91cbd7d03a0186e8916e94851d && $(sha256sum "$adapter"|cut -d' ' -f1) == 5aa4551f747b04b27299c4ce71dd6a799a98db71680d7d38d950d4040fc3b1b7 ]]
grep -Fxq 'controlled_crash_before_ack=true' "$run/controlled-crash.txt";grep -Fxq 'child_exit=137' "$run/controlled-crash.txt"
[[ $(cat "$run/smoke/server.exit") == 137 && ! -e "$run/smoke/runtime-smoke.json" && $(cat "$src/.pnxterra-fresh-world-diagnostic") == "$(printf 'pnxterra-fresh-test-v1\n%s' "$src")" ]]
old=("$src"/plugins/PNX-Terra/journal/*.wal);[[ ${#old[@]} == 1 ]];sha256sum -c <(tail -1 "$run/controlled-crash.txt")
mkdir "$out";cd "$out";mkdir -p inspect classes verify-classes plugins/PNX-Terra/journal
javac --release 21 -Xlint:all -Werror -d inspect "$here/InspectCrashWalPrefix.java"
java -Xmx256m -cp inspect InspectCrashWalPrefix "${old[0]}" | tee crash-prefix.txt
grep -Fxq 'acks=0' crash-prefix.txt
# Copy only native stopped crash data and exact test inputs. A copied marker is
# never accepted: the source provenance above is required to mint this exact
# disposable continuation marker for the same generation policy.
cp -a "$src/worlds" "$src/pnx.yml" "$src/server.properties" .
cp -a "$src/plugins/PNX-Terra/packs" "$src/plugins/PNX-Terra/config.yml" plugins/PNX-Terra/
cp "${old[0]}" plugins/PNX-Terra/journal/;cp "$adapter" plugins/PNX-Terra-1.0.0.jar
printf 'pnxterra-grouped-native-derived-v1\n%s\n' "$(pwd -P)" > .pnxterra-grouped-native-derived-fixture
printf 'pnxterra-fresh-test-v1\n%s\n' "$(pwd -P)" > .pnxterra-fresh-world-diagnostic
javac -proc:none --release 21 -cp "$core" -d classes "$here/SmokeRestartProbe.java"
javac -proc:none -cp "$core:$adapter" -d verify-classes "$here/VerifySmokePersistence.java"
cat >classes/plugin.yml <<'YAML'
name: ResumeProbe
version: '1.0.0'
main: org.powernukkitx.terra.validation.SmokeRestartProbe
api: 3.0.0
load: POSTWORLD
depend: [PNX-Terra]
YAML
jar cf plugins/ResumeProbe.jar -C classes .
mkfifo console.in;exec 3<>console.in
java -Xms512m -Xmx2560m -XX:ActiveProcessorCount=3 -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true \
 -Dpnx.terra.smoke.generate-neighbors=true -Dpnx.terra.smoke.target-chunk-x=0 -Dpnx.terra.smoke.target-chunk-z=0 \
 -Dpnxterra.testOnly.stableAnchorTerrain=true -Dpnxterra.testOnly.groupedAnchorPlacement=true \
 -Dpnxterra.testOnly.groupedNativeDerivedFixture=true -Dpnxterra.testOnly.groupedNativeColdRecovery=true \
 -Dpnxterra.testOnly.groupedNativeColdPlan=true -Dpnxterra.testOnly.bufferedNativeColdRead=true \
 -Dpnxterra.testOnly.groupedNativeColdBorrow=true -Dpnxterra.testOnly.verifyDurableProjection=true \
 -jar "$core" <console.in 3>&- >server.log 2>&1 &
pid=$!;echo "$pid" >server.pid
cleanup(){ rc=$?;trap - EXIT;if kill -0 "$pid" 2>/dev/null;then printf 'stop\n' >&3;for i in {1..20};do kill -0 "$pid" 2>/dev/null||break;sleep 1;done;if kill -0 "$pid" 2>/dev/null;then kill -TERM "$pid";fi;wait "$pid"||true;fi;exit "$rc";}
trap cleanup EXIT
# COMPLETE futures are not a durable ACK: the first controlled replay
# demonstrated that immediate stop after COMPLETE leaves East missing. Wait
# for all five actual native persistence receipts with the SAME original deadline.
start=$SECONDS
while :;do
  persisted=$(awk '/Cross-chunk target persisted chunk=ChunkPos\[x=-?[0-9]+, z=-?[0-9]+\]/ {sub(/^.*ChunkPos\[x=/, ""); split($0,c,", z="); seen[c[1]+0,c[2]+0]=1} END{print seen[0,0]+seen[-1,0]+seen[1,0]+seen[0,-1]+seen[0,1]}' server.log)
  if ((persisted==5)) && grep -Fq 'RESTART COMPLETE 5/5' server.log; then break;fi
  kill -0 "$pid"&&((SECONDS-start<420))||{ tail -30 server.log;exit 1; }
  ! grep -Eq 'RESTART FAILED|PermanentGenerationException|Cannot open durable Terra' server.log||{ tail -40 server.log;exit 1; }
  sleep 1
done
echo "complete_seconds=$((SECONDS-start))" >runner-status.txt
printf 'stop\n' >&3;for i in {1..45};do kill -0 "$pid" 2>/dev/null||break;sleep 1;done;! kill -0 "$pid" 2>/dev/null;wait "$pid";trap - EXIT
printf 'child_exit=0\n' >>runner-status.txt
wal=("$out"/plugins/PNX-Terra/journal/*.wal);[[ ${#wal[@]} == 1 ]]
prefix=$(sed -n 's/^valid_prefix_bytes=//p' crash-prefix.txt);cmp -n "$prefix" "${old[0]}" "${wal[0]}"
java -Xmx256m -cp inspect InspectCrashWalPrefix "${wal[0]}" | tee resumed-prefix.txt
grep -Fxq 'acks=5' resumed-prefix.txt;grep -Fxq 'torn_tail_bytes=0' resumed-prefix.txt
mkdir verify-tmp
strict_status=0
java -Xmx1800m -XX:ActiveProcessorCount=2 -Djava.io.tmpdir="$out/verify-tmp" -Dpnx.verify.physicalBlocks=true -Dpnx.verify.verbosePhysicalFailures=true -Dpnx.verify.legacyWithoutProjection=false -cp "$out/verify-classes:$core:$adapter" org.powernukkitx.terra.crosschunk.journal.VerifySmokePersistence "${wal[0]}" 'world|20261228|dimension=0' 0 0 256 "$out/worlds/world/db" > offline-verify.txt 2>offline-verify.err || strict_status=$?
printf 'strict_physical_exit=%s\n' "$strict_status" >>runner-status.txt
if ((strict_status!=0));then cat offline-verify.err >&2;exit "$strict_status";fi
[[ $(grep -cE '^Physical WAL/LevelDB .* differences=0$' offline-verify.txt) == 5 ]]
echo 'ACTIVE_GENERATION_CRASH_RESUME_PASS: exact valid WAL prefix retained, full five physical targets' | tee -a runner-status.txt
}
