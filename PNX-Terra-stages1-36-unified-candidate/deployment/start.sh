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
exec "$PNX_JAVA" -Xms512m -Xmx2560m -XX:+UseG1GC -XX:ActiveProcessorCount=2 \
  -Djava.awt.headless=true -jar powernukkitx.jar "$@"
