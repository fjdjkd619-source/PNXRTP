#!/usr/bin/env bash
# Resume an explicitly stopped, disposable runtime-smoke copy. Never target a server/world in use.
set -euo pipefail
[[ $# == 6 ]] || { echo "Usage: $0 JDK_HOME CORE.jar ADAPTER.jar STOPPED_SMOKE_OUTPUT WAL_SHA256 NEW_OUTPUT" >&2; exit 2; }
j=$(realpath "$1");core=$(realpath "$2");adapter=$(realpath "$3");evidence=$(realpath "$4");expected=$5;out=$(realpath -m "$6")
[[ "$expected" =~ ^[0-9a-f]{64}$ && ! -e "$out" ]] || { echo "Use a fresh destination and exact stopped WAL hash" >&2;exit 2; }
[[ "$(cat "$evidence/server.exit")" == 0 ]] && grep -Fxq 'child_exit=0' "$evidence/runner-status.txt" && grep -Fxq 'cleanup_action=graceful_stop' "$evidence/runner-status.txt" || { echo "Stopped smoke evidence required" >&2;exit 2; }
source=$(realpath "$(cat "$evidence/runtime-workdir.txt")")
oldpid=$(cat "$evidence/server.pid")
[[ "$oldpid" =~ ^[0-9]+$ ]] && ! kill -0 "$oldpid" 2>/dev/null || { echo "Source process may still exist; refusing" >&2;exit 2; }
grep -Fxq 'motd=PNXRTP Terra runtime smoke' "$source/server.properties"
grep -Eq '^  ip: 127\.0\.0\.1$' "$source/pnx.yml"
[[ -z "$(find "$source" \( -type l -o -type b -o -type c -o -type s -o \( -type p ! -name console.in \) \) -print -quit)" ]] || { echo "Unexpected special source entry" >&2;exit 2; }
wals=("$source"/plugins/PNX-Terra/journal/*.wal)
[[ ${#wals[@]} == 1 && -s "${wals[0]}" ]] || { echo "Expected one WAL" >&2;exit 2; }
wal_source="${wals[0]}";wal_size=$(stat -c %s "$wal_source")
[[ "$(sha256sum "$wal_source" | cut -d' ' -f1)" == "$expected" ]]
mkdir "$out"
cp -a "$source" "$out/world-copy";r="$out/world-copy"
printf '%s\n' "$r" > "$out/runtime-workdir.txt"
# Copy only; never unlink source console files.
[[ -p "$r/console.in" ]] && rm "$r/console.in"
mkfifo "$r/console.in"
cp "$adapter" "$r/plugins/PNX-Terra-1.0.0.jar"
wal="$r/plugins/PNX-Terra/journal/$(basename "$wal_source")"
[[ "$(sha256sum "$wal" | cut -d' ' -f1)" == "$expected" ]]
exec 3<>"$r/console.in"
(
 cd "$r"
 exec "$j/bin/java" -Xms512m -Xmx2560m -XX:+UseG1GC -XX:ActiveProcessorCount=3 -Djava.awt.headless=true -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -Dpnx.terra.smoke.generate-neighbors=true -jar "$core" < "$r/console.in" 3>&-
) > "$out/server.log" 2>&1 &
pid=$!
echo "$pid" > "$out/server.pid"
trap 'kill -0 "$pid" 2>/dev/null && printf "stop\n" >&3 || true' EXIT
date -u +%FT%TZ > "$out/start.utc"
start=$SECONDS;ready=0;observed=0;strict=NOT_OBSERVED
while kill -0 "$pid" 2>/dev/null && (( SECONDS-start < 1200 )); do
 if [[ "$ready" == 0 ]] && grep -Fq 'Runtime smoke requesting target neighborhood center=(0, 0)' "$out/server.log";then
  ready=$SECONDS;date -u +%FT%TZ > "$out/targets-requested.utc"
 fi
 if [[ "$ready" != 0 ]];then
  observed=$(awk '/Cross-chunk target persisted chunk=ChunkPos\[x=-?[0-9]+, z=-?[0-9]+\]/ { sub(/^.*ChunkPos\[x=/,"");split($0,c,", z=");seen[c[1]+0,c[2]+0]=1} END{print seen[0,0]+seen[-1,0]+seen[1,0]+seen[0,-1]+seen[0,1]}' "$out/server.log")
  if [[ "$strict" == NOT_OBSERVED ]] && (( SECONDS-ready>=420 ));then strict="FAIL_${observed}_OF_5";fi
  if (( observed==5 ));then
   [[ "$strict" != NOT_OBSERVED ]] || strict="PASS_RESUME_ONLY"
   date -u +%FT%TZ > "$out/fifth-target.utc";break
  fi
  (( SECONDS-ready<660 )) || break
 fi
 if [[ "$ready" == 0 ]] && (( SECONDS-start>=300 ));then break;fi
 if grep -Eq 'Cannot open durable Terra cross-chunk journal|Journal FileStore committed J quota denied|Journal FileStore physical disk reservation denied' "$out/server.log";then break;fi
 sleep 2
done
cleanup=none
if kill -0 "$pid" 2>/dev/null;then
 cleanup=graceful_stop
 awk '/^(VmHWM|VmRSS|VmPeak|Threads):/ {print}' "/proc/$pid/status" > "$out/memory.txt" || true
 printf 'stop\n' >&3
 for i in $(seq 1 60);do kill -0 "$pid" 2>/dev/null || break;sleep 1;done
 if kill -0 "$pid" 2>/dev/null;then cleanup=sigterm_after_graceful_stop_timeout;kill -TERM "$pid";fi
fi
status=0;wait "$pid" || status=$?
trap - EXIT
date -u +%FT%TZ > "$out/stop.utc"
printf 'exit=%s\nobserved=%s\nstrict_resume=%s\n' "$status" "$observed" "$strict" > "$out/result.txt"
printf '%s\n' "$status" > "$out/server.exit"
printf 'phase=isolated_copy_resume\ncleanup_action=%s\nchild_exit=%s\n' "$cleanup" "$status" > "$out/runner-status.txt"
[[ "$(sha256sum "$wal_source" | cut -d' ' -f1)" == "$expected" ]] || { echo "Source WAL hash changed!" >&2;exit 1; }
# A compacted copy requires a separate checkpoint-aware verification, never mislabel as corruption.
if [[ ! -e "$wal.checkpoint" && ! -e "$wal.compact" ]];then
 [[ "$(head -c "$wal_size" "$wal" | sha256sum | cut -d' ' -f1)" == "$expected" ]] || { echo "Source WAL prefix changed in WAL-only resumed copy" >&2;exit 1; }
 echo "original WAL and resumed prefix unchanged" >> "$out/result.txt"
fi
cat "$out/result.txt"
# Not a fresh-run or host acceptance: caller still needs independent closed LevelDB verification.
