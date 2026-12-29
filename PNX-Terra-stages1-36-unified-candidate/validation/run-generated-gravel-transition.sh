#!/usr/bin/env bash
# Disposable, exact Study11 synchronous raw prephysics -> actual native gravity experiment.
# Intentionally not a strict persistence PASS, even if the historical pattern reproduces.
{
set -Eeuo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
run=$(realpath "${1:?stopped exact source smoke evidence}")
out=$(realpath -m "${2:?fresh output outside input}")
core=$(realpath "${PNX_JAR:?trace Core}"); adapter=$(realpath "${ADAPTER_JAR:?separate V9 adapter}")
src=$(realpath "$(cat "$run/runtime-workdir.txt")")
[[ -f "$run/server.exit" && $(cat "$run/server.exit") == 0 && ! -d /proc/$(cat "$run/server.pid") ]]
[[ ! -e "$out" && "$out/" != "$src/"* && "$src/" != "$out/"* ]]
grep -Fq '"result": "FUNCTIONAL_ONLY_PASS"' "$run/runtime-smoke.json"
grep -Fq '"test_scope": "test-only-routed-art-immutable-group-native-v5-full-reach"' "$run/runtime-smoke.json"
[[ $(sha256sum "$core"|cut -d' ' -f1) == a8848044bfddfb01d6e013ec958097698f1463489f151573cb57d24dd52b596b ]]
[[ $(sha256sum "$adapter"|cut -d' ' -f1) == 547631eb3c57f8f1099ccafa5e6627980bf3376bd11a9c3629b04974dba0cb23 ]]
old=("$src"/plugins/PNX-Terra/journal/*.wal);[[ ${#old[@]} == 1 && $(sha256sum "${old[0]}"|cut -d' ' -f1) == 415478d18527f03ee51879e5cd47160b7e3116902243418bfebbb708b250e894 ]]
mkdir "$out";cd "$out"
cp -a "$src/worlds" "$src/pnx.yml" "$src/server.properties" .
mkdir -p plugins/PNX-Terra/journal classes
cp -a "$src/plugins/PNX-Terra/packs" "$src/plugins/PNX-Terra/config.yml" plugins/PNX-Terra/
cp "${old[0]}" plugins/PNX-Terra/journal/;cp "$adapter" plugins/PNX-Terra-1.0.0.jar
printf 'pnxterra-grouped-native-derived-v1\n%s\n' "$(pwd -P)" > .pnxterra-grouped-native-derived-fixture
printf 'generated-gravel-copy-v1\n%s\n' "$(pwd -P)" > .pnxterra-generated-gravel-copy
javac -proc:none --release 21 -Xlint:all -Werror -cp "$core" -d classes "$here/GeneratedGravelTransitionProbe.java"
cat >classes/plugin.yml <<'YAML'
name: GeneratedGravelTransitionProbe
version: '1.0.0'
main: org.powernukkitx.terra.validation.GeneratedGravelTransitionProbe
api: 3.0.0
load: POSTWORLD
depend: [PNX-Terra]
YAML
jar cf plugins/GeneratedGravelTransitionProbe.jar -C classes .
sed -i 's/^server-port=.*/server-port=19144/;s/^server-portv6=.*/server-portv6=19145/' server.properties
mkfifo console.in;exec 3<>console.in
java -ea -Xms512m -Xmx2560m -XX:ActiveProcessorCount=3 -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true \
 -Dpnxterra.testOnly.groupedNativeDerivedFixture=true -Dpnxterra.testOnly.groupedNativeColdRecovery=true \
 -Dpnxterra.testOnly.groupedNativeColdPlan=true -Dpnxterra.testOnly.bufferedNativeColdRead=true \
 -Dpnxterra.testOnly.groupedNativeColdBorrow=true -Dpnxterra.testOnly.traceNativeGravel=true \
 -jar "$core" <console.in 3>&- >server.log 2>&1 &
pid=$!;echo "$pid" >server.pid
cleanup(){ rc=$?;trap - EXIT;if kill -0 "$pid" 2>/dev/null;then printf 'stop\n' >&3;for i in {1..20};do kill -0 "$pid" 2>/dev/null||break;sleep 1;done;if kill -0 "$pid" 2>/dev/null;then kill -TERM "$pid";fi;wait "$pid"||true;fi;exit "$rc";}
trap cleanup EXIT
start=$SECONDS;until grep -Eq 'GENERATED_GRAVEL_(TRANSITION_PASS|FAILURE)' server.log;do kill -0 "$pid"&&((SECONDS-start<180))||{ tail -30 server.log;exit 1; };sleep 1;done
printf 'stop\n' >&3;for i in {1..45};do kill -0 "$pid" 2>/dev/null||break;sleep 1;done;! kill -0 "$pid" 2>/dev/null;wait "$pid";trap - EXIT
cmp "${old[0]}" plugins/PNX-Terra/journal/*.wal
! grep -Eq 'Anchor population durably completed|GENERATED_GRAVEL_FAILURE' server.log
grep -Eq 'GENERATED_GRAVEL_TRANSITION_PASS' server.log
grep -E 'GENERATED_GRAVEL_|NATIVE_GRAVEL_(SOURCE|LANDING)' server.log > native-events.txt
cat native-events.txt
}
