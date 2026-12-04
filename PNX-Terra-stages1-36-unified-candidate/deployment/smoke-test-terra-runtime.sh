#!/usr/bin/env bash
set -euo pipefail

SERVER_JAR=""
PLUGIN_JAR=""
PACK_DIR=""
SERVER_ROOT=""
WORLD="pnx-terra-smoke"
TIMEOUT_SECONDS=180
SEED=123456789

usage() {
  cat <<'EOF'
Usage: smoke-test-terra-runtime.sh --server-jar FILE --plugin-jar FILE --config-pack DIR --server-root DIR [--world NAME] [--timeout-seconds N] [--seed N]
Starts packaged PNX with PNX-Terra and the migrated ConfigPack; verifies plugin,
pack, generator attachment, generated terrain samples, and persisted world data.
EOF
}

while (($#)); do
  case "$1" in
    --server-jar) SERVER_JAR="${2:?missing server JAR}"; shift 2 ;;
    --plugin-jar) PLUGIN_JAR="${2:?missing plugin JAR}"; shift 2 ;;
    --config-pack) PACK_DIR="${2:?missing ConfigPack directory}"; shift 2 ;;
    --server-root) SERVER_ROOT="${2:?missing server root}"; shift 2 ;;
    --world) WORLD="${2:?missing world name}"; shift 2 ;;
    --timeout-seconds) TIMEOUT_SECONDS="${2:?missing timeout}"; shift 2 ;;
    --seed) SEED="${2:?missing seed}"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; usage >&2; exit 2 ;;
  esac
done

for value in "$SERVER_JAR" "$PLUGIN_JAR" "$PACK_DIR" "$SERVER_ROOT"; do
  [[ -n "$value" ]] || { usage >&2; exit 2; }
done
[[ -s "$SERVER_JAR" ]] || { echo "Missing PNX server JAR: $SERVER_JAR" >&2; exit 1; }
[[ -s "$PLUGIN_JAR" ]] || { echo "Missing PNX-Terra plugin JAR: $PLUGIN_JAR" >&2; exit 1; }
[[ -s "$PACK_DIR/pack.yml" ]] || { echo "Missing ConfigPack pack.yml: $PACK_DIR/pack.yml" >&2; exit 1; }
SERVER_JAR="$(realpath "$SERVER_JAR")"
PLUGIN_JAR="$(realpath "$PLUGIN_JAR")"
PACK_DIR="$(realpath "$PACK_DIR")"
mkdir -p "$SERVER_ROOT"
SERVER_ROOT="$(cd "$SERVER_ROOT" && pwd)"

[[ "$TIMEOUT_SECONDS" =~ ^[0-9]+$ ]] && (( TIMEOUT_SECONDS >= 30 )) || {
  echo "timeout-seconds must be an integer >= 30" >&2; exit 2;
}
[[ "$WORLD" != "." && "$WORLD" != ".." && "$WORLD" != */* && "$WORLD" != /* ]] || {
  echo "World must be a single folder name" >&2; exit 2;
}

JAVA_BIN="${JAVA_BIN:-java}"
command -v "$JAVA_BIN" >/dev/null 2>&1 || { echo "Java executable not found: $JAVA_BIN" >&2; exit 1; }
JAVA_MAJOR="$("$JAVA_BIN" -XshowSettings:properties -version 2>&1 | awk '/java.specification.version =/ {print $3; exit}')"
[[ "$JAVA_MAJOR" =~ ^[0-9]+$ ]] && (( JAVA_MAJOR >= 25 )) || {
  echo "PNX runtime requires Java 25+ (found ${JAVA_MAJOR:-unknown})" >&2; exit 1;
}

mkdir -p "$SERVER_ROOT/plugins/PNX-Terra/packs/OVERWORLD" "$SERVER_ROOT/worlds"
install -D "$PLUGIN_JAR" "$SERVER_ROOT/plugins/PNX-Terra-1.0.0.jar"
cp -a "$PACK_DIR/." "$SERVER_ROOT/plugins/PNX-Terra/packs/OVERWORLD/"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bash "$SCRIPT_DIR/configure-terra-world.sh" --server-root "$SERVER_ROOT" --world "$WORLD" --seed "$SEED"

cat > "$SERVER_ROOT/server.properties" <<EOF
server-port=19132
server-portv6=19133
motd=PNXRTP Terra runtime smoke
max-players=1
white-list=false
spawn-protection=0
level-name=$WORLD
level-type=DEFAULT
view-distance=4
EOF

LOG="$SERVER_ROOT/terra-runtime-smoke.log"
PID=""
cleanup() {
  if [[ -n "$PID" ]] && kill -0 "$PID" 2>/dev/null; then
    kill -INT "$PID" 2>/dev/null || true
    for _ in {1..10}; do
      kill -0 "$PID" 2>/dev/null || break
      sleep 1
    done
    kill -TERM "$PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT INT TERM

(
  cd "$SERVER_ROOT"
  "$JAVA_BIN" -Xms512M -Xmx2G -Dpnx.terra.smoke.generate-neighbors=true -jar "$SERVER_JAR"
) >"$LOG" 2>&1 &
PID=$!

DEADLINE=$((SECONDS + TIMEOUT_SECONDS))
TERRAIN_SAMPLE_MARKER='[PNX-Terra] Generated terrain column sample'
while (( SECONDS < DEADLINE )); do
  if grep -Fq "$TERRAIN_SAMPLE_MARKER" "$LOG" 2>/dev/null; then break; fi
  if ! kill -0 "$PID" 2>/dev/null; then break; fi
  sleep 2
done

if kill -0 "$PID" 2>/dev/null; then kill -INT "$PID" 2>/dev/null || true; fi
set +e
wait "$PID"
SERVER_EXIT=$?
set -e
PID=""

required_markers=(
  "[PNX-Terra] Terra platform initialized; generator key 'terra' is registered"
  "[PNX-Terra] ConfigPack ready: id=overworld"
  "[PNX-Terra] TerraGenerator successfully attached to world!"
  "[PNX-Terra] Terra terrain chunk count="
  "$TERRAIN_SAMPLE_MARKER"
)
missing=0
for marker in "${required_markers[@]}"; do
  if grep -Fq "$marker" "$LOG"; then echo "PASS log marker: $marker"
  else echo "FAIL missing log marker: $marker" >&2; missing=1
  fi
done

if grep -Eiq 'ExceptionInInitializerError|Can.t find terra config pack|PNX-Terra.*(ERROR|failed)|ERROR.*PNX-Terra' "$LOG"; then
  echo "FAIL Terra runtime reported a fatal initialization/generation error" >&2
  missing=1
fi

WORLD_DIR="$SERVER_ROOT/worlds/$WORLD"
PERSISTED_FILE="$(find "$WORLD_DIR" -type f ! -name 'config.json' ! -name 'config.json.pre-terra.bak' -size +0c -print -quit 2>/dev/null || true)"
if [[ -n "$PERSISTED_FILE" ]]; then echo "PASS world data persisted: $PERSISTED_FILE"
else echo "FAIL no persisted world data found under $WORLD_DIR" >&2; missing=1
fi

if (( missing != 0 )); then
  echo "--- PNX-Terra runtime smoke log (last 240 lines) ---" >&2
  tail -240 "$LOG" >&2 || true
  exit 1
fi

echo "PNX_TERRA_RUNTIME_SMOKE=PASS server_exit=$SERVER_EXIT java=$JAVA_MAJOR world=$WORLD"
