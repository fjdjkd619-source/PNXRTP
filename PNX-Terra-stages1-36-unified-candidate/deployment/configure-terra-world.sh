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
[[ -n "$WORLD" && "$WORLD" != "." && "$WORLD" != ".." && "$WORLD" != */* && "$WORLD" != /* ]] || {
  echo "World must be a single folder name, not a path" >&2
  exit 2
}
ROOT="$(cd "$ROOT" && pwd)"
CONFIG="$ROOT/worlds/$WORLD/config.json"
PLUGIN="$ROOT/plugins/PNX-Terra-1.0.0.jar"
PACK="$ROOT/plugins/PNX-Terra/packs/OVERWORLD/pack.yml"

[[ -s "$PLUGIN" ]] || {
  echo "Missing $PLUGIN. Install only the shaded PNX-Terra plugin JAR in plugins/." >&2
  exit 1
}
[[ -s "$PACK" ]] || {
  echo "Missing $PACK. Install the migrated Terra ConfigPack at plugins/PNX-Terra/packs/OVERWORLD/." >&2
  exit 1
}

shopt -s nullglob
for stray_terra_jar in "$ROOT"/plugins/Terra-common-*.jar "$ROOT"/plugins/terra-common-*.jar; do
  echo "Do not install Terra-common as a PNX plugin: $stray_terra_jar. Only PNX-Terra-1.0.0.jar belongs in plugins/." >&2
  exit 1
done
shopt -u nullglob

# Reject the wrong shaded Terra artifact and mismatched ConfigPack before touching world config.
python3 - "$PLUGIN" "$PACK" <<'PY'
import re
import sys
import zipfile
from pathlib import Path

plugin, pack = map(Path, sys.argv[1:])
try:
    with zipfile.ZipFile(plugin) as jar:
        metadata = jar.read("plugin.yml").decode("utf-8")
        jar_entries = set(jar.namelist())
        required_classes = {
            "org/powernukkitx/terra/TerraPlugin.class",
            "org/powernukkitx/terra/PNXPlatform.class",
            "org/powernukkitx/terra/TerraGenerator.class",
        }
        missing_classes = sorted(required_classes - jar_entries)
        if missing_classes:
            raise SystemExit("PNX-Terra shaded JAR is incomplete; missing classes: " + ", ".join(missing_classes))
except (zipfile.BadZipFile, KeyError, UnicodeDecodeError) as exc:
    raise SystemExit(f"Invalid PNX-Terra plugin JAR or missing plugin.yml: {exc}")

def field(name):
    match = re.search(rf"(?m)^{re.escape(name)}:\s*([^\s#]+)", metadata)
    return match.group(1).strip().strip("'").strip('"') if match else None

if field("name") != "PNX-Terra":
    raise SystemExit("The JAR is not the PNX-Terra adapter plugin (plugin.yml name mismatch)")
if field("main") != "org.powernukkitx.terra.TerraPlugin":
    raise SystemExit("The JAR does not declare the expected PNX-Terra entry point")
if field("load") != "STARTUP":
    raise SystemExit("PNX-Terra must load at STARTUP so the terra generator is registered before PNX loads worlds")
api = field("api")
if not api or api.split(".", 1)[0] != "3":
    raise SystemExit(f"PNX-Terra plugin API must target PNX 3.x, got {api!r}")

load_phase = field("load")
if load_phase != "STARTUP":
    raise SystemExit(f"PNX-Terra must load at STARTUP before the default world generator is created, got {load_phase!r}")

pack_text = pack.read_text(encoding="utf-8")
pack_id = re.search(r"(?m)^id:\s*([^\s#]+)", pack_text)
if not pack_id or pack_id.group(1).upper() != "OVERWORLD":
    raise SystemExit("Terra pack.yml must declare id: OVERWORLD to match the world preset")
print(f"Verified plugin={field('name')} main={field('main')} api={api} load={load_phase} pack={pack_id.group(1)}")
PY

python3 - "$CONFIG" "$SEED" <<'PY'
import json
import secrets
import sys
from pathlib import Path

path = Path(sys.argv[1])
seed_text = sys.argv[2]
path.parent.mkdir(parents=True, exist_ok=True)
seed = int(seed_text) if seed_text else secrets.randbits(64) - (1 << 63)
if not -(1 << 63) <= seed < (1 << 63):
    raise SystemExit("Seed must fit a signed 64-bit integer")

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
    if seed_text:
        overworld["seed"] = seed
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
