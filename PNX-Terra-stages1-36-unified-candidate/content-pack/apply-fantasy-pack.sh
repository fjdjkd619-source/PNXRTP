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

# The floating-island feature references this custom metadata key. It is not
# present in the pinned upstream pack, so define a bounded locator ceiling.
python3 - "$TERRA_CONFIG/meta.yml" <<'PY'
from pathlib import Path
import re
import sys

path = Path(sys.argv[1])
if not path.is_file():
    raise SystemExit(f"Terra meta.yml is missing: {path}")
text = path.read_text(encoding="utf-8")
key = "floating-island-max-y"
matches = re.findall(rf"(?m)^{re.escape(key)}:\s*([^\s#]+)", text)
if len(matches) > 1:
    raise SystemExit(f"Duplicate Terra metadata key: {key}")
if matches:
    value = int(matches[0])
    if value < 111:
        raise SystemExit(f"{key} must be at least 111, got {value}")
    # The island script reaches +9 Y above its anchor; keep the actual top <= 280.
    if value > 271:
        text = re.sub(rf"(?m)^({re.escape(key)}:\s*)[^\s#]+", rf"\g<1>271", text, count=1)
        path.write_text(text, encoding="utf-8")
        print("Clamped floating-island anchor ceiling to 271 (structure top <= 280)")
else:
    text = text.rstrip() + "\n\n# Anchor ceiling; floating-island script reaches +9 Y, so actual top is <= 280.\nfloating-island-max-y: 271\n"
    path.write_text(text, encoding="utf-8")
    print("Added floating-island-max-y: 271")
PY

FEATURE_FILES=(
  ancient_cities.yml
  ancient_sanctuaries.yml
  castle_keeps.yml
  crystal_clusters.yml
  floating_islands.yml
  homesteads.yml
  lakes.yml
  ruined_watchtowers.yml
  underground_crypts.yml
  underground_halls.yml
  underground_catacombs.yml
  villages.yml
  water_bridges.yml
  coastal_beacons.yml
  grain_markets.yml
  windmills.yml
  amphitheatres.yml
  snow_shelters.yml
  astral_gates.yml
  caravan_camps.yml
  aqueducts.yml
  sawmills.yml
  moon_pavilions.yml
  witch_huts.yml
  stone_circles.yml
  sun_tombs.yml
  burial_mounds.yml
  forges.yml
  glasshouses.yml
  timber_stockades.yml
  smokehouses.yml
  hunting_lodges.yml
  hay_barns.yml
  beached_cutters.yml
  salt_pans.yml
  drowned_colonnades.yml
  wrecked_galleys.yml
  tide_temples.yml
  whale_skeletons.yml
  pearl_vaults.yml
  vent_foundries.yml
  abyssal_spires.yml
  submerged_locks.yml
  fossil_galleries.yml
  root_libraries.yml
  frost_thrones.yml
  abandoned_mines.yml
  silk_prisons.yml
  moss_cisterns.yml
  magma_conduits.yml
  alpine_chapels.yml
  star_domes.yml
  quarry_cranes.yml
  mountain_viaducts.yml
  bell_towers.yml
  termite_cathedrals.yml
  raised_granaries.yml
  orchid_cloisters.yml
  camel_corrals.yml
  sandstone_mazes.yml
  falcon_roosts.yml
  jousting_fields.yml
  ice_docks.yml
  net_lofts.yml
  basalt_furnaces.yml
  stepped_ziggurats.yml
  river_weirs.yml
  bamboo_dojos.yml
  hanging_gardens.yml
  rain_courts.yml
  potter_workshops.yml
  glacier_rifts.yml
  caravan_sleds.yml
  salt_blossom_fields.yml
  canyon_stations.yml
  sand_oracles.yml
  woodland_schools.yml
  fur_traders.yml
  canopy_walks.yml
  spore_gardens.yml
  gatehouses.yml
  bandit_dens.yml
  sundial_plazas.yml
  olive_presses.yml
  peat_cuttings.yml
  apothecary_halls.yml
  rope_bridges.yml
  paper_mills.yml
  winter_arenas.yml
  ranger_outposts.yml
  resin_distillerys.yml
  archery_ranges.yml
  ancient_rib_vaults.yml
  fishing_blinds.yml
  cliff_signals.yml
  wind_harps.yml
  tar_extractors.yml
  avalanche_shelters.yml
  hunting_pits.yml
  dragon_roosts.yml
  mirage_pools.yml
  toll_barriers.yml
  charcoal_depots.yml
  cliff_dwellings.yml
  fairy_rings.yml
  prism_engines.yml
  oath_halls.yml
  snow_labyrinths.yml
  tidal_traps.yml
  reed_weavers.yml
  mangrove_boardwalks.yml
  wreckers_coves.yml
  sea_organs.yml
  sunken_forums.yml
  anchor_graveyards.yml
  glacial_chimneys.yml
  drowned_greenhouses.yml
  mosaic_baths.yml
  basalt_causeways.yml
  ice_fang_rings.yml
  pearl_stairs.yml
  leviathan_cages.yml
  sunken_astrolabes.yml
  clam_beds.yml
  broken_drydocks.yml
  frost_seals.yml
  echo_labyrinths.yml
  resin_workshops.yml
  crystal_choirs.yml
  spore_terraces.yml
  abyss_checkpoints.yml
  spring_bathhouses.yml
  cacao_dryers.yml
  jaguar_courts.yml
  polar_survey_camps.yml
  avalanche_fences.yml
  dark_citadels.yml
  hide_tannerys.yml
  spore_bells.yml
  caravanserais.yml
  oil_cisterns.yml
  tree_forts.yml
  sky_burials.yml
  rune_librarys.yml
  harvest_fairs.yml
  ice_boathouses.yml
  cliff_kilns.yml
  pearl_diver_camps.yml
  tidal_clocks.yml
  charcoal_kilns.yml
)
STRUCTURE_FILES=(
  fantasy_ancient_city.tesf
  fantasy_ancient_sanctuary.tesf
  fantasy_castle_keep.tesf
  fantasy_crystal_cluster.tesf
  fantasy_floating_island.tesf
  fantasy_homestead.tesf
  fantasy_lake.tesf
  fantasy_ruined_watchtower.tesf
  fantasy_underground_crypt.tesf
  fantasy_underground_hall.tesf
  fantasy_underground_catacombs.tesf
  fantasy_village.tesf
  fantasy_water_bridge.tesf
  fantasy_coastal_beacon.tesf
  fantasy_grain_market.tesf
  fantasy_windmill.tesf
  fantasy_amphitheatre.tesf
  fantasy_snow_shelter.tesf
  fantasy_astral_gate.tesf
  fantasy_caravan_camp.tesf
  fantasy_aqueduct.tesf
  fantasy_sawmill.tesf
  fantasy_moon_pavilion.tesf
  fantasy_witch_hut.tesf
  fantasy_stone_circle.tesf
  fantasy_sun_tomb.tesf
  fantasy_burial_mound.tesf
  fantasy_forge.tesf
  fantasy_glasshouse.tesf
  fantasy_timber_stockade.tesf
  fantasy_smokehouse.tesf
  fantasy_hunting_lodge.tesf
  fantasy_hay_barn.tesf
  fantasy_beached_cutter.tesf
  fantasy_salt_pan.tesf
  fantasy_drowned_colonnade.tesf
  fantasy_wrecked_galley.tesf
  fantasy_tide_temple.tesf
  fantasy_whale_skeleton.tesf
  fantasy_pearl_vault.tesf
  fantasy_vent_foundry.tesf
  fantasy_abyssal_spire.tesf
  fantasy_submerged_lock.tesf
  fantasy_fossil_gallery.tesf
  fantasy_root_library.tesf
  fantasy_frost_throne.tesf
  fantasy_abandoned_mine.tesf
  fantasy_silk_prison.tesf
  fantasy_moss_cistern.tesf
  fantasy_magma_conduit.tesf
  fantasy_alpine_chapel.tesf
  fantasy_star_dome.tesf
  fantasy_quarry_crane.tesf
  fantasy_mountain_viaduct.tesf
  fantasy_bell_tower.tesf
  fantasy_termite_cathedral.tesf
  fantasy_raised_granary.tesf
  fantasy_orchid_cloister.tesf
  fantasy_camel_corral.tesf
  fantasy_sandstone_maze.tesf
  fantasy_falcon_roost.tesf
  fantasy_jousting_field.tesf
  fantasy_ice_dock.tesf
  fantasy_net_loft.tesf
  fantasy_basalt_furnace.tesf
  fantasy_stepped_ziggurat.tesf
  fantasy_river_weir.tesf
  fantasy_bamboo_dojo.tesf
  fantasy_hanging_garden.tesf
  fantasy_rain_court.tesf
  fantasy_potter_workshop.tesf
  fantasy_glacier_rift.tesf
  fantasy_caravan_sled.tesf
  fantasy_salt_blossom_field.tesf
  fantasy_canyon_station.tesf
  fantasy_sand_oracle.tesf
  fantasy_woodland_school.tesf
  fantasy_fur_trader.tesf
  fantasy_canopy_walk.tesf
  fantasy_spore_garden.tesf
  fantasy_gatehouse.tesf
  fantasy_bandit_den.tesf
  fantasy_sundial_plaza.tesf
  fantasy_olive_press.tesf
  fantasy_peat_cutting.tesf
  fantasy_apothecary_hall.tesf
  fantasy_rope_bridge.tesf
  fantasy_paper_mill.tesf
  fantasy_winter_arena.tesf
  fantasy_ranger_outpost.tesf
  fantasy_resin_distillery.tesf
  fantasy_archery_range.tesf
  fantasy_ancient_rib_vault.tesf
  fantasy_fishing_blind.tesf
  fantasy_cliff_signal.tesf
  fantasy_wind_harp.tesf
  fantasy_tar_extractor.tesf
  fantasy_avalanche_shelter.tesf
  fantasy_hunting_pit.tesf
  fantasy_dragon_roost.tesf
  fantasy_mirage_pool.tesf
  fantasy_toll_barrier.tesf
  fantasy_charcoal_depot.tesf
  fantasy_cliff_dwelling.tesf
  fantasy_fairy_ring.tesf
  fantasy_prism_engine.tesf
  fantasy_oath_hall.tesf
  fantasy_snow_labyrinth.tesf
  fantasy_tidal_trap.tesf
  fantasy_reed_weaver.tesf
  fantasy_mangrove_boardwalk.tesf
  fantasy_wreckers_cove.tesf
  fantasy_sea_organ.tesf
  fantasy_sunken_forum.tesf
  fantasy_anchor_graveyard.tesf
  fantasy_glacial_chimney.tesf
  fantasy_drowned_greenhouse.tesf
  fantasy_mosaic_bath.tesf
  fantasy_basalt_causeway.tesf
  fantasy_ice_fang_ring.tesf
  fantasy_pearl_stair.tesf
  fantasy_leviathan_cage.tesf
  fantasy_sunken_astrolabe.tesf
  fantasy_clam_bed.tesf
  fantasy_broken_drydock.tesf
  fantasy_frost_seal.tesf
  fantasy_echo_labyrinth.tesf
  fantasy_resin_workshop.tesf
  fantasy_crystal_choir.tesf
  fantasy_spore_terrace.tesf
  fantasy_abyss_checkpoint.tesf
  fantasy_spring_bathhouse.tesf
  fantasy_cacao_dryer.tesf
  fantasy_jaguar_court.tesf
  fantasy_polar_survey_camp.tesf
  fantasy_avalanche_fence.tesf
  fantasy_dark_citadel.tesf
  fantasy_hide_tannery.tesf
  fantasy_spore_bell.tesf
  fantasy_caravanserai.tesf
  fantasy_oil_cistern.tesf
  fantasy_tree_fort.tesf
  fantasy_sky_burial.tesf
  fantasy_rune_library.tesf
  fantasy_harvest_fair.tesf
  fantasy_ice_boathouse.tesf
  fantasy_cliff_kiln.tesf
  fantasy_pearl_diver_camp.tesf
  fantasy_tidal_clock.tesf
  fantasy_charcoal_kiln.tesf
)
for file in "${FEATURE_FILES[@]}"; do
  [[ -s "$PACK/features/fantasy/$file" ]] || { echo "Missing fantasy feature source: $file" >&2; exit 1; }
done
for file in "${STRUCTURE_FILES[@]}"; do
  [[ -s "$PACK/structures/fantasy/$file" ]] || { echo "Missing fantasy structure source: $file" >&2; exit 1; }
done

BIOME_FILES=(
  basalt_smoker_field.yml
  mesquite_rifts.yml
  tidal_grotto_cliffs.yml
  crystal_highlands.yml
  enchanted_grove.yml
  ancient_highlands.yml
  whispering_plains.yml
  whispering_valleys.yml
  crystal_highlands_mediterranean.yml
  ancient_highlands_mediterranean.yml
  enchanted_grove_subtropical.yml
  fantasy_canyonlands.yml
  fantasy_crystal_caves.yml
  fantasy_moss_grotto.yml
  fantasy_deepslate_abyss.yml
)
for file in "${BIOME_FILES[@]}"; do
  [[ -s "$PACK/biomes/$file" ]] || { echo "Missing fantasy biome source: $file" >&2; exit 1; }
done
mkdir -p "$TERRA_CONFIG/biomes/land/temperate/oceanic/fantasy" \
  "$TERRA_CONFIG/biomes/land/temperate/mediterranean/fantasy" \
  "$TERRA_CONFIG/biomes/land/temperate/subtropical_humid/fantasy" \
  "$TERRA_CONFIG/biomes/cave/fantasy"
