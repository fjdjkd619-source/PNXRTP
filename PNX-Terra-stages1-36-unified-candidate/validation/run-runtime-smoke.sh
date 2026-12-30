#!/usr/bin/env bash
# Parse the entire run before starting the child. Editing the checkout during a
# long wait must never splice a different script into Bash's next read.
{
set -Eeuo pipefail

on_error() {
  local status=$?
  echo "PNX-Terra runtime smoke failed at line ${BASH_LINENO[0]:-unknown} (exit ${status})" >&2
  if [[ -n "${OUTPUT_DIR:-}" && -f "${OUTPUT_DIR}/server.log" ]]; then
    echo "----- PNX server.log (last 300 lines) -----" >&2
    tail -n 300 "${OUTPUT_DIR}/server.log" >&2 || true
  fi
  exit "$status"
}
trap on_error ERR

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

SERVER_JAR=""
ADAPTER_JAR=""
CONFIG_PACK=""
OUTPUT_DIR=""
SMOKE_SEED=""
SMOKE_PORT="${PNX_TERRA_SMOKE_PORT:-19132}"
VALIDATE_CONFIG_ONLY=false
EXACT_R16=false
R16_INPUT_PROFILE=legacy
STABLE_TERRAIN=false
GROUPED_ANCHOR=false
GROUPED_NATIVE=false
NATIVE_DERIVED_ONLY=false
BOUND_IMMUTABLE=false
PRODUCTION_IMMUTABLE=false
BOUND_NATIVE_OPTIMIZED=false
BOUND_FRESH_NATIVE=false
BOUND_FRESH_OWNED_READ=false
ART_IMMUTABLE_BASE=false
COMBINED_IMMUTABLE_DERIVED=false
WET_TERRAIN=false
DERIVED_BATCH_FIXTURE=false
OBSERVE_AFTER_DEADLINE=0
POST_RECEIPT_SETTLE=0
ACTIVE_PROCESSORS="${PNX_TERRA_ACTIVE_PROCESSORS:-2}"
while (($#)); do
  case "$1" in
    --server-jar) SERVER_JAR="${2:-}"; shift 2 ;;
    --adapter-jar) ADAPTER_JAR="${2:-}"; shift 2 ;;
    --config-pack) CONFIG_PACK="${2:-}"; shift 2 ;;
    --output) OUTPUT_DIR="${2:-}"; shift 2 ;;
    --seed) SMOKE_SEED="${2:-}"; shift 2 ;;
    --validate-config-only) VALIDATE_CONFIG_ONLY=true; shift ;;
    --art-r16) [[ "$R16_INPUT_PROFILE" == legacy ]] || { echo "Choose one input profile" >&2;exit 2; }; EXACT_R16=true; R16_INPUT_PROFILE=routed-art; shift ;;
    --exact-r16) [[ "$R16_INPUT_PROFILE" == legacy ]] || { echo "Choose one input profile" >&2;exit 2; }; EXACT_R16=true; R16_INPUT_PROFILE=phone-exact-v2; shift ;;
    --diagnostic-private-wide-147) [[ "$R16_INPUT_PROFILE" == legacy ]] || { echo "Choose one input profile" >&2;exit 2; }; EXACT_R16=true; R16_INPUT_PROFILE=private-wide-147; shift ;;
    --diagnostic-private-hospice-112|--diagnostic-private-hospice-256) [[ "$R16_INPUT_PROFILE" == legacy ]] || { echo "Choose one input profile" >&2;exit 2; }; EXACT_R16=true; R16_INPUT_PROFILE="private-hospice-${1##*-}"; shift ;;
    --immutable-new-world-policy) PRODUCTION_IMMUTABLE=true; shift ;;
    --diagnostic-stable-terrain) STABLE_TERRAIN=true; shift ;;
    --diagnostic-art-immutable-group-native) STABLE_TERRAIN=true; ART_IMMUTABLE_BASE=true; GROUPED_ANCHOR=true; GROUPED_NATIVE=true; shift ;;
    --diagnostic-art-bound-immutable-native) STABLE_TERRAIN=true; ART_IMMUTABLE_BASE=true; BOUND_IMMUTABLE=true; BOUND_NATIVE_OPTIMIZED=true; GROUPED_NATIVE=true; shift ;;
    --diagnostic-art-bound-immutable-group-native) STABLE_TERRAIN=true; ART_IMMUTABLE_BASE=true; BOUND_IMMUTABLE=true; BOUND_NATIVE_OPTIMIZED=true; GROUPED_NATIVE=true; GROUPED_ANCHOR=true; shift ;;
    --diagnostic-art-bound-immutable-resume-fresh) STABLE_TERRAIN=true; ART_IMMUTABLE_BASE=true; BOUND_IMMUTABLE=true; BOUND_NATIVE_OPTIMIZED=true; GROUPED_NATIVE=true; GROUPED_ANCHOR=true; BOUND_FRESH_NATIVE=true; shift ;;
    --diagnostic-art-bound-immutable-owned-read-fresh) STABLE_TERRAIN=true; ART_IMMUTABLE_BASE=true; BOUND_IMMUTABLE=true; BOUND_NATIVE_OPTIMIZED=true; GROUPED_NATIVE=true; GROUPED_ANCHOR=true; BOUND_FRESH_NATIVE=true; BOUND_FRESH_OWNED_READ=true; shift ;;
    --diagnostic-art-bound-immutable) STABLE_TERRAIN=true; ART_IMMUTABLE_BASE=true; BOUND_IMMUTABLE=true; shift ;;
    --diagnostic-art-native-derived-only) GROUPED_NATIVE=true; NATIVE_DERIVED_ONLY=true; shift ;;
    --diagnostic-art-immutable-group) STABLE_TERRAIN=true; ART_IMMUTABLE_BASE=true; GROUPED_ANCHOR=true; shift ;;
    --diagnostic-art-immutable-base) STABLE_TERRAIN=true; ART_IMMUTABLE_BASE=true; shift ;;
    --diagnostic-art-immutable-derived) STABLE_TERRAIN=true; ART_IMMUTABLE_BASE=true; DERIVED_BATCH_FIXTURE=true; COMBINED_IMMUTABLE_DERIVED=true; shift ;;
    --diagnostic-wet-terrain) WET_TERRAIN=true; shift ;;
    --diagnostic-derived-batch) DERIVED_BATCH_FIXTURE=true; shift ;;
    --observe-after-deadline) OBSERVE_AFTER_DEADLINE="${2:-}"; shift 2 ;;
    --diagnostic-observe-settling) POST_RECEIPT_SETTLE="${2:-}"; shift 2 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

# Extra time is for diagnosis only. A 420-second deadline miss remains a nonzero result.
[[ "$OBSERVE_AFTER_DEADLINE" =~ ^(0|[1-9][0-9]{0,3})$ ]] && (( OBSERVE_AFTER_DEADLINE <= 3600 )) || {
  echo "Diagnostic observation must be 0..3600 seconds" >&2; exit 2;
}
[[ "$POST_RECEIPT_SETTLE" =~ ^(0|[1-9][0-9]?)$ ]] && (( POST_RECEIPT_SETTLE <= 60 )) || {
  echo "Post-receipt observation must be 0..60 seconds" >&2; exit 2;
}
if [[ "$PRODUCTION_IMMUTABLE" == true ]]; then
  [[ "$R16_INPUT_PROFILE" == routed-art && "$STABLE_TERRAIN" == false && "$BOUND_IMMUTABLE" == false && "$GROUPED_ANCHOR" == false && "$GROUPED_NATIVE" == false && "$DERIVED_BATCH_FIXTURE" == false && "$WET_TERRAIN" == false && "$VALIDATE_CONFIG_ONLY" == false ]] || { echo "Explicit new-world immutable policy must use ordinary non-fixture backend" >&2;exit 2; }
  case "${JDK_JAVA_OPTIONS:-} ${JAVA_TOOL_OPTIONS:-} ${_JAVA_OPTIONS:-}" in
    *boundImmutablePolicy*|*boundImmutableOptimized*|*stableAnchorTerrain*|*groupedNative*|*groupedAnchorPlacement*|*realEnvelope*|*captureGenerationIdentity*|*exactR16WriteReach*) echo "New-world policy refuses inherited fixture/backend flags" >&2;exit 2 ;;
  esac
fi
if [[ "$BOUND_FRESH_NATIVE" == true ]]; then
  [[ "$SMOKE_SEED" == 20261228 ]] || { echo "Exact fresh native bound scope requires seed 20261228" >&2; exit 2; }
  case "${JDK_JAVA_OPTIONS:-} ${JAVA_TOOL_OPTIONS:-} ${_JAVA_OPTIONS:-}" in
    *realEnvelope*|*actualTerraStartupRecovery*) echo "Select exact fresh ordinary mode only through runner" >&2;exit 2 ;;
  esac
fi
# Bound receipt tests select only immutable base; no competing optimization can be inherited.
case "${JDK_JAVA_OPTIONS:-} ${JAVA_TOOL_OPTIONS:-} ${_JAVA_OPTIONS:-}" in
  *boundImmutablePolicy*|*boundImmutableOptimized*|*captureGenerationIdentity*)
    if [[ "$BOUND_IMMUTABLE" == true || "${JDK_JAVA_OPTIONS:-} ${JAVA_TOOL_OPTIONS:-} ${_JAVA_OPTIONS:-}" == *boundImmutablePolicy* || "${JDK_JAVA_OPTIONS:-} ${JAVA_TOOL_OPTIONS:-} ${_JAVA_OPTIONS:-}" == *boundImmutableOptimized* ]]; then
      echo "Select receipt-bound input capture only through the explicit runner flag" >&2; exit 2
    fi ;;
esac
if [[ "$BOUND_IMMUTABLE" == true ]]; then
  [[ "$R16_INPUT_PROFILE" == routed-art \
     && ( ( "$BOUND_NATIVE_OPTIMIZED" == false && "$GROUPED_ANCHOR" == false && "$GROUPED_NATIVE" == false ) \
          || ( "$BOUND_NATIVE_OPTIMIZED" == true && "$GROUPED_NATIVE" == true && "$NATIVE_DERIVED_ONLY" == false ) ) \
     && "$DERIVED_BATCH_FIXTURE" == false && "$WET_TERRAIN" == false && "$VALIDATE_CONFIG_ONLY" == false \
     && ( "$POST_RECEIPT_SETTLE" == 0 || "$BOUND_NATIVE_OPTIMIZED" == true ) \
     && "${JAVA_TOOL_OPTIONS:-}" == *-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true* ]] || {
    echo "Receipt-bound diagnostic requires a fresh routed-art full-reach runtime with explicit test-only admission and no other variants" >&2; exit 2
  }
  case "${JDK_JAVA_OPTIONS:-} ${JAVA_TOOL_OPTIONS:-} ${_JAVA_OPTIONS:-}" in
    *groupedNativeDerivedFixture*|*groupedAnchorPlacement*|*levelDbDerivedFixture*|*stableAnchorTerrain*|*exactR16WriteReach*|*privateHospiceWriteReach*)
      echo "Conflicting inherited property for receipt-bound immutable diagnostic" >&2; exit 2 ;;
  esac
