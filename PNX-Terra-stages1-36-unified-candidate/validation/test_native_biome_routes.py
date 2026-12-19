#!/usr/bin/env python3
"""Validate native ConfigPack biome routes, inheritance, palettes and feature references."""

from __future__ import annotations

import argparse
from pathlib import Path

import yaml


ROUTES = {
    "MARSH": ("temperate-warm-flat", "biomes/land/maritime/wet/marsh.yml", "EQ_WARPED_WETLANDS",
              ("SMALL_DRIPLEAF", "BIG_DRIPLEAF"), ("GRASS_MARSH",)),
    "SWAMP": ("temperate-warm-flat", "biomes/land/maritime/wet/swamp.yml", "EQ_SWAMP",
              ("LILY_PADS", "DENSE_SWAMP_TREES"), ("GRASS_MUDDY",)),
    "GALLERY_FOREST": ("tropical-rainforest-flat", "biomes/land/maritime/wet/gallery_forest.yml",
                       "EQ_WARPED_WETLANDS", ("DENSE_PALM_TREES", "SUBTROPICAL_BUSHES"), ("GRASS_MARSH",)),
    "RED_DRY_PALM_FOREST": (
        "temperate-hot-dry-flat", "biomes/land/dry/warm_semi_arid/plain/red/red_dry_palm_forest.yml",
        "DRY_PALM_FOREST", ("DENSE_PALM_TREES", "DEAD_TREES_SPARSE"), ("RED_SANDY_GRASS", "RED_SAND_SLANT")),
}


def load_definitions(directory: Path) -> dict[str, tuple[Path, dict]]:
    result = {}
    for path in directory.rglob("*.yml"):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("id"), str):
            continue
        key = data["id"].lower()
        if key in result:
            raise ValueError(f"duplicate definition ID {data['id']}: {result[key][0]} and {path}")
        result[key] = (path, data)
    return result


def sequence(value) -> list:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def named_references(node, name: str) -> list[str]:
    found = []
    if isinstance(node, dict):
        for key, value in node.items():
            if key == name:
                if isinstance(value, dict):
                    for nested in value.values():
                        found.extend(str(item) for item in sequence(nested) if isinstance(item, str))
                else:
                    found.extend(str(item) for item in sequence(value) if isinstance(item, str))
            else:
                found.extend(named_references(value, name))
    elif isinstance(node, list):
        for value in node:
            found.extend(named_references(value, name))
    return found


def palette_references(node) -> set[str]:
    found = set()
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "palette":
                for entry in sequence(value):
                    if isinstance(entry, dict):
                        found.update(str(item) for item in entry if item != "<<" and not str(item).startswith("BLOCK:"))
            found.update(palette_references(value))
    elif isinstance(node, list):
        for value in node:
            found.update(palette_references(value))
    return found


def resolve_biome(key: str, definitions: dict, active: tuple[str, ...] = ()) -> list[tuple[Path, dict]]:
    lowered = key.lower()
    if lowered in active:
        raise ValueError(f"biome inheritance cycle: {' -> '.join(active + (lowered,))}")
    if lowered not in definitions:
        raise ValueError(f"unresolved biome parent {key}")
    path, data = definitions[lowered]
    closure = [(path, data)]
    for parent in sequence(data.get("extends")):
        closure.extend(resolve_biome(str(parent), definitions, active + (lowered,)))
    return closure


def validate(config: Path) -> None:
    biome_root = config / "biomes"
    biome_defs = load_definitions(biome_root)
    feature_defs = load_definitions(config / "features")
    palette_defs = load_definitions(config / "palettes")
    climate = yaml.safe_load(
        (config / "biome-distribution/stages/set_biomes_in_climates.yml").read_text(encoding="utf-8")
    )["stages"][0]["to"]
    colors = yaml.safe_load((biome_root / "colors.yml").read_text(encoding="utf-8"))
    terrain_signatures = set()

    for biome_id, (bucket, relative, terrain, required_features, required_palettes) in ROUTES.items():
        path = config / relative
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if data.get("id") != biome_id or data.get("type") != "BIOME":
            raise ValueError(f"{biome_id}: source is not the expected concrete biome definition")
        choices = sequence(climate.get(bucket))
        route_ids = [str(key) for choice in choices for key in choice] if all(
            isinstance(choice, dict) for choice in choices
        ) else [str(choice) for choice in choices if isinstance(choice, str)]
        if route_ids.count(biome_id) != 1:
            raise ValueError(f"{biome_id}: expected exactly one route in {bucket}, found {route_ids.count(biome_id)}")

        color_ref = data.get("color")
        if not isinstance(color_ref, str) or not color_ref.startswith("$biomes/colors.yml:"):
            raise ValueError(f"{biome_id}: map color must reference the pinned color catalog")
        color_key = color_ref.split(":", 1)[1]
        if color_key != biome_id or color_key not in colors:
            raise ValueError(f"{biome_id}: unresolved or mismatched map color {color_ref}")

        closure = resolve_biome(biome_id, biome_defs)
        inherited = [parent for _, definition in closure for parent in sequence(definition.get("extends"))]
        if terrain not in inherited and terrain not in sequence(data.get("extends")):
            raise ValueError(f"{biome_id}: expected terrain/climate parent {terrain} is absent")
        feature_refs = {ref for _, definition in closure for ref in named_references(definition, "features")}
        pending = list(feature_refs)
        while pending:
            feature_id = pending.pop()
            feature = feature_defs.get(feature_id.lower())
            if feature is None:
                raise ValueError(f"{biome_id}: unresolved inherited/nested feature reference {feature_id}")
            nested = set(named_references(feature[1], "features")) - feature_refs
            feature_refs.update(nested)
            pending.extend(nested)
        if not set(required_features).issubset(feature_refs):
            raise ValueError(f"{biome_id}: missing inherited ecological features {sorted(set(required_features) - feature_refs)}")
        palette_keys = {key for _, definition in closure for key in palette_references(definition)}
        missing_palettes = sorted(ref for ref in required_palettes if ref.lower() not in palette_defs)
        if missing_palettes or not set(required_palettes).issubset(palette_keys):
            raise ValueError(f"{biome_id}: missing referenced palette definitions/usage: {missing_palettes or sorted(set(required_palettes) - palette_keys)}")
        signature = (terrain, tuple(sorted(feature_refs)))
        if signature in terrain_signatures:
            raise ValueError(f"{biome_id}: route duplicates another selected ecosystem signature")
        terrain_signatures.add(signature)
        print(f"{biome_id}: route={bucket} inheritance={len(closure)} feature_refs={len(feature_refs)} PASS")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config-pack", required=True, type=Path)
    args = parser.parse_args()
    validate(args.config_pack)
    print(f"NATIVE_BIOME_ROUTE_VALIDATION=PASS profiles={len(ROUTES)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
