#!/usr/bin/env bash
# Explicit manual offline cold-resume-only experiment. Never the live server launcher.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
root="$(pwd -P)"
[[ "$(basename "$(dirname "$root")")" == pnx.fix && "$(basename "$root")" =~ ^nexuz-bench-stage774-[A-Za-z0-9_-]+$ && -f .pnxterra-nexuz-bench && ! -L .pnxterra-nexuz-bench ]] || { echo "Use a new, separately marked pnx.fix/nexuz-bench-stage774-* directory" >&2; exit 2; }
cmp -s .pnxterra-nexuz-bench <(printf 'PNXRTP-NEXUZ-BENCH-v1\n') || { echo "Wrong benchmark marker" >&2; exit 2; }
[[ $# == 3 && ( "$1" == fresh || "$1" == resume ) && ( "$2" == cold-off || "$2" == cold-on ) && "$3" == offline-only-no-players ]] || { echo "Use: start-offline-prewarm-bench.sh fresh cold-off|resume cold-off|resume cold-on offline-only-no-players" >&2; exit 2; }
[[ "$1" != fresh || "$2" == cold-off ]] || { echo "Fresh must use cold-off. The cold flag is resume-only." >&2; exit 2; }
[[ -z "${JDK_JAVA_OPTIONS:-}${JAVA_TOOL_OPTIONS:-}${_JAVA_OPTIONS:-}" ]] || { echo "Refusing inherited JVM overrides" >&2; exit 2; }
cold=false
[[ "$2" == cold-off ]] || cold=true
# Same selected Stage738 offline overlap ON in both comparison arms.
# No automatic travel or generation request. Existing native no-player/pressure/
# storage guards remain in the exact tested candidate. Cold flag is opt-in only
# for explicit resume; the operator must use an already persisted offline cursor.
export JDK_JAVA_OPTIONS="-Dpnxrtp.stage686.autoTravel=false -Dpnxrtp.stage738.offlineProbePipeline=true -Dpnxrtp.stage762.offlinePersistedBatchPipeline=$cold"
echo "Stage774 isolated cold-resume benchmark (cold=$cold; base overlap=true; manual offline SPAWN only; no players permitted)."
# The unchanged launcher independently refuses resume without its prior world/engine/policy.
exec bash "$root/start-immutable-new-world.sh" "$1"
