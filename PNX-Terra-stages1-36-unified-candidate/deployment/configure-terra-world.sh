#!/usr/bin/env bash
set -euo pipefail

ROOT="."
WORLD="world"
SEED=""
while (($#)); do
  case "$1" in
    --server-root) ROOT="${2:?missing server root}"; shift 2 ;;
    --world) WORLD="${2:?missing world name}"; shift 2 ;;
    --seed) SEED="${2:?missing seed}"; shift 2 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done
ROOT="$(cd "$ROOT" && pwd)"
CONFIG="$ROOT/worlds/$WORLD/config.json"
PLUGIN="$ROOT/plugins/PNX-Terra-1.0.0.jar"
PACK="$ROOT/terra/packs/OVERWORLD/pack.yml"

[[ -s "$PLUGIN" ]] || {
  echo "Missing $PLUGIN. Install only the shaded PNX-Terra plugin JAR in plugins/." >&2
  exit 1
}
[[ -s "$PACK" ]] || {
  echo "Missing $PACK. Install the migrated Terra ConfigPack at terra/packs/OVERWORLD/." >&2
  exit 1
}

python3 - "$CONFIG" "$SEED" <<'PY'
import json
import secrets
import sys
from pathlib import Path

path = Path(sys.argv[1])
seed_text = sys.argv[2]
path.parent.mkdir(parents=True, exist_ok=True)
seed = int(seed_text) if seed_text else secrets.randbits(64) - (1 << 63)

def generator(name, dimension_id, dimension_name, min_y, max_y, sections, preset=None):
    return {
        "name": name,
        "seed": seed,
        "enableAntiXray": False,
        "antiXrayMode": "LOW",
        "preDeobfuscate": True,
        "dimensionData": {
            "dimensionName": dimension_name,
            "dimensionId": dimension_id,
            "minHeight": min_y,
            "maxHeight": max_y,
            "height": max_y - min_y + (1 if min_y <= 0 < max_y else 0),
            "chunkSectionCount": sections
        },
        "preset": preset or {}
    }

if path.exists():
    original = path.read_text(encoding="utf-8")
    data = json.loads(original)
    if not isinstance(data, dict):
        raise SystemExit("Existing config.json root must be an object")
    generators = data.get("generators")
    if not isinstance(generators, dict) or not generators:
        raise SystemExit("Existing config.json has no generators map; refusing to replace it")
    key = "0" if "0" in generators else 0 if 0 in generators else None
    if key is None or not isinstance(generators[key], dict):
        raise SystemExit("Existing config.json has no overworld generator entry (key 0)")
    overworld = generators[key]
    backup = path.with_suffix(path.suffix + ".pre-terra.bak")
    if not backup.exists():
        backup.write_text(original, encoding="utf-8")
    # Keep every existing generator option, seed and dimension setting intact.
    overworld["name"] = "terra"
    preset = overworld.get("preset")
    if not isinstance(preset, dict):
        preset = {}
    preset["pack"] = "overworld"
    preset.setdefault("structures", True)
    overworld["preset"] = preset
    data["generators"] = generators
else:
    data = {
        "format": "leveldb",
        "enable": True,
        "generators": {
            "0": generator("terra", 0, "minecraft:overworld", -64, 319, 24,
                           {"pack": "overworld", "structures": True}),
            "1": generator("nether", 1, "minecraft:nether", 0, 127, 8),
            "2": generator("the_end", 2, "minecraft:the_end", 0, 255, 16)
        }
    }

tmp = path.with_suffix(path.suffix + ".tmp")
tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
tmp.replace(path)
print(f"Terra generator configured for overworld: {path}")
print("Existing seed, dimension settings, and Nether/End generators were preserved.")
PY

echo "NOTE: Existing chunks are not regenerated. For a fully Terra-generated world, create a NEW world name before first startup."
