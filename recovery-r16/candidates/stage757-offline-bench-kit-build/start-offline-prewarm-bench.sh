#!/usr/bin/env bash
# Explicit manual offline-only experiment. Never the live server launcher.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
root="$(pwd -P)"
[[ "$(basename "$(dirname "$root")")" == pnx.fix && "$(basename "$root")" =~ ^nexuz-bench-stage757-[A-Za-z0-9_-]+$ && -f .pnxterra-nexuz-bench && ! -L .pnxterra-nexuz-bench ]] || { echo "Use a new, separately marked pnx.fix/nexuz-bench-stage757-* directory" >&2; exit 2; }
cmp -s .pnxterra-nexuz-bench <(printf 'PNXRTP-NEXUZ-BENCH-v1\n') || { echo "Wrong benchmark marker" >&2; exit 2; }
[[ $# == 3 && ( "$1" == fresh || "$1" == resume ) && ( "$2" == off || "$2" == on ) && "$3" == offline-only-no-players ]] || { echo "Use: start-offline-prewarm-bench.sh fresh|resume off|on offline-only-no-players" >&2; exit 2; }
[[ -z "${JDK_JAVA_OPTIONS:-}${JAVA_TOOL_OPTIONS:-}${_JAVA_OPTIONS:-}" ]] || { echo "Refusing inherited JVM overrides" >&2; exit 2; }
pipeline=false
[[ "$2" == off ]] || pipeline=true
# No automatic travel startup. The explicit switch only enables the guarded
# read-only next probe; manual SPAWN admission and the no-players gate remain native.
export JDK_JAVA_OPTIONS="-Dpnxrtp.stage686.autoTravel=false -Dpnxrtp.stage738.offlineProbePipeline=$pipeline"
echo "Stage757 isolated offline benchmark (pipeline=$pipeline; manual SPAWN only; no players permitted)."
# Original launcher keeps its Java25, CPU, hashes, receipt, fresh/resume, identity and engine checks.
exec bash "$root/start-immutable-new-world.sh" "$1"
