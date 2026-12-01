#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
CANDIDATE=""
PNX=""
TERRA=""
ADAPTER_CHECKOUT=""
CONFIG_CHECKOUT=""
ARTIFACTS=""
INVENTORY=""
SEED=""
EXPECTED_HEAD=""

while (($#)); do
  case "$1" in
    --candidate) CANDIDATE="\${2:-}"; shift 2 ;;
    --pnx) PNX="\${2:-}"; shift 2 ;;
    --terra) TERRA="\${2:-}"; shift 2 ;;
    --adapter-checkout) ADAPTER_CHECKOUT="\${2:-}"; shift 2 ;;
    --config-checkout) CONFIG_CHECKOUT="\${2:-}"; shift 2 ;;
    --artifacts) ARTIFACTS="\${2:-}"; shift 2 ;;
    --inventory) INVENTORY="\${2:-}"; shift 2 ;;
    --seed) SEED="\${2:-}"; shift 2 ;;
    --expected-candidate-head) EXPECTED_HEAD="\${2:-}"; shift 2 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

for value in "$CANDIDATE" "$PNX" "$TERRA" "$ADAPTER_CHECKOUT" "$CONFIG_CHECKOUT" \
             "$ARTIFACTS" "$INVENTORY" "$SEED" "$EXPECTED_HEAD"; do
  [[ -n "$value" ]] || { echo "Missing required Terra acceptance argument" >&2; exit 2; }
done

SERVER_JAR="$ARTIFACTS/pnx/powernukkitx.jar"
ADAPTER_JAR="$ARTIFACTS/adapter/PNX-Terra-1.0.0.jar"
CONFIG_PACK="$ARTIFACTS/content-pack/terra-overworld-fantasy"
[[ -s "$SERVER_JAR" && -s "$ADAPTER_JAR" && -s "$INVENTORY" ]] || {
  echo "Missing built JAR or post-migration inventory" >&2; exit 2;
}
mkdir -p "$ARTIFACTS/acceptance"

python3 "$ROOT/validation/acceptance/verify_bounds_jar.py" \
  --adapter-jar "$ADAPTER_JAR" \
  --inventory "$INVENTORY" \
  --minimum 228 \
  --output "$ARTIFACTS/acceptance/catalog-jar.json"

bash "$ROOT/validation/acceptance/run-world-storage-acceptance.sh" \
  --server-jar "$SERVER_JAR" \
  --adapter-jar "$ADAPTER_JAR" \
  --config-pack "$CONFIG_PACK" \
  --seed "$SEED" \
  --output "$ARTIFACTS/acceptance/world-storage"

python3 "$ROOT/validation/acceptance/provenance.py" capture \
  --candidate "$CANDIDATE" \
  --pnx "$PNX" \
  --terra "$TERRA" \
  --adapter "$ADAPTER_CHECKOUT" \
  --config "$CONFIG_CHECKOUT" \
  --artifacts "$ARTIFACTS" \
  --expected-candidate-head "$EXPECTED_HEAD" \
  --manifest "$ARTIFACTS/acceptance/provenance.json"

python3 "$ROOT/validation/acceptance/provenance.py" verify \
  --candidate "$CANDIDATE" \
  --pnx "$PNX" \
  --terra "$TERRA" \
  --adapter "$ADAPTER_CHECKOUT" \
  --config "$CONFIG_CHECKOUT" \
  --artifacts "$ARTIFACTS" \
  --expected-candidate-head "$EXPECTED_HEAD" \
  --manifest "$ARTIFACTS/acceptance/provenance.json"

(
  cd "$ARTIFACTS"
  find . -type f ! -name 'SHA256SUMS.txt' -print0 | sort -z \
    | xargs -0 sha256sum > SHA256SUMS.txt
  sha256sum -c SHA256SUMS.txt
)
echo "TERRA_RUNTIME_ACCEPTANCE_HARNESS=PASS"
