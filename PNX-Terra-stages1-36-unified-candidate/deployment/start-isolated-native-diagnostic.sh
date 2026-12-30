#!/usr/bin/env bash
# Explicitly isolated owner-private native diagnostic, NOT production startup.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
root="$(pwd -P)"
: "${PNX_JAVA:?Set PNX_JAVA to the Java 25 executable}"
[[ -x "$PNX_JAVA" && -f "$PNX_JAVA" ]] || { echo "Java executable unavailable" >&2;exit 2; }
version="$("$PNX_JAVA" -XshowSettings:properties -version 2>&1 | awk '$1 == "java.specification.version" { print $3 }')"
[[ "$version" == 25 ]] || { echo "Expected Java 25" >&2;exit 2; }
mode=${1:-};[[ $# == 1 && ( "$mode" == fresh || "$mode" == resume ) ]] || { echo "Use: start-isolated-native-diagnostic.sh fresh|resume (new disposable copy only)" >&2;exit 2; }
case "${JDK_JAVA_OPTIONS:-} ${JAVA_TOOL_OPTIONS:-} ${_JAVA_OPTIONS:-}" in
 *pnxterra*|*pnx.terra*|*Xmx*|*ActiveProcessorCount*|*javaagent*) echo "Refusing conflicting inherited JVM options" >&2;exit 2 ;;
esac
[[ -f MANIFEST.json && -f SHA256SUMS && -s diagnostic-prepare.jar && -s powernukkitx.jar && -s plugins/PNX-Terra-1.0.0.jar ]] || { echo "Not the verified private diagnostic kit" >&2;exit 2; }
grep -Eq '^server-ip=127\.0\.0\.1$' server.properties && grep -Eq '^  ip: 127\.0\.0\.1$' pnx.yml || { echo "This diagnostic is loopback-only; do not bind publicly" >&2;exit 2; }
marker() { printf '%s\n%s\n' "$2" "$root" > "$1"; }
require_marker() { [[ -f "$1" && ! -L "$1" && "$(cat "$1")" == "$(printf '%s\n%s' "$2" "$root")" ]]; }
journal=plugins/PNX-Terra/journal
engine=engine/powernukkitx.jar
FRESH_ARGS=()
if [[ "$mode" == fresh ]]; then
 [[ ! -e server.lock && ! -e "$journal" && ! -e engine && ! -e .pnxterra-bound-resume-diagnostic && ! -e .pnxterra-fresh-world-diagnostic && ! -e .pnxterra-grouped-native-derived-fixture ]] || { echo "Fresh diagnostic refuses an existing server, journal or prior run. Extract a new separate copy." >&2;exit 2; }
 [[ -d worlds/world && -f worlds/world/config.json && ! -L worlds && ! -L worlds/world && "$(find worlds -mindepth 1 -maxdepth 1 -printf '%f\n')" == world && "$(find worlds/world -mindepth 1 -maxdepth 1 -printf '%f\n')" == config.json ]] || { echo "Only the new config-only world is allowed" >&2;exit 2; }
 sha256sum -c SHA256SUMS >/dev/null || { echo "Exact kit input verification failed" >&2;exit 2; }
 mkdir -m 700 engine;cp -- powernukkitx.jar "$engine";cmp powernukkitx.jar "$engine"
 mkdir -p plugins/R16StructureRegistry
 marker .pnxterra-fresh-world-diagnostic pnxterra-fresh-test-v1
 marker .pnxterra-bound-resume-diagnostic pnxterra-bound-resume-v1
 marker .pnxterra-grouped-native-derived-fixture pnxterra-grouped-native-derived-v1
 "$PNX_JAVA" -Xmx384m -XX:ActiveProcessorCount=2 -cp "$root/diagnostic-prepare.jar:$root/$engine:$root/plugins/PNX-Terra-1.0.0.jar" org.powernukkitx.terra.crosschunk.identity.PrepareBoundImmutableFixture "$root" "$root/$engine" 20261228
 FRESH_ARGS=(-Dpnxterra.testOnly.realEnvelopeResumeFreshSmoke=true)
else
 require_marker .pnxterra-fresh-world-diagnostic pnxterra-fresh-test-v1 &&
 require_marker .pnxterra-bound-resume-diagnostic pnxterra-bound-resume-v1 &&
 require_marker .pnxterra-grouped-native-derived-fixture pnxterra-grouped-native-derived-v1 || { echo "Resume requires this same explicitly marked diagnostic directory" >&2;exit 2; }
 [[ -f "$engine" && ! -L "$engine" && -d worlds/world/db && -d "$journal" ]] || { echo "Missing prior diagnostic world or engine" >&2;exit 2; }
 cmp powernukkitx.jar "$engine"
 shopt -s nullglob
 wals=("$journal"/*.wal)
 [[ ${#wals[@]} == 1 && -s "${wals[0]}" && -s "${wals[0]}.generation-policy" ]] || { echo "Missing exact prior authoritative WAL and policy" >&2;exit 2; }
 FRESH_ARGS=(-Dpnxterra.testOnly.groupedNativeColdRecovery=true -Dpnxterra.testOnly.groupedNativeColdPlan=true -Dpnxterra.testOnly.bufferedNativeColdRead=true -Dpnxterra.testOnly.groupedNativeColdBorrow=true)
fi
echo "PRIVATE LOOPBACK DIAGNOSTIC ONLY. No production or real-player acceptance. Keep this directory separate."
exec "$PNX_JAVA" -Xms512m -Xmx2560m -XX:+UseG1GC -XX:ActiveProcessorCount=3 -Djava.awt.headless=true \
 -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true \
 -Dpnxterra.testOnly.groupedNativeDerivedFixture=true -Dpnxterra.testOnly.groupedNativeOwnedReadWeight=true \
 -Dpnxterra.testOnly.realEnvelopeResume=true -Dpnxterra.testOnly.realEnvelopeImmutableNative=true -Dpnxterra.testOnly.realEnvelopeNativeDerived=true \
 -Dpnxterra.testOnly.stableAnchorTerrain=true -Dpnxterra.testOnly.boundImmutablePolicy=true -Dpnxterra.testOnly.groupedAnchorPlacement=true \
 -Dpnx.terra.captureGenerationIdentity=true -Dpnx.terra.smoke.generate-neighbors=true \
 -Dpnx.terra.smoke.target-chunk-x=0 -Dpnx.terra.smoke.target-chunk-z=0 \
 -Dpnxterra.testOnly.verifyDurableProjection=true -Dpnxterra.testOnly.traceNativeGravel=true \
 "${FRESH_ARGS[@]}" -jar "$engine"