for file in crystal_highlands.yml enchanted_grove.yml ancient_highlands.yml whispering_plains.yml whispering_valleys.yml; do
  install -m 0644 "$PACK/biomes/$file" "$TERRA_CONFIG/biomes/land/temperate/oceanic/fantasy/$file"
done
for file in crystal_highlands_mediterranean.yml ancient_highlands_mediterranean.yml fantasy_canyonlands.yml; do
  install -m 0644 "$PACK/biomes/$file" "$TERRA_CONFIG/biomes/land/temperate/mediterranean/fantasy/$file"
done
install -m 0644 "$PACK/biomes/enchanted_grove_subtropical.yml" \
  "$TERRA_CONFIG/biomes/land/temperate/subtropical_humid/fantasy/enchanted_grove_subtropical.yml"
install -m 0644 "$PACK/biomes/fantasy_crystal_caves.yml" \
  "$TERRA_CONFIG/biomes/cave/fantasy/fantasy_crystal_caves.yml"
install -m 0644 "$PACK/biomes/fantasy_moss_grotto.yml" \
  "$TERRA_CONFIG/biomes/cave/fantasy/fantasy_moss_grotto.yml"
install -m 0644 "$PACK/biomes/fantasy_deepslate_abyss.yml" \
  "$TERRA_CONFIG/biomes/cave/fantasy/fantasy_deepslate_abyss.yml"

install -D -m 0644 "$PACK/biomes/tidal_grotto_cliffs.yml" "$TERRA_CONFIG/biomes/land/maritime/dry/fantasy/tidal_grotto_cliffs.yml"
install -D -m 0644 "$PACK/biomes/mesquite_rifts.yml" "$TERRA_CONFIG/biomes/land/dry/fantasy/mesquite_rifts.yml"
install -D -m 0644 "$PACK/biomes/basalt_smoker_field.yml" "$TERRA_CONFIG/biomes/ocean/temperate/fantasy/basalt_smoker_field.yml"
# Register all fantasy cave variants in Terra's native LAND_CAVES extrusion.
# Keep the upstream cellular sampler and cave-height interval unchanged.
python3 - "$TERRA_CONFIG/biome-distribution/extrusions/add_cave_biomes.yml" <<'PY'
from pathlib import Path
import re
import sys

path = Path(sys.argv[1])
if not path.is_file():
    raise SystemExit(f"Pinned Terra cave-biome extrusion is missing: {path}")
text = path.read_text(encoding="utf-8")
blocks = list(re.finditer(
    r"(?ms)^  - type: REPLACE\n(?:(?!^  - type: REPLACE\n).)*?^    from: LAND_CAVES\n(?:(?!^  - type: REPLACE\n).)*?(?=^  - type: REPLACE\n|\Z)",
    text,
))
if len(blocks) != 1:
    raise SystemExit(f"Expected exactly one LAND_CAVES replacement, found {len(blocks)}")
block = blocks[0].group(0)
if not re.search(r"(?m)^      - SELF: 6$", block) or not re.search(r"(?m)^      - DRIPSTONE_CAVES: 1$", block):
    raise SystemExit("Pinned LAND_CAVES distribution no longer matches the audited Terra baseline")
for biome_id in ("FANTASY_CRYSTAL_CAVES", "FANTASY_MOSS_GROTTO", "FANTASY_DEEPSLATE_ABYSS"):
    match = re.search(rf"(?m)^      - {re.escape(biome_id)}: (\d+)$", block)
    if match:
        if match.group(1) != "1":
            raise SystemExit(f"Unexpected LAND_CAVES weight for {biome_id}: {match.group(1)}")
        continue
    anchor = "FANTASY_DEEPSLATE_ABYSS" if "FANTASY_DEEPSLATE_ABYSS" in block else (
        "FANTASY_MOSS_GROTTO" if "FANTASY_MOSS_GROTTO" in block else
        "FANTASY_CRYSTAL_CAVES" if "FANTASY_CRYSTAL_CAVES" in block else "DRIPSTONE_CAVES"
    )
    block, count = re.subn(
        rf"(?m)^(      - {re.escape(anchor)}: 1\n)",
        rf"\1      - {biome_id}: 1\n",
        block,
        count=1,
    )
    if count != 1:
        raise SystemExit(f"Could not insert {biome_id} into LAND_CAVES distribution")
text = text[:blocks[0].start()] + block + text[blocks[0].end():]
path.write_text(text, encoding="utf-8")
print("Three fantasy cave variants registered in the native LAND_CAVES cellular distribution")
PY

# Register biome colors and insert the fantasy biome choices into climate/elevation buckets.
python3 - "$TERRA_CONFIG/biomes/colors.yml" "$TERRA_CONFIG/biome-distribution/stages/set_biomes_in_climates.yml" <<'PY'
from pathlib import Path
import re, sys
colors_path, climates_path = map(Path, sys.argv[1:])
colors = colors_path.read_text(encoding="utf-8")
color_entries = {
    "BASALT_SMOKER_FIELD": "0x19394d",
    "MESQUITE_RIFTS": "0xba9757",
    "TIDAL_GROTTO_CLIFFS": "0x657c87",
    "CRYSTAL_HIGHLANDS": "0x72b8c9",
    "ENCHANTED_GROVE": "0x477a52",
    "ANCIENT_HIGHLANDS": "0x8c8065",
    "CRYSTAL_HIGHLANDS_MEDITERRANEAN": "0x79aeb9",
    "ANCIENT_HIGHLANDS_MEDITERRANEAN": "0x96836a",
    "ENCHANTED_GROVE_SUBTROPICAL": "0x3f895b",
    "FANTASY_CRYSTAL_CAVES": "0x7454a8",
    "FANTASY_CANYONLANDS": "0xb36f42",
    "FANTASY_WHISPERING_PLAINS": "0x86a96f",
    "FANTASY_WHISPERING_VALLEYS": "0x5f8f79",
    "FANTASY_MOSS_GROTTO": "0x4e875b",
    "FANTASY_DEEPSLATE_ABYSS": "0x403b59",
}
for key, value in color_entries.items():
    if not re.search(rf"(?m)^{key}:\s*", colors):
        colors = colors.rstrip() + f"\n\n{key}: {value}\n"
colors_path.write_text(colors, encoding="utf-8")

climates = climates_path.read_text(encoding="utf-8")
native_oak_savanna = climates_path.parents[2] / "biomes/land/temperate/oceanic/plain/oak_savanna.yml"
if not native_oak_savanna.is_file():
    raise SystemExit("Pinned ConfigPack OAK_SAVANNA biome definition is missing")
oak_savanna = native_oak_savanna.read_text(encoding="utf-8")
for required in (
    "id: OAK_SAVANNA",
    "- ENVIRONMENT_LAND_TEMPERATE_OCEANIC",
    "- EQ_LAND",
    "- DRY_GRASS",
    "- PUMPKIN_PATCHES",
    "- SPARSE_DARK_OAK_TREE_PATCHES",
):
    if required not in oak_savanna:
        raise SystemExit(f"Pinned OAK_SAVANNA profile is missing required native content: {required}")
if not re.search(r"(?m)^OAK_SAVANNA:\s*", colors):
    raise SystemExit("Pinned ConfigPack OAK_SAVANNA map color is missing")

def add_to_bucket(bucket, biome):
    global climates
    pattern = re.compile(rf"(?m)^(      {re.escape(bucket)}:\n)((?:        - [^\n]+\n)+)")
    match = pattern.search(climates)
    if not match:
        raise SystemExit(f"Missing climate bucket: {bucket}")
    if re.search(rf"(?m)^        - {re.escape(biome)}:", match.group(2)):
        return
    climates = climates[:match.end()] + f"        - {biome}: 1\n" + climates[match.end():]
def regional_bucket(bucket, biome, native):
    global climates
    match = re.search(rf"(?m)^      {bucket}:\n((?:        - [^\n]+\n)+)", climates)
    if not match:
        raise SystemExit(f"Missing regional bucket {bucket}")
    original = "".join(f"        - {key}: 1\n" for key in native)
    installed = "".join(f"        - {key}: {value}\n" for key, value in native.items()) + f"        - {biome}: 1\n"
    if match[1] not in (original, installed):
        raise SystemExit(f"Unexpected regional choices in {bucket}")
    climates = climates[:match.start(1)] + installed + climates[match.end(1):]

regional_bucket("boreal-coast-highlands", "TIDAL_GROTTO_CLIFFS", {'ROCKY_SEA_CAVES': 5})
regional_bucket("temperate-steppe-flat", "MESQUITE_RIFTS", {'XERIC_SHRUBLAND': 4, 'DRYBRUSH': 4})
regional_bucket("temperate-deep-ocean", "BASALT_SMOKER_FIELD", {'DEEP_OCEAN': 6, 'DEEP_DEPTHS': 6})
# Keep the tropical choices dominant, preserving their relative weights.
add_to_bucket("temperate-warm-flat", "TEMPERATE_GRASSLAND")
for bucket, additions in {
    "hot-ocean": ("SUBTROPICAL_OCEAN", "SUBTROPICAL_OCEAN_SLOPES"),
    "hot-shallow-ocean-midlands": ("SUBTROPICAL_OCEAN_OVERHANGS",),
    "island-hot-shallow-ocean": ("SUBTROPICAL_ISLAND_SHALLOWS",),
    "hot-deep-ocean": ("SUBTROPICAL_DEEP_OCEAN", "SUBTROPICAL_DEEP_DEPTHS"),
}.items():
    for biome in additions:
        add_to_bucket(bucket, biome)
    match = re.search(rf"(?m)^      {bucket}:\n((?:        - [^\n]+\n)+)", climates)
    choices = match[1]
    for name in re.findall(r"(?m)^        - ([A-Z_]+):", choices):
        if name not in additions:
            choices = choices.replace(f"- {name}: 1\n", f"- {name}: 4\n")
    climates = climates[:match.start(1)] + choices + climates[match.end(1):]

rivers = climates_path.with_name("add_rivers.yml")
river_text = rivers.read_text()
anchor = "  # Regular rivers with temperate marshes"
if "from: USE_SWAMP_RIVER" not in river_text:
    if river_text.count(anchor) != 1:
        raise SystemExit("Missing river insertion point")
    rivers.write_text(river_text.replace(anchor, """  - type: REPLACE
    from: USE_SWAMP_RIVER
    to:
      - SELF: 1
      - SWAMP_RIVER: 1
    sampler: *riverSampler
""" + anchor))

# Restore the pinned ConfigPack's distinct oak-savanna ecosystem to the
# ordinary climate pipeline. The definition exists and resolves cleanly, but
# the upstream default distribution never selects it (only the single-biome
# debug preset does). Its oceanic-temperate climate and flat EQ_LAND profile
# make the hot-temperate flat bucket the closest native fit.
add_to_bucket("temperate-hot-flat", "OAK_SAVANNA")
oak_savanna_bucket = re.search(
    r"(?ms)^      temperate-hot-flat:\n((?:        - [^\n]+\n)+)", climates
)
if not oak_savanna_bucket or len(re.findall(r"(?m)^        - OAK_SAVANNA: 1$", oak_savanna_bucket.group(1))) != 1:
    raise SystemExit("OAK_SAVANNA must be registered exactly once in temperate-hot-flat")

# The cold tundra bucket previously exposed only the mixed grass/snow TUNDRA.
# Add the existing fully snow-covered plain to the same polar lowland climate,
# retaining its native snow accumulation and freeze/blend processors.
snowy_plains_path = climates_path.parents[2] / "biomes/land/polar/tundra/plain/snowy_plains.yml"
if not snowy_plains_path.is_file():
    raise SystemExit("Pinned ConfigPack SNOWY_PLAINS biome definition is missing")
snowy_plains = snowy_plains_path.read_text(encoding="utf-8")
for required in (
    "id: SNOWY_PLAINS",
    "- ENVIRONMENT_LAND_POLAR_TUNDRA",
    "- EQ_LAND",
    "- SNOW_LAYERS",
    "- POWDER_SNOW_DEPOSITS",
    "- TREE_SNOW",
    "- BLEND_SNOW",
):
    if required not in snowy_plains:
        raise SystemExit(f"Pinned SNOWY_PLAINS profile is missing required native content: {required}")
if not re.search(r"(?m)^SNOWY_PLAINS:\s*", colors):
    raise SystemExit("Pinned ConfigPack SNOWY_PLAINS map color is missing")
add_to_bucket("tundra-flat", "SNOWY_PLAINS")
snowy_tundra_bucket = re.search(r"(?ms)^      tundra-flat:\n((?:        - [^\n]+\n)+)", climates)
if not snowy_tundra_bucket or len(re.findall(r"(?m)^        - SNOWY_PLAINS: 1$", snowy_tundra_bucket.group(1))) != 1:
    raise SystemExit("SNOWY_PLAINS must be registered exactly once in tundra-flat")

# Make the existing alien marsh a rare native spot biome. Its cell-marsh
# terrain, colored mineral slopes and overhang columns form a separate wetland
# ecosystem; a low spot-choice weight avoids turning it into an ordinary biome.
alien_marsh_path = climates_path.parents[2] / "biomes/land/continental/humid_continental/plain/alien_marsh.yml"
if not alien_marsh_path.is_file():
    raise SystemExit("Pinned ConfigPack ALIEN_MARSH biome definition is missing")
alien_marsh = alien_marsh_path.read_text(encoding="utf-8")
for required in (
    "id: ALIEN_MARSH",
    "- ENVIRONMENT_LAND_CONTINENTAL_HUMID",
    "- EQ_CELL_MARSH",
    "- CARVING_OCEAN",
    "BLOCK:minecraft:light_blue_terracotta",
    "BLOCK:minecraft:pink_terracotta",
    "- OVERHANG_STONE_COLUMNS",
):
    if required not in alien_marsh:
        raise SystemExit(f"Pinned ALIEN_MARSH profile is missing required content: {required}")
