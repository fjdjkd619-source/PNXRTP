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
  PNX_PATCH="$ROOT/patches/36-standalone-core-deferred-entity-api.patch"
else
  PNX_PATCH="$ROOT/patches/36-pnx-deferred-entity-api.patch"
fi
for spec in "$PNX:$PNX_PATCH" "$ADAPTER:$ROOT/patches/36-stage36-deferred-entity-lifecycle.patch"; do
  IFS=: read -r dir patch <<< "$spec"
  git -C "$dir" apply --check "$patch"
  git -C "$dir" apply "$patch"
  git -C "$dir" diff --check
done
echo "Stage 1–36 source patches applied (standalone-core=$STANDALONE_CORE). Full upstream build and runtime certification are still required."