fi
if [[ "$NATIVE_DERIVED_ONLY" == true ]]; then
  [[ "$R16_INPUT_PROFILE" == routed-art && "$GROUPED_ANCHOR" == false && "$STABLE_TERRAIN" == false      && "$DERIVED_BATCH_FIXTURE" == false && "$WET_TERRAIN" == false && "$POST_RECEIPT_SETTLE" == 0      && "$ART_IMMUTABLE_BASE" == false && "${JAVA_TOOL_OPTIONS:-}" == *-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true* ]] || {
    echo "Native-derived-only diagnostic requires ordinary terrain, full reach, per-placement force, and isolated heap admission" >&2; exit 2;
  }
  case "${JDK_JAVA_OPTIONS:-} ${JAVA_TOOL_OPTIONS:-} ${_JAVA_OPTIONS:-}" in
    *stableAnchorTerrain*|*groupedAnchorPlacement*|*exactR16WriteReach*|*privateHospiceWriteReach*|*levelDbDerivedFixture*|*groupedNativeDerivedFixture*)
      echo "Conflicting inherited diagnostic property for ordinary-terrain native-index comparison" >&2;exit 2 ;;
  esac
fi
if (( POST_RECEIPT_SETTLE > 0 )); then
  [[ ( "$GROUPED_NATIVE" == true || "$PRODUCTION_IMMUTABLE" == true ) && "$R16_INPUT_PROFILE" == routed-art \
     && "${JAVA_TOOL_OPTIONS:-}" == *-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true* \
     && "${JAVA_TOOL_OPTIONS:-}" == *-Dpnxterra.testOnly.verifyDurableProjection=true* \
     && "${JAVA_TOOL_OPTIONS:-}" == *-Dpnxterra.testOnly.traceNativeGravel=true* ]] || {
    echo "Post-receipt observation requires explicit isolated native trace and prephysics proof" >&2;exit 2;
  }
fi
if [[ "$GROUPED_ANCHOR" == true ]]; then
  case "${JDK_JAVA_OPTIONS:-} ${JAVA_TOOL_OPTIONS:-} ${_JAVA_OPTIONS:-}" in
    *groupedNativeDerivedFixture*) echo "Select V5 only with the explicit runner flag" >&2; exit 2 ;;
  esac
  [[ "$DERIVED_BATCH_FIXTURE" == false && "$COMBINED_IMMUTABLE_DERIVED" == false && "$WET_TERRAIN" == false ]] || {
    echo "Grouped anchor diagnostic cannot mix historic derived or wet variants" >&2; exit 2;
  }
  [[ "${JAVA_TOOL_OPTIONS:-}" == *-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true* ]] || {
    echo "Grouped anchor diagnostic requires explicit test-only admission" >&2; exit 2;
  }
fi
if [[ "$ART_IMMUTABLE_BASE" == true ]]; then
  [[ "$R16_INPUT_PROFILE" == routed-art && "$WET_TERRAIN" == false && ( "$DERIVED_BATCH_FIXTURE" == false || "$COMBINED_IMMUTABLE_DERIVED" == true ) ]] || {
    echo "Immutable art probe requires routed art, without wet or an implicit derived fixture variant" >&2; exit 2;
  }
  case "${JDK_JAVA_OPTIONS:-} ${JAVA_TOOL_OPTIONS:-} ${_JAVA_OPTIONS:-}" in
    *exactR16WriteReach*|*privateHospiceWriteReach*) echo "Immutable art probe cannot enable a narrower reach" >&2; exit 2 ;;
  esac
fi
[[ -n "$CONFIG_PACK" ]] || { echo "Missing required --config-pack argument" >&2; exit 2; }
if [[ "$VALIDATE_CONFIG_ONLY" != true ]]; then
  for value in "$SERVER_JAR" "$ADAPTER_JAR" "$OUTPUT_DIR"; do
    [[ -n "$value" ]] || { echo "Missing required runtime smoke argument" >&2; exit 2; }
  done
fi
[[ "$SMOKE_PORT" =~ ^[0-9]{1,5}$ ]] && (( SMOKE_PORT >= 1024 && SMOKE_PORT <= 65534 )) || {
  echo "PNX_TERRA_SMOKE_PORT must be an integer from 1024 through 65534" >&2; exit 2;
}
[[ -f "$CONFIG_PACK/pack.yml" ]] || {
  echo "ConfigPack input missing: $CONFIG_PACK/pack.yml" >&2
  exit 2
}
if [[ "$VALIDATE_CONFIG_ONLY" != true ]]; then
  [[ -s "$SERVER_JAR" && -s "$ADAPTER_JAR" ]] || {
    echo "Runtime smoke input missing: executable server JAR or adapter JAR" >&2
    exit 2
  }
  unzip -p "$SERVER_JAR" META-INF/MANIFEST.MF | grep -Fq 'Main-Class: org.powernukkitx.JarStart' || {
    echo "The supplied PNX JAR is not the runnable ShadowJar (expected org.powernukkitx.JarStart)" >&2
    exit 2
  }
  for tool in java python3 awk timeout grep sed mktemp mkfifo realpath; do
    command -v "$tool" >/dev/null || { echo "Missing smoke dependency $tool" >&2; exit 2; }
  done
  # Validate the actual embedded add-ons before creating a world. A successful
  # adapter compile alone does not establish that the final Terra patches shipped.
  python3 "$ROOT/validation/verify-pinned-addon-bundle.py" "$ADAPTER_JAR"
  python3 "$ROOT/validation/verify-adapter-shutdown.py" "$ADAPTER_JAR"
fi

[[ "$ACTIVE_PROCESSORS" =~ ^[1-9][0-9]?$ ]] || { echo "Invalid PNX_TERRA_ACTIVE_PROCESSORS" >&2; exit 2; }
all_script_files=$(find "$CONFIG_PACK" -type f -name '*.tesf' | wc -l | tr -d ' ')
if [[ "$EXACT_R16" == true ]]; then
  addon_args=()
  if [[ "$VALIDATE_CONFIG_ONLY" != true ]]; then addon_args=(--adapter "$ADAPTER_JAR"); fi
  if [[ "$R16_INPUT_PROFILE" == routed-art ]]; then
    [[ "$WET_TERRAIN" == false && ( "$STABLE_TERRAIN" == false || "$ART_IMMUTABLE_BASE" == true ) ]] || { echo "Routed art has no narrow/immutable terrain certificate; use explicit full-reach diagnostic only" >&2; exit 2; }
    addon_args+=(--routed-art)
  elif [[ "$R16_INPUT_PROFILE" == private-wide-147 ]]; then
    [[ "$STABLE_TERRAIN" == false && "$WET_TERRAIN" == false ]] || { echo "No immutable base or wet fixture certificate for this private pack" >&2; exit 2; }
    addon_args+=(--diagnostic-private-wide-147)
  elif [[ "$R16_INPUT_PROFILE" == private-hospice-* ]]; then
    [[ "$STABLE_TERRAIN" == true && "$WET_TERRAIN" == false ]] || { echo "Private rich comparison requires explicitly marked fresh stable terrain" >&2;exit 2; }
    addon_args+=(--diagnostic-private-hospice)
  fi
  summary=$(python3 "$ROOT/validation/validate-exact-r16-input.py" "$CONFIG_PACK" "${addon_args[@]}")
  read -r fantasy_feature_count fantasy_biome_definition_count structure_count <<< "$summary"
  # This static contract measures direct biome/feature edges, not all surface reachability.
  surface_biome_count=null
  if [[ "$VALIDATE_CONFIG_ONLY" == true ]]; then
    echo "PNX_TERRA_EXACT_R16_INPUT=PASS profile=$R16_INPUT_PROFILE direct_features=$fantasy_feature_count direct_biomes=$fantasy_biome_definition_count fantasy_scripts=$structure_count all_scripts=$all_script_files"
    exit 0
  fi
else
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
for feature_file in "${FEATURE_FILES[@]}"; do
  [[ -s "$CONFIG_PACK/features/fantasy/$feature_file" ]] || {
    echo "Fantasy feature definition is missing: $feature_file" >&2
    exit 1
  }
  grep -Eq '^id: FANTASY_[A-Z0-9_]+' "$CONFIG_PACK/features/fantasy/$feature_file" || {
    echo "Fantasy feature has no valid Terra ID: $feature_file" >&2
    exit 1
  }
done

for structure_file in "${STRUCTURE_FILES[@]}"; do
  [[ -s "$CONFIG_PACK/structures/fantasy/$structure_file" ]] || {
    echo "Fantasy structure script is missing: $structure_file" >&2
    exit 1
  }
done

BIOME_DISTRIBUTION="$CONFIG_PACK/biome-distribution/stages/set_biomes_in_climates.yml"
CAVE_EXTRUSION="$CONFIG_PACK/biome-distribution/extrusions/add_cave_biomes.yml"
COLOR_FILE="$CONFIG_PACK/biomes/colors.yml"
FANTASY_BIOMES=(
  "CRYSTAL_HIGHLANDS|$CONFIG_PACK/biomes/land/temperate/oceanic/fantasy"
  "ENCHANTED_GROVE|$CONFIG_PACK/biomes/land/temperate/oceanic/fantasy"
  "ANCIENT_HIGHLANDS|$CONFIG_PACK/biomes/land/temperate/oceanic/fantasy"
  "FANTASY_WHISPERING_PLAINS|$CONFIG_PACK/biomes/land/temperate/oceanic/fantasy"
  "FANTASY_WHISPERING_VALLEYS|$CONFIG_PACK/biomes/land/temperate/oceanic/fantasy"
  "CRYSTAL_HIGHLANDS_MEDITERRANEAN|$CONFIG_PACK/biomes/land/temperate/mediterranean/fantasy"
  "ANCIENT_HIGHLANDS_MEDITERRANEAN|$CONFIG_PACK/biomes/land/temperate/mediterranean/fantasy"
  "FANTASY_CANYONLANDS|$CONFIG_PACK/biomes/land/temperate/mediterranean/fantasy"
  "ENCHANTED_GROVE_SUBTROPICAL|$CONFIG_PACK/biomes/land/temperate/subtropical_humid/fantasy"
  "FANTASY_CRYSTAL_CAVES|$CONFIG_PACK/biomes/cave/fantasy"
  "FANTASY_MOSS_GROTTO|$CONFIG_PACK/biomes/cave/fantasy"
  "FANTASY_DEEPSLATE_ABYSS|$CONFIG_PACK/biomes/cave/fantasy"
)
surface_biome_count=0
for entry in "${FANTASY_BIOMES[@]}"; do
  biome="${entry%%|*}"
  directory="${entry#*|}"
  biome_file="$(grep -rl --include='*.yml' -F "id: $biome" "$directory" | head -n 1 || true)"
  [[ -n "$biome_file" ]] || {
    echo "Fantasy biome definition is missing: $biome" >&2
    exit 1
  }
  grep -Fq "$biome:" "$COLOR_FILE" || {
    echo "Fantasy biome color is missing: $biome" >&2
    exit 1
  }
  if [[ "$biome" == "FANTASY_CRYSTAL_CAVES" || "$biome" == "FANTASY_MOSS_GROTTO" || "$biome" == "FANTASY_DEEPSLATE_ABYSS" ]]; then
    grep -Fq -- "- $biome: 1" "$CAVE_EXTRUSION" || {
      echo "Fantasy cave biome is not registered in LAND_CAVES extrusion: $biome" >&2
      exit 1
    }
  else
    grep -Fq -- "- $biome: 1" "$BIOME_DISTRIBUTION" || {
      echo "Fantasy surface biome is not connected to climate distribution: $biome" >&2
      exit 1
    }
    ((surface_biome_count+=1))
  fi