if not re.search(r"(?m)^ALIEN_MARSH:\s*", colors):
    raise SystemExit("Pinned ConfigPack ALIEN_MARSH map color is missing")
spots_path = climates_path.parents[1] / "stages/add_spots.yml"
if not spots_path.is_file():
    raise SystemExit("Pinned ConfigPack spot distribution is missing")
spots = spots_path.read_text(encoding="utf-8")
spot_blocks = list(re.finditer(
    r"(?ms)^  - type: REPLACE\n(?:(?!^  - type: REPLACE\n).)*?^    from: spot\n(?:(?!^  - type: REPLACE\n).)*?(?=^  - type: REPLACE\n|\Z)",
    spots,
))
if len(spot_blocks) != 1:
    raise SystemExit(f"Expected one root spot-selection stage, found {len(spot_blocks)}")
spot_block = spot_blocks[0].group(0)
alien_spot_count = len(re.findall(r"(?m)^      - ALIEN_MARSH: 1$", spot_block))
if alien_spot_count > 1:
    raise SystemExit("ALIEN_MARSH must appear once in root spot selection")
if alien_spot_count == 1:
    if not re.search(r"(?m)^      - volcano: 4$", spot_block) or not re.search(r"(?m)^      - mesa: 4$", spot_block):
        raise SystemExit("Existing native spot weights changed after ALIEN_MARSH integration")
else:
    old_choices = "      - volcano: 1\n      - mesa: 1\n"
    if old_choices not in spot_block:
        raise SystemExit("Pinned root spot choices no longer match the audited volcano/mesa baseline")
    spot_block = spot_block.replace(
        old_choices,
        "      - volcano: 4\n      - mesa: 4\n      - ALIEN_MARSH: 1\n",
        1,
    )
    spots = spots[:spot_blocks[0].start()] + spot_block + spots[spot_blocks[0].end():]
spots_path.write_text(spots, encoding="utf-8")


# The pinned ConfigPack creates island/coast climate categories but the island
# stage replaced every land core with mushroom fields. Add its existing wet
# and frozen archipelago profiles as concrete alternatives without cloning
# their source YAML or changing the pinned upstream checkout.
island_biomes = {
    "ARCHIPELAGO": ("biomes/land/maritime/wet/archipelago.yml", (
        "id: ARCHIPELAGO", "- ENVIRONMENT_LAND_MARITIME_WET", "- EQ_ERODED_COAST", "MUDDY_BEACH")),
    "FROZEN_ARCHIPELAGO": ("biomes/land/maritime/frozen/frozen_archipelago.yml", (
        "id: FROZEN_ARCHIPELAGO", "- ENVIRONMENT_LAND_MARITIME_FROZEN", "- EQ_ERODED_COAST", "- SNOW_LAYERS", "- ICE_COASTLINE")),
}
for biome_id, (relative_path, required_lines) in island_biomes.items():
    biome_path = climates_path.parents[2] / relative_path
    if not biome_path.is_file():
        raise SystemExit(f"Pinned ConfigPack {biome_id} biome definition is missing")
    source = biome_path.read_text(encoding="utf-8")
    for required in required_lines:
        if required not in source:
            raise SystemExit(f"Pinned {biome_id} profile is missing required native content: {required}")
    if not re.search(rf"(?m)^{re.escape(biome_id)}:\s*", colors):
        raise SystemExit(f"Pinned ConfigPack {biome_id} map color is missing")

island_path = climates_path.parents[1] / "stages/add_islands.yml"
if not island_path.is_file():
    raise SystemExit("Pinned ConfigPack island distribution is missing")
island_text = island_path.read_text(encoding="utf-8").rstrip() + "\n"
island_blocks = list(re.finditer(
    r"(?ms)^  - type: REPLACE_LIST\n(?:(?!^  - type: REPLACE_LIST\n).)*?^    default-from: island\n(?:(?!^  - type: REPLACE_LIST\n).)*?(?=^  - type: REPLACE_LIST\n|\Z)",
    island_text,
))
if len(island_blocks) != 1:
    raise SystemExit(f"Expected one root island-selection stage, found {len(island_blocks)}")
island_block = island_blocks[0].group(0)
default_choices = re.search(r"(?ms)^    default-to:\n((?:      - [^\n]+\n)+)", island_block)
if not default_choices:
    raise SystemExit("Pinned island stage has no default land-core choices")
default_archipelago_entry = "      - ARCHIPELAGO: 1\n"
default_archipelago_count = default_choices.group(1).count(default_archipelago_entry)
if default_archipelago_count > 1:
    raise SystemExit("ARCHIPELAGO must appear once in default island selection")
if default_archipelago_count == 0:
    island_block = island_block[:default_choices.end()] + "      - ARCHIPELAGO: 1\n" + island_block[default_choices.end():]
for bucket, biome_id in (
    ("island-coast", "ARCHIPELAGO"),
    ("polar-island", "FROZEN_ARCHIPELAGO"),
    ("polar-island-coast", "FROZEN_ARCHIPELAGO"),
    ("tropical-island", "ARCHIPELAGO"),
    ("tropical-island-coast", "ARCHIPELAGO"),
):
    match = re.search(rf"(?m)^(      {re.escape(bucket)}:\n)((?:        - [^\n]+\n)+)", island_block)
    if not match:
        raise SystemExit(f"Pinned island stage is missing climate bucket: {bucket}")
    entry = f"        - {biome_id}: 1\n"
    count = match.group(2).count(entry)
    if count > 1:
        raise SystemExit(f"Duplicate native island selection: {bucket} -> {biome_id}")
    if count == 0:
        island_block = island_block[:match.end()] + entry + island_block[match.end():]
island_text = island_text[:island_blocks[0].start()] + island_block + island_text[island_blocks[0].end():]
island_path.write_text(island_text, encoding="utf-8")

# Restore four independently authored native ecosystems that are defined in
# the pinned pack but are not selected by its default climate/spot routes.
# Keep them in their matching thermal/geographic regions and verify their
# defining terrain/features before enabling any route.
native_profiles = {
    "MARSH": (
        "biomes/land/maritime/wet/marsh.yml",
        ("id: MARSH", "- ENVIRONMENT_LAND_MARITIME_WET",
         "- EQ_WARPED_WETLANDS", "GRASS_MARSH", "SMALL_DRIPLEAF", "BIG_DRIPLEAF"),
    ),
    "SWAMP": (
        "biomes/land/maritime/wet/swamp.yml",
        ("id: SWAMP", "- ENVIRONMENT_LAND_MARITIME_WET", "- EQ_SWAMP",
         "GRASS_MUDDY", "LILY_PADS", "DENSE_SWAMP_TREES", "USE_SWAMP_RIVER"),
    ),
    "GALLERY_FOREST": (
        "biomes/land/maritime/wet/gallery_forest.yml",
        ("id: GALLERY_FOREST", "- ENVIRONMENT_LAND_MARITIME_WET",
         "- EQ_WARPED_WETLANDS", "DENSE_PALM_TREES", "SUBTROPICAL_BUSHES"),
    ),
    "RED_DRY_PALM_FOREST": (
        "biomes/land/dry/warm_semi_arid/plain/red/red_dry_palm_forest.yml",
        ("id: RED_DRY_PALM_FOREST", "extends: DRY_PALM_FOREST",
         "RED_SANDY_GRASS", "RED_SAND_SLANT"),
    ),
    "TRAVERTINE_TERRACES": (
        "biomes/land/unique/travertine_terraces.yml",
        ("id: TRAVERTINE_TERRACES", "- EQ_TRAVERTINE_TERRACES",
         "- ENVIRONMENT_LAND_TEMPERATE_OCEANIC", "TRAVERTINE_WATER", "TRAVERTINE_WATERFALLS"),
    ),
    "FROZEN_MARSH": (
        "biomes/land/maritime/frozen/frozen_marsh.yml",
        ("id: FROZEN_MARSH", "- ENVIRONMENT_LAND_MARITIME_FROZEN",
         "- EQ_WARPED_WETLANDS", "USE_FROZEN_RIVER_FROZEN_MARSH",
         "SNOW_LAYERS", "TREE_SNOW", "BLEND_SNOW"),
    ),
    "MANGROVE_SWAMP": (
        "biomes/land/maritime/wet/mangrove_swamp.yml",
        ("id: MANGROVE_SWAMP", "- ENVIRONMENT_LAND_MARITIME_WET",
         "- EQ_MANGROVE_SWAMP", "MANGROVE_SEAGRASS", "MANGROVE_TREES"),
    ),
    "YELLOWSTONE": (
        "biomes/land/continental/humid_continental/plain/yellowstone.yml",
        ("id: YELLOWSTONE", "- ENVIRONMENT_LAND_CONTINENTAL_HUMID",
         "- EQ_MULTI_TERRACED_LAND", "YELLOWSTONE_WATER", "CALCITE"),
    ),
}
for biome_id, (relative_path, required_lines) in native_profiles.items():
    profile_path = climates_path.parents[2] / relative_path
    if not profile_path.is_file():
        raise SystemExit(f"Pinned ConfigPack {biome_id} biome definition is missing")
    profile = profile_path.read_text(encoding="utf-8")
    for required in required_lines:
        if required not in profile:
            raise SystemExit(f"Pinned {biome_id} profile is missing audited content: {required}")
    if not re.search(rf"(?m)^{re.escape(biome_id)}:\s*", colors):
        raise SystemExit(f"Pinned ConfigPack {biome_id} map color is missing")

dry_palm_parent = climates_path.parents[2] / "biomes/land/dry/warm_semi_arid/plain/white/dry_palm_forest.yml"
if not dry_palm_parent.is_file():
    raise SystemExit("Pinned RED_DRY_PALM_FOREST inheritance parent is missing")
dry_palm_source = dry_palm_parent.read_text(encoding="utf-8")
for required in ("id: DRY_PALM_FOREST", "- DENSE_PALM_TREES", "- DEAD_TREES_SPARSE", "EQ_BUTTES"):
    if required not in dry_palm_source:
        raise SystemExit(f"Pinned RED_DRY_PALM_FOREST parent is missing required inherited content: {required}")
if "RED_DESERT_WELLS" not in dry_palm_source:
    dry_palm_lines = dry_palm_source.splitlines()
    features_positions = [index for index, line in enumerate(dry_palm_lines) if line == "features:"]
    if len(features_positions) != 1 or not any(line == "  landforms:" for line in dry_palm_lines[features_positions[0] + 1:]):
        raise SystemExit("Pinned DRY_PALM_FOREST feature block changed; refusing unsafe native well insertion")
    if any(line and not line.startswith(" ") for line in dry_palm_lines[features_positions[0] + 1:]):
        raise SystemExit("Pinned DRY_PALM_FOREST has a root field after features; refusing unsafe insertion")
    dry_palm_source = dry_palm_source.rstrip() + "\n  structures:\n    - RED_DESERT_WELLS\n"
    dry_palm_parent.write_text(dry_palm_source, encoding="utf-8")

# The pinned Yellowstone YAML inherits a humid-continental climate at 0.8/0.4,
# but delegates its Bedrock biome to cold taiga (0.25/0.8). PNX sends that
# delegate's climate to clients and uses it for snow accumulation. Plains has
# the matching pinned PNX climate, while the geothermal terrain/palette stays
# in the Terra profile. Change only the disposable installed pack and remain
# idempotent on a second migration.
yellowstone_path = climates_path.parents[2] / "biomes/land/continental/humid_continental/plain/yellowstone.yml"
yellowstone = yellowstone_path.read_text(encoding="utf-8")
if yellowstone.count("vanilla: minecraft:taiga") == 1:
    yellowstone = yellowstone.replace("vanilla: minecraft:taiga", "vanilla: minecraft:plains", 1)
elif yellowstone.count("vanilla: minecraft:plains") != 1:
    raise SystemExit("Pinned YELLOWSTONE Bedrock delegate no longer matches the audited taiga/plains migration")
yellowstone_path.write_text(yellowstone, encoding="utf-8")

# PNX's pinned Bedrock registry exposes minecraft:snowy_plains and
# minecraft:snowy_beach at 0.5/0.5, despite their names. Use cold delegates
# whose measured registry climate matches these native polar profiles.
def align_bedrock_delegate(relative_path: str, biome_id: str, old: str, new: str) -> None:
    path = climates_path.parents[2] / relative_path
    if not path.is_file():
        raise SystemExit(f"Pinned {biome_id} source is missing: {path}")
    text = path.read_text(encoding="utf-8")
    old_line = f"vanilla: {old}"
    new_line = f"vanilla: {new}"
    if text.count(old_line) == 1:
        text = text.replace(old_line, new_line, 1)
    elif text.count(new_line) != 1:
        raise SystemExit(f"Pinned {biome_id} Bedrock delegate drifted from audited values")
    path.write_text(text, encoding="utf-8")

align_bedrock_delegate(
    "biomes/land/polar/tundra/plain/snowy_plains.yml",
    "SNOWY_PLAINS", "minecraft:snowy_plains", "minecraft:snowy_slopes",
)
align_bedrock_delegate(
    "biomes/land/maritime/frozen/frozen_archipelago.yml",
    "FROZEN_ARCHIPELAGO", "minecraft:snowy_beach", "minecraft:frozen_river",
)

