#!/usr/bin/env bash
# Stage789 explicit nightly reserve benchmark. Never the live server launcher.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
root="$(pwd -P)"
[[ $# == 3 && ( "$1" == fresh || "$1" == resume ) && "$2" == nightly-offline-no-players ]] ||
  { echo "Use: start-nightly-prewarm.sh fresh|resume nightly-offline-no-players <canonical-panel-quota-root>" >&2; exit 2; }
[[ "$3" =~ ^/[A-Za-z0-9._/-]+$ && "$3" != / ]] ||
  { echo "Explicit absolute canonical quota root required" >&2; exit 2; }
quota="$(realpath -e -- "$3")"
[[ "$quota" == "$3" && -d "$quota" && ! -L "$quota" ]] ||
  { echo "Quota root must be canonical, no symlink or relative path" >&2; exit 2; }
[[ "$(dirname "$root")" == "$quota/pnx.fix" && "$(basename "$root")" =~ ^nexuz-bench-stage789-[A-Za-z0-9_-]+$ && -f .pnxterra-nexuz-bench && ! -L .pnxterra-nexuz-bench ]] ||
  { echo "Use a new separately marked child of quota-root/pnx.fix/nexuz-bench-stage789-*" >&2; exit 2; }
cmp -s .pnxterra-nexuz-bench <(printf 'PNXRTP-NEXUZ-BENCH-v1\n') ||
  { echo "Wrong benchmark marker" >&2; exit 2; }
[[ -z "${JDK_JAVA_OPTIONS:-}${JAVA_TOOL_OPTIONS:-}${_JAVA_OPTIONS:-}" ]] ||
  { echo "Refusing inherited JVM overrides" >&2; exit 2; }
# Exact Stage788 flags, apart from conservative real benchmark soft budget.
# Explicit opt-in; no automatic generation, no automatic travel or cold overlap.
export JDK_JAVA_OPTIONS="-Dpnxrtp.stage686.autoTravel=false -Dpnxrtp.stage738.offlineProbePipeline=true -Dpnxrtp.stage762.offlinePersistedBatchPipeline=false -Dpnxrtp.nightly.enabled=true -Dpnxrtp.nightly.root=$quota -Dpnxrtp.nightly.softBytes=20000000000 -Dpnxrtp.nightly.reserveBytes=2000000000"
echo "Stage789 isolated nightly benchmark: no players, quota root=$quota, soft budget20GB, reserve2GB. Scan is not a panel quota guarantee."
echo "Manual first finite area: rtpgen world world; rtpgen mode spawn; rtpgen radius 192; rtpgen speed 4; rtpgen start"
echo "No generation starts automatically. Monitor panel disk and rtpgen status; rtpgen stop then wait pending=0 before normal stop."
exec bash "$root/start-immutable-new-world.sh" "$1"
