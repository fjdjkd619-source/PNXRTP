#!/usr/bin/env bash
# Exact disposable Stage69 stored-before-ACK boundary. Kill only the child
# started here, after the diagnostic adapter reports actual durable save.
{
set -Eeuo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")"&&pwd)
core=$(realpath "${PNX_JAR:?core jar}");adapter=$(realpath "${CRASH_HOOK_JAR:?test-only hook jar}")
source=$(realpath "${1:?strict successful Stage69 smoke evidence directory}")
prefix=$(realpath "${2:?exact previously CRC-verified prefix WAL}")
out=$(realpath -m "${3:?fresh output directory}")
[[ $(sha256sum "$core"|cut -d' ' -f1) == 84867ac7440a250ae897dc9115df08aae9d377b6910eecced937587dee46ed6a ]]
[[ $(sha256sum "$adapter"|cut -d' ' -f1) == 8779f6bfd1eb1c1630770643868ae593525815a0e262616b447878283f98a408 ]]
[[ $(sha256sum "$prefix"|cut -d' ' -f1) == a48b71842a7c9801f6f9c010dbf2b062f0f6a529d46539b4079d85ef5da2977e ]]
[[ -z "${JAVA_TOOL_OPTIONS:-}${JDK_JAVA_OPTIONS:-}${_JAVA_OPTIONS:-}" ]]
src=$(realpath "$(cat "$source/runtime-workdir.txt")")
[[ ! -e "$out" && "$out/" != "$src/"* ]]
grep -Fxq 'child_exit=0' "$source/runner-status.txt"
orig=("$src"/plugins/PNX-Terra/journal/*.wal)
[[ ${#orig[@]} == 1 && $(sha256sum "${orig[0]}"|cut -d' ' -f1) == 1f4b17872d37cf6ee3bd5299728916faa700de0862790d20d511b0e194c720df ]]
mkdir "$out";cd "$out"
mkdir -p plugins/PNX-Terra/journal classes inspect
cp -a "$src/"{worlds,pnx.yml,server.properties} .
cp -a "$src/plugins/PNX-Terra/"{packs,config.yml} plugins/PNX-Terra/
cp "$adapter" plugins/PNX-Terra-1.0.0.jar
wal="$out/plugins/PNX-Terra/journal/$(basename "${orig[0]}")";cp "$prefix" "$wal"
printf 'pnxterra-fresh-test-v1\n%s\n' "$(pwd -P)" > .pnxterra-fresh-world-diagnostic
printf 'pnxterra-grouped-native-derived-v1\n%s\n' "$(pwd -P)" > .pnxterra-grouped-native-derived-fixture
sed -i 's/^server-port=.*/server-port=19148/;s/^server-portv6=.*/server-portv6=19149/;s/^server-ip=.*/server-ip=127.0.0.1/' server.properties
javac -proc:none --release 21 -cp "$core" -d classes "$here/SmokePublicationProbe.java"
javac -proc:none -d inspect "$here/InspectCrashWalPrefix.java"
java -Xmx256m -cp inspect InspectCrashWalPrefix "$wal" > before-prefix.txt
grep -Fxq 'frames=328144' before-prefix.txt;grep -Fxq 'acks=4' before-prefix.txt
cat >classes/plugin.yml <<'YAML'
name: PublicationProbe
version: '1.0.0'
main: org.powernukkitx.terra.validation.SmokePublicationProbe
api: 3.0.0
load: POSTWORLD
depend: [PNX-Terra]
YAML
jar cf plugins/PublicationProbe.jar -C classes .
mkfifo console.in;exec 3<>console.in
java -Xms512m -Xmx2560m -XX:ActiveProcessorCount=3 -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true \
 -Dpnx.terra.smoke.generate-neighbors=true -Dpnx.terra.smoke.target-chunk-x=0 -Dpnx.terra.smoke.target-chunk-z=0 \
 -Dpnxterra.testOnly.stableAnchorTerrain=true -Dpnxterra.testOnly.groupedAnchorPlacement=true \
 -Dpnxterra.testOnly.groupedNativeDerivedFixture=true -Dpnxterra.testOnly.groupedNativeColdRecovery=true \
 -Dpnxterra.testOnly.groupedNativeColdPlan=true -Dpnxterra.testOnly.bufferedNativeColdRead=true \
 -Dpnxterra.testOnly.groupedNativeColdBorrow=true -Dpnxterra.testOnly.verifyDurableProjection=true \
 -Dpnxterra.testOnly.pauseAfterEastSave=true -jar "$core" <console.in 3>&- >server.log 2>&1 &
pid=$!;echo "$pid" >server.pid
cleanup(){ rc=$?;trap - EXIT;if kill -0 "$pid" 2>/dev/null;then kill -TERM "$pid";for i in {1..5};do kill -0 "$pid" 2>/dev/null||break;sleep 1;done;if kill -0 "$pid" 2>/dev/null;then kill -KILL "$pid";fi;wait "$pid"||true;fi;exit "$rc";}
trap cleanup EXIT
start=$SECONDS
until grep -Fq 'PAUSE_AFTER_DURABLE_EAST_SAVE_BEFORE_ACK 646dd0204933925edff2fe7808f6c889f2e028dc71bac5de9cdd4fd3d125cb5f' server.log;do
 kill -0 "$pid"&&((SECONDS-start<420))||{ tail -30 server.log;exit 1; }
 ! grep -Eq 'PUBLICATION FAILED|PermanentGenerationException|Cannot open durable Terra|Durable target persistence failed|PUBLICATION_READY 1,0' server.log||{ tail -40 server.log;exit 1; }
 sleep 1
done
! grep -Eq 'PUBLICATION_READY 1,0|Anchor population durably completed' server.log
cmp "$prefix" "$wal"
# The pid is only the JVM started in this disposable output folder.
kill -KILL "$pid";rc=0;wait "$pid"||rc=$?;[[ $rc == 137 ]];trap - EXIT
cmp "$prefix" "$wal"
java -Xmx256m -cp inspect InspectCrashWalPrefix "$wal" > after-prefix.txt
cmp before-prefix.txt after-prefix.txt
printf 'child_exit=137\ncrash_boundary=after_durable_save_before_ack\nseconds=%s\n' "$((SECONDS-start))" > crash-status.txt
cat crash-status.txt
}
