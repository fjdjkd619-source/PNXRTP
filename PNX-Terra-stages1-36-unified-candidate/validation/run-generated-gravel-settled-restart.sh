#!/usr/bin/env bash
# This deliberately retains the strict FAIL verdict after controlled native physics.
# Only verifies exact trace-explained mutation survival in a second disposable copy.
{
set -Eeuo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
src=$(realpath "${1:?stopped generated gravel controlled source}")
out=$(realpath -m "${2:?fresh separate output}")
core=$(realpath "${PNX_JAR:?trace Core}");adapter=$(realpath "${ADAPTER_JAR:?V9 adapter}")
expected=415478d18527f03ee51879e5cd47160b7e3116902243418bfebbb708b250e894
[[ ! -e "$out" && "$out/" != "$src/"* && "$src/" != "$out/"* ]]
[[ ! -d /proc/$(cat "$src/server.pid") ]]
[[ $(cat "$src/.pnxterra-generated-gravel-copy") == "$(printf 'generated-gravel-copy-v1\n%s' "$src")" ]]
[[ $(sha256sum "$core"|cut -d' ' -f1) == a8848044bfddfb01d6e013ec958097698f1463489f151573cb57d24dd52b596b ]]
[[ $(sha256sum "$adapter"|cut -d' ' -f1) == 547631eb3c57f8f1099ccafa5e6627980bf3376bd11a9c3629b04974dba0cb23 ]]
old=("$src"/plugins/PNX-Terra/journal/*.wal);[[ ${#old[@]} == 1 && $(sha256sum "${old[0]}"|cut -d' ' -f1) == "$expected" ]]
grep -q GENERATED_GRAVEL_TRANSITION_PASS "$src/server.log";! grep -q GENERATED_GRAVEL_FAILURE "$src/server.log"
cmp "$src/strict-mismatches.txt" "$here/evidence/routed-art-runtime/study11-v9-strict-mismatches.txt"
python3 "$here/explain-native-gravel-trace.py" "$src/server.log" "$src/strict-mismatches.txt" --world world
mkdir "$out";cd "$out";cp -a "$src/worlds" "$src/pnx.yml" "$src/server.properties" .
mkdir -p plugins/PNX-Terra/journal classes verify-classes
cp -a "$src/plugins/PNX-Terra/packs" "$src/plugins/PNX-Terra/config.yml" plugins/PNX-Terra/
cp "${old[0]}" plugins/PNX-Terra/journal/;cp "$adapter" plugins/PNX-Terra-1.0.0.jar
printf 'pnxterra-grouped-native-derived-v1\n%s\n' "$(pwd -P)" > .pnxterra-grouped-native-derived-fixture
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
 -Dpnxterra.testOnly.groupedNativeDerivedFixture=true -Dpnxterra.testOnly.groupedNativeColdRecovery=true \
 -Dpnxterra.testOnly.groupedNativeColdPlan=true -Dpnxterra.testOnly.bufferedNativeColdRead=true \
 -Dpnxterra.testOnly.groupedNativeColdBorrow=true -jar "$core" <console.in 3>&- >server.log 2>&1 &
pid=$!;echo "$pid" >server.pid
cleanup(){ rc=$?;trap - EXIT;if kill -0 "$pid" 2>/dev/null;then printf 'stop\n' >&3;for i in {1..20};do kill -0 "$pid" 2>/dev/null||break;sleep 1;done;if kill -0 "$pid" 2>/dev/null;then kill -TERM "$pid";fi;wait "$pid"||true;fi;exit "$rc";}
trap cleanup EXIT
start=$SECONDS;until grep -Fq 'RESTART COMPLETE 5/5' server.log;do kill -0 "$pid"&&((SECONDS-start<420))||{ tail -30 server.log;exit 1; };! grep -q 'RESTART FAILED' server.log||exit 1;sleep 1;done
echo "complete_seconds=$((SECONDS-start))" >runner-status.txt
printf 'stop\n' >&3;for i in {1..45};do kill -0 "$pid" 2>/dev/null||break;sleep 1;done;! kill -0 "$pid" 2>/dev/null;wait "$pid";trap - EXIT
printf 'child_exit=0\n' >>runner-status.txt
! grep -Eq 'Anchor population durably completed|RESTART FAILED' server.log
wal=("$out"/plugins/PNX-Terra/journal/*.wal);[[ ${#wal[@]} == 1 ]];cmp "${old[0]}" "${wal[0]}"
python3 "$here/verify-settled-gravel-restart.py" --java "$(command -v java)" --classpath "$out/verify-classes:$core:$adapter" \
 --original-wal "${old[0]}" --resumed-wal "${wal[0]}" --before-db "$src/worlds/world/db" --after-db "$out/worlds/world/db" \
 --trace-log "$src/server.log" --output "$out/settled-verify" --expected-sha "$expected" | tee "$out/settled-verify-summary.txt"
}