add_to_bucket("temperate-warm-highlands", "TRAVERTINE_TERRACES")
add_to_bucket("tropical-rainforest-flat", "MANGROVE_SWAMP")
add_to_bucket("temperate-warm-flat", "MARSH")
add_to_bucket("temperate-warm-flat", "SWAMP")
add_to_bucket("tropical-rainforest-flat", "GALLERY_FOREST")
add_to_bucket("temperate-hot-dry-flat", "RED_DRY_PALM_FOREST")

# Frozen marsh is a less common polar lowland outcome; keep frozen beach as
# the dominant coastal plain profile with a 3:1 beach:marsh selection.
frozen_coast = re.search(r"(?ms)^      polar-coast-flat:\n((?:        - [^\n]+\n)+)", climates)
if frozen_coast is None:
    raise SystemExit("Missing polar-coast-flat climate bucket")
frozen_body = frozen_coast.group(1)
marsh_entry = "        - FROZEN_MARSH: 1\n"
marsh_count = frozen_body.count(marsh_entry)
beach_one = "        - FROZEN_BEACH: 1\n"
beach_three = "        - FROZEN_BEACH: 3\n"
if marsh_count > 1:
    raise SystemExit("FROZEN_MARSH must be registered only once in polar-coast-flat")
if marsh_count == 0:
    if beach_one not in frozen_body or beach_three in frozen_body:
        raise SystemExit("polar-coast-flat baseline no longer matches the audited FROZEN_BEACH weight")
    frozen_body = frozen_body.replace(beach_one, beach_three, 1) + marsh_entry
elif beach_three not in frozen_body or beach_one in frozen_body:
    raise SystemExit("FROZEN_MARSH requires the verified 3:1 FROZEN_BEACH weight")
climates = climates[:frozen_coast.start(1)] + frozen_body + climates[frozen_coast.end(1):]

# Yellowstone is a rare hydrothermal region, so it enters the existing spot
# route rather than diluting ordinary continental lowland climate choices.
spot_blocks = list(re.finditer(
    r"(?ms)^  - type: REPLACE\n(?:(?!^  - type: REPLACE\n).)*?^    from: spot\n(?:(?!^  - type: REPLACE\n).)*?(?=^  - type: REPLACE\n|\Z)",
    spots,
))
if len(spot_blocks) != 1:
    raise SystemExit(f"Expected one root spot-selection stage, found {len(spot_blocks)}")
spot_block = spot_blocks[0].group(0)
yellowstone_entry = "      - YELLOWSTONE: 1\n"
yellowstone_count = spot_block.count(yellowstone_entry)
if yellowstone_count > 1:
    raise SystemExit("YELLOWSTONE must occur only once in root spot selection")
if yellowstone_count == 0:
    marsh_entry_spot = "      - ALIEN_MARSH: 1\n"
    if marsh_entry_spot not in spot_block:
        raise SystemExit("Root spot-selection baseline is missing the audited ALIEN_MARSH route")
    spot_block = spot_block.replace(marsh_entry_spot, marsh_entry_spot + yellowstone_entry, 1)
spots = spots[:spot_blocks[0].start()] + spot_block + spots[spot_blocks[0].end():]
spots_path.write_text(spots, encoding="utf-8")

for bucket, biome_id in (
    ("temperate-warm-flat", "MARSH"),
    ("temperate-warm-flat", "SWAMP"),
    ("tropical-rainforest-flat", "GALLERY_FOREST"),
    ("temperate-hot-dry-flat", "RED_DRY_PALM_FOREST"),
    ("temperate-warm-highlands", "TRAVERTINE_TERRACES"),
    ("tropical-rainforest-flat", "MANGROVE_SWAMP"),
    ("polar-coast-flat", "FROZEN_MARSH"),
):
    registered = re.search(
        rf"(?ms)^      {re.escape(bucket)}:\n((?:        - [^\n]+\n)+)", climates
    )
    if registered is None or len(re.findall(rf"(?m)^        - {re.escape(biome_id)}: 1$", registered.group(1))) != 1:
        raise SystemExit(f"{biome_id} must be registered exactly once in {bucket}")
if len(re.findall(r"(?m)^      - YELLOWSTONE: 1$", spot_block)) != 1:
    raise SystemExit("YELLOWSTONE must be registered exactly once in root spot selection")

# Keep fantasy highlands available across the full temperate elevation band.
for bucket in ("temperate-hot-highlands", "temperate-warm-highlands", "temperate-cold-highlands"):
    add_to_bucket(bucket, "FANTASY_WHISPERING_VALLEYS")
    add_to_bucket(bucket, "CRYSTAL_HIGHLANDS")
    add_to_bucket(bucket, "ANCIENT_HIGHLANDS")
# Mediterranean variants are selected in the dry temperate mountain bands.
for bucket in ("temperate-hot-dry-highlands", "temperate-warm-dry-highlands"):
    add_to_bucket(bucket, "CRYSTAL_HIGHLANDS_MEDITERRANEAN")
    add_to_bucket(bucket, "ANCIENT_HIGHLANDS_MEDITERRANEAN")
    add_to_bucket(bucket, "FANTASY_CANYONLANDS")

# Open plains belong in Terra's explicit flat-elevation buckets. Groves
# occupy the ordinary temperate lowland buckets and retain their forest profile.
for bucket in ("temperate-hot-flat", "temperate-warm-flat", "temperate-cold-flat"):
    add_to_bucket(bucket, "FANTASY_WHISPERING_PLAINS")
for bucket in ("temperate-hot", "temperate-warm", "temperate-cold"):
    add_to_bucket(bucket, "ENCHANTED_GROVE")
for bucket in ("temperate-hot", "temperate-warm"):
    add_to_bucket(bucket, "ENCHANTED_GROVE_SUBTROPICAL")

climates_path.write_text(climates, encoding="utf-8")
print("Fantasy biome distribution registered across oceanic, Mediterranean and subtropical temperate climate buckets")
PY

mkdir -p "$TERRA_CONFIG/features/fantasy" "$TERRA_CONFIG/structures/fantasy"
for file in "${FEATURE_FILES[@]}"; do
  install -m 0644 "$PACK/features/fantasy/$file" "$TERRA_CONFIG/features/fantasy/$file"
done
for file in "${STRUCTURE_FILES[@]}"; do
  install -m 0644 "$PACK/structures/fantasy/$file" "$TERRA_CONFIG/structures/fantasy/$file"
done

# Verify every copied overlay asset byte-for-byte; existence checks alone can
# silently accept stale files left by an earlier ConfigPack overlay.
python3 - "$PACK" "$TERRA_CONFIG" <<'PY'
from hashlib import sha256
from pathlib import Path
import sys

source, target = map(Path, sys.argv[1:])
biome_targets = {
    "basalt_smoker_field.yml": "biomes/ocean/temperate/fantasy/basalt_smoker_field.yml",
    "mesquite_rifts.yml": "biomes/land/dry/fantasy/mesquite_rifts.yml",
    "tidal_grotto_cliffs.yml": "biomes/land/maritime/dry/fantasy/tidal_grotto_cliffs.yml",
    "crystal_highlands.yml": "biomes/land/temperate/oceanic/fantasy/crystal_highlands.yml",
    "enchanted_grove.yml": "biomes/land/temperate/oceanic/fantasy/enchanted_grove.yml",
    "ancient_highlands.yml": "biomes/land/temperate/oceanic/fantasy/ancient_highlands.yml",
    "whispering_plains.yml": "biomes/land/temperate/oceanic/fantasy/whispering_plains.yml",
    "whispering_valleys.yml": "biomes/land/temperate/oceanic/fantasy/whispering_valleys.yml",
    "crystal_highlands_mediterranean.yml": "biomes/land/temperate/mediterranean/fantasy/crystal_highlands_mediterranean.yml",
    "ancient_highlands_mediterranean.yml": "biomes/land/temperate/mediterranean/fantasy/ancient_highlands_mediterranean.yml",
    "fantasy_canyonlands.yml": "biomes/land/temperate/mediterranean/fantasy/fantasy_canyonlands.yml",
    "enchanted_grove_subtropical.yml": "biomes/land/temperate/subtropical_humid/fantasy/enchanted_grove_subtropical.yml",
    "fantasy_crystal_caves.yml": "biomes/cave/fantasy/fantasy_crystal_caves.yml",
    "fantasy_moss_grotto.yml": "biomes/cave/fantasy/fantasy_moss_grotto.yml",
    "fantasy_deepslate_abyss.yml": "biomes/cave/fantasy/fantasy_deepslate_abyss.yml",
}

feature_names = sorted(p.name for p in (source / "features/fantasy").glob("*.yml"))
structure_names = sorted(p.name for p in (source / "structures/fantasy").glob("*.tesf"))
if len(feature_names) != 150:
    raise SystemExit(f"Expected one hundred fifty fantasy feature definitions, found {len(feature_names)}")
if len(structure_names) != 150:
    raise SystemExit(f"Expected one hundred fifty fantasy structure scripts, found {len(structure_names)}")
pairs = [(source / "features/fantasy" / name, target / "features/fantasy" / name) for name in feature_names]
pairs += [(source / "structures/fantasy" / name, target / "structures/fantasy" / name) for name in structure_names]
pairs += [(source / "biomes" / name, target / destination) for name, destination in biome_targets.items()]
for src, dst in pairs:
    if not src.is_file() or not dst.is_file():
        raise SystemExit(f"Overlay asset missing after migration: {src} -> {dst}")
    if sha256(src.read_bytes()).digest() != sha256(dst.read_bytes()).digest():
        raise SystemExit(f"Stale or modified overlay asset in migrated ConfigPack: {dst}")
print(f"Verified byte-identical installation of {len(pairs)} fantasy feature, structure and biome assets")
PY

# R5 continental rebalance + R4 terrain parameters for Terra 6.6.1.
# The pinned TerraOverworldConfig baseline uses continental-scale=2 and
# continental-offset=0.15. Scale controls continent size, not land ratio;
# offset controls the continental noise distribution. The pinned formula is a
# theoretical reference, so retain the runtime provider sample as the land-share
# acceptance check. At the fixed smoke seed, offset 0.35 produced 90.23% land;
# offset 0 produced 67.19% while retaining fantasy-biome hits.
python3 - "$TERRA_CONFIG/customization.yml" "$TERRA_CONFIG/R5-OVERLAY-APPLIED.txt" <<'PY'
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
    "continental-offset": "0",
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
        raise SystemExit(f"R5 overlay expected exactly one customization key: {key}")
path.write_text(text, encoding="utf-8")
Path(sys.argv[2]).write_text(
    "R5 continental rebalance + R4 terrain tuning applied to Terra 6.6.1 checkout.\n"
    + "\n".join(f"{k}: {v}" for k, v in values.items()) + "\n",
    encoding="utf-8",
)
print(f"R5 continental rebalance and terrain overlay applied: {len(values)} settings")
PY

# Guard against the former ocean-heavy R4 continental settings being reintroduced.
python3 - "$TERRA_CONFIG/customization.yml" <<'PY'
from pathlib import Path
import re
import sys

text = Path(sys.argv[1]).read_text(encoding="utf-8")
expected = {"continental-scale": "2", "continental-offset": "0"}
for key, value in expected.items():
    matches = re.findall(rf"(?m)^{re.escape(key)}:\s*([^#\r\n]+)", text)
    if len(matches) != 1 or matches[0].strip() != value:
        raise SystemExit(f"Continental rebalance invariant failed: {key} expected {value}, got {matches}")
print("Continental rebalance invariants verified")
PY

python3 - "$TERRA_CONFIG/biomes/land/temperate/oceanic/fantasy" "$TERRA_CONFIG/biomes/land/temperate/mediterranean/fantasy" "$TERRA_CONFIG/biomes/land/temperate/subtropical_humid/fantasy" "$TERRA_CONFIG/biomes/cave/fantasy" "$TERRA_CONFIG/biomes/abstract/base.yml" "$TERRA_CONFIG/biomes/land" <<'PY'
from pathlib import Path
import re
import sys

oceanic_root, mediterranean_root, subtropical_root, cave_root, base_path, land_root = map(Path, sys.argv[1:])

def add_feature_list(path: Path, stage: str, feature_ids: list[str]) -> None:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    # Some pinned upstream biome YAML files have no trailing newline. Add a
    # line boundary before appending new stages, or the first feature becomes
    # part of the preceding scalar instead of a sibling list item.
    if lines and not lines[-1].endswith(("\n", "\r")):
        lines[-1] += "\n"
    stage_index = next(
        (i for i, line in enumerate(lines) if line.rstrip("\r\n") == f"  {stage}:"),
        None,
    )
    if stage_index is not None:
        end = stage_index + 1
        while end < len(lines):
            line = lines[end]
            # Stop at any sibling stage or top-level mapping, including attributes.
            if line.strip() and not line.lstrip().startswith("#") and not line.startswith("    "):
                break
            end += 1
        existing = {
            match.group(1)
            for line in lines[stage_index + 1:end]
            if (match := re.match(r"^    - ([A-Z0-9_]+)(?:\s+#.*)?\s*(?:\r?\n)?$", line))
        }
        missing = [feature for feature in feature_ids if feature not in existing]
        insertion = end
        while insertion > stage_index + 1 and not lines[insertion - 1].strip():
            insertion -= 1
        lines[insertion:insertion] = [f"    - {feature}\n" for feature in missing]
    else:
        features_index = next(
            (i for i, line in enumerate(lines) if line.rstrip("\r\n") == "features:"),
            None,
        )
        if features_index is None:
            lines.extend(["\n", "features:\n", f"  {stage}:\n"])
            lines.extend(f"    - {feature}\n" for feature in feature_ids)
        else:
            end = features_index + 1
            while end < len(lines):
                line = lines[end]
                if line.strip() and not line[0].isspace() and not line.lstrip().startswith("#"):
                    break
                end += 1
            lines[end:end] = [f"  {stage}:\n"]
            lines[end + 1:end + 1] = [f"    - {feature}\n" for feature in feature_ids]
    # Do not turn whitespace-only blank lines into added trailing-whitespace
    # lines when inserting features into upstream files.
    lines = [
        ("\r\n" if line.endswith("\r\n") else "\n" if line.endswith("\n") else "")
        if not line.strip() else line
        for line in lines
    ]
    path.write_text("".join(lines), encoding="utf-8")