done

# This native ConfigPack biome is intentionally wired by the overlay installer:
# its distinct dry-grass / pumpkin / sparse-dark-oak ecosystem was present in
# the pinned pack but absent from the ordinary climate buckets.
OAK_SAVANNA_FILE="$CONFIG_PACK/biomes/land/temperate/oceanic/plain/oak_savanna.yml"
[[ -s "$OAK_SAVANNA_FILE" ]] || { echo "Pinned native OAK_SAVANNA definition is missing" >&2; exit 1; }
grep -Fq -- '- OAK_SAVANNA: 1' "$BIOME_DISTRIBUTION" || {
  echo "Native OAK_SAVANNA is not wired into the climate distribution" >&2; exit 1;
}
grep -Fq -- '- DRY_GRASS' "$OAK_SAVANNA_FILE" || { echo "OAK_SAVANNA dry-grass ecology is missing" >&2; exit 1; }
grep -Fq -- '- PUMPKIN_PATCHES' "$OAK_SAVANNA_FILE" || { echo "OAK_SAVANNA pumpkin patches are missing" >&2; exit 1; }
grep -Fq -- '- SPARSE_DARK_OAK_TREE_PATCHES' "$OAK_SAVANNA_FILE" || {
  echo "OAK_SAVANNA dark-oak canopy is missing" >&2; exit 1;
}
grep -Fq 'ENVIRONMENT_LAND_TEMPERATE_OCEANIC' "$OAK_SAVANNA_FILE" || {
  echo "OAK_SAVANNA climate parent is incompatible with its registration" >&2; exit 1;
}
SNOWY_PLAINS_FILE="$CONFIG_PACK/biomes/land/polar/tundra/plain/snowy_plains.yml"
[[ -s "$SNOWY_PLAINS_FILE" ]] || { echo "Pinned native SNOWY_PLAINS definition is missing" >&2; exit 1; }
grep -Fq -- '- SNOWY_PLAINS: 1' "$BIOME_DISTRIBUTION" || {
  echo "Native SNOWY_PLAINS is not connected to the tundra climate distribution" >&2; exit 1;
}
grep -Fq 'vanilla: minecraft:snowy_slopes' "$SNOWY_PLAINS_FILE" || {
  echo "SNOWY_PLAINS Bedrock delegate does not match its cold Terra profile" >&2; exit 1;
}
for native_feature in POWDER_SNOW_DEPOSITS TREE_SNOW BLEND_SNOW; do
  grep -Fq -- "- $native_feature" "$SNOWY_PLAINS_FILE" || {
    echo "SNOWY_PLAINS native seasonal/snow feature is missing: $native_feature" >&2; exit 1;
  }
done
ISLAND_DISTRIBUTION="$CONFIG_PACK/biome-distribution/stages/add_islands.yml"
ARCHIPELAGO_FILE="$CONFIG_PACK/biomes/land/maritime/wet/archipelago.yml"
FROZEN_ARCHIPELAGO_FILE="$CONFIG_PACK/biomes/land/maritime/frozen/frozen_archipelago.yml"
[[ -s "$ISLAND_DISTRIBUTION" && -s "$ARCHIPELAGO_FILE" && -s "$FROZEN_ARCHIPELAGO_FILE" ]] || {
  echo "Pinned native archipelago definitions or island distribution are missing" >&2; exit 1;
}
grep -Fq -- '- ARCHIPELAGO: 1' "$ISLAND_DISTRIBUTION" || {
  echo "Native ARCHIPELAGO is not reachable from island selection" >&2; exit 1;
}
grep -Fq -- '- FROZEN_ARCHIPELAGO: 1' "$ISLAND_DISTRIBUTION" || {
  echo "Native FROZEN_ARCHIPELAGO is not reachable from polar island selection" >&2; exit 1;
}
grep -Fq 'EQ_ERODED_COAST' "$ARCHIPELAGO_FILE" || { echo "ARCHIPELAGO coast terrain profile is missing" >&2; exit 1; }
grep -Fq 'ENVIRONMENT_LAND_MARITIME_FROZEN' "$FROZEN_ARCHIPELAGO_FILE" || {
  echo "FROZEN_ARCHIPELAGO climate parent is missing" >&2; exit 1;
}
grep -Fq 'vanilla: minecraft:frozen_river' "$FROZEN_ARCHIPELAGO_FILE" || {
  echo "FROZEN_ARCHIPELAGO Bedrock delegate does not match its cold Terra profile" >&2; exit 1;
}
ALIEN_MARSH_FILE="$CONFIG_PACK/biomes/land/continental/humid_continental/plain/alien_marsh.yml"
SPOT_DISTRIBUTION="$CONFIG_PACK/biome-distribution/stages/add_spots.yml"
[[ -s "$ALIEN_MARSH_FILE" && -s "$SPOT_DISTRIBUTION" ]] || {
  echo "Pinned native ALIEN_MARSH definition or spot distribution is missing" >&2; exit 1;
}
grep -Fq -- '- ALIEN_MARSH: 1' "$SPOT_DISTRIBUTION" || {
  echo "Native ALIEN_MARSH is not connected to rare spot selection" >&2; exit 1;
}
grep -Fq 'EQ_CELL_MARSH' "$ALIEN_MARSH_FILE" || { echo "ALIEN_MARSH cellular terrain profile is missing" >&2; exit 1; }
grep -Fq 'light_blue_terracotta' "$ALIEN_MARSH_FILE" || { echo "ALIEN_MARSH mineral palette is missing" >&2; exit 1; }
grep -Fq 'OVERHANG_STONE_COLUMNS' "$ALIEN_MARSH_FILE" || {
  echo "ALIEN_MARSH landform feature is missing" >&2; exit 1;
}
NATIVE_CLIMATE_DISTRIBUTION="$CONFIG_PACK/biome-distribution/stages/set_biomes_in_climates.yml"
MARSH_FILE="$CONFIG_PACK/biomes/land/maritime/wet/marsh.yml"
SWAMP_FILE="$CONFIG_PACK/biomes/land/maritime/wet/swamp.yml"
GALLERY_FOREST_FILE="$CONFIG_PACK/biomes/land/maritime/wet/gallery_forest.yml"
RED_DRY_PALM_FOREST_FILE="$CONFIG_PACK/biomes/land/dry/warm_semi_arid/plain/red/red_dry_palm_forest.yml"
TRAVERTINE_FILE="$CONFIG_PACK/biomes/land/unique/travertine_terraces.yml"
FROZEN_MARSH_FILE="$CONFIG_PACK/biomes/land/maritime/frozen/frozen_marsh.yml"
MANGROVE_FILE="$CONFIG_PACK/biomes/land/maritime/wet/mangrove_swamp.yml"
YELLOWSTONE_FILE="$CONFIG_PACK/biomes/land/continental/humid_continental/plain/yellowstone.yml"
for native_file in "$MARSH_FILE" "$SWAMP_FILE" "$GALLERY_FOREST_FILE" "$RED_DRY_PALM_FOREST_FILE" "$TRAVERTINE_FILE" "$FROZEN_MARSH_FILE" "$MANGROVE_FILE" "$YELLOWSTONE_FILE"; do
  [[ -s "$native_file" ]] || { echo "Pinned native biome source is missing: $native_file" >&2; exit 1; }
done
grep -Fq -- '- MARSH: 1' "$NATIVE_CLIMATE_DISTRIBUTION" || {
  echo "Native MARSH wetland is not connected to temperate lowlands" >&2; exit 1;
}
grep -Fq -- '- SWAMP: 1' "$NATIVE_CLIMATE_DISTRIBUTION" || {
  echo "Native SWAMP terrain/ecosystem is not connected to temperate lowlands" >&2; exit 1;
}
grep -Fq -- '- GALLERY_FOREST: 1' "$NATIVE_CLIMATE_DISTRIBUTION" || {
  echo "Native GALLERY_FOREST ecosystem is not connected to humid tropical lowlands" >&2; exit 1;
}
grep -Fq -- '- RED_DRY_PALM_FOREST: 1' "$NATIVE_CLIMATE_DISTRIBUTION" || {
  echo "Native red dry-palm ecosystem is not connected to hot semi-arid lowlands" >&2; exit 1;
}
grep -Fq 'EQ_WARPED_WETLANDS' "$MARSH_FILE" && grep -Fq -- '- BIG_DRIPLEAF' "$MARSH_FILE" || {
  echo "Native MARSH terrain or wetland flora is missing" >&2; exit 1;
}
grep -Fq 'EQ_SWAMP' "$SWAMP_FILE" && grep -Fq -- '- DENSE_SWAMP_TREES' "$SWAMP_FILE" || {
  echo "Native SWAMP terrain or characteristic tree cover is missing" >&2; exit 1;
}
grep -Fq -- '- DENSE_PALM_TREES' "$GALLERY_FOREST_FILE" && grep -Fq -- '- SUBTROPICAL_BUSHES' "$GALLERY_FOREST_FILE" || {
  echo "Native GALLERY_FOREST plant communities are missing" >&2; exit 1;
}
grep -Fq 'extends: DRY_PALM_FOREST' "$RED_DRY_PALM_FOREST_FILE" && grep -Fq 'RED_SAND_SLANT' "$RED_DRY_PALM_FOREST_FILE" || {
  echo "Native red dry-palm biome lost its inherited palm profile or red terrain palette" >&2; exit 1;
}
DRY_PALM_PARENT="$CONFIG_PACK/biomes/land/dry/warm_semi_arid/plain/white/dry_palm_forest.yml"
grep -Fq -- '- DENSE_PALM_TREES' "$DRY_PALM_PARENT" && grep -Fq 'EQ_BUTTES' "$DRY_PALM_PARENT" || {
  echo "Native red dry-palm biome inheritance lost its parent tree community or butte terrain" >&2; exit 1;
}
grep -Fq -- '- TRAVERTINE_TERRACES: 1' "$NATIVE_CLIMATE_DISTRIBUTION" || {
  echo "Travertine terraces are not connected to temperate highlands" >&2; exit 1;
}
grep -Fq -- '- MANGROVE_SWAMP: 1' "$NATIVE_CLIMATE_DISTRIBUTION" || {
  echo "Mangrove swamp is not connected to tropical rainforest lowlands" >&2; exit 1;
}
grep -Fq -- '- FROZEN_MARSH: 1' "$NATIVE_CLIMATE_DISTRIBUTION" || {
  echo "Frozen marsh is not connected to polar coastal lowlands" >&2; exit 1;
}
grep -Fq -- '- FROZEN_BEACH: 3' "$NATIVE_CLIMATE_DISTRIBUTION" || {
  echo "Frozen marsh coastal registration lost its rare 3:1 frozen-beach weighting" >&2; exit 1;
}
grep -Fq -- '- YELLOWSTONE: 1' "$SPOT_DISTRIBUTION" || {
  echo "Hydrothermal Yellowstone region is not connected to rare spot selection" >&2; exit 1;
}
grep -Fq 'ENVIRONMENT_LAND_CONTINENTAL_HUMID' "$YELLOWSTONE_FILE" || {
  echo "Yellowstone climate model assumption differs from its pinned humid-continental parent" >&2; exit 1;
}
grep -Fq -- '- TREE_SNOW' "$FROZEN_MARSH_FILE" && grep -Fq -- '- BLEND_SNOW' "$FROZEN_MARSH_FILE" || {
  echo "Frozen marsh lost its native seasonal snow processors" >&2; exit 1;
}
grep -Fq -- '- MANGROVE_TREES' "$MANGROVE_FILE" || {
  echo "Mangrove swamp lost its native mangrove-tree ecosystem" >&2; exit 1;
}
grep -Fq -- 'TRAVERTINE_WATERFALLS' "$TRAVERTINE_FILE" || {
  echo "Travertine terraces lost its native waterfall processor" >&2; exit 1;
}
grep -Fq -- 'YELLOWSTONE_WATER' "$YELLOWSTONE_FILE" || {
  echo "Yellowstone lost its geothermal water palette" >&2; exit 1;
}

