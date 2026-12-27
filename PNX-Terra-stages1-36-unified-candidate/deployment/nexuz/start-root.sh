#!/usr/bin/env bash
# PNXRTP root startup (контейнер Nexuz).
# Раскладка контейнера: рядом лежат java21/, java25/, pnx.gen/, pnx.time/.
# Запускается управляющим процессом: bash ./start.sh [args...]
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

# --- отдельные каталоги ------------------------------------------------------
PNX_GEN="${PNX_GEN_DIR:-$ROOT/pnx.gen}"                 # рабочий каталог генератора
JAVA25="${PNX_JAVA:-$ROOT/java25/bin/java}"             # Java 25 для ядра
JAVA_PREFIX="${JAVA_PREFIX:-$ROOT/java25}"              # JAVA_HOME (java.base/locale)
# Ядро/плагины/пак Terra берутся из PNX_GEN (powernukkitx.jar, plugins/PNX-Terra/...).
# /pnx.time НИКОГДА не используется этим скриптом и не изменяется.

[[ -x "$JAVA25" ]] || { echo "no executable Java 25: $JAVA25" >&2; exit 2; }
[[ -d "$PNX_GEN" ]] || { echo "no generator dir: $PNX_GEN" >&2; exit 2; }
[[ -s "$PNX_GEN/powernukkitx.jar" ]] || { echo "no core jar: $PNX_GEN/powernukkitx.jar" >&2; exit 2; }
[[ -s "$PNX_GEN/plugins/PNX-Terra-1.0.0.jar" ]] || {
  echo "no PNX-Terra adapter: $PNX_GEN/plugins/PNX-Terra-1.0.0.jar" >&2; exit 2; }
[[ -s "$PNX_GEN/plugins/PNX-Terra/packs/OVERWORLD/pack.yml" ]] || {
  echo "no OVERWORLD pack: $PNX_GEN/plugins/PNX-Terra/packs/OVERWORLD" >&2; exit 2; }

ver="$("$JAVA25" -XshowSettings:properties -version 2>&1 | awk '$1 == "java.specification.version" { print $3 }')"
[[ "$ver" == 25 ]] || { echo "Expected Java 25 for this build, found $ver" >&2; exit 2; }

# --- лимиты целевого слота ---------------------------------------------------
# CPU quota 300% => не более 3 видимых процессоров; RAM 6144 МБ => heap 2560 МБ,
# остальное оставляем native/Off-heap/LevelDB. Disk 25 ГБ проверяется ядром.
ACTIVE="${PNX_TERRA_ACTIVE_PROCESSORS:-3}"
[[ "$ACTIVE" =~ ^[1-3]$ ]] || { echo "PNX_TERRA_ACTIVE_PROCESSORS must be 1..3 (300% quota)" >&2; exit 2; }
XMS="${PNX_JAVA_XMS:-512m}"
XMX="${PNX_JAVA_XMX:-2560m}"
EXTRA_OPTS="${PNX_JAVA_OPTS:-}"

# shellcheck disable=SC2086
cd -- "$PNX_GEN"
export JAVA_HOME="${JAVA_HOME:-$JAVA_PREFIX}"
exec "$JAVA25" -Xms"$XMS" -Xmx"$XMX" -XX:+UseG1GC "-XX:ActiveProcessorCount=$ACTIVE" \
  -Djava.awt.headless=true $EXTRA_OPTS -jar powernukkitx.jar "$@"
