#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
bash "$ROOT/apply-stages1-35.sh" "$@"
PNX=""; ADAPTER=""; STANDALONE_CORE=0
while (($#)); do
  case "$1" in
    --pnx) PNX="${2:-}"; shift 2 ;;
    --adapter) ADAPTER="${2:-}"; shift 2 ;;
    --standalone-core) STANDALONE_CORE=1; shift ;;
    *) shift ;;
  esac
done
[[ -n "$PNX" && -n "$ADAPTER" ]] || { echo "Missing --pnx or --adapter directory" >&2; exit 2; }
if (( STANDALONE_CORE )); then
  python3 "$ROOT/tools/apply-standalone-core-entity-api.py" --pnx-root "$PNX"
else
  PNX_PATCH="$ROOT/patches/36-pnx-deferred-entity-api.patch"
  git -C "$PNX" apply --check "$PNX_PATCH"
  git -C "$PNX" apply "$PNX_PATCH"
  git -C "$PNX" diff --check
fi
ADAPTER_PATCH="$ROOT/patches/36-stage36-deferred-entity-lifecycle.patch"
git -C "$ADAPTER" apply --check "$ADAPTER_PATCH"
git -C "$ADAPTER" apply "$ADAPTER_PATCH"
git -C "$ADAPTER" diff --check
echo "Stage 1–36 source patches applied (standalone-core=$STANDALONE_CORE). Full upstream build and runtime certification are still required."
