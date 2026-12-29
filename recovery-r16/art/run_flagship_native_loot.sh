#!/usr/bin/env bash
# Exact actor-only WAL fixture to actual native PNX LevelDB chest/spawner test.
# Never touch a working world. Inputs are a disposable stopped fixture, verified
# compiled actor-WAL and exact Core/adapter jars. Fresh output only.
{
set -Eeuo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
A=$(realpath "${PNX_JAR:?core jar}");B=$(realpath "${ADAPTER_JAR:?adapter jar}")
source=$(realpath "${1:?verified disposable source fixture root}")
wal=$(realpath "${2:?compiled actor-only WAL}")
expected="${3:?expected SHA256 of actor WAL}"
out=$(realpath -m "${4:?fresh output directory}")
[[ ! -e "$out" && "$out/" != "$source/"* && "$source/" != "$out/"* ]]
[[ $(sha256sum "$wal"|cut -d' ' -f1) == "$expected" && "$expected" =~ ^[0-9a-f]{64}$ ]]
[[ -d "$source/plugins/PNX-Terra/packs/OVERWORLD" && -f "$source/worlds/world/config.json" ]]
mkdir "$out";cd "$out"
mkdir -p plugins/PNX-Terra/packs fixture worlds/world classes
cp "$source/pnx.yml" "$source/server.properties" .
# Use explicit configured generator; level-type alone is insufficient in PNX.
sed -i 's/^server-port=.*/server-port=19142/;s/^server-portv6=.*/server-portv6=19143/;s/^level-type=.*/level-type=FLAT/' server.properties
cp "$source/plugins/PNX-Terra/config.yml" plugins/PNX-Terra/
cp -r "$source/plugins/PNX-Terra/packs/OVERWORLD" plugins/PNX-Terra/packs/
cp "$B" plugins/PNX-Terra-1.0.0.jar;cp "$wal" fixture/actors.wal
python3 - "$source/worlds/world/config.json" <<'PY'
import json,sys,pathlib
j=json.load(open(sys.argv[1]));j['generators']['0']['name']='flat';j['generators']['0']['preset']={}
pathlib.Path('worlds/world/config.json').write_text(json.dumps(j,indent=2))
PY
javac --release 21 -proc:none -cp "$A:$B" -d classes "$here/FlagshipNativeLootProbe.java"
cat > classes/plugin.yml <<'YML'
name: RiftNativeLootProbe
version: "1.0.0"
main: org.powernukkitx.terra.validation.FlagshipNativeLootProbe
api: 3.0.0
load: POSTWORLD
depend: [PNX-Terra]
YML
jar cf plugins/RiftNativeLootProbe.jar -C classes .
spawners="${RIFT_LOOT_EXPECTED_SPAWNERS:-2}"; [[ "$spawners" == 2 || "$spawners" == 4 ]]
heap="${RIFT_LOOT_HEAP_MIB:-1536}"; [[ "$heap" =~ ^[0-9]+$ && "$heap" -ge 1536 && "$heap" -le 2560 ]]
for mode in write restart;do
 mkfifo "$mode.console";exec 3<>"$mode.console"
 java -ea -Xms256m "-Xmx${heap}m" -XX:ActiveProcessorCount=2 -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true "-Drift.loot.wal.sha256=$expected" "-Drift.loot.spawners=$spawners" "-Drift.loot.write=$([[ $mode == write ]] && echo true || echo false)" -jar "$A" <"$mode.console" 3>&- >"$mode.log" 2>&1 &
 pid=$!
 cleanup(){
   rc=$?;trap - EXIT
   if kill -0 "$pid" 2>/dev/null;then
     printf 'stop\n' >&3
     for i in {1..20};do kill -0 "$pid" 2>/dev/null || break;sleep 1;done
     if kill -0 "$pid" 2>/dev/null;then kill -TERM "$pid";for i in {1..5};do kill -0 "$pid" 2>/dev/null || break;sleep 1;done;fi
     if kill -0 "$pid" 2>/dev/null;then kill -KILL "$pid";fi
     wait "$pid" || true
   fi
   exit "$rc"
 }
 trap cleanup EXIT
 start=$SECONDS
 until grep -Fq "RIFT_NATIVE_LOOT_${mode^^}_PASS" "$mode.log";do
  if grep -Fq RIFT_LOOT_FAILURE "$mode.log" || ! kill -0 "$pid" 2>/dev/null || (( SECONDS-start>=120 ));then tail -30 "$mode.log";exit 1;fi
  sleep 1
 done
 grep -F "RIFT_NATIVE_LOOT_${mode^^}_PASS" "$mode.log"
 printf 'stop\n' >&3
 for i in {1..30};do kill -0 "$pid" 2>/dev/null || break;sleep 1;done
 if kill -0 "$pid" 2>/dev/null;then echo timeout;exit 1;fi
 wait "$pid";trap - EXIT;exec 3>&-
done
[[ $(sha256sum fixture/actors.wal|cut -d' ' -f1) == "$expected" ]]
echo "FLAGSHIP_NATIVE_LOOT_FIXTURE_PASS exact_actor_wal=$expected"
}