def remove_feature_list(path: Path, stage: str, feature_id: str) -> None:
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"(?ms)^(  {re.escape(stage)}:\s*\n)(.*?)(?=^  [A-Za-z0-9_-]+:\s*(?:#.*)?$|\Z)"
    )
    matches = list(pattern.finditer(text))
    if len(matches) > 1:
        raise SystemExit(f"Duplicate {stage} stage in {path}")
    if not matches:
        return
    block = matches[0]
    lines = block.group(2).splitlines(keepends=True)
    exact = [i for i, line in enumerate(lines)
             if re.fullmatch(rf"    - {re.escape(feature_id)}\s*(?:\r?\n)?", line)]
    if len(exact) > 1:
        raise SystemExit(f"Duplicate {feature_id} in {path}:{stage}")
    if exact:
        del lines[exact[0]]
        text = text[:block.start(2)] + "".join(lines) + text[block.end(2):]
        path.write_text(text, encoding="utf-8")

assignments = {
    "crystal_highlands.yml": {
        "preprocessors": ["TRAVERTINE_WATER"],
        "postprocessors": ["TRAVERTINE_WATERFALLS"],
        "landforms": ["FANTASY_FLOATING_ISLANDS", "FANTASY_CRYSTAL_CLUSTERS"],
        "structures": [
            "FANTASY_RUINED_WATCHTOWERS",
            "FANTASY_CASTLE_KEEPS",
            "FANTASY_ANCIENT_SANCTUARIES",
            "FANTASY_WATER_BRIDGES",
        ],
    },
    "ancient_highlands.yml": {
        "preprocessors": ["TRAVERTINE_WATER"],
        "postprocessors": ["TRAVERTINE_WATERFALLS"],
        "landforms": ["FANTASY_CRYSTAL_CLUSTERS"],
        "structures": [
            "FANTASY_ANCIENT_CITIES",
            "FANTASY_RUINED_WATCHTOWERS",
            "FANTASY_CASTLE_KEEPS",
            "FANTASY_ANCIENT_SANCTUARIES",
            "FANTASY_WATER_BRIDGES",
        ],
    },
    "whispering_valleys.yml": {
        "preprocessors": ["TRAVERTINE_WATER"],
        "postprocessors": ["TRAVERTINE_WATERFALLS"],
        "landforms": ["FANTASY_CRYSTAL_CLUSTERS", "SMALL_MOSSY_BOULDER_PATCHES"],
        "flora": ["TALL_GRASS", "WHITE_FLOWER_COVER", "BUSH"],
        "structures": ["FANTASY_LAKES", "FANTASY_VILLAGES", "FANTASY_WATER_BRIDGES", "FANTASY_RUINED_WATCHTOWERS", "FANTASY_ANCIENT_SANCTUARIES"],
    },
    "whispering_plains.yml": {
        "trees": ["SPARSE_OAK_TREES"],
        "flora": ["TALL_GRASS", "WHITE_FLOWER_COVER", "BUSH"],
        "structures": ["FANTASY_LAKES", "FANTASY_VILLAGES", "FANTASY_HOMESTEADS", "FANTASY_WATER_BRIDGES"],
    },
    "enchanted_grove.yml": {
        "structures": [
            "FANTASY_CHARCOAL_KILNS",
            "FANTASY_LAKES",
            "FANTASY_VILLAGES",
            "FANTASY_HOMESTEADS",
            "FANTASY_RUINED_WATCHTOWERS",
            "FANTASY_UNDERGROUND_CRYPTS",
            "FANTASY_UNDERGROUND_HALLS",
            "FANTASY_WATER_BRIDGES",
        ],
    },
    "crystal_highlands_mediterranean.yml": {
        "preprocessors": ["TRAVERTINE_WATER"],
        "postprocessors": ["TRAVERTINE_WATERFALLS"],
        "landforms": ["FANTASY_FLOATING_ISLANDS", "FANTASY_CRYSTAL_CLUSTERS"],
        "structures": ["FANTASY_RUINED_WATCHTOWERS", "FANTASY_CASTLE_KEEPS", "FANTASY_ANCIENT_SANCTUARIES", "FANTASY_WATER_BRIDGES"],
    },
    "ancient_highlands_mediterranean.yml": {
        "preprocessors": ["TRAVERTINE_WATER"],
        "postprocessors": ["TRAVERTINE_WATERFALLS"],
        "landforms": ["FANTASY_CRYSTAL_CLUSTERS"],
        "structures": ["FANTASY_ANCIENT_CITIES", "FANTASY_RUINED_WATCHTOWERS", "FANTASY_CASTLE_KEEPS", "FANTASY_ANCIENT_SANCTUARIES", "FANTASY_WATER_BRIDGES"],
    },
    "enchanted_grove_subtropical.yml": {
        "structures": ["FANTASY_VILLAGES", "FANTASY_HOMESTEADS", "FANTASY_RUINED_WATCHTOWERS", "FANTASY_UNDERGROUND_CRYPTS", "FANTASY_UNDERGROUND_HALLS", "FANTASY_WATER_BRIDGES"],
    },
    "fantasy_canyonlands.yml": {
        "landforms": ["FANTASY_CRYSTAL_CLUSTERS"],
        "structures": ["FANTASY_LAKES", "FANTASY_ANCIENT_CITIES", "FANTASY_RUINED_WATCHTOWERS", "FANTASY_WATER_BRIDGES"],
    },
    "fantasy_crystal_caves.yml": {
        "landforms": ["FANTASY_CRYSTAL_CLUSTERS"],
        "flora": ["CAVE_SPORE_BLOSSOMS", "CAVE_GLOW_BERRIES", "SMALL_DRIPLEAF_CAVES", "BIG_DRIPLEAF_CAVES"],
        "structures": ["FANTASY_UNDERGROUND_CRYPTS", "FANTASY_UNDERGROUND_HALLS", "FANTASY_UNDERGROUND_CATACOMBS"],
    },
}
biome_roots = {
    "crystal_highlands.yml": oceanic_root,
    "ancient_highlands.yml": oceanic_root,
    "enchanted_grove.yml": oceanic_root,
    "whispering_plains.yml": oceanic_root,
    "whispering_valleys.yml": oceanic_root,
    "crystal_highlands_mediterranean.yml": mediterranean_root,
    "ancient_highlands_mediterranean.yml": mediterranean_root,
    "enchanted_grove_subtropical.yml": subtropical_root,
    "fantasy_canyonlands.yml": mediterranean_root,
    "fantasy_crystal_caves.yml": cave_root,
}
for filename, stages in assignments.items():
    path = biome_roots[filename] / filename
    if not path.is_file():
        raise SystemExit(f"Fantasy biome source missing: {path}")
    for stage, feature_ids in stages.items():
        add_feature_list(path, stage, feature_ids)
    print(f"Biome-specific fantasy features wired: {filename}")

# BASE already runs this cave root for every descendant. Remove the legacy
# direct entries from previously migrated pack copies to avoid double attempts.
for filename in ("fantasy_crystal_caves.yml", "fantasy_moss_grotto.yml"):
    remove_feature_list(cave_root / filename, "flora", "CAVE_GLOW_LICHEN")
remove_feature_list(cave_root / "fantasy_crystal_caves.yml", "preprocessors", "LUSH_CAVE_WATER_POOLS")

# Make medieval discoveries available in every non-abstract surface-land biome,
# not only the new temperate fantasy variants. Each feature keeps its own
# deterministic PADDED_GRID spacing and locator suitability rules.
# Cave-only landmarks are intentionally excluded from this surface list.
worldwide_land_landforms = ["FANTASY_FLOATING_ISLANDS"]
worldwide_land_structures = [
    "FANTASY_RUINED_WATCHTOWERS",
    "FANTASY_CASTLE_KEEPS",
    "FANTASY_ANCIENT_SANCTUARIES",
    "FANTASY_VILLAGES",
    "FANTASY_HOMESTEADS",
    "FANTASY_ANCIENT_CITIES",
    "FANTASY_LAKES",
    "FANTASY_WATER_BRIDGES",
]
subsurface_sites = {
    "FANTASY_SUNKEN_FORUMS": "DEEP_DEPTHS",
    "FANTASY_ANCHOR_GRAVEYARDS": "COLD_DEEP_DEPTHS",
    "FANTASY_GLACIAL_CHIMNEYS": "FROZEN_DEEP_DEPTHS",
    "FANTASY_DROWNED_GREENHOUSES": "TROPICAL_DEEP_DEPTHS",
    "FANTASY_MOSAIC_BATHS": "SUBTROPICAL_DEEP_DEPTHS",
    "FANTASY_BASALT_CAUSEWAYS": "COLD_OCEAN_SLOPES",
    "FANTASY_ICE_FANG_RINGS": "FROZEN_OCEAN_SLOPES",
    "FANTASY_PEARL_STAIRS": "SUBTROPICAL_OCEAN_SLOPES",
    "FANTASY_LEVIATHAN_CAGES": "OCEAN_SLOPES",
    "FANTASY_SUNKEN_ASTROLABES": "TROPICAL_OCEAN_SLOPES",
    "FANTASY_CLAM_BEDS": "SEAGRASS_MEADOW",
    "FANTASY_BROKEN_DRYDOCKS": "COLD_OCEAN_OVERHANGS",
    "FANTASY_FROST_SEALS": "FROZEN_OCEAN_OVERHANGS",
    "FANTASY_ECHO_LABYRINTHS": "DEEP_DARK",
    "FANTASY_RESIN_WORKSHOPS": "RESIN_ROOTS",
    "FANTASY_CRYSTAL_CHOIRS": "FANTASY_CRYSTAL_CAVES",
    "FANTASY_SPORE_TERRACES": "FANTASY_MOSS_GROTTO",
    "FANTASY_ABYSS_CHECKPOINTS": "FANTASY_DEEPSLATE_ABYSS",
    "FANTASY_DROWNED_COLONNADES": "ROCKY_SHALLOW_OCEAN",
    "FANTASY_WRECKED_GALLEYS": "KELP_FOREST",
    "FANTASY_TIDE_TEMPLES": "CORAL_OCEAN",
    "FANTASY_WHALE_SKELETONS": "ICEBERG_OCEAN",
    "FANTASY_PEARL_VAULTS": "SUBTROPICAL_OCEAN",
    "FANTASY_VENT_FOUNDRIES": "DEEP_OCEAN_VENTS",
    "FANTASY_ABYSSAL_SPIRES": "BASALT_SMOKER_FIELD",
    "FANTASY_SUBMERGED_LOCKS": "OCEAN_OVERHANGS",
    "FANTASY_FOSSIL_GALLERIES": "DRIPSTONE_CAVES",
    "FANTASY_ROOT_LIBRARIES": "JUNGLE_CAVES",
    "FANTASY_FROST_THRONES": "ICE_CAVES",
    "FANTASY_ABANDONED_MINES": "ANCIENT_CAVES",
    "FANTASY_SILK_PRISONS": "SPIDER_CAVES",
    "FANTASY_MOSS_CISTERNS": "LUSH_CAVES",
    "FANTASY_MAGMA_CONDUITS": "LAVA_TUBES"
}
remaining = set(subsurface_sites)
for zone in ("ocean", "cave"):
    for path in sorted((land_root.parent / zone).rglob("*.yml")):
        match = re.search(r"(?m)^id: ([A-Z0-9_]+)$", path.read_text(encoding="utf-8"))
        if not match:
            continue
        for feature, biome in subsurface_sites.items():
            if match[1] == biome:
                if feature not in remaining:
                    raise SystemExit(f"Duplicate subsurface biome {biome}")
                add_feature_list(path, "structures", [feature])
                remaining.remove(feature)
if remaining:
    raise SystemExit(f"Missing subsurface routes {sorted(remaining)}")