require_features() {
  local biome_file="$1"
  shift
  [[ -s "$biome_file" ]] || {
    echo "Fantasy biome file is missing: $biome_file" >&2
    exit 1
  }
  local feature
  for feature in "$@"; do
    grep -Fq -- "- $feature" "$biome_file" || {
      echo "Feature $feature is not wired into $biome_file" >&2
      exit 1
    }
  done
}
OCEANIC_DIR="$CONFIG_PACK/biomes/land/temperate/oceanic/fantasy"
MEDITERRANEAN_DIR="$CONFIG_PACK/biomes/land/temperate/mediterranean/fantasy"
SUBTROPICAL_DIR="$CONFIG_PACK/biomes/land/temperate/subtropical_humid/fantasy"
CAVE_DIR="$CONFIG_PACK/biomes/cave/fantasy"

require_features "$OCEANIC_DIR/crystal_highlands.yml" \
  FANTASY_FLOATING_ISLANDS FANTASY_CRYSTAL_CLUSTERS FANTASY_RUINED_WATCHTOWERS \
  FANTASY_CASTLE_KEEPS FANTASY_ANCIENT_SANCTUARIES FANTASY_WATER_BRIDGES
require_features "$OCEANIC_DIR/ancient_highlands.yml" \
  FANTASY_ANCIENT_CITIES FANTASY_CRYSTAL_CLUSTERS FANTASY_RUINED_WATCHTOWERS \
  FANTASY_CASTLE_KEEPS FANTASY_ANCIENT_SANCTUARIES FANTASY_WATER_BRIDGES
require_features "$OCEANIC_DIR/whispering_valleys.yml" \
  FANTASY_LAKES FANTASY_VILLAGES FANTASY_WATER_BRIDGES FANTASY_RUINED_WATCHTOWERS \
  FANTASY_ANCIENT_SANCTUARIES FANTASY_CRYSTAL_CLUSTERS
require_features "$OCEANIC_DIR/whispering_plains.yml" \
  FANTASY_LAKES FANTASY_VILLAGES FANTASY_HOMESTEADS FANTASY_WATER_BRIDGES
require_features "$OCEANIC_DIR/enchanted_grove.yml" \
  FANTASY_CHARCOAL_KILNS FANTASY_LAKES FANTASY_VILLAGES FANTASY_HOMESTEADS FANTASY_RUINED_WATCHTOWERS \
  FANTASY_UNDERGROUND_CRYPTS FANTASY_UNDERGROUND_HALLS FANTASY_WATER_BRIDGES
require_features "$MEDITERRANEAN_DIR/crystal_highlands_mediterranean.yml" \
  FANTASY_FLOATING_ISLANDS FANTASY_CRYSTAL_CLUSTERS FANTASY_RUINED_WATCHTOWERS \
  FANTASY_CASTLE_KEEPS FANTASY_ANCIENT_SANCTUARIES FANTASY_WATER_BRIDGES
require_features "$MEDITERRANEAN_DIR/ancient_highlands_mediterranean.yml" \
  FANTASY_ANCIENT_CITIES FANTASY_CRYSTAL_CLUSTERS FANTASY_RUINED_WATCHTOWERS \
  FANTASY_CASTLE_KEEPS FANTASY_ANCIENT_SANCTUARIES FANTASY_WATER_BRIDGES
require_features "$MEDITERRANEAN_DIR/fantasy_canyonlands.yml" \
  FANTASY_LAKES FANTASY_ANCIENT_CITIES FANTASY_CRYSTAL_CLUSTERS \
  FANTASY_RUINED_WATCHTOWERS FANTASY_WATER_BRIDGES
require_features "$SUBTROPICAL_DIR/enchanted_grove_subtropical.yml" \
  FANTASY_VILLAGES FANTASY_HOMESTEADS FANTASY_RUINED_WATCHTOWERS \
  FANTASY_UNDERGROUND_CRYPTS FANTASY_UNDERGROUND_HALLS FANTASY_WATER_BRIDGES
require_features "$CAVE_DIR/fantasy_crystal_caves.yml" \
  FANTASY_CRYSTAL_CLUSTERS FANTASY_UNDERGROUND_CRYPTS FANTASY_UNDERGROUND_HALLS \
  FANTASY_UNDERGROUND_CATACOMBS \
  CAVE_SPORE_BLOSSOMS CAVE_GLOW_BERRIES SMALL_DRIPLEAF_CAVES BIG_DRIPLEAF_CAVES
require_features "$CAVE_DIR/fantasy_moss_grotto.yml" \
  LUSH_CAVE_WATER_POOLS FANTASY_CRYSTAL_CLUSTERS GREAT_AZALEA_TREES \
  LARGE_LEAF_VINES_UNDERGROUND MOSS_CARPET CAVE_GLOW_BERRIES \
  CAVE_SPORE_BLOSSOMS SMALL_DRIPLEAF_CAVES BIG_DRIPLEAF_CAVES \
  GRASS_CAVES AZALEA_BLOCK FLOWERING_AZALEA_BLOCK FANTASY_UNDERGROUND_HALLS
require_features "$CAVE_DIR/fantasy_deepslate_abyss.yml" \
  ANCIENT_FLOWER_COVER SUSPICIOUS_SAND_DEPOSITS SUSPICIOUS_GRAVEL_DEPOSITS \
  TRIAL_RUIN_REMNANTS SUSPICIOUS_SAND SUSPICIOUS_GRAVEL FANTASY_CRYSTAL_CLUSTERS \
  FOSSILS FANTASY_UNDERGROUND_CRYPTS FANTASY_UNDERGROUND_CATACOMBS
grep -Fq -- "- CAVE_GLOW_LICHEN" "$CONFIG_PACK/biomes/abstract/base.yml" || {
  echo "Pinned BASE no longer supplies global cave glow lichen" >&2; exit 1;
}
if grep -Fq -- "- CAVE_GLOW_LICHEN" "$CAVE_DIR/fantasy_crystal_caves.yml" "$CAVE_DIR/fantasy_moss_grotto.yml"; then
  echo "Cave biomes must not duplicate BASE's CAVE_GLOW_LICHEN root" >&2; exit 1;
fi
if grep -Fq -- "- LUSH_CAVE_WATER_POOLS" "$CAVE_DIR/fantasy_crystal_caves.yml"; then
  echo "Crystal Caves lacks the clay substrate required by lush-cave water pools" >&2; exit 1;
fi

structure_count="$(find "$CONFIG_PACK/structures/fantasy" -maxdepth 1 -type f -name '*.tesf' | wc -l | tr -d ' ')"
[[ "$structure_count" -ge "${#STRUCTURE_FILES[@]}" ]] || {
  echo "Expected at least ${#STRUCTURE_FILES[@]} fantasy structure scripts, found $structure_count" >&2
  exit 1
}
grep -Eq '^continental-offset:[[:space:]]*0([[:space:]]|$)' "$CONFIG_PACK/customization.yml" || {
  echo "Runtime-verified continental rebalance (continental-offset=0) is missing" >&2
  exit 1
}
if grep -Eq '^    - FANTASY_' "$CONFIG_PACK/biomes/abstract/base.yml"; then
  echo "Fantasy features must remain biome-scoped, not globally enabled through BASE" >&2
  exit 1
fi

python3 "$ROOT/validation/test_native_biome_routes.py" --config-pack "$CONFIG_PACK"

if [[ "$VALIDATE_CONFIG_ONLY" == true ]]; then
  echo "PNX_TERRA_CONFIG_VALIDATION=PASS features=${#FEATURE_FILES[@]} structures=${#STRUCTURE_FILES[@]} native_profiles=48"
  exit 0
fi

fantasy_feature_count=${#FEATURE_FILES[@]}
fantasy_biome_definition_count=${#FANTASY_BIOMES[@]}
fi

mkdir -p "$OUTPUT_DIR"
OUTPUT_DIR="$(realpath "$OUTPUT_DIR")"
SERVER_JAR="$(realpath "$SERVER_JAR")"
(set -C; : > "$OUTPUT_DIR/server.log") || {
  echo "Use a fresh smoke output directory. Existing evidence must be preserved." >&2
  exit 2
}
WORK="$(mktemp -d)"
if [[ "$DERIVED_BATCH_FIXTURE" == true ]]; then
  [[ "$EXACT_R16" == true && "$R16_INPUT_PROFILE" == routed-art && ( "$STABLE_TERRAIN" == false || "$COMBINED_IMMUTABLE_DERIVED" == true ) && "$WET_TERRAIN" == false ]] || { echo "Derived batch diagnostic requires fresh routed art" >&2; exit 2; }
  [[ "${JAVA_TOOL_OPTIONS:-}" == *-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true* ]] || { echo "Derived batch diagnostic requires explicit test-only admission" >&2; exit 2; }
  unzip -Z1 "$ADAPTER_JAR" | grep -Fx 'org/powernukkitx/terra/crosschunk/journal/FixtureLevelDbDerivedIndex.class' >/dev/null || { echo "Diagnostic adapter required" >&2; exit 2; }
  printf 'pnxterra-derived-batch-v1\n%s\n' "$(realpath "$WORK")" > "$WORK/.pnxterra-derived-batch-fixture"
fi
if [[ "$GROUPED_NATIVE" == true ]]; then
  unzip -Z1 "$ADAPTER_JAR" | grep -Fx 'org/powernukkitx/terra/crosschunk/journal/FixtureGroupedLevelDbDerivedIndex.class' >/dev/null || {
    echo "V5 diagnostic adapter required" >&2; exit 2;
  }
  printf 'pnxterra-grouped-native-derived-v1\n%s\n' "$(realpath "$WORK")" > "$WORK/.pnxterra-grouped-native-derived-fixture"
fi
STABLE_TERRAIN_ARGS=()
if [[ "$NATIVE_DERIVED_ONLY" == true ]]; then STABLE_TERRAIN_ARGS+=(-Dpnxterra.testOnly.groupedNativeDerivedFixture=true); fi
if [[ "$STABLE_TERRAIN" == true ]]; then
  [[ "$EXACT_R16" == true && ! -e "$WORK/worlds" ]] || { echo "Stable reads require a fresh exact-pack fixture" >&2; exit 2; }
  printf 'pnxterra-fresh-test-v1\n%s\n' "$(realpath "$WORK")" > "$WORK/.pnxterra-fresh-world-diagnostic"
  STABLE_TERRAIN_ARGS=(-Dpnxterra.testOnly.stableAnchorTerrain=true)
  if [[ "$BOUND_IMMUTABLE" == true ]]; then STABLE_TERRAIN_ARGS+=(-Dpnxterra.testOnly.boundImmutablePolicy=true -Dpnx.terra.captureGenerationIdentity=true); fi
  if [[ "$BOUND_NATIVE_OPTIMIZED" == true ]]; then STABLE_TERRAIN_ARGS+=(-Dpnxterra.testOnly.boundImmutableOptimized=true); fi
  if [[ "$BOUND_FRESH_NATIVE" == true ]]; then
    printf 'pnxterra-bound-resume-v1\n%s\n' "$(realpath "$WORK")" > "$WORK/.pnxterra-bound-resume-diagnostic"
    STABLE_TERRAIN_ARGS+=(-Dpnxterra.testOnly.realEnvelopeResume=true -Dpnxterra.testOnly.realEnvelopeResumeFreshSmoke=true
        -Dpnxterra.testOnly.realEnvelopeImmutableNative=true -Dpnxterra.testOnly.realEnvelopeNativeDerived=true)
  fi
  if [[ "$BOUND_FRESH_OWNED_READ" == true ]]; then
    unzip -p "$ADAPTER_JAR" org/powernukkitx/terra/crosschunk/journal/FixtureGroupedLevelDbDerivedIndex.class | grep -aFq 'groupedNativeOwnedReadWeight' || { echo "Owned warm derived-read fixture required" >&2;exit 2; }
    STABLE_TERRAIN_ARGS+=(-Dpnxterra.testOnly.groupedNativeOwnedReadWeight=true)
  fi
  if [[ "$GROUPED_ANCHOR" == true ]]; then STABLE_TERRAIN_ARGS+=(-Dpnxterra.testOnly.groupedAnchorPlacement=true); fi
  if [[ "$GROUPED_NATIVE" == true ]]; then STABLE_TERRAIN_ARGS+=(-Dpnxterra.testOnly.groupedNativeDerivedFixture=true); fi
  case "$R16_INPUT_PROFILE" in
    private-hospice-112) STABLE_TERRAIN_ARGS+=(-Dpnxterra.testOnly.privateHospiceWriteReach=true) ;;
    private-hospice-256|routed-art) ;; # No physical-envelope opt-in; conservative full reach.
    *) STABLE_TERRAIN_ARGS+=(-Dpnxterra.testOnly.exactR16WriteReach=true) ;;
  esac
