#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BUILD="${BUILD_DIR:-$ROOT/validation/block-property-alias-build}"
rm -rf "$BUILD"
mkdir -p "$BUILD"
javac --release 21 -Xlint:all -Werror -d "$BUILD" \
  "$ROOT/source/org/powernukkitx/terra/crosschunk/state/CanonicalBlockState.java" \
  "$ROOT/source/org/powernukkitx/terra/crosschunk/state/BlockStatePropertyBridge.java" \
  "$ROOT/tests/org/powernukkitx/terra/crosschunk/Stage21StateBridgeTest.java" \
  "$ROOT/tests/org/powernukkitx/terra/crosschunk/Stage29PropertyAliasTest.java"
java -cp "$BUILD" org.powernukkitx.terra.crosschunk.Stage21StateBridgeTest
java -cp "$BUILD" org.powernukkitx.terra.crosschunk.Stage29PropertyAliasTest
echo "Terra/PNX block property alias contract: PASS"