worldwide_biome_count = 0
for path in sorted(land_root.rglob("*.yml")):
    text = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^type:\s*BIOME\s*$", text):
        continue
    if re.search(r"(?m)^abstract:\s*true\s*$", text):
        continue
    add_feature_list(path, "landforms", worldwide_land_landforms)
    add_feature_list(path, "structures", worldwide_land_structures)
    if re.search(r"(?m)^id: (SHALE_BEACH|SHRUB_BEACH|PALM_BEACH)$", text):
        add_feature_list(path, "structures", ["FANTASY_COASTAL_BEACONS"])
    if re.search(r"(?m)^id: (TEMPERATE_GRASSLAND|FANTASY_WHISPERING_PLAINS|OAK_SAVANNA)$", text):
        add_feature_list(path, "structures", ["FANTASY_GRAIN_MARKETS"])
    if re.search(r"(?m)^id: (TEMPERATE_GRASSLAND|FANTASY_WHISPERING_PLAINS)$", text):
        add_feature_list(path, "structures", ["FANTASY_WINDMILLS"])
    if re.search(r"(?m)^id: (XERIC_SHRUBLAND|DRYBRUSH|GRASS_SAVANNA)$", text):
        add_feature_list(path, "structures", ["FANTASY_AMPHITHEATRES"])
    if re.search(r"(?m)^id: (TUNDRA|SNOWY_PLAINS)$", text):
        add_feature_list(path, "structures", ["FANTASY_SNOW_SHELTERS"])
    if re.search(r"(?m)^id: (ENCHANTED_GROVE|CRYSTAL_HIGHLANDS)$", text):
        add_feature_list(path, "structures", ["FANTASY_ASTRAL_GATES"])
    if re.search(r"(?m)^id: (SAVANNA|GRASS_SAVANNA|XERIC_SHRUBLAND)$", text):
        add_feature_list(path, "structures", ["FANTASY_CARAVAN_CAMPS"])
    if re.search(r"(?m)^id: (ANCIENT_HIGHLANDS|MESQUITE_RIFTS)$", text):
        add_feature_list(path, "structures", ["FANTASY_AQUEDUCTS"])
    if re.search(r"(?m)^id: (OAK_FOREST|BROADLEAF_FOREST)$", text):
        add_feature_list(path, "structures", ["FANTASY_SAWMILLS"])
    if re.search(r"(?m)^id: (SAKURA_GROVE)$", text):
        add_feature_list(path, "structures", ["FANTASY_MOON_PAVILIONS"])
    if re.search(r"(?m)^id: (DARK_FOREST|SWAMP)$", text):
        add_feature_list(path, "structures", ["FANTASY_WITCH_HUTS"])
    if re.search(r"(?m)^id: (WOODED_BUTTES|ROCKY_GRASSLAND)$", text):
        add_feature_list(path, "structures", ["FANTASY_STONE_CIRCLES"])
    if re.search(r"(?m)^id: (DESERT)$", text):
        add_feature_list(path, "structures", ["FANTASY_SUN_TOMBS"])
    if re.search(r"(?m)^id: (COLD_STEPPE)$", text):
        add_feature_list(path, "structures", ["FANTASY_BURIAL_MOUNDS"])
    if re.search(r"(?m)^id: (ROCKY_GRASSLAND)$", text):
        add_feature_list(path, "structures", ["FANTASY_FORGES"])
    if re.search(r"(?m)^id: (FLOWERING_FOREST)$", text):
        add_feature_list(path, "structures", ["FANTASY_GLASSHOUSES"])
    if re.search(r"(?m)^id: (PINE_BARRENS)$", text):
        add_feature_list(path, "structures", ["FANTASY_TIMBER_STOCKADES"])
    if re.search(r"(?m)^id: (SNOWY_TAIGA)$", text):
        add_feature_list(path, "structures", ["FANTASY_SMOKEHOUSES"])
    if re.search(r"(?m)^id: (TAIGA_CLEARING)$", text):
        add_feature_list(path, "structures", ["FANTASY_HUNTING_LODGES"])
    if re.search(r"(?m)^id: (SUNFLOWER_PRAIRIE)$", text):
        add_feature_list(path, "structures", ["FANTASY_HAY_BARNS"])
    if re.search(r"(?m)^id: (PALM_BEACH)$", text):
        add_feature_list(path, "structures", ["FANTASY_BEACHED_CUTTERS"])
    if re.search(r"(?m)^id: (SHALE_BEACH)$", text):
        add_feature_list(path, "structures", ["FANTASY_SALT_PANS"])
    if re.search(r"(?m)^id: (SNOWY_MOUNTAINS)$", text):
        add_feature_list(path, "structures", ["FANTASY_ALPINE_CHAPELS"])
    if re.search(r"(?m)^id: (DIKSAM_PLATEAU)$", text):
        add_feature_list(path, "structures", ["FANTASY_STAR_DOMES"])
    if re.search(r"(?m)^id: (XERIC_MOUNTAINS)$", text):
        add_feature_list(path, "structures", ["FANTASY_QUARRY_CRANES"])
    if re.search(r"(?m)^id: (TEMPERATE_ALPHA_MOUNTAINS)$", text):
        add_feature_list(path, "structures", ["FANTASY_MOUNTAIN_VIADUCTS"])
    if re.search(r"(?m)^id: (MOUNTAINS)$", text):
        add_feature_list(path, "structures", ["FANTASY_BELL_TOWERS"])
    if re.search(r"(?m)^id: (SAVANNA_OVERHANGS)$", text):
        add_feature_list(path, "structures", ["FANTASY_TERMITE_CATHEDRALS"])
    if re.search(r"(?m)^id: (WET_SAVANNA)$", text):
        add_feature_list(path, "structures", ["FANTASY_RAISED_GRANARIES"])
    if re.search(r"(?m)^id: (CLOUD_FOREST)$", text):
        add_feature_list(path, "structures", ["FANTASY_ORCHID_CLOISTERS"])
    if re.search(r"(?m)^id: (DESERT_TERRACES)$", text):
        add_feature_list(path, "structures", ["FANTASY_CAMEL_CORRALS"])
    if re.search(r"(?m)^id: (ROCKY_DESERT)$", text):
        add_feature_list(path, "structures", ["FANTASY_SANDSTONE_MAZES"])
    if re.search(r"(?m)^id: (STEPPE)$", text):
        add_feature_list(path, "structures", ["FANTASY_FALCON_ROOSTS"])
    if re.search(r"(?m)^id: (PRAIRIE)$", text):
        add_feature_list(path, "structures", ["FANTASY_JOUSTING_FIELDS"])
    if re.search(r"(?m)^id: (FROZEN_BEACH)$", text):
        add_feature_list(path, "structures", ["FANTASY_ICE_DOCKS"])
    if re.search(r"(?m)^id: (BEACH)$", text):
        add_feature_list(path, "structures", ["FANTASY_NET_LOFTS"])
    if re.search(r"(?m)^id: (BLACK_SAND_BEACH)$", text):
        add_feature_list(path, "structures", ["FANTASY_BASALT_FURNACES"])
    if re.search(r"(?m)^id: (TROPICAL_RAINFOREST)$", text):
        add_feature_list(path, "structures", ["FANTASY_STEPPED_ZIGGURATS"])
    if re.search(r"(?m)^id: (TROPICAL_FLOODPLAIN)$", text):
        add_feature_list(path, "structures", ["FANTASY_RIVER_WEIRS"])
    if re.search(r"(?m)^id: (BAMBOO_JUNGLE)$", text):
        add_feature_list(path, "structures", ["FANTASY_BAMBOO_DOJOS"])
    if re.search(r"(?m)^id: (OVERGROWN_CLIFFS)$", text):
        add_feature_list(path, "structures", ["FANTASY_HANGING_GARDENS"])
    if re.search(r"(?m)^id: (MONSOON_FOREST)$", text):
        add_feature_list(path, "structures", ["FANTASY_RAIN_COURTS"])
    if re.search(r"(?m)^id: (DRY_WOODLANDS)$", text):
        add_feature_list(path, "structures", ["FANTASY_POTTER_WORKSHOPS"])
    if re.search(r"(?m)^id: (LAND_GLACIER)$", text):
        add_feature_list(path, "structures", ["FANTASY_GLACIER_RIFTS"])
    if re.search(r"(?m)^id: (SNOWY_DUNES)$", text):
        add_feature_list(path, "structures", ["FANTASY_CARAVAN_SLEDS"])
    if re.search(r"(?m)^id: (SALT_FLATS)$", text):
        add_feature_list(path, "structures", ["FANTASY_SALT_BLOSSOM_FIELDS"])
    if re.search(r"(?m)^id: (BADLANDS_BUTTES)$", text):
        add_feature_list(path, "structures", ["FANTASY_CANYON_STATIONS"])
    if re.search(r"(?m)^id: (DESERT_PILLARS)$", text):
        add_feature_list(path, "structures", ["FANTASY_SAND_ORACLES"])
    if re.search(r"(?m)^id: (ASPEN_FOREST)$", text):
        add_feature_list(path, "structures", ["FANTASY_WOODLAND_SCHOOLS"])
    if re.search(r"(?m)^id: (TAIGA)$", text):
        add_feature_list(path, "structures", ["FANTASY_FUR_TRADERS"])
    if re.search(r"(?m)^id: (SEQUOIA_FOREST)$", text):
        add_feature_list(path, "structures", ["FANTASY_CANOPY_WALKS"])
    if re.search(r"(?m)^id: (TROPICAL_MUSHROOM_FIELDS)$", text):
        add_feature_list(path, "structures", ["FANTASY_SPORE_GARDENS"])
    if re.search(r"(?m)^id: (HIGHLANDS)$", text):
        add_feature_list(path, "structures", ["FANTASY_GATEHOUSES"])
    if re.search(r"(?m)^id: (BADLANDS)$", text):
        add_feature_list(path, "structures", ["FANTASY_BANDIT_DENS"])
    if re.search(r"(?m)^id: (DESERT_SPIKES)$", text):
        add_feature_list(path, "structures", ["FANTASY_SUNDIAL_PLAZAS"])
    if re.search(r"(?m)^id: (CHAPARRAL)$", text):
        add_feature_list(path, "structures", ["FANTASY_OLIVE_PRESSES"])
    if re.search(r"(?m)^id: (MOORLAND)$", text):
        add_feature_list(path, "structures", ["FANTASY_PEAT_CUTTINGS"])
    if re.search(r"(?m)^id: (AZALEA_FOREST)$", text):
        add_feature_list(path, "structures", ["FANTASY_APOTHECARY_HALLS"])
    if re.search(r"(?m)^id: (TEMPERATE_RAINFOREST)$", text):
        add_feature_list(path, "structures", ["FANTASY_ROPE_BRIDGES"])
    if re.search(r"(?m)^id: (BIRCH_FOREST)$", text):
        add_feature_list(path, "structures", ["FANTASY_PAPER_MILLS"])
    if re.search(r"(?m)^id: (SNOWY_MEADOW)$", text):
        add_feature_list(path, "structures", ["FANTASY_WINTER_ARENAS"])
    if re.search(r"(?m)^id: (MONTANE_FOREST)$", text):
        add_feature_list(path, "structures", ["FANTASY_RANGER_OUTPOSTS"])
    if re.search(r"(?m)^id: (PINE_CANOPY)$", text):
        add_feature_list(path, "structures", ["FANTASY_RESIN_DISTILLERYS"])
    if re.search(r"(?m)^id: (FIR_FIELDS)$", text):
        add_feature_list(path, "structures", ["FANTASY_ARCHERY_RANGES"])
    if re.search(r"(?m)^id: (BOREAL_SHRUBLAND)$", text):
        add_feature_list(path, "structures", ["FANTASY_ANCIENT_RIB_VAULTS"])
    if re.search(r"(?m)^id: (FROZEN_MARSH)$", text):
        add_feature_list(path, "structures", ["FANTASY_FISHING_BLINDS"])
    if re.search(r"(?m)^id: (ROCKY_ARCHIPELAGO)$", text):
        add_feature_list(path, "structures", ["FANTASY_CLIFF_SIGNALS"])
    if re.search(r"(?m)^id: (ARID_SPIKES)$", text):
        add_feature_list(path, "structures", ["FANTASY_WIND_HARPS"])
    if re.search(r"(?m)^id: (TAR_PITS)$", text):
        add_feature_list(path, "structures", ["FANTASY_TAR_EXTRACTORS"])
    if re.search(r"(?m)^id: (SNOWY_BADLANDS)$", text):
        add_feature_list(path, "structures", ["FANTASY_AVALANCHE_SHELTERS"])
    if re.search(r"(?m)^id: (DRY_FIR_FIELDS)$", text):
        add_feature_list(path, "structures", ["FANTASY_HUNTING_PITS"])
    if re.search(r"(?m)^id: (FIRMIHIN_FOREST)$", text):
        add_feature_list(path, "structures", ["FANTASY_DRAGON_ROOSTS"])
    if re.search(r"(?m)^id: (PEARLESCENT_DESERT)$", text):
        add_feature_list(path, "structures", ["FANTASY_MIRAGE_POOLS"])
    if re.search(r"(?m)^id: (TEMPERATE_OVERPASS)$", text):
        add_feature_list(path, "structures", ["FANTASY_TOLL_BARRIERS"])
    if re.search(r"(?m)^id: (DENSELY_WOODED_HIGHLANDS)$", text):
        add_feature_list(path, "structures", ["FANTASY_CHARCOAL_DEPOTS"])
    if re.search(r"(?m)^id: (FANTASY_CANYONLANDS)$", text):
        add_feature_list(path, "structures", ["FANTASY_CLIFF_DWELLINGS"])
    if re.search(r"(?m)^id: (ENCHANTED_GROVE)$", text):
        add_feature_list(path, "structures", ["FANTASY_FAIRY_RINGS"])
    if re.search(r"(?m)^id: (CRYSTAL_HIGHLANDS)$", text):
        add_feature_list(path, "structures", ["FANTASY_PRISM_ENGINES"])
    if re.search(r"(?m)^id: (ANCIENT_HIGHLANDS)$", text):
        add_feature_list(path, "structures", ["FANTASY_OATH_HALLS"])
    if re.search(r"(?m)^id: (SNOWY_BIRCH_FOREST)$", text):
        add_feature_list(path, "structures", ["FANTASY_SNOW_LABYRINTHS"])
    if re.search(r"(?m)^id: (MUDDY_COASTS)$", text):
        add_feature_list(path, "structures", ["FANTASY_TIDAL_TRAPS"])
    if re.search(r"(?m)^id: (MARSH)$", text):
        add_feature_list(path, "structures", ["FANTASY_REED_WEAVERS"])
    if re.search(r"(?m)^id: (MANGROVE_SWAMP)$", text):
        add_feature_list(path, "structures", ["FANTASY_MANGROVE_BOARDWALKS"])
    if re.search(r"(?m)^id: (ROCKY_SEA_CAVES)$", text):
        add_feature_list(path, "structures", ["FANTASY_WRECKERS_COVES"])
    if re.search(r"(?m)^id: (TEMPERATE_SEA_ARCHES)$", text):
        add_feature_list(path, "structures", ["FANTASY_SEA_ORGANS"])
    if re.search(r"(?m)^id: (TRAVERTINE_TERRACES)$", text):
        add_feature_list(path, "structures", ["FANTASY_SPRING_BATHHOUSES"])
    if re.search(r"(?m)^id: (JUNGLE)$", text):
        add_feature_list(path, "structures", ["FANTASY_CACAO_DRYERS"])
    if re.search(r"(?m)^id: (ROCKY_JUNGLE)$", text):
        add_feature_list(path, "structures", ["FANTASY_JAGUAR_COURTS"])
    if re.search(r"(?m)^id: (ICE_CAPS)$", text):
        add_feature_list(path, "structures", ["FANTASY_POLAR_SURVEY_CAMPS"])
    if re.search(r"(?m)^id: (SNOWY_TUFF_MOUNTAINS)$", text):
        add_feature_list(path, "structures", ["FANTASY_AVALANCHE_FENCES"])
    if re.search(r"(?m)^id: (SNOWY_BLACKSTONE_MOUNTAINS)$", text):
        add_feature_list(path, "structures", ["FANTASY_DARK_CITADELS"])
    if re.search(r"(?m)^id: (TUNDRA)$", text):
        add_feature_list(path, "structures", ["FANTASY_HIDE_TANNERYS"])
    if re.search(r"(?m)^id: (POLAR_MUSHROOM_FIELDS)$", text):
        add_feature_list(path, "structures", ["FANTASY_SPORE_BELLS"])
    if re.search(r"(?m)^id: (RED_DESERT)$", text):
        add_feature_list(path, "structures", ["FANTASY_CARAVANSERAIS"])
    if re.search(r"(?m)^id: (RED_DRY_PALM_FOREST)$", text):
        add_feature_list(path, "structures", ["FANTASY_OIL_CISTERNS"])
    if re.search(r"(?m)^id: (WOODED_BUTTES)$", text):
        add_feature_list(path, "structures", ["FANTASY_TREE_FORTS"])
    if re.search(r"(?m)^id: (DRY_TEMPERATE_MOUNTAINS)$", text):
        add_feature_list(path, "structures", ["FANTASY_SKY_BURIALS"])
    if re.search(r"(?m)^id: (FANTASY_WHISPERING_VALLEYS)$", text):
        add_feature_list(path, "structures", ["FANTASY_RUNE_LIBRARYS"])
    if re.search(r"(?m)^id: (FANTASY_WHISPERING_PLAINS)$", text):
        add_feature_list(path, "structures", ["FANTASY_HARVEST_FAIRS"])
    if re.search(r"(?m)^id: (SNOWY_SEA_CAVES)$", text):
        add_feature_list(path, "structures", ["FANTASY_ICE_BOATHOUSES"])
    if re.search(r"(?m)^id: (TERRACOTTA_SEA_CAVES)$", text):
        add_feature_list(path, "structures", ["FANTASY_CLIFF_KILNS"])
    if re.search(r"(?m)^id: (SANDSTONE_ARCHIPELAGO)$", text):
        add_feature_list(path, "structures", ["FANTASY_PEARL_DIVER_CAMPS"])
    if re.search(r"(?m)^id: (TIDAL_GROTTO_CLIFFS)$", text):
        add_feature_list(path, "structures", ["FANTASY_TIDAL_CLOCKS"])
    worldwide_biome_count += 1
