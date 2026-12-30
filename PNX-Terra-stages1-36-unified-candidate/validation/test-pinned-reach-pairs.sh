#!/usr/bin/env bash
# Test actual compiled record corpora against both frozen packs. Only disposable copies are mutated.
set -euo pipefail
[[ $# == 6 ]] || { echo "Usage: $0 legacy-pack exact-pack exact-generated-OrigenBoundsCatalog.java exact-core.jar exact-adapter.jar verified-on-disk-addons-dir" >&2; exit 2; }
source_root="$(cd "$(dirname "$0")/.." && pwd)"
legacy="$(realpath "$1")"; exact="$(realpath "$2")"; exact_catalog="$(realpath "$3")"
core="$(realpath "$4")"; adapter="$(realpath "$5")"; addons="$(realpath "$6")"
tmp="$(mktemp -d)"; trap 'rm -rf -- "$tmp"' EXIT
pkg=org/powernukkitx/terra/crosschunk/bounds
python3 "$source_root/validation/verify-exact-r16-reach.py" --legacy-pack "$legacy" --pack "$exact" --catalog "$exact_catalog"
mkdir "$tmp/edited"
python3 - "$exact_catalog" "$tmp/edited/OrigenBoundsCatalog.java" <<'PY'
import sys
from pathlib import Path
src=Path(sys.argv[1]).read_text()
if '62720, 439040' not in src:raise ValueError('missing expected reviewed row')
Path(sys.argv[2]).write_text(src.replace('62720, 439040','62719, 439040',1))
PY
for kind in legacy exact tampered; do
  out="$tmp/$kind";mkdir "$out"; args=()
  case "$kind" in legacy) src="$source_root/source/$pkg/OrigenBoundsCatalog.java" ;; exact) src="$exact_catalog";; tampered)src="$tmp/edited/OrigenBoundsCatalog.java";args=(-DtestMutatedRows=true);; esac
  javac -proc:none -J-XX:ActiveProcessorCount=1 -d "$out" -cp "$adapter:$core" "$source_root/tests/PinnedPackReachTest.java" "$source_root/source/$pkg/PinnedPackReach.java" "$src"
  java "-DtestAddonDir=$addons" "${args[@]}" -XX:ActiveProcessorCount=1 -Xmx224m -cp "$out:$adapter:$core" org.powernukkitx.terra.crosschunk.bounds.PinnedPackReachTest "$legacy" "$exact"
done
