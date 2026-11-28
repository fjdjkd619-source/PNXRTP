#!/usr/bin/env bash
set -euo pipefail

SERVER_JAR=""
ADAPTER_JAR=""
CONFIG_PACK=""
OUTPUT_DIR=""
while (($#)); do
  case "$1" in
    --server-jar) SERVER_JAR="${2:-}"; shift 2 ;;
    --adapter-jar) ADAPTER_JAR="${2:-}"; shift 2 ;;
    --config-pack) CONFIG_PACK="${2:-}"; shift 2 ;;
    --output) OUTPUT_DIR="${2:-}"; shift 2 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

for value in "$SERVER_JAR" "$ADAPTER_JAR" "$CONFIG_PACK" "$OUTPUT_DIR"; do
  [[ -n "$value" ]] || { echo "Missing required runtime smoke argument" >&2; exit 2; }
done
[[ -f "$SERVER_JAR" && -f "$ADAPTER_JAR" && -f "$CONFIG_PACK/pack.yml" ]] || {
  echo "Runtime smoke input missing: server JAR, adapter JAR, or ConfigPack" >&2
  exit 2
}

FEATURES=(
  FANTASY_FLOATING_ISLANDS
  FANTASY_CRYSTAL_CLUSTERS
  FANTASY_RUINED_WATCHTOWERS
  FANTASY_CASTLE_KEEPS
  FANTASY_HOMESTEADS
  FANTASY_UNDERGROUND_CRYPTS
  FANTASY_ANCIENT_SANCTUARIES
  FANTASY_WATER_BRIDGES
  FANTASY_UNDERGROUND_HALLS
)
BASE_BIOME="$CONFIG_PACK/biomes/abstract/base.yml"
[[ -f "$BASE_BIOME" ]] || { echo "ConfigPack base biome is missing" >&2; exit 1; }
for feature in "${FEATURES[@]}"; do
  grep -Fq -- "- $feature" "$BASE_BIOME" || {
    echo "Fantasy feature is not wired into the active base biome: $feature" >&2
    exit 1
  }
done
structure_count="$(find "$CONFIG_PACK/structures/fantasy" -maxdepth 1 -type f -name '*.tesf' | wc -l | tr -d ' ')"
[[ "$structure_count" -ge 9 ]] || {
  echo "Expected 9 fantasy structure scripts in ConfigPack, found $structure_count" >&2
  exit 1
}

mkdir -p "$OUTPUT_DIR"
WORK="$(mktemp -d)"
PID=""
cleanup() {
  if [[ -n "$PID" ]] && kill -0 "$PID" 2>/dev/null; then
    kill -TERM "$PID" 2>/dev/null || true
    for _ in $(seq 1 20); do
      kill -0 "$PID" 2>/dev/null || break
      sleep 1
    done
    kill -KILL "$PID" 2>/dev/null || true
  fi
  if [[ -n "$PID" ]]; then wait "$PID" 2>/dev/null || true; fi
  rm -rf "$WORK"
}
trap cleanup EXIT

mkdir -p "$WORK/plugins" "$WORK/terra/packs/OVERWORLD"
cp "$ADAPTER_JAR" "$WORK/plugins/PNX-Terra-1.0.0.jar"
cp -a "$CONFIG_PACK/." "$WORK/terra/packs/OVERWORLD/"
(
  cd "$WORK"
  exec java -Djava.awt.headless=true \
    -Dpnx.terra.smoke.generate-neighbors=true \
    -jar "$SERVER_JAR"
) >"$OUTPUT_DIR/server.log" 2>&1 &
PID=$!

deadline=$((SECONDS + 240))
while (( SECONDS < deadline )); do
  if grep -Fq "[PNX-Terra] Terra features populated chunk count=5" "$OUTPUT_DIR/server.log" \
      && grep -Fq "[PNX-Terra] TerraGenerator successfully attached to world!" "$OUTPUT_DIR/server.log"; then
    break
  fi
  if ! kill -0 "$PID" 2>/dev/null; then
    echo "PNX server exited before Terra smoke acceptance" >&2
    tail -n 250 "$OUTPUT_DIR/server.log" >&2 || true
    exit 1
  fi
  sleep 2
done

if ! grep -Fq "[PNX-Terra] Terra features populated chunk count=5" "$OUTPUT_DIR/server.log"; then
  echo "Timed out waiting for five successfully populated Terra chunks" >&2
  tail -n 300 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
fi
if ! grep -Fq "[PNX-Terra] TerraGenerator successfully attached to world!" "$OUTPUT_DIR/server.log"; then
  echo "TerraGenerator did not attach to the default world" >&2
  tail -n 300 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
fi
if grep -Eq '\[PNX-Terra\].*(ERROR|failed)|Terra population failed|Could not durably finalize Terra' "$OUTPUT_DIR/server.log"; then
  echo "PNX-Terra runtime error detected" >&2
  tail -n 300 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
fi

cat > "$OUTPUT_DIR/runtime-smoke.json" <<EOF
{
  "result": "PASS",
  "generator": "terra",
  "populated_chunks_required": 5,
  "fantasy_features_wired": ${#FEATURES[@]},
  "fantasy_structure_scripts": $structure_count
}
EOF
echo "PNX_TERRA_RUNTIME_SMOKE=PASS"
