#!/usr/bin/env bash
set -Eeuo pipefail

on_error() {
  local status=$?
  echo "PNX-Terra runtime smoke failed at line ${BASH_LINENO[0]:-unknown} (exit ${status})" >&2
  if [[ -n "${OUTPUT_DIR:-}" && -f "${OUTPUT_DIR}/server.log" ]]; then
    echo "----- PNX server.log (last 300 lines) -----" >&2
    tail -n 300 "${OUTPUT_DIR}/server.log" >&2 || true
  fi
  exit "$status"
}
trap on_error ERR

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
[[ -s "$SERVER_JAR" && -s "$ADAPTER_JAR" && -f "$CONFIG_PACK/pack.yml" ]] || {
  echo "Runtime smoke input missing: executable server JAR, adapter JAR, or ConfigPack" >&2
  exit 2
}
unzip -p "$SERVER_JAR" META-INF/MANIFEST.MF | grep -Fq 'Main-Class: org.powernukkitx.JarStart' || {
  echo "The supplied PNX JAR is not the runnable ShadowJar (expected org.powernukkitx.JarStart)" >&2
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

FANTASY_BIOMES=(
  CRYSTAL_HIGHLANDS
  ENCHANTED_GROVE
  ANCIENT_HIGHLANDS
)
FANTASY_BIOME_DIR="$CONFIG_PACK/biomes/land/temperate/oceanic/fantasy"
for biome in "${FANTASY_BIOMES[@]}"; do
  grep -R -Fq "id: $biome" "$FANTASY_BIOME_DIR" || {
    echo "Fantasy biome definition is missing: $biome" >&2
    exit 1
  }
  grep -Fq "$biome:" "$CONFIG_PACK/biomes/colors.yml" || {
    echo "Fantasy biome color is missing: $biome" >&2
    exit 1
  }
  grep -Fq -- "- $biome: 1" "$CONFIG_PACK/biome-distribution/stages/set_biomes_in_climates.yml" || {
    echo "Fantasy biome is not connected to climate distribution: $biome" >&2
    exit 1
  }
done
structure_count="$(find "$CONFIG_PACK/structures/fantasy" -maxdepth 1 -type f -name '*.tesf' | wc -l | tr -d ' ')"
[[ "$structure_count" -ge 9 ]] || {
  echo "Expected 9 fantasy structure scripts in ConfigPack, found $structure_count" >&2
  exit 1
}
grep -Eq '^continental-offset:[[:space:]]*0\.15([[:space:]]|$)' "$CONFIG_PACK/customization.yml" || {
  echo "R4 continental-offset tuning is missing" >&2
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
bash "$ROOT/deployment/configure-terra-world.sh" --server-root "$WORK" --world world
(
  cd "$WORK"
  exec java -Xms512m -Xmx2g -Djava.awt.headless=true \
    -Dpnx.terra.smoke.generate-neighbors=true \
    -jar "$SERVER_JAR" </dev/null
) >"$OUTPUT_DIR/server.log" 2>&1 &
PID=$!

deadline=$((SECONDS + 300))
while (( SECONDS < deadline )); do
  if grep -Fq "[PNX-Terra] Terra features populated chunk count=5" "$OUTPUT_DIR/server.log" \
      && grep -Fq "[PNX-Terra] TerraGenerator successfully attached to world!" "$OUTPUT_DIR/server.log" \
      && grep -Eq '\[PNX-Terra\] Terra feature stages completed count=[1-9][0-9]*' "$OUTPUT_DIR/server.log"; then
    break
  fi
  if ! kill -0 "$PID" 2>/dev/null; then
    echo "PNX server exited before Terra smoke acceptance" >&2
    tail -n 250 "$OUTPUT_DIR/server.log" >&2 || true
    exit 1
  fi
  sleep 2
done

# Population is not the end of the generation transaction: cross-chunk WAL
# projections must be applied and the target chunk durably persisted afterwards.
persist_deadline=$((SECONDS + 180))
persisted_targets=0
while (( SECONDS < persist_deadline )); do
  # grep returns 1 before the first persistence event; tolerate that expected state
  # under set -euo pipefail so the bounded wait can continue.
  persisted_targets="$( (grep -F "[PNX-Terra] Cross-chunk target persisted chunk=" "$OUTPUT_DIR/server.log" || true) \
    | sed 's/.*chunk=//' | sort -u | wc -l | tr -d ' ')"
  if (( persisted_targets >= 5 )); then break; fi
  if ! kill -0 "$PID" 2>/dev/null; then
    echo "PNX server exited before five cross-chunk targets were durably persisted" >&2
    tail -n 300 "$OUTPUT_DIR/server.log" >&2 || true
    exit 1
  fi
  sleep 2
done
if (( persisted_targets < 5 )); then
  echo "Timed out waiting for five durably persisted cross-chunk targets; observed $persisted_targets" >&2
  tail -n 300 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
fi

if grep -Fq "Can't find block mapping for" "$OUTPUT_DIR/server.log"; then
  echo "Terra schematic palette contains block states that PNX cannot map; AIR substitution is not accepted" >&2
  grep -Fn "Can't find block mapping for" "$OUTPUT_DIR/server.log" | tail -n 80 >&2 || true
  tail -n 250 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
fi
if grep -Eqi 'Failed to load script|TerraScript.*(ERROR|failed)|Could not load.*ConfigPack|Can.t find terra config pack' "$OUTPUT_DIR/server.log"; then
  echo "Terra ConfigPack or TerraScript structure loading failed" >&2
  grep -Ein 'Failed to load script|TerraScript.*(ERROR|failed)|Could not load.*ConfigPack|Can.t find terra config pack' "$OUTPUT_DIR/server.log" | tail -n 80 >&2 || true
  tail -n 250 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
fi
grep -Fq "[PNX-Terra] ConfigPack ready: id=overworld" "$OUTPUT_DIR/server.log" || {
  echo "Migrated R4 ConfigPack OVERWORLD did not load" >&2
  tail -n 300 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
}
grep -Fq "[PNX-Terra] TerraGenerator successfully attached to world!" "$OUTPUT_DIR/server.log" || {
  echo "TerraGenerator did not attach to the default overworld" >&2
  tail -n 300 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
}
grep -Fq "[PNX-Terra] Terra features populated chunk count=5" "$OUTPUT_DIR/server.log" || {
  echo "Timed out waiting for five successfully populated Terra chunks" >&2
  tail -n 300 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
}
grep -Eq '\[PNX-Terra\] Terra feature stages completed count=[1-9][0-9]*' "$OUTPUT_DIR/server.log" || {
  echo "Terra ConfigPack feature stages did not complete successfully" >&2
  tail -n 300 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
}
if grep -Eq '\[PNX-Terra\].*(ERROR|failed)|Terra population failed|Could not durably finalize Terra' "$OUTPUT_DIR/server.log"; then
  echo "PNX-Terra runtime error detected" >&2
  tail -n 300 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
fi

cat > "$OUTPUT_DIR/runtime-smoke.json" <<EOF
{
  "result": "PASS",
  "generator": "terra",
  "default_world_attached": true,
  "successfully_populated_chunks_required": 5,
  "feature_stage_execution_observed": true,
  "cross_chunk_targets_durably_persisted": $persisted_targets,
  "script_files_present_in_pack": $structure_count,
  "script_load_errors_observed": false,
  "script_execution_scope": "runtime log contains no observed TerraScript load errors; successful parsing and execution of every script are not independently instrumented",
  "fantasy_feature_definitions_wired": ${#FEATURES[@]},
  "fantasy_biome_definitions_wired": ${#FANTASY_BIOMES[@]},
  "fantasy_structure_scripts_loaded_in_pack": $structure_count,
  "runtime_scope": "Terra terrain and ConfigPack population pipeline executed; this smoke does not claim a rare structure was physically placed in the small spawn sample."
}
EOF
echo "PNX_TERRA_RUNTIME_SMOKE=PASS"
