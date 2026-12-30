#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
TERRA=""
args=("$@")
for ((i=0; i<${#args[@]}; i++)); do
  case "${args[$i]}" in
    --terra=*) TERRA="${args[$i]#--terra=}" ;;
    --terra)
      (( i + 1 < ${#args[@]} )) || { echo "Missing value for --terra" >&2; exit 2; }
      TERRA="${args[$((i+1))]}"
      ;;
  esac
done

[[ -n "$TERRA" ]] || { echo "Missing --terra directory" >&2; exit 2; }
[[ -d "$TERRA/.git" ]] || { echo "Terra directory is not a git checkout: $TERRA" >&2; exit 2; }

# Apply the established PNX/adapter source chain first. It also applies Terra
# Stages 1 and 15, which provide the placement-scope and guard APIs required by
# the final Sponge and placement-guard wiring below.
bash "$ROOT/apply-stages1-48.sh" "$@"

expected_terra="016961c19c41c2501737599175937ae40699beb1"
actual_terra="$(git -C "$TERRA" rev-parse HEAD)"
[[ "$actual_terra" == "$expected_terra" ]] || {
  echo "Terra revision mismatch: expected $expected_terra, found $actual_terra" >&2
  exit 1
}

for patch in \
  "$ROOT/patches/54-sponge-blockentity-capture.patch" \
  "$ROOT/patches/55-terra-placement-guard-wiring.patch" \
  "$ROOT/patches/59-compact-biome-grid.patch" \
  "$ROOT/patches/60-inline-extrusion-range.patch" \
  "$ROOT/patches/61-publish-context-and-biome-tags.patch" \
  "$ROOT/patches/62-registry-replacement-and-views.patch" \
  "$ROOT/patches/63-fixed-terra-addon-build-identity.patch" \
  "$ROOT/patches/65-biome-tag-query-identity-cache.patch" \
  "$ROOT/patches/66-extrusion-height-first.patch" \
  "$ROOT/patches/209-terra-skip-high-air-biome.patch" \
  "$ROOT/patches/135-compact-exact-authored-preflight.patch" \
  "$ROOT/patches/138-compact-exact-authored-cuboid-writes.patch" \
  "$ROOT/patches/139-compact-exact-authored-native-preflight.patch"; do
  echo "Applying $(basename "$patch")"
  git -C "$TERRA" apply --check "$patch"
  git -C "$TERRA" apply "$patch"
done

git -C "$TERRA" diff --check
echo "PNX-Terra Stages 1–55 source overlays applied; full runtime/gameplay acceptance remains open."
