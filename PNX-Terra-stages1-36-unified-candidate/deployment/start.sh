#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
: "${PNX_JAVA:?Set PNX_JAVA to the path of your JDK 25 bin/java}"
[[ -x "$PNX_JAVA" && -f "$PNX_JAVA" ]] || { echo "Java executable unavailable" >&2; exit 2; }
[[ -s powernukkitx.jar && -s plugins/PNX-Terra-1.0.0.jar && -s plugins/PNX-Terra/packs/OVERWORLD/pack.yml ]] || {
  echo "Missing Core, PNX-Terra adapter or OVERWORLD pack" >&2
  exit 2
}
version="$("$PNX_JAVA" -XshowSettings:properties -version 2>&1 | awk '$1 == "java.specification.version" { print $3 }')"
[[ "$version" == 25 ]] || { echo "Expected Java 25 for this build, found $version" >&2; exit 2; }
active_processors="${PNX_TERRA_ACTIVE_PROCESSORS:-3}"
[[ "$active_processors" =~ ^[1-3]$ ]] || { echo "PNX_TERRA_ACTIVE_PROCESSORS must be 1..3 for Nexuz" >&2; exit 2; }
# Heap size is a previous trial profile, not a proof of total/cgroup headroom.
exec "$PNX_JAVA" -Xms512m -Xmx2560m -XX:+UseG1GC "-XX:ActiveProcessorCount=$active_processors" \
  -Djava.awt.headless=true -jar powernukkitx.jar "$@"
