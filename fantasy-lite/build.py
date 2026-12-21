#!/usr/bin/env python3
"""Build a separate experimental pack for unmodified PNX-Terra 6.6.1."""
import argparse
import gzip
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = ROOT / "PNX-Terra-stages1-36-unified-candidate"
sys.path.insert(0, str(CANDIDATE / "validation"))
from sponge_schematic import load_schematic, strip_block_entity_nbt

PIN = "445848bc9f9f28fab1d760f01f9a552d93944681"

def nbt_name(value):
    data = value.encode("utf-8")
    return struct.pack(">H", len(data)) + data

def sanitize(path):
    before = load_schematic(path)
    replacements = {s: strip_block_entity_nbt(s) for s in before.palette if "{" in s}
    if not replacements:
        return 0
    expected = [replacements.get(s, s) for s in before.palette]
    if len(set(expected)) != len(expected):
        raise ValueError(f"Palette collision; refusing to alter indices: {path}")
    original = path.read_bytes()
    compressed = original.startswith(b"\x1f\x8b")
    raw = gzip.decompress(original) if compressed else original
    for old, new in replacements.items():
        key = b"\x03" + nbt_name(old)
        if raw.count(key) != 1:
            raise ValueError(f"Ambiguous palette key in {path}: {old}")
        raw = raw.replace(key, b"\x03" + nbt_name(new), 1)
    path.write_bytes(gzip.compress(raw, mtime=0) if compressed else raw)
    after = load_schematic(path)
    if after.palette != tuple(sorted(expected)) or (
        before.version, before.width, before.height, before.length,
        before.offset_x, before.offset_y, before.offset_z
    ) != (
        after.version, after.width, after.height, after.length,
        after.offset_x, after.offset_y, after.offset_z
    ):
        raise ValueError(f"Unexpected schematic change: {path}")
    return len(replacements)


def adapt_scripts(pack):
    import re
    pattern = re.compile(r"minecraft:(chest|suspicious_sand|suspicious_gravel)\{LootTable:'[^']+'\}")
    replacements = {
        "chest": "minecraft:chest[facing=north,type=single,waterlogged=false]",
        "suspicious_sand": "minecraft:suspicious_sand[dusted=0]",
        "suspicious_gravel": "minecraft:suspicious_gravel[dusted=0]",
    }
    changes = {}
    for path in sorted(pack.rglob("*.tesf")):
        source = path.read_text(encoding="utf-8")
        updated, count = pattern.subn(lambda m: replacements[m[1]], source)
        if re.search(r"minecraft:[a-z_]+\{", updated):
            raise ValueError(f"Unconverted inline block NBT: {path}")
        if count:
            path.write_text(updated, encoding="utf-8")
            changes[path.relative_to(pack).as_posix()] = count
    return changes


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", required=True, type=Path, help="Clean pinned TerraOverworldConfig git checkout")
    parser.add_argument("--output", required=True, type=Path, help="New ZIP file")
    args = parser.parse_args()
    base = args.base.resolve()
    output = args.output.resolve()
    if output.exists():
        raise SystemExit("Output already exists; choose a new file")
    head = subprocess.check_output(["git", "-C", str(base), "rev-parse", "HEAD"], text=True).strip()
    if head != PIN or subprocess.check_output(["git", "-C", str(base), "status", "--porcelain"], text=True).strip():
        raise SystemExit("Require clean pinned base checkout")
    with tempfile.TemporaryDirectory() as tmp:
        pack = Path(tmp) / "OVERWORLD"
        shutil.copytree(base, pack, ignore=shutil.ignore_patterns(".git"))
        subprocess.run([sys.executable, str(CANDIDATE / "validation/migrate-terra-661-configpack.py"), "--root", str(pack)], check=True)
        subprocess.run(["bash", str(CANDIDATE / "content-pack/apply-fantasy-pack.sh"), "--terra-config", str(pack)], check=True)
        scripts = sorted(pack.rglob("*.tesf"))
        ids = [p.stem for p in scripts]
        if len(set(ids)) != len(ids):
            raise ValueError("Duplicate TerraScript IDs")
        manifest = json.loads((CANDIDATE / "content-pack/fantasy/manifest.json").read_text())
        missing = (set(manifest["structures"]) | {"spruce_tree_procedural"}) - set(ids)
        if missing:
            raise ValueError(f"Missing scripts: {sorted(missing)}")
        script_changes = adapt_scripts(pack)
        changes = {}
        for path in sorted(pack.rglob("*.schem")):
            count = sanitize(path)
            if count:
                changes[path.relative_to(pack).as_posix()] = count
        import yaml
        for path in pack.rglob("*.yml"):
            yaml.safe_load(path.read_text(encoding="utf-8"))
        output.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(output, "x", zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(pack.rglob("*")):
                if path.is_file() and not any(part.startswith('.') for part in path.relative_to(pack).parts):
                    archive.write(path, path.relative_to(pack).as_posix())
        with zipfile.ZipFile(output) as archive:
            if archive.testzip() or "pack.yml" not in archive.namelist():
                raise ValueError("Invalid archive")
        print(json.dumps({"scripts": len(ids), "fantasy_structures": len(manifest["structures"]), "sanitized_palettes": changes, "sanitized_scripts": script_changes, "output": str(output), "runtime_verified": False}, indent=2))

if __name__ == "__main__":
    run()
