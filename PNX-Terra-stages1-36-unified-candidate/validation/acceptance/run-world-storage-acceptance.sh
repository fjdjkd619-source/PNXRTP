#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PLUGIN_ROOT="$ROOT/validation/acceptance/plugin"
SERVER_JAR=""
ADAPTER_JAR=""
CONFIG_PACK=""
OUTPUT=""
SEED=""
while (($#)); do
  case "$1" in
    --server-jar) SERVER_JAR="${2:-}"; shift 2 ;;
    --adapter-jar) ADAPTER_JAR="${2:-}"; shift 2 ;;
    --config-pack) CONFIG_PACK="${2:-}"; shift 2 ;;
    --output) OUTPUT="${2:-}"; shift 2 ;;
    --seed) SEED="${2:-}"; shift 2 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done
for value in "$SERVER_JAR" "$ADAPTER_JAR" "$CONFIG_PACK" "$OUTPUT" "$SEED"; do
  [[ -n "$value" ]] || { echo "Missing required world-storage acceptance argument" >&2; exit 2; }
done
[[ -s "$SERVER_JAR" && -s "$ADAPTER_JAR" && -f "$CONFIG_PACK/pack.yml" ]] || {
  echo "Missing runnable JAR or migrated ConfigPack" >&2; exit 2;
}
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
mkdir -p "$WORK/classes" "$WORK/fixtures"
javac -Xlint:all -Werror -cp "$SERVER_JAR:$ADAPTER_JAR" \
  -d "$WORK/classes" \
  "$PLUGIN_ROOT/src/main/java/org/powernukkitx/terra/acceptance/TerraRuntimeAcceptancePlugin.java"
jar --create --file "$WORK/TerraRuntimeAcceptance.jar" \
  -C "$WORK/classes" . -C "$PLUGIN_ROOT" plugin.yml
mkdir -p "$OUTPUT"
cp "$WORK/TerraRuntimeAcceptance.jar" "$OUTPUT/acceptance-plugin.jar"
for fixture in \
  fantasy_floating_island.tesf \
  fantasy_castle_keep.tesf \
  fantasy_ancient_city.tesf \
  fantasy_underground_catacombs.tesf; do
  test -s "$CONFIG_PACK/structures/fantasy/$fixture"
  cp "$CONFIG_PACK/structures/fantasy/$fixture" "$WORK/fixtures/$fixture"
done
bash "$ROOT/validation/run-runtime-smoke.sh" \
  --server-jar "$SERVER_JAR" \
  --adapter-jar "$ADAPTER_JAR" \
  --config-pack "$CONFIG_PACK" \
  --output "$OUTPUT" \
  --acceptance-plugin "$WORK/TerraRuntimeAcceptance.jar" \
  --acceptance-fixtures "$WORK/fixtures" \
  --acceptance-seed "$SEED"
test -s "$OUTPUT/runtime-acceptance.json"
python3 - "$OUTPUT/runtime-acceptance.json" "$SEED" <<'PY'
import json, sys
from pathlib import Path
report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
if report.get("result") != "PASS":
    raise SystemExit("world storage acceptance report is not PASS")
if int(report.get("seed", -1)) != int(sys.argv[2]):
    raise SystemExit("world storage acceptance seed mismatch")
required = {
    "fantasy_floating_island.tesf",
    "fantasy_castle_keep.tesf",
    "fantasy_ancient_city.tesf",
    "fantasy_underground_catacombs.tesf",
}
if set(report.get("structures", {})) != required:
    raise SystemExit("world storage acceptance did not verify all four structure fixtures")
if report.get("block_writes_verified_after_reopen", 0) <= 0:
    raise SystemExit("no block writes were verified after reopen")
if len(report.get("biome_ids_verified_after_reopen", [])) < 3:
    raise SystemExit("fewer than three biome IDs were verified after reopen")
print("TERRA_WORLD_STORAGE_ACCEPTANCE=PASS")
PY
