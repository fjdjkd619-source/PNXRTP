#!/usr/bin/env bash
# Stage792 explicit nightly reserve/deadline benchmark. Never the live server launcher.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
root="$(pwd -P)"
[[ $# == 4 && ( "$1" == fresh || "$1" == resume ) && "$2" == nightly-offline-no-players ]] ||
  { echo "Use: start-nightly-deadline-bench.sh fresh|resume nightly-offline-no-players <canonical-panel-quota-root> <seconds:1..86400>" >&2; exit 2; }
[[ "$4" =~ ^[1-9][0-9]{0,4}$ ]] && (( 10#$4 <= 86400 )) ||
  { echo "Explicit deadline seconds must be 1..86400 (no leading zeros)" >&2; exit 2; }
[[ "$3" =~ ^/[A-Za-z0-9._/-]+$ && "$3" != / ]] ||
  { echo "Explicit absolute canonical quota root required" >&2; exit 2; }
quota="$(realpath -e -- "$3")"
[[ "$quota" == "$3" && -d "$quota" && ! -L "$quota" ]] ||
  { echo "Quota root must be canonical, no symlink or relative path" >&2; exit 2; }
[[ "$(dirname "$root")" == "$quota/pnx.fix" && "$(basename "$root")" =~ ^nexuz-bench-stage792-[A-Za-z0-9_-]+$ && -f .pnxterra-nexuz-bench && ! -L .pnxterra-nexuz-bench ]] ||
  { echo "Use a new separately marked child of quota-root/pnx.fix/nexuz-bench-stage792-*" >&2; exit 2; }
cmp -s .pnxterra-nexuz-bench <(printf 'PNXRTP-NEXUZ-BENCH-v1\n') ||
  { echo "Wrong benchmark marker" >&2; exit 2; }
[[ -z "${JDK_JAVA_OPTIONS:-}${JAVA_TOOL_OPTIONS:-}${_JAVA_OPTIONS:-}" ]] ||
  { echo "Refusing inherited JVM overrides" >&2; exit 2; }
# Exact Stage791 deadline profile, with conservative real benchmark soft budget.
# Explicit opt-in; no automatic generation, no automatic travel or cold overlap.
export JDK_JAVA_OPTIONS="-Dpnxrtp.stage686.autoTravel=false -Dpnxrtp.stage738.offlineProbePipeline=true -Dpnxrtp.stage762.offlinePersistedBatchPipeline=false -Dpnxrtp.nightly.enabled=true -Dpnxrtp.nightly.root=$quota -Dpnxrtp.nightly.softBytes=20000000000 -Dpnxrtp.nightly.reserveBytes=2000000000 -Dpnxrtp.nightly.maxSeconds=$4"
echo "Stage792 isolated nightly benchmark: no players, quota root=$quota, soft budget20GB, reserve2GB, deadline=$4 seconds. Scan is not a panel quota guarantee."
echo "Manual first finite area: rtpgen world world; rtpgen mode spawn; rtpgen radius 192; rtpgen speed 4; rtpgen start"
echo "No generation or server stop starts automatically. Timer binds on manual rtpgen start; cutoff stops new requests, accepted work drains."
echo "New timed attempt only rtpgen stop, wait pending=0, then explicit rtpgen start; resume does not reset timer. Monitor panel disk."
exec bash "$root/start-immutable-new-world.sh" "$1"