if worldwide_biome_count < 100:
    raise SystemExit(f"Expected broad surface-land coverage, found only {worldwide_biome_count} biome files")
print(f"Worldwide medieval discovery features wired into {worldwide_biome_count} surface-land biomes")
base_text = base_path.read_text(encoding="utf-8")
for feature in (
    "FANTASY_RUINED_WATCHTOWERS", "FANTASY_CASTLE_KEEPS",
    "FANTASY_HOMESTEADS", "FANTASY_VILLAGES", "FANTASY_LAKES", "FANTASY_UNDERGROUND_CRYPTS",
    "FANTASY_ANCIENT_SANCTUARIES", "FANTASY_WATER_BRIDGES",
    "FANTASY_UNDERGROUND_HALLS", "FANTASY_UNDERGROUND_CATACOMBS", "FANTASY_ANCIENT_CITIES", "FANTASY_FLOATING_ISLANDS",
    "FANTASY_CRYSTAL_CLUSTERS",
):
    if re.search(rf"(?m)^    - {re.escape(feature)}$", base_text):
        raise SystemExit(f"Global BASE feature leak detected: {feature}")
print("Fantasy features are biome-scoped; BASE remains free of global fantasy placement")
PY

# Fail closed if the overlay is incomplete or a feature root is not active.
for file in "${FEATURE_FILES[@]}"; do
  [[ -s "$TERRA_CONFIG/features/fantasy/$file" ]] || { echo "Fantasy feature copy missing: $file" >&2; exit 1; }
done
for file in "${STRUCTURE_FILES[@]}"; do
  [[ -s "$TERRA_CONFIG/structures/fantasy/$file" ]] || { echo "Fantasy structure copy missing: $file" >&2; exit 1; }
done
# Terrain inheritance is part of the feature contract: fail closed if the
# pinned ConfigPack revision no longer contains the abstract terrain profiles.
grep -Fq -- "id: EQ_MOUNTAINS" "$TERRA_CONFIG/biomes/abstract/terrain/land/legacy/eq_mountains.yml" || {
  echo "Required EQ_MOUNTAINS terrain profile is missing" >&2; exit 1;
}
grep -Fq -- "id: EQ_MULTI_TERRACED_LAND" "$TERRA_CONFIG/biomes/abstract/terrain/land/eq_multi_terraced_land.yml" || {
  echo "Required EQ_MULTI_TERRACED_LAND terrain profile is missing" >&2; exit 1;
}
grep -Fq -- "id: EQ_ROCKY" "$TERRA_CONFIG/biomes/abstract/terrain/land/eq_rocky.yml" || {
  echo "Required EQ_ROCKY terrain profile is missing" >&2; exit 1;
}
grep -Fq -- "id: EQ_ROCKY_BUTTES" "$TERRA_CONFIG/biomes/abstract/terrain/land/eq_rocky_buttes.yml" || {
  echo "Required EQ_ROCKY_BUTTES canyonlands terrain profile is missing" >&2; exit 1;
}
grep -Fq -- "id: EQ_ERODED_MOUNTAINS" "$TERRA_CONFIG/biomes/abstract/terrain/land/legacy/eq_eroded_mountains.yml" || {
  echo "Required EQ_ERODED_MOUNTAINS valley terrain profile is missing" >&2; exit 1;
}
grep -Fq -- "id: EQ_FLAT_BUMPY" "$TERRA_CONFIG/biomes/abstract/terrain/land/legacy/eq_flat_bumpy.yml" || {
  echo "Required EQ_FLAT_BUMPY plains terrain profile is missing" >&2; exit 1;
}
grep -Fq -- "- UNDERGROUND_WATER_LAKES" "$TERRA_CONFIG/biomes/abstract/base.yml" || {
  echo "Base underground water lake preprocessor is missing" >&2; exit 1;
}
grep -Fq -- "- UNDERGROUND_WATER_STREAMS" "$TERRA_CONFIG/biomes/abstract/base.yml" || {
  echo "Base underground water stream preprocessor is missing" >&2; exit 1;
}
# Validate the dedicated fantasy cave biome against the pinned native cave pipeline.
CAVE_BIOME="$TERRA_CONFIG/biomes/cave/fantasy/fantasy_crystal_caves.yml"
CAVE_EXTRUSION="$TERRA_CONFIG/biome-distribution/extrusions/add_cave_biomes.yml"
[[ -s "$CAVE_BIOME" && -s "$CAVE_EXTRUSION" ]] || {
  echo "Fantasy crystal cave biome or native cave extrusion is missing" >&2; exit 1;
}
grep -Fq -- "id: FANTASY_CRYSTAL_CAVES" "$CAVE_BIOME" || {
  echo "Fantasy crystal cave biome ID is missing" >&2; exit 1;
}
grep -Fq -- "  - CAVE" "$CAVE_BIOME" || {
  echo "Fantasy crystal cave biome must inherit Terra CAVE" >&2; exit 1;
}
grep -Fq -- "  - BASE" "$CAVE_BIOME" || {
  echo "Fantasy crystal cave biome must inherit Terra BASE hydrology" >&2; exit 1;
}
grep -Fq -- "- FANTASY_CRYSTAL_CAVES: 1" "$CAVE_EXTRUSION" || {
  echo "Fantasy crystal caves are not reachable from LAND_CAVES distribution" >&2; exit 1;
}
grep -Fq -- "- FANTASY_CRYSTAL_CLUSTERS" "$CAVE_BIOME" || {
  echo "Fantasy crystal cave biome has no crystal cluster feature" >&2; exit 1;
}
grep -Fq -- "- FANTASY_UNDERGROUND_CRYPTS" "$CAVE_BIOME" || {
  echo "Fantasy crystal cave biome has no crypt feature" >&2; exit 1;
}
grep -Fq -- "- FANTASY_UNDERGROUND_HALLS" "$CAVE_BIOME" || {
  echo "Fantasy crystal cave biome has no underground hall feature" >&2; exit 1;
}
grep -Fq -- "- FANTASY_UNDERGROUND_CATACOMBS" "$CAVE_BIOME" || {
  echo "Fantasy crystal cave biome has no catacomb feature" >&2; exit 1;
}
MOSS_GROTTO="$TERRA_CONFIG/biomes/cave/fantasy/fantasy_moss_grotto.yml"
DEEPSLATE_ABYSS="$TERRA_CONFIG/biomes/cave/fantasy/fantasy_deepslate_abyss.yml"
for cave_variant in "$MOSS_GROTTO" "$DEEPSLATE_ABYSS"; do
  [[ -s "$cave_variant" ]] || { echo "Fantasy cave variant is missing: $cave_variant" >&2; exit 1; }
  grep -Fq -- "- CAVE" "$cave_variant" || { echo "Fantasy cave variant must inherit CAVE: $cave_variant" >&2; exit 1; }
  grep -Fq -- "- BASE" "$cave_variant" || { echo "Fantasy cave variant must inherit BASE: $cave_variant" >&2; exit 1; }
done
for cave_id in FANTASY_CRYSTAL_CAVES FANTASY_MOSS_GROTTO FANTASY_DEEPSLATE_ABYSS; do
  grep -Fq -- "- $cave_id: 1" "$CAVE_EXTRUSION" || {
    echo "Fantasy cave variant is not registered in LAND_CAVES: $cave_id" >&2; exit 1;
  }
done
for feature in LUSH_CAVE_WATER_POOLS GREAT_AZALEA_TREES MOSS_CARPET CAVE_GLOW_BERRIES CAVE_SPORE_BLOSSOMS; do
  grep -Fq -- "- $feature" "$MOSS_GROTTO" || {
    echo "Fantasy moss grotto is missing native lush-cave feature $feature" >&2; exit 1;
  }
done
for feature in FOSSILS TRIAL_RUIN_REMNANTS FANTASY_CRYSTAL_CLUSTERS FANTASY_UNDERGROUND_CATACOMBS; do
  grep -Fq -- "- $feature" "$DEEPSLATE_ABYSS" || {
    echo "Fantasy deepslate abyss is missing ancient-cave feature $feature" >&2; exit 1;
  }
done
# Underground landmark locators must select a solid cave ceiling with open air below.
# This prevents random solid terrain positions from being treated as cave anchors.
CRYPT_FEATURE="$TERRA_CONFIG/features/fantasy/underground_crypts.yml"
HALL_FEATURE="$TERRA_CONFIG/features/fantasy/underground_halls.yml"
CATACOMB_FEATURE="$TERRA_CONFIG/features/fantasy/underground_catacombs.yml"
for cave_feature in "$CRYPT_FEATURE" "$HALL_FEATURE" "$CATACOMB_FEATURE"; do
  [[ -s "$cave_feature" ]] || {
    echo "Underground landmark feature is missing: $cave_feature" >&2; exit 1;
  }
  grep -Fq -- "type: MATCH_SOLID" "$cave_feature" || {
    echo "Underground landmark has no solid ceiling anchor: $cave_feature" >&2; exit 1;
  }
  grep -Fq -- "type: MATCH_AIR" "$cave_feature" || {
    echo "Underground landmark has no open-cave clearance check: $cave_feature" >&2; exit 1;
  }
  grep -Fq -- "offset: -1" "$cave_feature" || {
    echo "Underground landmark must require air below its ceiling anchor: $cave_feature" >&2; exit 1;
  }
  grep -Fq -- "amount: 12" "$cave_feature" || {
    echo "Underground landmark must sample twelve vertical candidates: $cave_feature" >&2; exit 1;
  }
done