fi
printf '%s\n' "$WORK" > "$OUTPUT_DIR/runtime-workdir.txt"
PID=""
server_exit_status=unknown
SMOKE_PHASE="server_prepared"
CLEANUP_ACTION="none"
CONSOLE_PIPE="$WORK/console.in"
mkfifo "$CONSOLE_PIPE"
# Keep the pipe open even if the child dies between the liveness check and stop.
exec 3<>"$CONSOLE_PIPE"
record_event() {
  printf '%s elapsed=%s phase=%s pid=%s event=%s\n' "$(date -u +%FT%TZ)" \
    "$SECONDS" "$SMOKE_PHASE" "${PID:-none}" "$1" >> "$OUTPUT_DIR/lifecycle.log"
}
capture_process_memory() {
  # Kernel high-water at this pre-stop sample, not the machine/cgroup total or a host claim.
  if [[ -n "${PID:-}" && -r "/proc/$PID/status" ]]; then
    awk '/^(VmHWM|VmRSS|VmPeak|Threads):/ {print}' "/proc/$PID/status" > "$OUTPUT_DIR/process-memory-before-stop.txt" || true
  fi
}
dump_profile() {
  capture_process_memory
  # PNX uses Runtime.halt on normal shutdown, so dumponexit alone can leave a zero-byte JFR.
  if [[ "${PNX_TERRA_PROFILE_SMOKE:-false}" == true && -n "$PID" ]] && kill -0 "$PID" 2>/dev/null; then
    # Sandbox attach sockets can be unavailable. Ask the in-process diagnostic
    # agent first; a periodic snapshot is retained even if the request times out.
    : > "$OUTPUT_DIR/profile.request"
    for _ in {1..10}; do
      [[ -e "$OUTPUT_DIR/profile.request" ]] || break
      sleep 1
    done
    if [[ -s "$OUTPUT_DIR/before-stop.jfr" ]]; then
      printf 'in-process snapshot available\n' > "$OUTPUT_DIR/profile-status.txt"
    else
      timeout 10s jcmd "$PID" JFR.dump "filename=$OUTPUT_DIR/before-stop.jfr" \
        > "$OUTPUT_DIR/profile-status.txt" 2>&1 || record_event profile_dump_failed
    fi
  fi
}
capture_limits() {
  local relative group metric
  [[ -r /proc/self/cgroup ]] || return 0
  relative="$(sed -n 's/^0:://p' /proc/self/cgroup)"
  [[ "$relative" == /* && "$relative" != *..* ]] || return 0
  group="/sys/fs/cgroup$relative"
  {
    printf 'cgroup=%s\n' "$relative"
    for metric in cpu.max cpu.stat memory.max memory.current memory.peak memory.events memory.swap.max io.stat; do
      if [[ -r "$group/$metric" ]]; then
        printf '[%s]\n' "$metric"
        cat "$group/$metric"
      fi
    done
  } > "$OUTPUT_DIR/cgroup-$1.txt"
}
cleanup() {
  local runner_exit_status=$?
  trap - EXIT TERM INT HUP
  record_event "cleanup_exit_$runner_exit_status"
  if [[ -n "$PID" ]] && kill -0 "$PID" 2>/dev/null; then
    dump_profile
    CLEANUP_ACTION="graceful_stop"
    record_event stop
    printf 'stop\n' >&3
    for _ in $(seq 1 30); do
      kill -0 "$PID" 2>/dev/null || break
      sleep 1
    done
    if kill -0 "$PID" 2>/dev/null; then
      CLEANUP_ACTION="sigterm_after_graceful_stop_timeout"
      echo "Runtime smoke cleanup: graceful stop did not exit within 30 seconds; sending SIGTERM" >&2
      record_event sending_SIGTERM
      kill -TERM "$PID" 2>/dev/null || true
      for _ in $(seq 1 5); do
        kill -0 "$PID" 2>/dev/null || break
        sleep 1
      done
      if kill -0 "$PID" 2>/dev/null; then
        record_event sending_SIGKILL
        kill -KILL "$PID" 2>/dev/null || true
      fi
    fi
  fi
  if [[ -n "$PID" ]]; then
    server_exit_status=0
    wait "$PID" 2>/dev/null || server_exit_status=$?
    printf '%s\n' "$server_exit_status" > "$OUTPUT_DIR/server.exit"
    PID=""
  fi
  exec 3>&-
  printf 'runner_exit=%s\nphase=%s\ncleanup_action=%s\nchild_exit=%s\n' \
    "$runner_exit_status" "$SMOKE_PHASE" "$CLEANUP_ACTION" "$server_exit_status" \
    > "$OUTPUT_DIR/runner-status.txt"
  capture_limits end
  if [[ "${PNX_TERRA_PRESERVE_SMOKE_WORK:-true}" == "false" && "$runner_exit_status" == 0 ]]; then
    rm -rf "$WORK"
  fi
}
trap cleanup EXIT
trap 'record_event runner_SIGTERM; exit 143' TERM
trap 'record_event runner_SIGINT; exit 130' INT
trap 'record_event runner_SIGHUP; exit 129' HUP
capture_limits start

mkdir -p "$WORK/plugins/PNX-Terra/packs/OVERWORLD"
cp "$ADAPTER_JAR" "$WORK/plugins/PNX-Terra-1.0.0.jar"
if [[ "$WET_TERRAIN" == true ]]; then
  [[ "$STABLE_TERRAIN" == true && "$EXACT_R16" == true && "$SMOKE_SEED" == 20261227 ]] || {
    echo 'Wet terrain probe requires a fresh marked exact fixture with seed 20261227' >&2; exit 2; }
  mkdir "$WORK/wet-probe-classes"
  javac -proc:none -J-XX:ActiveProcessorCount=1 -d "$WORK/wet-probe-classes" -cp "$SERVER_JAR:$ADAPTER_JAR" "$ROOT/validation/SmokeWetTerrainProbe.java"
  cat >"$WORK/wet-probe-classes/plugin.yml" <<'YML'
name: WetTerrainProbe
version: "1.0.0"
main: org.powernukkitx.terra.validation.SmokeWetTerrainProbe
api: 3.0.0
load: POSTWORLD
depend: [PNX-Terra]
YML
  jar cf "$WORK/plugins/WetTerrainProbe.jar" -C "$WORK/wet-probe-classes" .
fi

cp -a "$CONFIG_PACK/." "$WORK/plugins/PNX-Terra/packs/OVERWORLD/"
CONFIG_ARGS=()
if [[ -n "$SMOKE_SEED" ]]; then CONFIG_ARGS+=(--seed "$SMOKE_SEED"); fi
bash "$ROOT/deployment/configure-terra-world.sh" --server-root "$WORK" --world world "${CONFIG_ARGS[@]}"
cat > "$WORK/server.properties" <<EOF
server-port=$SMOKE_PORT
server-portv6=$((SMOKE_PORT + 1))
motd=PNXRTP Terra runtime smoke
max-players=2
white-list=false
spawn-protection=0
level-name=world
level-type=DEFAULT
view-distance=6
EOF
cat > "$WORK/pnx.yml" <<EOF
settings:
  ip: 127.0.0.1
  port: $SMOKE_PORT
  maxPlayers: 2
  defaultLevelName: world
  language: eng
player-settings:
  spawnRadius: 2
gameplay-settings:
  viewDistance: 6
  spawnProtection: 0
level-settings:
  levelThread: false
chunk-settings:
  tickRadius: 4
EOF
EFFECTIVE_SEED="$(python3 - "$WORK/worlds/world/config.json" <<'PY'
import json
import sys
with open(sys.argv[1], encoding="utf-8") as config_file:
    print(json.load(config_file)["generators"]["0"]["seed"])
PY
)"
if [[ "$BOUND_IMMUTABLE" == true ]]; then
  mkdir "$WORK/bound-provision-classes"
  python3 "$ROOT/validation/prepare-bound-fixture-addons.py" "$WORK/plugins/PNX-Terra-1.0.0.jar" "$WORK/plugins/PNX-Terra"
  javac --release 21 -proc:none -cp "$SERVER_JAR:$ADAPTER_JAR" -d "$WORK/bound-provision-classes" "$ROOT/validation/PrepareBoundImmutableFixture.java"
  java -cp "$WORK/bound-provision-classes:$SERVER_JAR:$ADAPTER_JAR" org.powernukkitx.terra.crosschunk.identity.PrepareBoundImmutableFixture "$WORK" "$SERVER_JAR" "$EFFECTIVE_SEED" > "$OUTPUT_DIR/bound-receipt-provision.txt"
fi
if [[ "$PRODUCTION_IMMUTABLE" == true ]]; then
  # Only this newly created runtime fixture; normal engine, no diagnostic markers.
  [[ ! -e "$WORK/worlds/world/db" && ! -e "$WORK/plugins/PNX-Terra/journal" ]]
  # The attestation includes immediate parent inode/ctime; normal server
  # logs and world creation change the server root, so isolate executable.
  mkdir "$WORK/engine"
  cp "$SERVER_JAR" "$WORK/engine/powernukkitx.jar"
  SERVER_JAR="$WORK/engine/powernukkitx.jar"
  python3 - "$WORK/worlds/world/config.json" <<'PY_IMMUTABLE_PREP'
import json,sys
from pathlib import Path
p=Path(sys.argv[1]); data=json.loads(p.read_text()); preset=data['generators']['0']['preset']; assert set(preset)=={'pack','structures'};preset['generation-policy']='immutable-base-v1';p.write_text(json.dumps(data,indent=2)+'\n')
PY_IMMUTABLE_PREP
  python3 "$ROOT/validation/prepare-bound-fixture-addons.py" "$WORK/plugins/PNX-Terra-1.0.0.jar" "$WORK/plugins/PNX-Terra"
  java -cp "$SERVER_JAR:$ADAPTER_JAR" org.powernukkitx.terra.crosschunk.identity.PrepareNewImmutableWorld new-world-immutable-base-v1 "$WORK" "$EFFECTIVE_SEED" > "$OUTPUT_DIR/immutable-new-world-provision.txt"
fi
TRACE_ARGS=()
if [[ "$PRODUCTION_IMMUTABLE" == true ]];then TRACE_ARGS+=(-Dpnx.terra.captureGenerationIdentity=true -Dpnxterra.testOnly.verifyImmutableBaseNative=true);fi
if [[ "$DERIVED_BATCH_FIXTURE" == true ]]; then TRACE_ARGS+=(-Dpnxterra.testOnly.levelDbDerivedFixture=true); fi
if [[ "${PNX_TERRA_TRACE_ANCHOR_REQUESTS:-false}" == "true" ]]; then
  TRACE_ARGS+=(-Dpnx.terra.traceAnchorRequests=true)
fi
if [[ "${PNX_TERRA_TRACE_GENERATION_DEMAND:-false}" == "true" ]]; then
  TRACE_ARGS+=(-Dpnx.terra.traceGenerationDemand=true)
fi
if [[ "${PNX_TERRA_TRACE_GENERATION_MANAGER:-false}" == "true" ]]; then
  TRACE_ARGS+=(-Dpnx.trace.generationManager=true)
fi
if [[ -n "${PNX_TERRA_SMOKE_TARGET_CHUNK_X:-}" || -n "${PNX_TERRA_SMOKE_TARGET_CHUNK_Z:-}" ]]; then
  [[ "${PNX_TERRA_SMOKE_TARGET_CHUNK_X:-}" =~ ^-?[0-9]+$ \
      && "${PNX_TERRA_SMOKE_TARGET_CHUNK_Z:-}" =~ ^-?[0-9]+$ ]] || {
    echo "PNX_TERRA_SMOKE_TARGET_CHUNK_X and _Z must both be integer chunk coordinates" >&2
    exit 2
  }
  TRACE_ARGS+=(
    "-Dpnx.terra.smoke.target-chunk-x=${PNX_TERRA_SMOKE_TARGET_CHUNK_X}"
    "-Dpnx.terra.smoke.target-chunk-z=${PNX_TERRA_SMOKE_TARGET_CHUNK_Z}"
  )
fi
if [[ "${PNX_TERRA_PROFILE_SMOKE:-false}" == true ]]; then
  profile_agent="$OUTPUT_DIR/profile-agent"; mkdir -p "$profile_agent/classes"
  javac --release 21 -proc:none -d "$profile_agent/classes" "$ROOT/validation/RuntimeProfileSnapshotAgent.java"
  printf 'Premain-Class: RuntimeProfileSnapshotAgent\n\n' > "$profile_agent/MANIFEST.MF"
  jar cfm "$profile_agent/agent.jar" "$profile_agent/MANIFEST.MF" -C "$profile_agent/classes" .
  TRACE_ARGS+=(-XX:NativeMemoryTracking=summary "-Xlog:gc*,safepoint:file=$OUTPUT_DIR/gc.log:uptime,level,tags:filecount=3,filesize=8m"
    "-XX:StartFlightRecording=settings=default,maxsize=64m,dumponexit=false,jdk.FileForce#threshold=1ms"
    "-javaagent:$profile_agent/agent.jar=$OUTPUT_DIR")
fi
phase() {
  SMOKE_PHASE="$1"
  printf 'phase=%s\nseed=%s\nutc=%s\n' "$SMOKE_PHASE" "$EFFECTIVE_SEED" "$(date -u +%FT%TZ)" \
    > "$OUTPUT_DIR/runner-status.txt"
  printf '[PNX-Terra smoke] PHASE %s seed=%s utc=%s\n' \
    "$1" "$EFFECTIVE_SEED" "$(date -u +%FT%TZ)" | tee -a "$OUTPUT_DIR/server.log"
}
phase server_start
(
  cd "$WORK"
  exec >> "$OUTPUT_DIR/server.log" 2>&1
  exec java "${TRACE_ARGS[@]}" "${STABLE_TERRAIN_ARGS[@]}" -Xms512m -Xmx2560m -XX:+UseG1GC "-XX:ActiveProcessorCount=$ACTIVE_PROCESSORS" -Djava.awt.headless=true \
    -Dpnx.terra.smoke.generate-neighbors=true \
    -jar "$SERVER_JAR" < "$CONSOLE_PIPE" 3>&-
) &
PID=$!
record_event started
printf '%s\n' "$PID" > "$OUTPUT_DIR/server.pid"

deadline=$((SECONDS + 300))
terra_addons_logged=false
config_pack_logged=false
generator_attached_logged=false
generation_logged=false
while (( SECONDS < deadline )); do
  if [[ "$terra_addons_logged" == false ]] \
      && grep -Fq 'Terra addons successfully loaded.' "$OUTPUT_DIR/server.log"; then
    phase terra_addons_loaded
    terra_addons_logged=true
  fi
  if [[ "$config_pack_logged" == false ]] \
      && grep -Fq '[PNX-Terra] ConfigPack ready: id=overworld' "$OUTPUT_DIR/server.log"; then
    phase config_pack_registered
    config_pack_logged=true
  fi
  if [[ "$generator_attached_logged" == false ]] \
      && grep -Fq '[PNX-Terra] TerraGenerator successfully attached to world!' "$OUTPUT_DIR/server.log"; then
    phase terra_generator_attached
    generator_attached_logged=true
  fi
  if [[ "$generation_logged" == false ]] \
      && grep -Fq '[PNX-Terra] Terra features populated chunk count=5' "$OUTPUT_DIR/server.log"; then
    phase terra_chunk_generation_observed
    generation_logged=true
  fi
  if grep -Fq 'Cannot open durable Terra cross-chunk journal' "$OUTPUT_DIR/server.log"; then
    echo "Durable journal could not open during terrain generation" >&2
    exit 1
  fi
  if grep -Fq "[PNX-Terra] Terra features populated chunk count=5" "$OUTPUT_DIR/server.log" \
      && grep -Fq "[PNX-Terra] ConfigPack ready: id=overworld" "$OUTPUT_DIR/server.log" \
      && grep -Fq "[PNX-Terra] TerraGenerator successfully attached to world!" "$OUTPUT_DIR/server.log" \
      && grep -Eq '\[PNX-Terra\] Terra feature stages completed count=[1-9][0-9]*' "$OUTPUT_DIR/server.log"; then
    break
  fi
  if ! kill -0 "$PID" 2>/dev/null; then
    server_exit_status=0
    wait "$PID" || server_exit_status=$?
    printf '%s\n' "$server_exit_status" > "$OUTPUT_DIR/server.exit"
    record_event "early_child_exit_$server_exit_status"
    PID=""
    echo "PNX server exited before Terra smoke acceptance (exit ${server_exit_status})" >&2
    tail -n 250 "$OUTPUT_DIR/server.log" >&2 || true
    exit 1
  fi
  sleep 2
done
if ! grep -Fq "[PNX-Terra] ConfigPack ready: id=overworld" "$OUTPUT_DIR/server.log" \
    || ! grep -Fq "[PNX-Terra] TerraGenerator successfully attached to world!" "$OUTPUT_DIR/server.log" \
    || ! grep -Eq '\[PNX-Terra\] Terra feature stages completed count=[1-9][0-9]*' "$OUTPUT_DIR/server.log"; then
  echo "Timed out waiting for ConfigPack registration and Terra generation startup" >&2
  tail -n 250 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
fi
phase terra_configpack_attached

# Confirm the runtime loaded the rebalance values into Terra's actual biome
# provider. The 16x16 deterministic sample contains 256 points over a
# 32,768 x 32,768 block grid and excludes the small spawn-island bias. The
# accepted 55-80% interval rejects the former ocean-dominated result while
# avoiding a claim that biome sampling validates generated surface columns.
sample_deadline=$((SECONDS + 60))
continental_line=""
while [[ -z "$continental_line" ]] && (( SECONDS < sample_deadline )); do
  continental_line="$(grep -F "[PNX-Terra] Continental biome sample " "$OUTPUT_DIR/server.log" | head -n 1 || true)"
  if [[ -z "$continental_line" ]]; then sleep 2; fi
done
[[ -n "$continental_line" ]] || {
  echo "Terra did not emit the deterministic continental biome sample" >&2
  tail -n 250 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
}
continental_land_percent="$(sed -n 's/.*landPercent=\([0-9.]*\).*/\1/p' <<<"$continental_line")"
[[ -n "$continental_land_percent" ]] || {
  echo "Could not parse continental land percentage from: $continental_line" >&2
  exit 1
}
fantasy_biome_count="$(sed -n 's/.*fantasyBiomes=\([0-9]*\).*/\1/p' <<<"$continental_line")"
[[ -n "$fantasy_biome_count" ]] || {
  echo "Could not parse fantasy biome sample count from: $continental_line" >&2
  exit 1
}
(( fantasy_biome_count > 0 )) || {
  echo "Fantasy biomes were not selected anywhere in the deterministic biome-provider sample" >&2
  echo "$continental_line" >&2
  exit 1
}
awk -v land="$continental_land_percent" 'BEGIN { if (land + 0 < 55.0 || land + 0 > 80.0) exit 1 }' || {
  echo "Continental biome sample is still ocean-dominated: land=${continental_land_percent}%" >&2
  echo "$continental_line" >&2
  exit 1
}

# Independently inspect real block columns from the generated spawn-neighborhood
# chunks. This local sample is diagnostic only and is not treated as a world-scale
# land/ocean percentage because spawn protection/island logic can bias it.
terrain_line="$(grep -F "[PNX-Terra] Generated terrain column sample " "$OUTPUT_DIR/server.log" | head -n 1 || true)"
[[ -n "$terrain_line" ]] || {
  echo "Terra did not emit the generated terrain-column sample" >&2
  tail -n 250 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
}
terrain_sample_chunks="$(sed -n 's/.*chunks=\([0-9]*\).*/\1/p' <<<"$terrain_line")"
terrain_column_count="$(sed -n 's/.*columns=\([0-9]*\).*/\1/p' <<<"$terrain_line")"
terrain_land_count="$(sed -n 's/.*land=\([0-9]*\).*/\1/p' <<<"$terrain_line")"
terrain_ocean_count="$(sed -n 's/.*ocean=\([0-9]*\).*/\1/p' <<<"$terrain_line")"
terrain_land_percent="$(sed -n 's/.*landPercent=\([0-9.]*\).*/\1/p' <<<"$terrain_line")"
[[ -n "$terrain_sample_chunks" && -n "$terrain_column_count" && -n "$terrain_land_count" \
   && -n "$terrain_ocean_count" && -n "$terrain_land_percent" ]] || {
  echo "Could not parse generated terrain-column sample: $terrain_line" >&2
  exit 1
}
(( terrain_sample_chunks >= 5 && terrain_column_count >= 1280 )) || {
  echo "Generated terrain-column sample is incomplete: $terrain_line" >&2
  exit 1
}
awk -v columns="$terrain_column_count" -v land="$terrain_land_count" \
    -v ocean="$terrain_ocean_count" -v percent="$terrain_land_percent" 'BEGIN {
  if (columns <= 0 || land < 0 || ocean < 0 || land + ocean != columns) exit 1
  calculated = 100.0 * land / columns
  if (percent < calculated - 0.02 || percent > calculated + 0.02) exit 1
}' || {
  echo "Generated terrain-column counts or land percentage are inconsistent: $terrain_line" >&2
  exit 1
}
phase biome_and_generated_terrain_sampled

# Population is not the end of the generation transaction: cross-chunk WAL
# projections must be applied and the target chunk durably persisted afterwards.
phase cross_chunk_target_persistence
# Keep the acceptance deadline independent of the current dependency envelope.
persist_start=$SECONDS
persist_deadline=$((persist_start + 420))
observation_deadline=$((persist_deadline + OBSERVE_AFTER_DEADLINE))
missed_persistence_deadline=false
persisted_targets=0
while (( SECONDS < observation_deadline )); do
  # Incidental spawn chunks and repeated log lines cannot satisfy the five requested positions.
  persisted_targets="$(awk '
    /\[PNX-Terra\] Runtime smoke requesting target neighborhood center=\(/ {
      sub(/^.*center=\(/, ""); split($0, c, ", "); cx=c[1]+0; cz=c[2]+0; haveCenter=1
    }
    /\[PNX-Terra\] Cross-chunk target persisted chunk=ChunkPos\[x=-?[0-9]+, z=-?[0-9]+\]/ {
      sub(/^.*ChunkPos\[x=/, ""); split($0, c, ", z="); seen[c[1]+0, c[2]+0]=1
    }
    END {
      if (!haveCenter) { print 0; exit }
      print seen[cx,cz]+seen[cx-1,cz]+seen[cx+1,cz]+seen[cx,cz-1]+seen[cx,cz+1]
    }' "$OUTPUT_DIR/server.log")"
  if grep -Eq 'Journal FileStore committed J quota denied|Journal FileStore physical disk reservation denied' "$OUTPUT_DIR/server.log"; then
    echo "Journal disk admission refused; stopping disposable smoke rather than flooding disk with retries" >&2
    exit 1
  fi
  if grep -Eq 'Failed to generate structure at|Failed to place block at location' "$OUTPUT_DIR/server.log"; then
    echo "Terra reported a structure generation failure before target persistence" >&2
    exit 1
  fi
  if (( SECONDS >= persist_deadline )) && [[ "$missed_persistence_deadline" == false ]]; then
    # Poll granularity is conservative: never call a first post-deadline observation a timely PASS.
    missed_persistence_deadline=true
    printf 'strict_deadline=FAIL\ndeadline_seconds=420\nfirst_observed_targets_after_deadline=%d\n' \
      "$persisted_targets" > "$OUTPUT_DIR/persistence-deadline.txt"
  fi
  if (( persisted_targets >= 5 )); then break; fi
  if ! kill -0 "$PID" 2>/dev/null; then
    echo "PNX server exited before five cross-chunk targets were durably persisted" >&2
    tail -n 300 "$OUTPUT_DIR/server.log" >&2 || true
    exit 1
  fi
  sleep 2
done
if (( persisted_targets < 5 )); then
  if [[ ! -s "$OUTPUT_DIR/persistence-deadline.txt" ]]; then
    printf 'strict_deadline=FAIL\ndeadline_seconds=420\nlast_observed_targets=%d\n' \
      "$persisted_targets" > "$OUTPUT_DIR/persistence-deadline.txt"
  fi
  echo "Timed out waiting for five durably persisted cross-chunk targets; observed $persisted_targets" >&2
  tail -n 300 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
fi
phase five_cross_chunk_targets_persisted
# Hold the already-received disposable server briefly for native physics
# observations. The strict 420s receipt decision has already been made;
# the independent physical comparison below remains strict and unchanged.
if (( POST_RECEIPT_SETTLE > 0 )); then
  phase native_post_receipt_settling_observation
  for (( elapsed_settle=0; elapsed_settle<POST_RECEIPT_SETTLE; elapsed_settle++ )); do
    kill -0 "$PID" 2>/dev/null || { echo "Server stopped during native settling observation" >&2;exit 1; }
    sleep 1
  done
  phase native_post_receipt_observation_complete
fi

if grep -Fq "Can't find block mapping for" "$OUTPUT_DIR/server.log"; then
  echo "Terra schematic palette contains block states that PNX cannot map; AIR substitution is not accepted" >&2
  grep -Fn "Can't find block mapping for" "$OUTPUT_DIR/server.log" | tail -n 80 >&2 || true
  tail -n 250 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
fi
if grep -Eqi 'Failed to load script|TerraScript.*(ERROR|failed)|Could not load.*ConfigPack|Can.t find terra config pack' "$OUTPUT_DIR/server.log"; then
  echo "Terra ConfigPack or TerraScript structure loading failed" >&2
  grep -Ein 'Failed to load script|TerraScript.*(ERROR|failed)|Could not load.*ConfigPack|Can.t find terra config pack' "$OUTPUT_DIR/server.log" | tail -n 80 >&2 || true
  tail -n 250 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
fi
grep -Fq "[PNX-Terra] ConfigPack ready: id=overworld" "$OUTPUT_DIR/server.log" || {
  echo "Migrated R4 ConfigPack OVERWORLD did not load" >&2
  tail -n 300 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
}
grep -Fq "[PNX-Terra] TerraGenerator successfully attached to world!" "$OUTPUT_DIR/server.log" || {
  echo "TerraGenerator did not attach to the default overworld" >&2
  tail -n 300 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
}
grep -Fq "[PNX-Terra] Terra features populated chunk count=5" "$OUTPUT_DIR/server.log" || {
  echo "Timed out waiting for five successfully populated Terra chunks" >&2
  tail -n 300 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
}
grep -Eq '\[PNX-Terra\] Terra feature stages completed count=[1-9][0-9]*' "$OUTPUT_DIR/server.log" || {
  echo "Terra ConfigPack feature stages did not complete successfully" >&2
  tail -n 300 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
}
if grep -Eq '\[PNX-Terra\].*(ERROR|failed)|Terra population failed|Could not durably finalize Terra|Failed to generate structure at|Failed to place block at location' "$OUTPUT_DIR/server.log"; then
  echo "PNX-Terra runtime error detected" >&2
  tail -n 300 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
fi

generation_diagnostic_count="$( (grep -F "[PNX-Terra] Generation diagnostic " "$OUTPUT_DIR/server.log" || true) | wc -l | tr -d ' ')"
if grep -Fq "placement skipped (fail-closed)" "$OUTPUT_DIR/server.log"     || grep -Fq "Structure has no usable identifier" "$OUTPUT_DIR/server.log"; then
  echo "A Terra feature root was rejected because its bounds profile or structure ID is missing" >&2
  grep -En "placement skipped \(fail-closed\)|Structure has no usable identifier" "$OUTPUT_DIR/server.log" | tail -n 80 >&2 || true
  exit 1
fi

phase graceful_server_shutdown
dump_profile
record_event stop
printf 'stop\n' >&3
for _ in {1..60}; do
  kill -0 "$PID" 2>/dev/null || break
  sleep 1
done
if kill -0 "$PID" 2>/dev/null; then
  echo "Server failed to stop cleanly within 60 seconds" >&2
  exit 1
fi
server_exit_status=0
wait "$PID" || server_exit_status=$?
PID=""
printf '%s\n' "$server_exit_status" > "$OUTPUT_DIR/server.exit"
if (( server_exit_status != 0 )); then
  echo "PNX did not exit cleanly after runtime acceptance (exit $server_exit_status)" >&2
  tail -n 300 "$OUTPUT_DIR/server.log" >&2 || true
  exit 1
fi
if grep -Eqi 'Exception while unloading/saving level|Level close aborted|Timed out draining target finalizations|Could not durably finalize Terra|WAL close failed|Failed to generate structure at|Failed to place block at location' "$OUTPUT_DIR/server.log"; then
  echo "PNX exited with code 0 but reported a world persistence or lifecycle shutdown failure" >&2
  grep -Ein 'Exception while unloading/saving level|Level close aborted|Timed out draining target finalizations|Could not durably finalize Terra|WAL close failed|Failed to generate structure at|Failed to place block at location' "$OUTPUT_DIR/server.log" | tail -n 80 >&2 || true
  exit 1
fi
phase server_stopped_cleanly
# Only the post-close snapshot is exact. Never count sampled INFO messages as commits.
structure_placement_count="$(sed -n 's/.*\[PNX-Terra\] Structure placement total count=\([0-9][0-9]*\).*/\1/p' "$OUTPUT_DIR/server.log" | tail -1)"
if [[ -z "$structure_placement_count" ]]; then
  if grep -Fq '[PNX-Terra] Structure placement progress count=' "$OUTPUT_DIR/server.log"; then
    echo "Missing final placement count after shutdown" >&2
    exit 1
  fi
  # Compatibility with older adapters which logged every placement.
  structure_placement_count="$(grep -Fc '[PNX-Terra] Structure placement committed ' "$OUTPUT_DIR/server.log" || true)"
fi

# For the operator's exact pack, log lines alone are not positivity evidence. The child
# is stopped. The Java verifier inspects a read-only WAL and a separate temporary LevelDB
# copy; never open the original DB with iq80. A nonzero/absent result aborts acceptance.
offline_target_storage_verified=false
if [[ "$EXACT_R16" == true ]]; then
  phase independent_stopped_storage_verification
  mapfile -t world_keys < <(sed -n 's/.*Placement journal recovered world=\([^ ]*\) walBytes=.*/\1/p' "$OUTPUT_DIR/server.log" | sort -u)
  mapfile -t reaches < <(sed -n 's/.*ConfigPack ready: id=overworld generationStages=[0-9][0-9]* dependencyReach=\([0-9][0-9]*\).*/\1/p' "$OUTPUT_DIR/server.log" | sort -u)
  if [[ "$R16_INPUT_PROFILE" == private-wide-147 || "$R16_INPUT_PROFILE" == routed-art ]]; then
    [[ ${#reaches[@]} == 1 && "${reaches[0]}" == 256 ]] || { echo "Private rich candidate must not inherit a narrow source certificate" >&2; exit 1; }
  elif [[ "$R16_INPUT_PROFILE" == private-hospice-* ]]; then
    [[ ${#reaches[@]} == 1 && "${reaches[0]}" == "${R16_INPUT_PROFILE##*-}" ]] || { echo "Wrong rich/flat runtime physical source reach" >&2;exit 1; }
  fi
  mapfile -t centers < <(sed -nE 's/.*Runtime smoke requesting target neighborhood center=\((-?[0-9]+), (-?[0-9]+)\).*/\1 \2/p' "$OUTPUT_DIR/server.log" | sort -u)
  wals=("$WORK"/plugins/PNX-Terra/journal/*.wal)
  [[ ${#world_keys[@]} == 1 && ${#reaches[@]} == 1 && ${#centers[@]} == 1 && ${#wals[@]} == 1 && -s "${wals[0]}" ]] || {
    echo 'Missing/ambiguous stopped WAL, target center, world key or dependency reach' >&2; exit 1;
  }
  read -r target_x target_z <<<"${centers[0]}"
  offline_dir="$OUTPUT_DIR/offline-verify"; mkdir -p "$offline_dir"
  javac -proc:none -J-XX:ActiveProcessorCount=1 -d "$offline_dir" -cp "$SERVER_JAR:$ADAPTER_JAR" "$ROOT/validation/VerifySmokePersistence.java"
  java -Xmx1800m -XX:ActiveProcessorCount=1 "-Djava.io.tmpdir=$offline_dir" -Dpnx.verify.physicalBlocks=true -Dpnx.verify.verbosePhysicalFailures=true -Dpnx.verify.legacyWithoutProjection=false \
    -cp "$offline_dir:$SERVER_JAR:$ADAPTER_JAR" org.powernukkitx.terra.crosschunk.journal.VerifySmokePersistence \
    "${wals[0]}" "${world_keys[0]}" "$target_x" "$target_z" "${reaches[0]}" "$WORK/worlds/world/db" > "$OUTPUT_DIR/offline-persistence.txt"
  grep -Fxq 'PASS 5/5 complete LevelDB targets and matching WAL projection acknowledgements' "$OUTPUT_DIR/offline-persistence.txt" || {
    echo "Missing proof of offline target storage" >&2; exit 1;
  }
  test "$(grep -cE '^Physical WAL/LevelDB .* differences=0$' "$OUTPUT_DIR/offline-persistence.txt")" -eq 5 || { echo "Missing proof of actual five target block projections" >&2; exit 1; }
  offline_target_storage_verified=true
fi

runtime_verdict=PASS
runtime_scope="isolated-functional-smoke"
# A local functional test may use this explicit test-only admission mode.
# Neither a heap-only run nor simply having cgroups authenticates a Nexuz deployment.
case "${JDK_JAVA_OPTIONS:-} ${JAVA_TOOL_OPTIONS:-} ${_JAVA_OPTIONS:-}" in
  *-Dpnxterra.testOnly.exactR16WriteReach=true*)
    runtime_scope="test-only-exact-write-envelope-diagnostic"; runtime_verdict=FUNCTIONAL_ONLY_PASS ;;
  *-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true*)
    runtime_scope="heap-only-functional-diagnostic"; runtime_verdict=FUNCTIONAL_ONLY_PASS ;;
esac
if [[ "$R16_INPUT_PROFILE" == private-wide-147 ]]; then
  runtime_scope="private-wide-147-functional-diagnostic"; runtime_verdict=FUNCTIONAL_ONLY_PASS
fi
if [[ "$STABLE_TERRAIN" == true ]]; then
  runtime_scope="test-only-immutable-base-functional-diagnostic"; runtime_verdict=FUNCTIONAL_ONLY_PASS
  for coord in '0, 0' '-1, 0' '0, -1'; do
    grep -Fq "Fresh detached base matches native chunk=($coord) cellsAndLayers=196608" "$OUTPUT_DIR/server.log" || { echo "Missing real native-vs-detached equality proof for $coord" >&2;exit 1; }
  done
fi
if [[ "$R16_INPUT_PROFILE" == private-hospice-* ]]; then
  runtime_scope="$R16_INPUT_PROFILE-fresh-immutable-functional-diagnostic"; runtime_verdict=FUNCTIONAL_ONLY_PASS
fi
if [[ "$ART_IMMUTABLE_BASE" == true ]]; then runtime_scope="test-only-routed-art-immutable-base-full-reach"; runtime_verdict=FUNCTIONAL_ONLY_PASS; fi
if [[ "$BOUND_IMMUTABLE" == true ]]; then
  bound_open='BOUND_IMMUTABLE_RUNTIME_OPEN world='
  if [[ "$BOUND_FRESH_NATIVE" == true ]]; then bound_open='BOUND_IMMUTABLE_RESUME_RUNTIME_OPEN world='; fi
  grep -Fq "$bound_open" "$OUTPUT_DIR/server.log" || { echo "Missing exact native receipt-bound runtime open" >&2; exit 1; }
  runtime_scope="test-only-routed-art-receipt-bound-immutable-full-reach"; runtime_verdict=FUNCTIONAL_ONLY_PASS
fi
if [[ "$DERIVED_BATCH_FIXTURE" == true ]]; then runtime_scope="test-only-derived-batch-fixture"; runtime_verdict=FUNCTIONAL_ONLY_PASS; fi
if [[ "$GROUPED_ANCHOR" == true ]]; then runtime_scope="test-only-routed-art-immutable-group-full-reach"; runtime_verdict=FUNCTIONAL_ONLY_PASS; fi
if [[ "$GROUPED_NATIVE" == true ]]; then runtime_scope="test-only-routed-art-immutable-group-native-v5-full-reach"; runtime_verdict=FUNCTIONAL_ONLY_PASS; fi
if [[ "$NATIVE_DERIVED_ONLY" == true ]]; then runtime_scope="test-only-routed-art-ordinary-terrain-native-derived-v5-full-reach"; runtime_verdict=FUNCTIONAL_ONLY_PASS; fi
if [[ "$COMBINED_IMMUTABLE_DERIVED" == true ]]; then runtime_scope="test-only-routed-art-immutable-derived-full-reach"; runtime_verdict=FUNCTIONAL_ONLY_PASS; fi
if [[ "$BOUND_NATIVE_OPTIMIZED" == true ]]; then
  if [[ "$GROUPED_ANCHOR" == true ]]; then runtime_scope="test-only-receipt-bound-immutable-group-native-full-reach";
  else runtime_scope="test-only-receipt-bound-immutable-native-derived-only-full-reach"; fi
  runtime_verdict=FUNCTIONAL_ONLY_PASS
fi
if [[ "$BOUND_FRESH_NATIVE" == true ]]; then runtime_scope="test-only-exact-bound-native-fresh-ordinary-full-reach"; fi
if [[ "$PRODUCTION_IMMUTABLE" == true ]];then
  grep -Fq 'IMMUTABLE_BASE_V1_RUNTIME_OPEN world=' "$OUTPUT_DIR/server.log" || { echo "Missing exact new-world immutable policy runtime" >&2;exit 1; }
  for coord in '0, 0' '-1, 0' '0, -1'; do
    grep -Fq "Fresh detached base matches native chunk=($coord) cellsAndLayers=196608" "$OUTPUT_DIR/server.log" || { echo "Missing actual native-vs-detached equality proof for $coord" >&2;exit 1; }
  done
  runtime_scope="test-only-cloud-new-world-immutable-policy";runtime_verdict=FUNCTIONAL_ONLY_PASS
fi
if [[ "$missed_persistence_deadline" == true ]]; then runtime_verdict=DIAGNOSTIC_ONLY_MISSED_DEADLINE; fi
rss_hwm=null
if [[ -f "$OUTPUT_DIR/process-memory-before-stop.txt" ]]; then
  value=$(awk '$1=="VmHWM:" && $2~/^[0-9]+$/ && $3=="kB" {print $2;exit}' "$OUTPUT_DIR/process-memory-before-stop.txt")
  if [[ "$value" =~ ^[0-9]+$ ]];then rss_hwm=$value;fi
fi
cat > "$OUTPUT_DIR/runtime-smoke.json" <<EOF
{
  "result": "$runtime_verdict",
  "test_scope": "$runtime_scope",
  "input_profile": "$R16_INPUT_PROFILE",
  "target_host_verified": false,
  "process_rss_high_water_kib_at_pre_stop_sample": $rss_hwm,
  "persistence_deadline_seconds": 420,
  "test_only_post_receipt_settle_seconds": $POST_RECEIPT_SETTLE,
  "persistence_deadline_missed": $missed_persistence_deadline,
  "generator": "terra",
  "seed": $EFFECTIVE_SEED,
  "default_world_attached": true,
  "continental_biome_sample": {
    "land_percent": $continental_land_percent,
    "minimum_accepted_land_percent": 55.0,
    "fantasy_biome_sample_count": $fantasy_biome_count,
    "biome_provider_sample_passed": true,
    "terrain_column_blocks_validated": false,
    "scope_note": "biome-provider sampling only; actual generated blocks are reported separately below",
    "method": "256 biome-provider samples at Y=64 over a 32768x32768 block grid"
  },
  "generated_terrain_column_sample": {
    "chunks": $terrain_sample_chunks,
    "columns": $terrain_column_count,
    "land_columns": $terrain_land_count,
    "ocean_columns": $terrain_ocean_count,
    "land_percent": $terrain_land_percent,
    "terrain_column_blocks_sampled": true,
    "world_scale_representative": false,
    "method": "topmost non-air block in generated spawn-neighborhood chunks"
  },
  "successfully_populated_chunks_required": 5,
  "feature_stage_execution_observed": true,
  "generation_diagnostic_count": $generation_diagnostic_count,
  "generation_diagnostics_logged": $([[ "$generation_diagnostic_count" -gt 0 ]] && echo true || echo false),
  "placement_count_scope": "All committed non-empty placement transactions, including ores and flora; not distinct architectural structures",
  "committed_structure_placement_count": $structure_placement_count,
  "structure_placement_log_observed": $([[ "$structure_placement_count" -gt 0 ]] && echo true || echo false),
  "cross_chunk_targets_durably_persisted": $persisted_targets,
  "offline_wal_leveldb_checked": $offline_target_storage_verified,
  "actual_wal_winner_block_states_checked": $offline_target_storage_verified,
  "script_files_present_in_pack": $all_script_files,
  "script_load_errors_observed": false,
  "script_execution_scope": "runtime log contains no observed TerraScript load errors; successful parsing and execution of every script are not independently instrumented",
  "fantasy_feature_definitions_wired": $fantasy_feature_count,
  "fantasy_biome_definitions_wired": $fantasy_biome_definition_count,
  "surface_biome_definitions_wired": $surface_biome_count,
  "fantasy_structure_script_files_present": $structure_count,
  "runtime_scope": "Terra terrain and ConfigPack population pipeline executed; this smoke does not claim a rare structure was physically placed in the small spawn sample."
}
EOF
if [[ "$missed_persistence_deadline" == true ]]; then
  echo "PNX_TERRA_RUNTIME_SMOKE=FAIL: targets reached only during diagnostic observation" >&2
  exit 1
fi
if [[ "$WET_TERRAIN" == true ]]; then
  grep -F 'WET-TERRAIN PASS seed=20261227 chunk=-1012,-585 cellsAndLayers=196608' "$OUTPUT_DIR/server.log" >"$OUTPUT_DIR/wet-terrain-result.txt" || {
    echo 'Missing positive independently sampled native/detached ocean-terrain equality' >&2; exit 1; }
  if grep -Fq 'WET-TERRAIN FAILED' "$OUTPUT_DIR/server.log"; then echo 'Wet terrain probe failed' >&2; exit 1; fi
fi
echo "PNX_TERRA_RUNTIME_SMOKE=$runtime_verdict"
}
