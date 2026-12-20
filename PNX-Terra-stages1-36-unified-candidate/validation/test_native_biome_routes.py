#!/usr/bin/env python3
"""Validate native ConfigPack biome routes, inheritance, palettes and feature references."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import yaml


ROUTES = {
    "TROPICAL_MUSHROOM_FIELDS": ("climate", "tropical-mushroom", "biomes/land/unique/mushroom/tropical/tropical_mushroom_fields.yml",
                   ("EQ_ERODED_MOUNTAINS",), ("LARGE_MUSHROOMS", "FANTASY_SPORE_GARDENS"), ("MYCELIUM",)),
    "SEQUOIA_FOREST": ("climate", "boreal-warm", "biomes/land/continental/humid_continental/forest/sequoia_forest.yml",
                   ("EQ_MULTI_TERRACED_LAND",), ("SEQUOIA_FOREST_TREES", "FANTASY_CANOPY_WALKS"), ("GRASS_PODZOL",)),
    "SNOWY_DUNES": ("climate", "cold-desert", "biomes/land/dry/desert/cold/snowy_dunes.yml",
                   ("EQ_GLOBAL_DUNES",), ("BLEND_SNOW", "FANTASY_CARAVAN_SLEDS"), ("SNOW",)),
    "LAND_GLACIER": ("climate", "ice-cap", "biomes/land/polar/ice_cap/plain/land_glacier.yml",
                   ("EQ_ELEVATED_LANDSCAPES",), ("STONE_SLABS", "FANTASY_GLACIER_RIFTS"), ("SNOW_ICE_MIX",)),
    "MONSOON_FOREST": ("climate", "tropical-monsoon-flat", "biomes/land/tropical/monsoon/forest/monsoon_forest.yml",
                   ("EQ_MULTI_TERRACED_LAND",), ("MONSOON_TREES", "FANTASY_RAIN_COURTS"), ("GRASS_MOSSY",)),
    "BAMBOO_JUNGLE": ("climate", "tropical-rainforest-flat", "biomes/land/tropical/equatorial/forest/bamboo_jungle.yml",
                   ("EQ_MULTI_TERRACED_LAND",), ("BAMBOO_PATCHES", "FANTASY_BAMBOO_DOJOS"), ("GRASS",)),
    "TROPICAL_FLOODPLAIN": ("climate", "tropical-rainforest-flat", "biomes/land/tropical/equatorial/forest/tropical_floodplain.yml",
                   ("EQ_MANGROVE_SWAMP",), ("PALM_TREES", "FANTASY_RIVER_WEIRS"), ("BAMBOO_PONDS",)),
    "TROPICAL_RAINFOREST": ("climate", "tropical-rainforest-flat", "biomes/land/tropical/equatorial/forest/tropical_rainforest.yml",
                   ("EQ_LAND",), ("SPARSE_JUNGLE_TREES", "FANTASY_STEPPED_ZIGGURATS"), ("GRASS",)),
    "WET_SAVANNA": ("climate", "tropical-savanna-wet-flat", "biomes/land/tropical/savanna/plain/wet_savanna.yml",
                   ("SAVANNA",), ("TALL_GRASS", "FANTASY_RAISED_GRANARIES"), ("GRASS",)),
    "BLACK_SAND_BEACH": ("climate", "volcano-coast", "biomes/land/maritime/dry/black_sand_beach.yml",
                   ("EQ_FLAT_BUMPY",), ("FANTASY_BASALT_FURNACES",), ("BLACK_SAND", "BLACKSTONE", "SAND")),
    "CLOUD_FOREST": ("climate", "tropical-rainforest", "biomes/land/tropical/equatorial/mountain/cloud_forest.yml",
                   ("EQ_GLOBAL_ERODED_PILLARS",), ("CLOUD_FOREST_TREES", "FANTASY_ORCHID_CLOISTERS"), ("MOSS_TUFF",)),
    "DIKSAM_PLATEAU": ("climate", "hot-steppe-highlands-white", "biomes/land/dry/warm_semi_arid/mountain/white/diksam_plateau.yml",
                   ("EQ_ROCKY_BUTTES",), ("BOULDERS_FLAT", "FANTASY_STAR_DOMES"), ("SOCOTRA",)),
    "SNOWY_MOUNTAINS": ("climate", "boreal-snowy-highlands", "biomes/land/polar/tundra/mountain/snowy_mountains.yml",
                   ("EQ_LAND",), ("SNOW_LAYERS", "FANTASY_ALPINE_CHAPELS"), ("SNOW",)),
    "ROCKY_SHALLOW_OCEAN": ("climate", "temperate-shallow-ocean-midlands", "biomes/ocean/temperate/rocky_shallow_ocean.yml",
        ("OCEAN", "EQ_GLOBAL_OCEAN"), ("UNDERWATER_STONE_SPIKES", "RIVER_BOULDERS", "FANTASY_DROWNED_COLONNADES"), ("SAND_GRAVEL_OCEAN",)),
    "OCEAN_OVERHANGS": ("climate", "temperate-shallow-ocean-midlands", "biomes/ocean/temperate/ocean_overhangs.yml",
        ("OCEAN", "EQ_SUBMERGED_OVERHANGS"), ("OCEAN_BOULDERS", "FANTASY_SUBMERGED_LOCKS"), ("SAND_GRAVEL_OCEAN",)),
    "ERUPTED_VOLCANO": ("climate", "live-volcano", "biomes/spot/volcano/erupted_volcano.yml",
        ("EQ_VOLCANO", "CARVING_NONE"), ("VOLCANO_LAVA", "MOLTEN_ROCKS", "VOLCANO_SMOKE"), ("LAVA_CRACKS",)),
    "FLOWERING_FOREST": ("climate", "temperate-warm-flat", "biomes/land/temperate/subtropical_humid/forest/flowering_forest.yml",
                   ("BROADLEAF_FOREST",), ("MIXED_FLOWER_COVER", "FANTASY_GLASSHOUSES"), ("GRASS",)),
    "SUNFLOWER_PRAIRIE": ("climate", "boreal-hot-flat", "biomes/land/continental/humid_continental/plain/sunflower_prairie.yml",
                   ("PRAIRIE",), ("SUNFLOWER_COVER", "FANTASY_HAY_BARNS"), ("GRASS",)),
    "TAIGA_CLEARING": ("climate", "boreal-warm", "biomes/land/continental/humid_continental/plain/taiga_clearing.yml",
                   ("EQ_LAND",), ("MOSSY_BOULDERS", "FANTASY_HUNTING_LODGES"), ("STONY_GRASS",)),
    "PINE_BARRENS": ("climate", "boreal-coast-flat", "biomes/land/maritime/dry/pine_barrens.yml",
                   ("EQ_FLAT_ERODED",), ("FERNS", "FANTASY_TIMBER_STOCKADES"), ("PINE_BARRENS",)),
    "COLD_STEPPE": ("climate", "cold-steppe-flat", "biomes/land/dry/cold_semi_arid/cold_steppe.yml",
                   ("EQ_LAND",), ("DRY_GRASS", "FANTASY_BURIAL_MOUNDS"), ("PACKED_MUDDY_GRASS",)),
    "SAKURA_GROVE": ("climate", "temperate-warm-flat", "biomes/land/temperate/oceanic/forest/sakura_grove.yml",
                   ("EQ_MULTI_TERRACED_LAND", "TEMPERATE_MOUNTAINS"), ("SAKURA_TREES", "FANTASY_MOON_PAVILIONS"), ("MOSS_STONE",)),
    "DARK_FOREST": ("climate", "temperate-warm-flat", "biomes/land/temperate/oceanic/forest/dark_forest.yml",
                   ("EQ_MULTI_TERRACED_LAND", "ENVIRONMENT_LAND_TEMPERATE_OCEANIC"), ("DENSE_DARK_FOREST_TREES", "FANTASY_WITCH_HUTS"), ("COARSE_DIRT",)),
    "OAK_FOREST": ("climate", "temperate-warm-flat", "biomes/land/temperate/oceanic/forest/oak_forest.yml",
                   ("EQ_MULTI_TERRACED_LAND", "ENVIRONMENT_LAND_TEMPERATE_OCEANIC"), ("DENSE_OAK_TREE_PATCHES", "FANTASY_SAWMILLS"), ("GRASS",)),
    "BASALT_SMOKER_FIELD": ("climate", "temperate-deep-ocean", "biomes/ocean/temperate/fantasy/basalt_smoker_field.yml", ('ENVIRONMENT_MARINE_OCEAN', 'EQ_SUBMERGED_SPIKES', 'CARVING_OCEAN'), ('HYDROTHERMAL_VENTS',), ("BASALT_TUFF_OCEAN",)),
    "MESQUITE_RIFTS": ("climate", "temperate-steppe-flat", "biomes/land/dry/fantasy/mesquite_rifts.yml", ('ENVIRONMENT_LAND_DRY_WARM_SEMI_ARID', 'EQ_CRACKED_FLATS', 'CARVING_LAND'), ('DEAD_BUSHES', 'CACTUS_SPARSE', 'MESQUITE_TREES', 'DEAD_TREES_SPARSE'), ("XERIC",)),
    "TIDAL_GROTTO_CLIFFS": ("climate", "boreal-coast-highlands", "biomes/land/maritime/dry/fantasy/tidal_grotto_cliffs.yml", ('ENVIRONMENT_LAND_MARITIME_DRY', 'EQ_SEA_CAVES', 'CARVING_OCEAN'), ('RIVER_BOULDERS', 'COASTAL_WATER_POOLS'), ("SHALE_BEACH",)),
    "TEMPERATE_GRASSLAND": ("climate", "temperate-warm-flat", "biomes/land/temperate/oceanic/plain/temperate_grassland.yml",
                            ("EQ_LAND", "ENVIRONMENT_LAND_TEMPERATE_OCEANIC"), ("SPARSE_OAK_TREES", "POPPY_PATCH"), ("GRASS", "MUD")),
    "SWAMP_RIVER": ("river", "USE_SWAMP_RIVER", "biomes/river/unique/swamp_river.yml",
                    ("SWAMP", "EQ_GLOBAL_RIVER"), ("DENSE_SWAMP_TREES",), ()),

    # route kind, bucket, source, defining parents, defining features, palettes
    "OAK_SAVANNA": ("climate", "temperate-hot-flat", "biomes/land/temperate/oceanic/plain/oak_savanna.yml",
                    ("ENVIRONMENT_LAND_TEMPERATE_OCEANIC",), ("DRY_GRASS", "PUMPKIN_PATCHES"), ("GRASS_VARIATION",)),
    "SNOWY_PLAINS": ("climate", "tundra-flat", "biomes/land/polar/tundra/plain/snowy_plains.yml",
                     ("ENVIRONMENT_LAND_POLAR_TUNDRA",), ("SNOW_LAYERS", "BLEND_SNOW"), ("SNOW",)),
    "ALIEN_MARSH": ("spot", "spot", "biomes/land/continental/humid_continental/plain/alien_marsh.yml",
                    ("ENVIRONMENT_LAND_CONTINENTAL_HUMID", "EQ_CELL_MARSH"), ("OVERHANG_STONE_COLUMNS",), ("GRASS", "MUD")),
    "ARCHIPELAGO": ("island", "default-to", "biomes/land/maritime/wet/archipelago.yml",
                    ("ENVIRONMENT_LAND_MARITIME_WET", "EQ_ERODED_COAST"), ("KELP", "SEAGRASS"), ("MUDDY_BEACH", "SAND")),
    "FROZEN_ARCHIPELAGO": ("island", "polar-island", "biomes/land/maritime/frozen/frozen_archipelago.yml",
                           ("ENVIRONMENT_LAND_MARITIME_FROZEN", "EQ_ERODED_COAST"), ("ICE_COASTLINE", "SNOW_LAYERS"), ("SNOW",)),
    "MARSH": ("climate", "temperate-warm-flat", "biomes/land/maritime/wet/marsh.yml",
              ("ENVIRONMENT_LAND_MARITIME_WET", "EQ_WARPED_WETLANDS"), ("SMALL_DRIPLEAF", "BIG_DRIPLEAF"), ("GRASS_MARSH",)),
    "SWAMP": ("climate", "temperate-warm-flat", "biomes/land/maritime/wet/swamp.yml",
              ("ENVIRONMENT_LAND_MARITIME_WET", "EQ_SWAMP"), ("LILY_PADS", "DENSE_SWAMP_TREES"), ("GRASS_MUDDY",)),
    "GALLERY_FOREST": ("climate", "tropical-rainforest-flat", "biomes/land/maritime/wet/gallery_forest.yml",
                       ("ENVIRONMENT_LAND_MARITIME_WET", "EQ_WARPED_WETLANDS"), ("DENSE_PALM_TREES", "SUBTROPICAL_BUSHES"), ("GRASS_MARSH",)),
    "RED_DRY_PALM_FOREST": ("climate", "temperate-hot-dry-flat", "biomes/land/dry/warm_semi_arid/plain/red/red_dry_palm_forest.yml",
                            ("DRY_PALM_FOREST", "ENVIRONMENT_LAND_DRY_WARM_SEMI_ARID", "EQ_BUTTES"),
                            ("DENSE_PALM_TREES", "DEAD_TREES_SPARSE", "RED_DESERT_WELLS"), ("RED_SANDY_GRASS", "RED_SAND_SLANT")),
    "TRAVERTINE_TERRACES": ("climate", "temperate-warm-highlands", "biomes/land/unique/travertine_terraces.yml",
                            ("ENVIRONMENT_LAND_TEMPERATE_OCEANIC", "EQ_TRAVERTINE_TERRACES"),
                            ("TRAVERTINE_WATER", "TRAVERTINE_WATERFALLS"), ()),
    "FROZEN_MARSH": ("climate", "polar-coast-flat", "biomes/land/maritime/frozen/frozen_marsh.yml",
                     ("ENVIRONMENT_LAND_MARITIME_FROZEN", "EQ_WARPED_WETLANDS"), ("ICE_COASTLINE", "SNOW_LAYERS", "BLEND_SNOW"), ("GRASS",)),
    "MANGROVE_SWAMP": ("climate", "tropical-rainforest-flat", "biomes/land/maritime/wet/mangrove_swamp.yml",
                       ("ENVIRONMENT_LAND_MARITIME_WET", "EQ_MANGROVE_SWAMP"), ("MANGROVE_SEAGRASS", "MANGROVE_TREES"), ("MUD", "MUDDY_GRASS")),
    "YELLOWSTONE": ("spot", "spot", "biomes/land/continental/humid_continental/plain/yellowstone.yml",
                    ("ENVIRONMENT_LAND_CONTINENTAL_HUMID", "EQ_MULTI_TERRACED_LAND"),
                    ("SPARSE_OAK_TREES", "SPARSE_FALLEN_OAK_TREES"),
                    ("CALCITE", "YELLOWSTONE", "YELLOWSTONE_BASALT", "YELLOWSTONE_RED_SAND", "YELLOWSTONE_WATER")),
}


# Related ocean profiles are checked individually, never counted as independent ecosystems.
for suffix, bucket, parent in (
    ("OCEAN", "hot-ocean", "ENVIRONMENT_MARINE_OCEAN_LUKEWARM"),
    ("OCEAN_SLOPES", "hot-ocean", "EQ_SUBMERGED_SPIKES"),
    ("OCEAN_OVERHANGS", "hot-shallow-ocean-midlands", "EQ_SUBMERGED_OVERHANGS"),
    ("ISLAND_SHALLOWS", "island-hot-shallow-ocean", "EQ_SHALLOW_OCEAN"),
    ("DEEP_OCEAN", "hot-deep-ocean", "SUBTROPICAL_OCEAN"),
    ("DEEP_DEPTHS", "hot-deep-ocean", "SUBTROPICAL_DEEP_OCEAN"),
):
    name = "SUBTROPICAL_" + suffix
    folder = "deep-ocean/" if suffix.startswith("DEEP_") else ""
    roots = ("PHANTOM_NESTS", "UNDERWATER_SCULK_PATCHES") if suffix == "DEEP_DEPTHS" else ("SPARSE_GIANT_CLAMS", "OCEAN_BOULDERS")
    ROUTES[name] = ("climate", bucket, f"biomes/ocean/lukewarm/{folder}{name.lower()}.yml",
                    (parent, "PALETTE_SAND_OCEAN"), roots, ())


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


def choices_with_id(node, biome_id: str) -> int:
    if isinstance(node, dict):
        return int(biome_id in node) + sum(choices_with_id(value, biome_id) for key, value in node.items() if key != biome_id)
    if isinstance(node, list):
        return sum(choices_with_id(value, biome_id) for value in node)
    return 0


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


def check_catalog(config: Path, definitions: dict) -> None:
    """Reject disconnected or identical ecology profiles, without estimating area from weights."""
    roadmap = Path(__file__).resolve().parents[2] / "PROJECT_COMPLETION_ROADMAP.md"
    rows = roadmap.read_text(encoding="utf-8").split("- Сооружения (", 1)[0].splitlines()
    catalog = [name for row in rows if row.startswith("- ") and ") — " in row
               for name in re.findall(r"`([A-Z_]+)`", row)]
    if len(set(catalog)) < 60 or len(set(catalog)) != len(catalog):
        raise ValueError("R16 biome register incomplete or repeated")
    targets = set()
    for path in (config / "biome-distribution").rglob("*.yml"):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        for group in ("stages", "extrusions"):
            for stage in data.get(group, []) if isinstance(data, dict) else []:
                if isinstance(stage, dict):
                    targets.update(re.findall(r"\b[A-Z][A-Z_]+\b", str(stage.get("to", []))))
    signatures = {}
    for key in catalog:
        chain = [item for _, item in resolve_biome(key, definitions)]
        if key not in targets or chain[0].get("abstract"):
            raise ValueError(f"{key}: missing concrete biome or distribution target")
        parents = frozenset(d["id"] for d in chain if d["id"].startswith(("EQ_", "ENVIRONMENT_")))
        ecology = frozenset(f for d in chain for f in named_references(d, "features")
                            if not f.startswith("FANTASY_"))
        signature = parents, ecology, str(chain[0].get("palette"))
        if signature in signatures:
            raise ValueError(f"{key}: same ecological signature as {signatures[signature]}")
        signatures[signature] = key
    print(f"R16 static catalog: {len(signatures)} distinct signatures, frequencies unverified")


def validate(config: Path) -> None:
    addons = yaml.safe_load((config / "pack.yml").read_text(encoding="utf-8"))["addons"]
    if ({"config-attributes", "minecraft-attributes", "biome-provider-pipeline"} & addons.keys()
            or addons.get("biome-provider-pipeline-v2") != "1.+"
            or addons.get("biome-provider-extrusion") != "1.+"):
        raise ValueError("Incompatible Terra addons: run migrate-terra-661-configpack.py before the Fantasy overlay")
    biome_root = config / "biomes"
    biome_defs = load_definitions(biome_root)
    check_catalog(config, biome_defs)
    feature_defs = load_definitions(config / "features")
    palette_defs = load_definitions(config / "palettes")
    climate = yaml.safe_load(
        (config / "biome-distribution/stages/set_biomes_in_climates.yml").read_text(encoding="utf-8")
    )["stages"][0]["to"]
    colors = yaml.safe_load((biome_root / "colors.yml").read_text(encoding="utf-8"))
    # Terra hashes seed, cell and salt. Distinct sites on the same grid
    # can nominate the same column even when inherited from separate parents.
    grids = {}
    for _, feature in feature_defs.values():
        distributor = feature.get("distributor")
        if not feature["id"].startswith("FANTASY_") or not isinstance(distributor, dict):
            continue
        if distributor.get("type") == "PADDED_GRID":
            grids[feature["id"]] = tuple(distributor[field] for field in ("width", "padding", "salt"))
    shared = {name for name, grid in grids.items() if grid == (1088, 128, 48500)}
    if len(shared) != 81:
        raise ValueError(f"Expected 81 regional sites on shared grid, found {len(shared)}")
    for key, (_, biome) in biome_defs.items():
        if biome.get("abstract") or biome.get("type") != "BIOME":
            continue
        candidates = {name for _, parent in resolve_biome(key, biome_defs)
                      for name in named_references(parent, "features") if name in grids}
        occupied = {}
        for name in sorted(candidates):
            grid = grids[name]
            if grid in occupied:
                raise ValueError(f"{key}: competing inherited regional sites on {grid}: "
                                 f"{occupied[grid]} and {name}")
            occupied[grid] = name
    print(f"Checked {len(grids)} direct Fantasy grids across inherited biome stages")
    regional_choices = {
        "boreal-coast-highlands": [{"ROCKY_SEA_CAVES": 5}, {"TIDAL_GROTTO_CLIFFS": 1}],
        "temperate-steppe-flat": [{"XERIC_SHRUBLAND": 4}, {"DRYBRUSH": 4}, {"MESQUITE_RIFTS": 1}],
        "temperate-deep-ocean": [{"DEEP_OCEAN": 6}, {"DEEP_DEPTHS": 6}, {"BASALT_SMOKER_FIELD": 1}],
    }
    for bucket, expected in regional_choices.items():
        if climate.get(bucket) != expected:
            raise ValueError(f"{bucket}: regional choices or weights changed")
    terrain_signatures = set()

    for biome_id, (route_kind, bucket, relative, required_parents, required_features, required_palettes) in ROUTES.items():
        path = config / relative
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if data.get("id") != biome_id or data.get("type") != "BIOME":
            raise ValueError(f"{biome_id}: source is not the expected concrete biome definition")
        if biome_id == "YELLOWSTONE" and data.get("vanilla") != "minecraft:plains":
            raise ValueError("YELLOWSTONE must use the PNX plains delegate matching its humid-continental 0.8/0.4 climate")
        if biome_id == "SNOWY_PLAINS" and data.get("vanilla") != "minecraft:snowy_slopes":
            raise ValueError("SNOWY_PLAINS must use a cold PNX delegate; pinned snowy_plains maps to 0.5/0.5")
        if biome_id == "FROZEN_ARCHIPELAGO" and data.get("vanilla") != "minecraft:frozen_river":
            raise ValueError("FROZEN_ARCHIPELAGO must use a cold PNX delegate; pinned snowy_beach maps to 0.5/0.5")
        if route_kind == "climate":
            distribution = climate
            route_count = choices_with_id(distribution.get(bucket, []), biome_id)
            if biome_id.startswith("SUBTROPICAL_"):
                for choice in climate[bucket]:
                    for name, weight in choice.items():
                        if weight != (1 if name.startswith("SUBTROPICAL_") else 4):
                            raise ValueError(f"{bucket}: unexpected weight for {name}")
        elif route_kind == "river":
            stages = yaml.safe_load((config / "biome-distribution/stages/add_rivers.yml").read_text())["stages"]
            routes = [stage for stage in stages if stage.get("from") == bucket]
            if len(routes) != 1 or routes[0]["to"] != [{"SELF": 1}, {"SWAMP_RIVER": 1}] or bucket not in biome_defs["swamp"][1]["tags"]:
                raise ValueError("Invalid swamp channel")
            route_count = choices_with_id(routes[0]["to"], biome_id)
        elif route_kind == "spot":
            distribution = yaml.safe_load((config / "biome-distribution/stages/add_spots.yml").read_text(encoding="utf-8"))
            matches = [stage for stage in distribution["stages"] if stage.get("type") == "REPLACE" and stage.get("from") == bucket]
            if len(matches) != 1:
                raise ValueError(f"{biome_id}: expected exactly one {bucket} replacement stage, found {len(matches)}")
            route_count = choices_with_id(matches[0].get("to", []), biome_id)
        elif route_kind == "island":
            distribution = yaml.safe_load((config / "biome-distribution/stages/add_islands.yml").read_text(encoding="utf-8"))
            root = distribution["stages"][0]
            choices = root.get("default-to", []) if bucket == "default-to" else root.get("to", {}).get(bucket, [])
            route_count = choices_with_id(choices, biome_id)
        else:
            raise ValueError(f"{biome_id}: unsupported route kind {route_kind}")
        if route_count != 1:
            raise ValueError(f"{biome_id}: expected exactly one {route_kind}/{bucket} route, found {route_count}")

        color_ref = data.get("color")
        if not isinstance(color_ref, str) or not color_ref.startswith("$biomes/colors.yml:"):
            raise ValueError(f"{biome_id}: map color must reference the pinned color catalog")
        color_key = color_ref.split(":", 1)[1]
        if color_key != biome_id or color_key not in colors:
            raise ValueError(f"{biome_id}: unresolved or mismatched map color {color_ref}")

        closure = resolve_biome(biome_id, biome_defs)
        inherited = [parent for _, definition in closure for parent in sequence(definition.get("extends"))]
        for parent in required_parents:
            if parent not in inherited and parent not in sequence(data.get("extends")):
                raise ValueError(f"{biome_id}: expected terrain/climate parent {parent} is absent")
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
        signature = (tuple(sorted(required_parents)), tuple(sorted(feature_refs)))
        if signature in terrain_signatures:
            raise ValueError(f"{biome_id}: route duplicates another selected ecosystem signature")
        terrain_signatures.add(signature)
        print(f"{biome_id}: route={route_kind}/{bucket} inheritance={len(closure)} feature_refs={len(feature_refs)} PASS")

    extrusions = yaml.safe_load((config / "biome-distribution/extrusions/add_cave_biomes.yml").read_text())["extrusions"]
    spots = yaml.safe_load((config / "biome-distribution/stages/add_spots.yml").read_text())["stages"]
    if not any(stage.get("from") == "active-volcano" and {"live-volcano": 4} in stage.get("to", [])
               for stage in spots):
        raise ValueError("Missing active volcano source")
    lava = [e for e in extrusions if e["from"] == "LAVA_TUBES"]
    if ("LAVA_TUBES" not in biome_defs["erupted_volcano"][1]["tags"] or len(lava) != 1
            or lava[0]["to"] != [{"LAVA_TUBES": 1}]):
        raise ValueError("Broken volcanic cave extrusion")
    tube = biome_defs["lava_tubes"][1]
    if ("LAVA_CRACKS" not in palette_references(tube)
            or not {"LAVA_TUNNEL", "HORNITOS"}.issubset(tube["features"]["landforms"])
            or tube["features"]["structures"].count("FANTASY_MAGMA_CONDUITS") != 1):
        raise ValueError("Volcanic cave palette or structure missing")
    for surface, cave, weights, required in (
        ("ANCIENT_HIGHLANDS", "ANCIENT_CAVES", (3, 1), {"TRIAL_RUIN_REMNANTS", "FOSSILS",
            "SUSPICIOUS_SAND_DEPOSITS", "SUSPICIOUS_GRAVEL_DEPOSITS"}),
        ("ENCHANTED_GROVE", "SPIDER_CAVES", (5, 1), {"SPIDER_NESTS", "WEB_CROSS_STRANDS", "HANGING_WEB_STRANDS"}),
        ("ENCHANTED_GROVE_SUBTROPICAL", "JUNGLE_CAVES", (3, 7), {"LARGE_UNDERGROUND_BEE_NESTS", "HONEY_DRIPS"}),
    ):
        tags = biome_defs[surface.lower()][1]["tags"]
        routes = [e for e in extrusions if e["from"] in tags]
        if len(routes) != 1 or routes[0]["from"] != cave or routes[0]["sampler"]["type"] != "CELLULAR":
            raise ValueError(f"{surface}: missing or competing cave route")
        if routes[0]["to"] != [{"SELF": weights[0]}, {cave: weights[1]}]:
            raise ValueError(f"{surface}: cave frequency changed")
        closure = resolve_biome(cave, biome_defs)
        refs = {ref for _, definition in closure for ref in named_references(definition, "features")}
        if not required <= refs or any(ref.lower() not in feature_defs for ref in refs):
            raise ValueError(f"{surface}: incomplete {cave} ecosystem")
        print(f"{surface} -> {cave}: native cellular route and features PASS")

    # Reuse the pinned archaeology feature in two arid ecosystems; ensure it
    # resolves to the existing red-well TESF rather than an unattached alias.
    well_feature = feature_defs.get("red_desert_wells")
    structure_config = well_feature[1].get("structures", {}) if well_feature else {}
    if structure_config.get("structures") != "red_desert_well":
        raise ValueError("RED_DESERT_WELLS must remain connected to the native red_desert_well structure")
    well_source = config / "structures/misc/red_desert_well/red_desert_well.tesf"
    if not well_source.is_file() or not str(well_feature[1].get("id")) == "RED_DESERT_WELLS":
        raise ValueError("Pinned red desert well TerraScript source is unavailable")
    well_locator = well_feature[1].get("locator", {})
    well_distributor = well_feature[1].get("distributor", {})
    if well_locator.get("type") != "TOP" or well_distributor.get("type") != "PADDED_GRID":
        raise ValueError("RED_DESERT_WELLS must retain its surface locator and spacing control")
    if well_distributor.get("width") != 100 or well_distributor.get("padding") != 45:
        raise ValueError("RED_DESERT_WELLS placement spacing changed from its pinned values")

    candidate_root = Path(__file__).resolve().parents[1]
    canyon_path = candidate_root / "content-pack/fantasy/biomes/fantasy_canyonlands.yml"
    canyon = yaml.safe_load(canyon_path.read_text(encoding="utf-8"))
    canyon_structures = sequence(canyon.get("features", {}).get("structures"))
    if canyon_structures.count("RED_DESERT_WELLS") != 1:
        raise ValueError("FANTASY_CANYONLANDS must use the native red desert well exactly once")
    dry_palm_closure = resolve_biome("RED_DRY_PALM_FOREST", biome_defs)
    dry_palm_features = {ref for _, definition in dry_palm_closure for ref in named_references(definition, "features")}
    if "RED_DESERT_WELLS" not in dry_palm_features:
        raise ValueError("RED_DRY_PALM_FOREST must inherit the native red desert well feature")
    print("RED_DESERT_WELLS: native TESF, dry-palm inheritance and canyonlands route PASS")

    moss_path = candidate_root / "content-pack/fantasy/biomes/fantasy_moss_grotto.yml"
    moss = yaml.safe_load(moss_path.read_text(encoding="utf-8"))
    moss_features = moss.get("features", {})
    crystal_path = candidate_root / "content-pack/fantasy/biomes/fantasy_crystal_caves.yml"
    crystal = yaml.safe_load(crystal_path.read_text(encoding="utf-8"))
    crystal_features = crystal.get("features", {})
    if "LUSH_CAVE_WATER_POOLS" in sequence(crystal_features.get("preprocessors")):
        raise ValueError("FANTASY_CRYSTAL_CAVES uses an ancient-cave palette without the clay substrate required by LUSH_CAVE_WATER_POOLS")
    crystal_palette_refs = palette_references(crystal)
    moss_palette_refs = palette_references(moss)
    ancient_palette = palette_defs.get("ancient_caves")
    lush_palette = palette_defs.get("lush_caves")
    if ("ANCIENT_CAVES" not in crystal_palette_refs or ancient_palette is None
            or "minecraft:clay" in str(ancient_palette[1])):
        raise ValueError("FANTASY_CRYSTAL_CAVES must retain its clay-free ancient-cave palette contract")
    if ("LUSH_CAVES" not in moss_palette_refs or lush_palette is None
            or "minecraft:clay" not in str(lush_palette[1])
            or "minecraft:moss_block" not in str(lush_palette[1])):
        raise ValueError("FANTASY_MOSS_GROTTO must provide native clay/moss substrates for its lush features")
    if sequence(moss_features.get("landforms")).count("LARGE_UNDERGROUND_BEE_NESTS") != 1:
        raise ValueError("FANTASY_MOSS_GROTTO must route the native large underground bee nest once")
    if sequence(moss_features.get("postprocessors")).count("HONEY_DRIPS") != 1:
        raise ValueError("FANTASY_MOSS_GROTTO must run native honey drips after underground nest placement")
    bee_nests = feature_defs.get("large_underground_bee_nests")
    honey_drips = feature_defs.get("honey_drips")
    nest_choices = sequence(bee_nests[1].get("structures", {}).get("structures")) if bee_nests else []
    nest_distributor = bee_nests[1].get("distributor", {}) if bee_nests else {}
    if (bee_nests is None
            or {next(iter(choice)) for choice in nest_choices if isinstance(choice, dict)}.isdisjoint({"large_bee_nest"})
            or nest_distributor.get("type") != "PADDED_GRID"
            or nest_distributor.get("width") != 85
            or nest_distributor.get("padding") != 45):
        raise ValueError("Native bee-nest feature no longer resolves to its large bee nest structure")
    if honey_drips is None or honey_drips[1].get("structures", {}).get("structures") != "honey_drip":
        raise ValueError("Native honey-drip postprocessor no longer resolves to its TerraScript structure")
    if "minecraft:bee_nest" not in named_references(honey_drips[1], "block"):
        raise ValueError("HONEY_DRIPS must remain guarded by an existing bee-nest block")
    for relative in (
        "structures/misc/bee-nest/large_bee_nest.tesf",
        "structures/misc/bee-nest/honey_drip.tesf",
    ):
        if not (config / relative).is_file():
            raise ValueError(f"Pinned underground bee ecosystem structure is missing: {relative}")

    # Validate the complete lush-cave plant/water batch against its native
    # locators. These constraints prevent cave-only features from spilling
    # onto unsupported surfaces or bypassing their water/moss substrates.
    moss_batch = {
        "LUSH_CAVE_WATER_POOLS": ("preprocessors", "clay"),
        "CAVE_GLOW_BERRIES": ("flora", "MATCH_AIR"),
        "CAVE_SPORE_BLOSSOMS": ("flora", "minecraft:spore_blossom"),
        "SMALL_DRIPLEAF_CAVES": ("flora", "minecraft:clay"),
        "BIG_DRIPLEAF_CAVES": ("flora", "dripleaf-plantable-blocks"),
    }
    for feature_id, (stage, marker) in moss_batch.items():
        if sequence(moss_features.get(stage)).count(feature_id) != 1:
            raise ValueError(f"FANTASY_MOSS_GROTTO must route {feature_id} once in {stage}")
        feature = feature_defs.get(feature_id.lower())
        if feature is None:
            raise ValueError(f"Pinned ConfigPack feature definition is missing: {feature_id}")
        if marker not in named_references(feature[1], "block") and marker not in str(feature[1]):
            raise ValueError(f"{feature_id}: native locator no longer contains expected substrate/structure marker {marker}")
        if not isinstance(feature[1].get("locator"), dict) or not isinstance(feature[1].get("distributor"), dict):
            raise ValueError(f"{feature_id}: native bounded locator/distributor is missing")
    dripleaf_meta = yaml.safe_load((config / "features/vegetation/meta.yml").read_text(encoding="utf-8"))
    dripleaf_blocks = sequence(dripleaf_meta.get("dripleaf-plantable-blocks"))
    if "minecraft:clay" not in dripleaf_blocks or "minecraft:moss_block" not in dripleaf_blocks:
        raise ValueError("Native dripleaf substrate dependency must include clay and moss blocks")
    base_closure = resolve_biome("BASE", biome_defs)
    base_features = {ref for _, definition in base_closure for ref in named_references(definition, "features")}
    if "CAVE_GLOW_LICHEN" not in base_features:
        raise ValueError("CAVE_GLOW_LICHEN must remain inherited from the pinned BASE global preprocessor")
    for cave_name in ("fantasy_moss_grotto", "fantasy_crystal_caves"):
        cave_path = candidate_root / f"content-pack/fantasy/biomes/{cave_name}.yml"
        cave = yaml.safe_load(cave_path.read_text(encoding="utf-8"))
        if "CAVE_GLOW_LICHEN" in named_references(cave.get("features", {}), "features"):
            raise ValueError(f"{cave_name} must not duplicate BASE's inherited CAVE_GLOW_LICHEN root")
    lichen_locator = feature_defs["cave_glow_lichen"][1]["locator"]
    lichen_text = str(lichen_locator)
    if "bottom-y" not in lichen_text or "ocean-level" not in lichen_text:
        raise ValueError("CAVE_GLOW_LICHEN must remain vertically constrained to underground levels")
    print("LUSH_CAVE_WATER_POOLS + cave flora + inherited glow-lichen + bee nest/honey sequence: moss-grotto integration PASS")


def survey(logs, rare_limit):
    """Check complete grids, rejecting mixed reruns and incomplete samples."""
    from collections import Counter
    import json
    if not 0 < rare_limit < 1:
        raise ValueError("choose an explicit rare area fraction between zero and one")
    roadmap = (Path(__file__).resolve().parents[2] / "PROJECT_COMPLETION_ROADMAP.md").read_text()
    groups = [re.findall(r"`([A-Z0-9_]+)`", line) for line in roadmap.splitlines()
              if line.startswith(("- Наземные зоны (", "- Рельеф Fantasy (", "- Побережья и океан (", "- Подземные зоны ("))]
    catalog = set().union(*groups)
    if len(catalog) != 60 or len(groups) != 4:
        raise ValueError("R16 catalog mismatch")
    caves = set(groups[-1])
    rows = {}
    for path in logs:
        with path.open(errors="replace") as stream:
            for line in stream:
                match = re.search(r"R16GRID1 seed=(-?\d+) y=(-?\d+) gx=(\d+) ids=([\w:,.-]+)", line)
                if not match:
                    continue
                key = tuple(map(int, match.groups()[:3]))
                cells = tuple(item.split(":")[-1].upper() for item in match[4].split(","))
                if len(cells) != 64 or not all(cells) or rows.setdefault(key, cells) != cells:
                    raise ValueError(f"malformed or nondeterministic row {key}")
    seeds = sorted({key[0] for key in rows})
    if len(seeds) < 3 or set(rows) != {(s,y,x) for s in seeds for y in (-32,16,64) for x in range(64)}:
        raise ValueError("need complete grids from at least three distinct seeds")
    counts = {(s,y): Counter(b for x in range(64) for b in rows[s,y,x]) for s in seeds for y in (-32,16,64)}
    result = {}
    for name in sorted(catalog):
        levels = (-32,16) if name in caves else (64,)
        hits = [sum(counts[s,y][name] for y in levels) for s in seeds]
        share = sum(hits) / (4096 * len(seeds) * len(levels))
        group = "absent" if not sum(hits) else "rare" if share < rare_limit else "regular" if min(hits) else "inconsistent"
        witness = next(((s, (x-32)*509, y, (cells.index(name)-32)*509)
                        for (s,y,x),cells in sorted(rows.items()) if y in levels and name in cells), None)
        result[name] = dict(hits=hits, fraction=share, group=group, seed_xyz=witness)
    totals = Counter(row["group"] for row in result.values())
    print(json.dumps(dict(scope="provider only", seeds=seeds, rare_limit=rare_limit, totals=totals, biomes=result)))
    return int(totals["regular"] < 30 or totals["rare"] < 30)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config-pack", required=True, type=Path)
    parser.add_argument("--survey", nargs="+", type=Path)
    parser.add_argument("--rare-limit", type=float)
    args = parser.parse_args()
    if args.survey and args.rare_limit is None:
        parser.error("--survey requires --rare-limit")
    validate(args.config_pack)
    if args.survey:
        return survey(args.survey, args.rare_limit)
    print(f"NATIVE_BIOME_ROUTE_VALIDATION=PASS profiles={len(ROUTES)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
