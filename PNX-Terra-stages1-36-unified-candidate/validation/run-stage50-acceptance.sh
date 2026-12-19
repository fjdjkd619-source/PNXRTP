#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CANDIDATE=""
TERRA_CONFIG=""
PNX_ROOT=""
INVENTORY=""
BOUNDS_CATALOG=""
BOUNDS_SUMMARY=""
OUTPUT=""

while (($#)); do
  case "$1" in
    --candidate) CANDIDATE="${2:-}"; shift 2 ;;
    --terra-config) TERRA_CONFIG="${2:-}"; shift 2 ;;
    --pnx) PNX_ROOT="${2:-}"; shift 2 ;;
    --inventory) INVENTORY="${2:-}"; shift 2 ;;
    --bounds-catalog) BOUNDS_CATALOG="${2:-}"; shift 2 ;;
    --bounds-summary) BOUNDS_SUMMARY="${2:-}"; shift 2 ;;
    --output) OUTPUT="${2:-}"; shift 2 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

for value in "$CANDIDATE" "$TERRA_CONFIG" "$PNX_ROOT" "$INVENTORY" "$BOUNDS_CATALOG" "$BOUNDS_SUMMARY" "$OUTPUT"; do
  [[ -n "$value" ]] || { echo "Missing required Stage 50 argument" >&2; exit 2; }
done
[[ -d "$CANDIDATE" && -d "$TERRA_CONFIG" && -d "$PNX_ROOT" ]] || { echo "Stage 50 checkout directory missing" >&2; exit 2; }

PNX_JAR="$PNX_ROOT/build/powernukkitx.jar"
[[ -s "$PNX_JAR" ]] || { echo "Stage 50 requires the built pinned Core JAR: $PNX_JAR" >&2; exit 2; }
JAVA_MAJOR="$(javac -version 2>&1 | awk '{print $2}' | cut -d. -f1)"
[[ "$JAVA_MAJOR" =~ ^[0-9]+$ && "$JAVA_MAJOR" -ge 25 ]] || {
  echo "Stage 50 requires javac 25 or newer to read the pinned Core class files (major 69)." >&2
  exit 2
}
export JAVA_RELEASE="${JAVA_RELEASE:-25}"
[[ "$JAVA_RELEASE" == "25" ]] || {
  echo "Stage 50 pinned Core regression compilation requires JAVA_RELEASE=25." >&2
  exit 2
}
export PNX_CLASSPATH="${PNX_CLASSPATH:-$PNX_JAR}"
export PNX_RUNTIME_CLASSPATH="${PNX_RUNTIME_CLASSPATH:-$PNX_JAR}"

echo "== Stage 50: content and bounds acceptance =="
python3 "$ROOT/validation/stage50_acceptance.py" \
  --candidate "$CANDIDATE" \
  --terra-config "$TERRA_CONFIG" \
  --inventory "$INVENTORY" \
  --bounds-catalog "$BOUNDS_CATALOG" \
  --bounds-summary "$BOUNDS_SUMMARY" \
  --output "$OUTPUT"

echo "== Stage 50: source and patch acceptance =="
bash -n "$ROOT/content-pack/apply-fantasy-pack.sh"
bash -n "$ROOT/validation/run-runtime-smoke.sh"
test -s "$ROOT/deployment/configure-terra-world.sh"
grep -Fq 'bash "$ROOT/deployment/configure-terra-world.sh" --server-root "$WORK" --world world' "$ROOT/validation/run-runtime-smoke.sh" || {
  echo "Runtime smoke must invoke the candidate deployment configurator from its root" >&2
  exit 1
}
python3 -m py_compile "$ROOT/validation/migrate-terra-661-configpack.py" "$ROOT/tools/generate_bounds_profiles.py"
python3 "$ROOT/validation/test_bounds_expression_analyzer.py"
python3 "$ROOT/validation/test_sponge_schematic.py"
bash -n "$ROOT/validation/run-core-tests.sh"
bash -n "$ROOT/validation/run-delegate-contract-compile.sh"
bash -n "$ROOT/validation/run-entity-spawn-contract-compile.sh"
bash -n "$ROOT/validation/run-pnx-be-contract-compile.sh"
bash -n "$ROOT/validation/run-runtime-contract-compile.sh"
python3 "$ROOT/validation/test_seasonal_climate_integration.py" --candidate "$ROOT"
python3 "$ROOT/validation/test_native_biome_routes.py" --config-pack "$TERRA_CONFIG"
bash "$ROOT/validation/check-stage37-42-patch.sh"
PNX_ROOT="$PNX_ROOT" bash "$ROOT/validation/run-stage36-pnx-api-patch-test.sh"

surface_classes="$(mktemp -d)"
javac --release 25 -cp "$PNX_CLASSPATH" -d "$surface_classes" "$ROOT/validation/SeasonalSurfaceContract.java"
java -cp "$surface_classes:$PNX_RUNTIME_CLASSPATH" org.powernukkitx.level.format.SeasonalSurfaceContract

echo "== Stage 50: pinned Core regression suites (Java $JAVA_RELEASE) =="
bash "$ROOT/validation/run-core-tests.sh"

echo "== Stage 50: adapter and PNX contract suites =="
bash "$ROOT/validation/run-delegate-contract-compile.sh"
bash "$ROOT/validation/run-entity-spawn-contract-compile.sh"
bash "$ROOT/validation/run-pnx-be-contract-compile.sh"
bash "$ROOT/validation/run-runtime-contract-compile.sh"

echo "STAGE50_ACCEPTANCE=PASS"
