#!/usr/bin/env bash
# Explicit version-bound new-world mode. Never migrate an existing world.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
root="$(pwd -P)"
# Hardware diagnostics must run only from a new explicitly marked child of pnx.fix.
[[ "$(basename "$(dirname "$root")")" == pnx.fix && "$(basename "$root")" =~ ^nexuz-bench-[A-Za-z0-9_-]+$ && -f .pnxterra-nexuz-bench && ! -L .pnxterra-nexuz-bench ]] || { echo "Use a separate marked pnx.fix/nexuz-bench-* directory" >&2;exit 2; }
cmp -s .pnxterra-nexuz-bench <(printf 'PNXRTP-NEXUZ-BENCH-v1\n') || { echo "Wrong benchmark marker" >&2;exit 2; }
: "${PNX_JAVA:?Set PNX_JAVA to the Java 25 executable}"
[[ -x "$PNX_JAVA" && -f "$PNX_JAVA" ]] || { echo "Java executable unavailable" >&2;exit 2; }
version="$("$PNX_JAVA" -XshowSettings:properties -version 2>&1 | awk '$1 == "java.specification.version" { print $3 }')"
[[ "$version" == 25 ]] || { echo "Expected Java 25" >&2;exit 2; }
mode=${1:-auto};[[ $# -le 1 && ( "$mode" == fresh || "$mode" == resume || "$mode" == auto ) ]] || { echo "Use: start-immutable-new-world.sh fresh|resume|auto (new separate world only)" >&2;exit 2; }
case "${JDK_JAVA_OPTIONS:-} ${JAVA_TOOL_OPTIONS:-} ${_JAVA_OPTIONS:-}" in
 *pnxterra*|*pnx.terra*|*Xmx*|*ActiveProcessorCount*|*javaagent*) echo "Refusing conflicting inherited JVM options" >&2;exit 2 ;;
esac
active_processors="${PNX_TERRA_ACTIVE_PROCESSORS:-3}"
[[ "$active_processors" =~ ^[1-3]$ ]] || { echo "PNX_TERRA_ACTIVE_PROCESSORS must be 1..3" >&2;exit 2; }
full_inline="${PNX_NEXUZ_FULL_INLINE:-false}"
trace="${PNX_NEXUZ_ENTITY_TRACE:-true}"
near_focus="${PNX_NEXUZ_NEAR_FOCUS:-true}"
for flag in "$full_inline" "$trace" "$near_focus"; do
 [[ "$flag" == true || "$flag" == false ]] || { echo "Expected literal true/false benchmark option" >&2;exit 2; }
done
journal=plugins/PNX-Terra/journal
engine=engine/powernukkitx.jar
[[ -s MANIFEST.json && -s ENGINE_SHA256SUMS && -s powernukkitx.jar && -s plugins/PNX-Terra-1.0.0.jar ]] || { echo "Not the version-bound initial kit" >&2;exit 2; }
# Only invariant release inputs are checked here; pnx.yml, server.properties,
# config-only world seed and separate resource packs are operator editable.
sha256sum -c ENGINE_SHA256SUMS --quiet || { echo "Engine/pack input verification failed" >&2;exit 2; }
if [[ "$mode" == auto ]]; then
 if [[ -e engine || -e "$journal" || -e worlds/world/db || -e server.lock ]]; then mode=resume;else mode=fresh;fi
fi
echo "PNXRTP start mode=$mode Java25 CPUs=$active_processors"
if [[ "$mode" == fresh ]]; then
 [[ ! -e server.lock && ! -e "$journal" && ! -e engine ]] || { echo "Fresh refuses an existing server, journal or prior run. Extract a new separate copy." >&2;exit 2; }
 # All data folders that the plugin manager would otherwise create must be
 # present before checking the adapter JAR's immediate parent identity.
 mkdir -p plugins/R16StructureRegistry plugins/PNXRTP plugins/NexuzBench
 mkdir -m 700 engine;cp -- powernukkitx.jar "$engine";cmp powernukkitx.jar "$engine"
 "$PNX_JAVA" -Xmx384m -XX:ActiveProcessorCount=2 -cp "$root/$engine:$root/plugins/PNX-Terra-1.0.0.jar" org.powernukkitx.terra.crosschunk.identity.PrepareNewImmutableWorld new-world-immutable-base-v1 "$root" config
else
 [[ -f "$engine" && ! -L "$engine" && -d worlds/world/db && -d "$journal" ]] || { echo "Missing prior version-bound world or engine" >&2;exit 2; }
 cmp powernukkitx.jar "$engine"
 shopt -s nullglob
 receipts=("$journal"/*.wal.generation-policy)
 [[ ${#receipts[@]} == 1 && -s "${receipts[0]}" && ! -L "${receipts[0]}" ]] || { echo "Missing exact prior generation policy" >&2;exit 2; }
fi
# Runtime independently verifies the actual loaded pack, addons, config and
# engine plus the existing immutable policy receipt. No diagnostic bypass.
exec "$PNX_JAVA" -Xms512m -Xmx2560m -XX:+UseG1GC "-XX:ActiveProcessorCount=$active_processors" -Djava.awt.headless=true \
 -Dpnx.terra.captureGenerationIdentity=true -Dpnxterra.nexuz.measure=true -Dpnxterra.stable.hotPair=true -Dpnxterra.stable.hotPairTrace=true "-Dpnxterra.nearHoleFocus=$near_focus" "-Dpnxterra.nexuz.fullInline=$full_inline" "-Dpnxterra.nexuz.entityTrace=$trace" -jar "$engine"