require_locator_offset() {
  local feature="$1" pattern_type="$2" offset="$3"
  awk -v wanted_type="$pattern_type" -v wanted_offset="$offset" '
    $0 ~ "type: " wanted_type "$" {
      if (getline && $0 ~ "offset: " wanted_offset "$") found=1
    }
    END { exit(found ? 0 : 1) }
  ' "$feature" || {
    echo "Underground locator $feature is missing $pattern_type at offset $offset" >&2
    exit 1
  }
}
# Match the entire vertical chamber footprint: air clearance, then the intended floor.
for offset in -1 -2 -3 -4 -5; do require_locator_offset "$CRYPT_FEATURE" MATCH_AIR "$offset"; done
require_locator_offset "$CRYPT_FEATURE" MATCH_SOLID -6
for offset in -1 -2 -3 -4; do require_locator_offset "$HALL_FEATURE" MATCH_AIR "$offset"; done
require_locator_offset "$HALL_FEATURE" MATCH_SOLID -5
for offset in -1 -2 -3 -4 -5 -6; do require_locator_offset "$CATACOMB_FEATURE" MATCH_AIR "$offset"; done
require_locator_offset "$CATACOMB_FEATURE" MATCH_SOLID -7

# Validate the pinned lush-cave flora and water-pool feature dependencies.
for feature_file in \
  "$TERRA_CONFIG/features/geological/lush_cave_water_pools.yml" \
  "$TERRA_CONFIG/features/vegetation/cave_glow_lichen.yml" \
  "$TERRA_CONFIG/features/vegetation/cave_spore_blossoms.yml" \
  "$TERRA_CONFIG/features/vegetation/vines/cave_glow_berries.yml" \
  "$TERRA_CONFIG/features/vegetation/dripleaf/small_dripleaf_caves.yml" \
  "$TERRA_CONFIG/features/vegetation/dripleaf/big_dripleaf_caves.yml"; do
  [[ -s "$feature_file" ]] || {
    echo "Required pinned cave feature is missing: $feature_file" >&2; exit 1;
  }
done
for feature in CAVE_SPORE_BLOSSOMS CAVE_GLOW_BERRIES SMALL_DRIPLEAF_CAVES BIG_DRIPLEAF_CAVES; do
  grep -Fq -- "- $feature" "$CAVE_BIOME" || {
    echo "Missing native cave feature $feature in fantasy crystal cave biome" >&2; exit 1;
  }
done
grep -Fq -- "- LUSH_CAVE_WATER_POOLS" "$MOSS_GROTTO" || {
  echo "Moss Grotto must route lush-cave pools on a compatible palette" >&2; exit 1;
}
if grep -Fq -- "- LUSH_CAVE_WATER_POOLS" "$CAVE_BIOME"; then
  echo "Crystal Caves has no clay substrate for lush-cave water pools" >&2; exit 1;
fi
grep -Fq -- "- CAVE_GLOW_LICHEN" "$TERRA_CONFIG/biomes/abstract/base.yml" || {
  echo "Pinned BASE no longer supplies global cave glow lichen" >&2; exit 1;
}
if grep -Fq -- "- CAVE_GLOW_LICHEN" "$CAVE_BIOME" "$MOSS_GROTTO"; then
  echo "Fantasy cave variants must not duplicate BASE's global CAVE_GLOW_LICHEN root" >&2; exit 1;
fi
if grep -Fq -- "  - LAND_CAVES" "$CAVE_BIOME"; then
  echo "Fantasy cave biome must not recursively opt into LAND_CAVES replacement" >&2; exit 1;
fi
# Verify the upstream river replacement stage still consumes USE_RIVER tags.
RIVER_STAGE="$TERRA_CONFIG/biome-distribution/stages/add_rivers.yml"
[[ -s "$RIVER_STAGE" ]] || { echo "Pinned Terra add_rivers stage is missing" >&2; exit 1; }
grep -Fq -- "default-from: USE_RIVER" "$RIVER_STAGE" || {
  echo "Pinned Terra river stage no longer maps USE_RIVER" >&2; exit 1;
}
grep -Fq -- "- RIVER: 1" "$RIVER_STAGE" || {
  echo "Pinned Terra river stage no longer provides the generic river fallback" >&2; exit 1;
}

# These pinned upstream features form a two-stage spring/waterfall pipeline:
# calcite cliff surfaces are hydrated during preprocessing, then adjacent
# water/air cliff faces are decorated as flowing waterfall structures.
[[ -s "$TERRA_CONFIG/features/geological/travertine/travertine_water.yml" ]] || {
  echo "Pinned TRAVERTINE_WATER feature is missing" >&2; exit 1;
}
[[ -s "$TERRA_CONFIG/features/geological/travertine/travertine_waterfalls.yml" ]] || {
  echo "Pinned TRAVERTINE_WATERFALLS feature is missing" >&2; exit 1;
}

CRYSTAL_BIOME="$TERRA_CONFIG/biomes/land/temperate/oceanic/fantasy/crystal_highlands.yml"
ANCIENT_BIOME="$TERRA_CONFIG/biomes/land/temperate/oceanic/fantasy/ancient_highlands.yml"
GROVE_BIOME="$TERRA_CONFIG/biomes/land/temperate/oceanic/fantasy/enchanted_grove.yml"
VALLEYS_BIOME="$TERRA_CONFIG/biomes/land/temperate/oceanic/fantasy/whispering_valleys.yml"
PLAINS_BIOME="$TERRA_CONFIG/biomes/land/temperate/oceanic/fantasy/whispering_plains.yml"
CRYSTAL_MED_BIOME="$TERRA_CONFIG/biomes/land/temperate/mediterranean/fantasy/crystal_highlands_mediterranean.yml"
ANCIENT_MED_BIOME="$TERRA_CONFIG/biomes/land/temperate/mediterranean/fantasy/ancient_highlands_mediterranean.yml"
GROVE_SUBTROPICAL_BIOME="$TERRA_CONFIG/biomes/land/temperate/subtropical_humid/fantasy/enchanted_grove_subtropical.yml"
CANYONLANDS_BIOME="$TERRA_CONFIG/biomes/land/temperate/mediterranean/fantasy/fantasy_canyonlands.yml"
for feature in FANTASY_FLOATING_ISLANDS FANTASY_CRYSTAL_CLUSTERS FANTASY_RUINED_WATCHTOWERS FANTASY_CASTLE_KEEPS FANTASY_ANCIENT_SANCTUARIES FANTASY_WATER_BRIDGES; do
  grep -Fq -- "- $feature" "$CRYSTAL_BIOME" || { echo "Missing $feature in Crystal Highlands" >&2; exit 1; }
done
for feature in FANTASY_ANCIENT_CITIES FANTASY_CRYSTAL_CLUSTERS FANTASY_RUINED_WATCHTOWERS FANTASY_CASTLE_KEEPS FANTASY_ANCIENT_SANCTUARIES FANTASY_WATER_BRIDGES; do
  grep -Fq -- "- $feature" "$ANCIENT_BIOME" || { echo "Missing $feature in Ancient Highlands" >&2; exit 1; }
done
for feature in FANTASY_LAKES FANTASY_VILLAGES FANTASY_WATER_BRIDGES FANTASY_RUINED_WATCHTOWERS FANTASY_ANCIENT_SANCTUARIES FANTASY_CRYSTAL_CLUSTERS; do
  grep -Fq -- "- $feature" "$VALLEYS_BIOME" || { echo "Missing $feature in Whispering Valleys" >&2; exit 1; }
done
grep -Fq -- "- TRAVERTINE_WATER" "$VALLEYS_BIOME" || { echo "Missing valley waterfall water preprocessor" >&2; exit 1; }
grep -Fq -- "- TRAVERTINE_WATERFALLS" "$VALLEYS_BIOME" || { echo "Missing valley waterfall postprocessor" >&2; exit 1; }
for feature in FANTASY_LAKES FANTASY_VILLAGES FANTASY_HOMESTEADS FANTASY_WATER_BRIDGES; do
  grep -Fq -- "- $feature" "$PLAINS_BIOME" || { echo "Missing $feature in Whispering Plains" >&2; exit 1; }
done
for feature in FANTASY_LAKES FANTASY_VILLAGES FANTASY_HOMESTEADS FANTASY_RUINED_WATCHTOWERS FANTASY_UNDERGROUND_CRYPTS FANTASY_UNDERGROUND_HALLS FANTASY_WATER_BRIDGES FANTASY_CHARCOAL_KILNS; do
  grep -Fq -- "- $feature" "$GROVE_BIOME" || { echo "Missing $feature in Enchanted Grove" >&2; exit 1; }
done
for feature in FANTASY_FLOATING_ISLANDS FANTASY_CRYSTAL_CLUSTERS FANTASY_RUINED_WATCHTOWERS FANTASY_CASTLE_KEEPS FANTASY_ANCIENT_SANCTUARIES FANTASY_WATER_BRIDGES; do
  grep -Fq -- "- $feature" "$CRYSTAL_MED_BIOME" || { echo "Missing $feature in Mediterranean Crystal Highlands" >&2; exit 1; }
done
for feature in FANTASY_ANCIENT_CITIES FANTASY_CRYSTAL_CLUSTERS FANTASY_RUINED_WATCHTOWERS FANTASY_CASTLE_KEEPS FANTASY_ANCIENT_SANCTUARIES FANTASY_WATER_BRIDGES; do
  grep -Fq -- "- $feature" "$ANCIENT_MED_BIOME" || { echo "Missing $feature in Mediterranean Ancient Highlands" >&2; exit 1; }
done
for feature in FANTASY_VILLAGES FANTASY_HOMESTEADS FANTASY_RUINED_WATCHTOWERS FANTASY_UNDERGROUND_CRYPTS FANTASY_UNDERGROUND_HALLS FANTASY_WATER_BRIDGES; do
  grep -Fq -- "- $feature" "$GROVE_SUBTROPICAL_BIOME" || { echo "Missing $feature in Subtropical Enchanted Grove" >&2; exit 1; }
done
for feature in FANTASY_LAKES FANTASY_ANCIENT_CITIES FANTASY_CRYSTAL_CLUSTERS FANTASY_RUINED_WATCHTOWERS FANTASY_WATER_BRIDGES; do
  grep -Fq -- "- $feature" "$CANYONLANDS_BIOME" || { echo "Missing $feature in Fantasy Canyonlands" >&2; exit 1; }
done
if grep -Eq '^    - FANTASY_' "$TERRA_CONFIG/biomes/abstract/base.yml"; then
  echo "Fantasy features must not be globalized through BASE" >&2
  exit 1
fi
[[ -s "$TERRA_CONFIG/R5-OVERLAY-APPLIED.txt" ]] || { echo "R5 overlay marker missing" >&2; exit 1; }
# Validate that every installed climate variant has one YAML feature mapping
# and inherits the intended upstream temperature/rainfall environment.
python3 - "$CRYSTAL_BIOME" "$ANCIENT_BIOME" "$GROVE_BIOME" \
  "$CRYSTAL_MED_BIOME" "$ANCIENT_MED_BIOME" "$GROVE_SUBTROPICAL_BIOME" \
  "$TERRA_CONFIG/biome-distribution/stages/set_biomes_in_climates.yml" <<'PY'
from pathlib import Path
import re
import sys

expected = {
    "CRYSTAL_HIGHLANDS": "ENVIRONMENT_LAND_TEMPERATE_OCEANIC",
    "ANCIENT_HIGHLANDS": "ENVIRONMENT_LAND_TEMPERATE_OCEANIC",
    "ENCHANTED_GROVE": "ENVIRONMENT_LAND_TEMPERATE_OCEANIC",
    "CRYSTAL_HIGHLANDS_MEDITERRANEAN": "ENVIRONMENT_LAND_TEMPERATE_MEDITERRANEAN",
    "ANCIENT_HIGHLANDS_MEDITERRANEAN": "ENVIRONMENT_LAND_TEMPERATE_MEDITERRANEAN",
    "ENCHANTED_GROVE_SUBTROPICAL": "ENVIRONMENT_LAND_TEMPERATE_SUBTROPICAL_HUMID",
}
for raw_path in sys.argv[1:7]:
    path = Path(raw_path)
    text = path.read_text(encoding="utf-8")
    ids = re.findall(r"(?m)^id:\s*([A-Z0-9_]+)\s*$", text)
    if len(ids) != 1 or ids[0] not in expected:
        raise SystemExit(f"Unexpected or duplicate fantasy biome ID in {path}: {ids}")
    if len(re.findall(r"(?m)^features:\s*$", text)) != 1:
        raise SystemExit(f"Biome must contain exactly one top-level features mapping: {path}")
    if not re.search(rf"(?m)^  - {re.escape(expected[ids[0]])}\s*$", text):
        raise SystemExit(f"Biome {ids[0]} does not inherit {expected[ids[0]]}")
distribution = Path(sys.argv[7]).read_text(encoding="utf-8")
for biome in expected:
    if not re.search(rf"(?m)^        - {re.escape(biome)}:\s*1\s*$", distribution):
        raise SystemExit(f"Fantasy biome missing from climate distribution: {biome}")
print("Six climate-specific biome definitions, environment parents and distribution entries validated")
PY
# Waterfall activation is deliberately limited to highland biomes with calcite
# cliff palettes; fail closed if either stage or the locator substrate is lost.
for biome in "$CRYSTAL_BIOME" "$ANCIENT_BIOME" "$CRYSTAL_MED_BIOME" "$ANCIENT_MED_BIOME"; do
  grep -Fq -- "- TRAVERTINE_WATER" "$biome" || {
    echo "Missing TRAVERTINE_WATER preprocessor in $biome" >&2; exit 1;
  }
  grep -Fq -- "- TRAVERTINE_WATERFALLS" "$biome" || {
    echo "Missing TRAVERTINE_WATERFALLS postprocessor in $biome" >&2; exit 1;
  }
  grep -Fq -- "BLOCK:minecraft:calcite" "$biome" || {
    echo "Waterfall biome has no calcite cliff palette: $biome" >&2; exit 1;
  }
done
echo "R5 ConfigPack terrain overlay and biome-scoped fantasy features applied."
