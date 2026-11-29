#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
PACK="$ROOT/fantasy"
TERRA_CONFIG=""
while (($#)); do
  case "$1" in
    --terra-config) TERRA_CONFIG="${2:-}"; shift 2 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done
[[ -n "$TERRA_CONFIG" && -d "$TERRA_CONFIG" ]] || { echo "Usage: $0 --terra-config DIR" >&2; exit 2; }
[[ -f "$TERRA_CONFIG/pack.yml" && -f "$TERRA_CONFIG/biomes/abstract/base.yml" && -f "$TERRA_CONFIG/customization.yml" ]] || {
  echo "Target is not a TerraOverworldConfig checkout" >&2; exit 1;
}

mkdir -p "$TERRA_CONFIG/features/fantasy" "$TERRA_CONFIG/structures/fantasy"
cp "$PACK/features/fantasy/"*.yml "$TERRA_CONFIG/features/fantasy/"
cp "$PACK/structures/fantasy/"*.tesf "$TERRA_CONFIG/structures/fantasy/"

# R4 ConfigPack terrain parameters, copied from the supplied
# terra-overworld-fantasy-6.6.1-candidate-r4 archive.
python3 - "$TERRA_CONFIG/customization.yml" "$TERRA_CONFIG/R4-OVERLAY-APPLIED.txt" <<'PY'
from pathlib import Path
import re
import sys

path = Path(sys.argv[1])
text = path.read_text(encoding="utf-8")
values = {
    "terrain-base-y-level": "65",
    "terrain-height": "230",
    "terrain-ocean-base-y-level": "60",
    "terrain-ocean-depth": "100",
    "continental-offset": "0.15",
    "continental-spread": "1",
    "continental-scale": "2",
    "elevation-scale": "1.05",
    "flatness-scale": "1.05",
    "flatness-percent": "0.26",
    "flatness-blend": "0.35",
    "flatness-factor": "0.95",
    "temperature-scale": "1.01",
    "temperature-min": "-1.04",
    "temperature-max": "1.025",
    "temperature-altitude-lapse-rate": "0.8",
    "temperature-altitude-lapse-start": "0.2",
    "ocean-shallow-threshold": "-0.15",
    "ocean-deep-threshold": "-0.8",
    "spot-spread": "2150",
    "large-spot-spawn-radius-offset": "4000",
    "large-spot-spread": "4150",
}
for key, value in values.items():
    pattern = re.compile(rf"(?m)^({re.escape(key)}:[ \t]*)[^\r\n]*(.*)$")
    text, count = pattern.subn(lambda m: m.group(1) + value + m.group(2), text, count=1)
    if count != 1:
        raise SystemExit(f"R4 overlay expected exactly one customization key: {key}")
path.write_text(text, encoding="utf-8")
Path(sys.argv[2]).write_text(
    "R4 ConfigPack terrain tuning applied to Terra 6.6.1 checkout.\n"
    + "\n".join(f"{k}: {v}" for k, v in values.items()) + "\n",
    encoding="utf-8",
)
print(f"R4 terrain overlay applied: {len(values)} settings")
PY

python3 - "$TERRA_CONFIG/biomes/abstract/base.yml" <<'PY'
from pathlib import Path
import re
import sys

path = Path(sys.argv[1])
text = path.read_text(encoding="utf-8")

def add_feature_list(stage: str, feature_ids: list[str]) -> None:
    global text
    match = re.search(rf"(?m)^  {re.escape(stage)}:\n((?:    - [A-Z0-9_]+(?:\n|$))+)", text)
    if not match:
        if stage != "landforms":
            raise SystemExit(f"Expected base biome feature list missing: {stage}")
        text = text.rstrip() + f"\n  {stage}:\n" + "".join(f"    - {feature}\n" for feature in feature_ids)
        return
    existing_ids = set(re.findall(r"(?m)^    - ([A-Z0-9_]+)$", match.group(1)))
    missing = [feature for feature in feature_ids if feature not in existing_ids]
    if missing:
        text = text[:match.end()] + "".join(f"    - {feature}\n" for feature in missing) + text[match.end():]

add_feature_list("structures", [
    "FANTASY_RUINED_WATCHTOWERS",
    "FANTASY_CASTLE_KEEPS",
    "FANTASY_HOMESTEADS",
    "FANTASY_UNDERGROUND_CRYPTS",
    "FANTASY_ANCIENT_SANCTUARIES",
    "FANTASY_WATER_BRIDGES",
    "FANTASY_UNDERGROUND_HALLS",
])
add_feature_list("landforms", [
    "FANTASY_FLOATING_ISLANDS",
    "FANTASY_CRYSTAL_CLUSTERS",
])
path.write_text(text, encoding="utf-8")
print("Fantasy feature roots wired into BASE biome")
PY

echo "R4 ConfigPack terrain overlay and fantasy structures applied."
