#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
PNX=""
ADAPTER=""

args=("$@")
for ((i=0; i<${#args[@]}; i++)); do
  case "${args[$i]}" in
    --pnx=*) PNX="${args[$i]#--pnx=}" ;;
    --adapter=*) ADAPTER="${args[$i]#--adapter=}" ;;
    --pnx)
      (( i + 1 < ${#args[@]} )) || { echo "Missing value for --pnx" >&2; exit 2; }
      PNX="${args[$((i+1))]}"
      ;;
    --adapter)
      (( i + 1 < ${#args[@]} )) || { echo "Missing value for --adapter" >&2; exit 2; }
      ADAPTER="${args[$((i+1))]}"
      ;;
  esac
done

[[ -n "$PNX" ]] || { echo "Missing --pnx directory" >&2; exit 2; }
[[ -n "$ADAPTER" ]] || { echo "Missing --adapter directory" >&2; exit 2; }
[[ -d "$PNX/.git" ]] || { echo "PNX directory is not a git checkout: $PNX" >&2; exit 2; }
[[ -d "$ADAPTER/.git" ]] || { echo "Adapter directory is not a git checkout: $ADAPTER" >&2; exit 2; }

# Never build an adapter with the checked-in deny-all placeholder catalog.
# CI must first migrate the pinned ConfigPack, audit its full inventory and
# generate this catalog from the exact post-overlay TerraScript sources.
echo "[PNX-Terra] Stage 48 catalog preflight: start"
python3 - "$ROOT/source/org/powernukkitx/terra/crosschunk/bounds/OrigenBoundsCatalog.java" "$ROOT/tools" <<'PY'
from pathlib import Path
import re
import sys
sys.path.insert(0, sys.argv[2])
from verified_catalog_proof import verified_static_entry

path = Path(sys.argv[1])
if not path.is_file():
    raise SystemExit(f"Missing generated Origen bounds catalog: {path}")
source = path.read_text(encoding="utf-8")
pack = re.search(r'public static final String PACK_SOURCE = "([^"\n]+)";', source)
if pack is None:
    raise SystemExit("Generated Origen catalog has no source provenance")
if re.search(r"private static final Map<String, ScriptBoundsProfile> PROFILES = Map\.of\(\);", source):
    raise SystemExit("OrigenBoundsCatalog is the deny-all placeholder; generate it from the migrated ConfigPack before applying patches")
entries = re.findall(r'Map\.entry\("([^"]+)", profile\("\1",', source)
required = {
    "fantasy_ancient_city", "fantasy_ancient_sanctuary", "fantasy_castle_keep",
    "fantasy_crystal_cluster", "fantasy_floating_island", "fantasy_homestead",
    "fantasy_lake", "fantasy_ruined_watchtower", "fantasy_underground_crypt",
    "fantasy_underground_hall", "fantasy_underground_catacombs",
    "fantasy_coastal_beacon",
    "fantasy_grain_market",
    "fantasy_windmill",
    "fantasy_amphitheatre",
    "fantasy_snow_shelter",
    "fantasy_astral_gate",
    "fantasy_caravan_camp",
    "fantasy_aqueduct",
    "fantasy_sawmill",
    "fantasy_moon_pavilion",
    "fantasy_witch_hut",
    "fantasy_stone_circle",
    "fantasy_sun_tomb",
    "fantasy_burial_mound",
    "fantasy_forge",
    "fantasy_glasshouse",
    "fantasy_timber_stockade",
    "fantasy_smokehouse",
    "fantasy_hunting_lodge",
    "fantasy_hay_barn",
    "fantasy_beached_cutter",
    "fantasy_salt_pan",
    "fantasy_drowned_colonnade",
    "fantasy_wrecked_galley",
    "fantasy_tide_temple",
    "fantasy_whale_skeleton",
    "fantasy_pearl_vault",
    "fantasy_vent_foundry",
    "fantasy_abyssal_spire",
    "fantasy_submerged_lock",
    "fantasy_fossil_gallery",
    "fantasy_root_library",
    "fantasy_frost_throne",
    "fantasy_abandoned_mine",
    "fantasy_silk_prison",
    "fantasy_moss_cistern",
    "fantasy_magma_conduit",
    "fantasy_alpine_chapel",
    "fantasy_star_dome",
    "fantasy_quarry_crane",
    "fantasy_mountain_viaduct",
    "fantasy_bell_tower",
    "fantasy_termite_cathedral",
    "fantasy_raised_granary",
    "fantasy_orchid_cloister",
    "fantasy_camel_corral",
    "fantasy_sandstone_maze",
    "fantasy_falcon_roost",
    "fantasy_jousting_field",
    "fantasy_ice_dock",
    "fantasy_net_loft",
    "fantasy_basalt_furnace",
    "fantasy_stepped_ziggurat",
    "fantasy_river_weir",
    "fantasy_bamboo_dojo",
    "fantasy_hanging_garden",
    "fantasy_rain_court",
    "fantasy_potter_workshop",
    "fantasy_glacier_rift",
    "fantasy_caravan_sled",
    "fantasy_salt_blossom_field",
    "fantasy_canyon_station",
    "fantasy_sand_oracle",
    "fantasy_woodland_school",
    "fantasy_fur_trader",
    "fantasy_canopy_walk",
    "fantasy_spore_garden",
    "fantasy_gatehouse",
    "fantasy_bandit_den",
    "fantasy_sundial_plaza",
    "fantasy_olive_press",
    "fantasy_peat_cutting",
    "fantasy_apothecary_hall",
    "fantasy_rope_bridge",
    "fantasy_paper_mill",
    "fantasy_winter_arena",
    "fantasy_ranger_outpost",
    "fantasy_resin_distillery",
    "fantasy_archery_range",
    "fantasy_ancient_rib_vault",
    "fantasy_fishing_blind",
    "fantasy_cliff_signal",
    "fantasy_wind_harp",
    "fantasy_tar_extractor",
    "fantasy_avalanche_shelter",
    "fantasy_hunting_pit",
    "fantasy_dragon_roost",
    "fantasy_mirage_pool",
    "fantasy_toll_barrier",
    "fantasy_charcoal_depot",
    "fantasy_cliff_dwelling",
    "fantasy_fairy_ring",
    "fantasy_prism_engine",
    "fantasy_oath_hall",
    "fantasy_snow_labyrinth",
    "fantasy_tidal_trap",
    "fantasy_reed_weaver",
    "fantasy_mangrove_boardwalk",
    "fantasy_wreckers_cove",
    "fantasy_sea_organ",
    "fantasy_sunken_forum",
    "fantasy_anchor_graveyard",
    "fantasy_glacial_chimney",
    "fantasy_drowned_greenhouse",
    "fantasy_mosaic_bath",
    "fantasy_basalt_causeway",
    "fantasy_ice_fang_ring",
    "fantasy_pearl_stair",
    "fantasy_leviathan_cage",
    "fantasy_sunken_astrolabe",
    "fantasy_clam_bed",
    "fantasy_broken_drydock",
    "fantasy_frost_seal",
    "fantasy_echo_labyrinth",
    "fantasy_resin_workshop",
    "fantasy_crystal_choir",
    "fantasy_spore_terrace",
    "fantasy_abyss_checkpoint",
    "fantasy_spring_bathhouse",
    "fantasy_cacao_dryer",
    "fantasy_jaguar_court",
    "fantasy_polar_survey_camp",
    "fantasy_avalanche_fence",
    "fantasy_dark_citadel",
    "fantasy_hide_tannery",
    "fantasy_spore_bell",
    "fantasy_caravanserai",
    "fantasy_oil_cistern",
    "fantasy_tree_fort",
    "fantasy_sky_burial",
    "fantasy_rune_library",
    "fantasy_harvest_fair",
    "fantasy_ice_boathouse",
    "fantasy_cliff_kiln",
    "fantasy_pearl_diver_camp",
    "fantasy_tidal_clock",
    "fantasy_village", "fantasy_water_bridge",
}
missing = sorted(required - set(entries))
if missing:
    raise SystemExit("Generated Origen catalog is missing fantasy roots: " + ", ".join(missing))
for structure_id in sorted(required):
    entry = next((line for line in source.splitlines()
                  if f'Map.entry("{structure_id}", profile("{structure_id}",' in line), None)
    if not verified_static_entry(pack.group(1), structure_id, entry):
        raise SystemExit(f"{structure_id} lacks a recognized generated static proof; refusing to build")
if "UNVERIFIED_DENY_ALL; unknown structure id" not in source:
    raise SystemExit("Origen catalog is missing the required unknown-ID deny-all fallback")
if 'Map.entry("<unverified-deny-all>"' in source:
    raise SystemExit("Unknown-ID deny-all sentinel must not be admitted as a catalog root")
if len(entries) < 228:
    raise SystemExit(f"Generated Origen catalog unexpectedly small: {len(entries)} roots (expected all 228 pinned structure roots)")
print(f"[PNX-Terra] Generated Origen catalog preflight passed: {len(entries)} profiles")
PY

echo "[PNX-Terra] Applying Stages 1–47: start"
bash "$ROOT/apply-stages1-47.sh" "$@"
echo "[PNX-Terra] Applying Stages 1–47: complete"

git -C "$PNX" apply --check "$ROOT/patches/56-regional-surface.patch"
git -C "$PNX" apply "$ROOT/patches/56-regional-surface.patch"
# This contract belongs to the standalone scheduler; do not install it in a legacy Core.
for arg in "${args[@]}"; do
  [[ "$arg" == "--standalone-core" ]] || continue
  # Keep the replayed CI Core aligned with registered intermediate target semantics.
  git -C "$PNX" apply --check "$ROOT/patches/53f-stable-intermediate-demand.patch"
  git -C "$PNX" apply "$ROOT/patches/53f-stable-intermediate-demand.patch"
  install -D "$ROOT/source/org/powernukkitx/level/generator/PermanentGenerationException.java" \
    "$PNX/src/main/java/org/powernukkitx/level/generator/PermanentGenerationException.java"
  git -C "$PNX" apply --check "$ROOT/patches/64-core-permanent-generation-failure.patch"
  git -C "$PNX" apply "$ROOT/patches/64-core-permanent-generation-failure.patch"
  git -C "$PNX" apply --check "$ROOT/patches/68-core-fresh-world-creation-guard.patch"
  git -C "$PNX" apply "$ROOT/patches/68-core-fresh-world-creation-guard.patch"
  git -C "$PNX" apply --check "$ROOT/patches/69-core-durable-publication-fence.patch"
  git -C "$PNX" apply "$ROOT/patches/69-core-durable-publication-fence.patch"
  install -D "$ROOT/validation/DurableChunkPublicationTest.java" \
    "$PNX/src/test/java/org/powernukkitx/level/generator/DurableChunkPublicationTest.java"
  install -D "$ROOT/validation/FreshLevelDBCreationTest.java" \
    "$PNX/src/test/java/org/powernukkitx/level/format/leveldb/FreshLevelDBCreationTest.java"
  # These tests must execute on the replayed Core, not a separate source checkout.
  for test in BoundedGenerationDemandTest ReplayedBoundedGenerationTest PermanentGenerationFailureTest; do
    install -D "$ROOT/validation/$test.java" \
      "$PNX/src/test/java/org/powernukkitx/level/generator/$test.java"
  done
  break
done

# Register a Level.close() bridge so world unload and server shutdown drain
# world-scoped persistence owners before the Level provider is released.
echo "[PNX-Terra] Installing Stage 48 Core lifecycle and default-world integration"
install -D "$ROOT/source/org/powernukkitx/level/LevelLifecycleHooks.java" \
  "$PNX/src/main/java/org/powernukkitx/level/LevelLifecycleHooks.java"
python3 - "$PNX/src/main/java/org/powernukkitx/level/Level.java" <<'PY'
from pathlib import Path
import sys

path = Path(sys.argv[1])
source = path.read_text(encoding="utf-8")
# The runtime drains level-owned persistence only after the level has entered
# closing state and tick locks are held. Keep the provider open until it drains.
marker = "    public void close() {\n"
old = marker + "        LevelLifecycleHooks.fire(this);\n"
source = source.replace(old, marker, 1)
start = source.index(marker)
end = source.index("    private void remove() {", start)
body = source[start:end]
inside = "                    if (this.provider.get() != null) {"
outside = "        } else {\n            remove();"
if body.count("LevelLifecycleHooks.fire(this);") == 2:
    print("[PNX-Terra] Level lifecycle hook already installed at both stable close paths")
elif body.count(inside) == 1 and body.count(outside) == 1 and "LevelLifecycleHooks.fire(this);" not in body:
    body = body.replace(inside, "                    LevelLifecycleHooks.fire(this);\n" + inside, 1)
    body = body.replace(outside, "        } else {\n            LevelLifecycleHooks.fire(this);\n            remove();", 1)
    path.write_text(source[:start] + body + source[end:], encoding="utf-8")
    print("[PNX-Terra] Installed stable Level.close lifecycle hooks")
else:
    raise SystemExit("Unexpected Level.close() body; refusing unsafe lifecycle patch")
PY


# Stage71: explicit owned-normal-update tick hook. Install only on the
# standalone Core for which it has actual native boundary evidence. It is
# intentionally not called by current production Terra finalization.
for arg in "${args[@]}"; do
  [[ "$arg" == "--standalone-core" ]] || continue
  git -C "$PNX" apply --check "$ROOT/patches/71-core-owned-normal-updates.patch"
  git -C "$PNX" apply "$ROOT/patches/71-core-owned-normal-updates.patch"
  install -D "$ROOT/../src/main/java/org/powernukkitx/level/OwnedNormalUpdateBatch.java" \
    "$PNX/src/main/java/org/powernukkitx/level/OwnedNormalUpdateBatch.java"
  cmp "$ROOT/../src/main/java/org/powernukkitx/level/OwnedNormalUpdateBatch.java" \
    "$PNX/src/main/java/org/powernukkitx/level/OwnedNormalUpdateBatch.java"
  install -D "$ROOT/../src/test/java/org/powernukkitx/level/OwnedNormalUpdateBatchTest.java" \
    "$PNX/src/test/java/org/powernukkitx/level/OwnedNormalUpdateBatchTest.java"
  break
done
# Stage72: private atomic generation checkpoint and strict current actor NBT.
# No production Terra group caller; ordinary writes must not publish private chunks.
for arg in "${args[@]}"; do
  [[ "$arg" == "--standalone-core" ]] || continue
  git -C "$PNX" apply --check "$ROOT/patches/72-core-private-group-checkpoint.patch"
  git -C "$PNX" apply "$ROOT/patches/72-core-private-group-checkpoint.patch"
  git -C "$PNX" apply --check "$ROOT/patches/73-core-strict-terrain-checkpoint.patch"
  git -C "$PNX" apply "$ROOT/patches/73-core-strict-terrain-checkpoint.patch"
  git -C "$PNX" apply --check "$ROOT/patches/74-core-storage-lock-order.patch"
  git -C "$PNX" apply "$ROOT/patches/74-core-storage-lock-order.patch"
  git -C "$PNX" apply --check "$ROOT/patches/76-core-persistent-generation-hold.patch"
  git -C "$PNX" apply "$ROOT/patches/76-core-persistent-generation-hold.patch"
  git -C "$PNX" apply --check "$ROOT/patches/78-core-held-boolean-load.patch"
  git -C "$PNX" apply "$ROOT/patches/78-core-held-boolean-load.patch"
  git -C "$PNX" apply --check "$ROOT/patches/79-core-held-ordinary-updates.patch"
  git -C "$PNX" apply "$ROOT/patches/79-core-held-ordinary-updates.patch"
  git -C "$PNX" apply --check "$ROOT/patches/80-core-held-neighbor-scheduled-ticks.patch"
  git -C "$PNX" apply "$ROOT/patches/80-core-held-neighbor-scheduled-ticks.patch"
  git -C "$PNX" apply --check "$ROOT/patches/81-core-owned-synchronous-cascades.patch"
  git -C "$PNX" apply "$ROOT/patches/81-core-owned-synchronous-cascades.patch"
  git -C "$PNX" apply --check "$ROOT/patches/82-core-held-native-actor-ticks.patch"
  git -C "$PNX" apply "$ROOT/patches/82-core-held-native-actor-ticks.patch"
  git -C "$PNX" apply --check "$ROOT/patches/83-core-cold-held-readonly-preflight.patch"
  git -C "$PNX" apply "$ROOT/patches/83-core-cold-held-readonly-preflight.patch"
  git -C "$PNX" apply --check "$ROOT/patches/84-core-cold-owner-normal-queue-proof.patch"
  git -C "$PNX" apply "$ROOT/patches/84-core-cold-owner-normal-queue-proof.patch"
  git -C "$PNX" apply --check "$ROOT/patches/85-core-defer-private-biome-snow.patch"
  git -C "$PNX" apply "$ROOT/patches/85-core-defer-private-biome-snow.patch"
  git -C "$PNX" apply --check "$ROOT/patches/86-core-reserve-cold-owners.patch"
  git -C "$PNX" apply "$ROOT/patches/86-core-reserve-cold-owners.patch"
  git -C "$PNX" apply --check "$ROOT/patches/87-core-private-cold-runtime.patch"
  git -C "$PNX" apply "$ROOT/patches/87-core-private-cold-runtime.patch"
  git -C "$PNX" apply --check "$ROOT/patches/88-core-owned-actor-descendant-queue.patch"
  git -C "$PNX" apply "$ROOT/patches/88-core-owned-actor-descendant-queue.patch"
  git -C "$PNX" apply --check "$ROOT/patches/89-core-cold-atomic-settlement.patch"
  git -C "$PNX" apply "$ROOT/patches/89-core-cold-atomic-settlement.patch"
  git -C "$PNX" apply --check "$ROOT/patches/90-core-java25-event-executor-fallback.patch"
  git -C "$PNX" apply "$ROOT/patches/90-core-java25-event-executor-fallback.patch"
  git -C "$PNX" apply --check "$ROOT/patches/91-core-network-publication-fence.patch"
  git -C "$PNX" apply "$ROOT/patches/91-core-network-publication-fence.patch"
  git -C "$PNX" apply --check "$ROOT/patches/92-core-native-tick-persistence.patch"
  git -C "$PNX" apply "$ROOT/patches/92-core-native-tick-persistence.patch"
  git -C "$PNX" apply --check "$ROOT/patches/93-core-native-tick-placeholder-hydration.patch"
  git -C "$PNX" apply "$ROOT/patches/93-core-native-tick-placeholder-hydration.patch"
  git -C "$PNX" apply --check "$ROOT/patches/96-core-frozen-native-tick-retention.patch"
  git -C "$PNX" apply "$ROOT/patches/96-core-frozen-native-tick-retention.patch"
  git -C "$PNX" apply --check "$ROOT/patches/98-core-wal-held-settlement.patch"
  git -C "$PNX" apply "$ROOT/patches/98-core-wal-held-settlement.patch"
  git -C "$PNX" apply --check "$ROOT/patches/99-core-held-settled-recovery.patch"
  git -C "$PNX" apply "$ROOT/patches/99-core-held-settled-recovery.patch"
  git -C "$PNX" apply --check "$ROOT/patches/100-core-warm-native-checkpoint-pins.patch"
  git -C "$PNX" apply "$ROOT/patches/100-core-warm-native-checkpoint-pins.patch"
  git -C "$PNX" apply --check "$ROOT/patches/102-core-restricted-warm-effects.patch"
  git -C "$PNX" apply "$ROOT/patches/102-core-restricted-warm-effects.patch"
  git -C "$PNX" apply --check "$ROOT/patches/103-core-warm-native-readiness.patch"
  git -C "$PNX" apply "$ROOT/patches/103-core-warm-native-readiness.patch"
  git -C "$PNX" apply --check "$ROOT/patches/108-core-native-frontier-envelope.patch"
  git -C "$PNX" apply "$ROOT/patches/108-core-native-frontier-envelope.patch"
  git -C "$PNX" apply --check "$ROOT/patches/109-core-cold-native-envelope-reservation.patch"
  git -C "$PNX" apply "$ROOT/patches/109-core-cold-native-envelope-reservation.patch"
  git -C "$PNX" apply --check "$ROOT/patches/111-core-native-envelope-phase.patch"
  git -C "$PNX" apply "$ROOT/patches/111-core-native-envelope-phase.patch"
  git -C "$PNX" apply --check "$ROOT/patches/112-core-envelope-effect-role-inspection.patch"
  git -C "$PNX" apply "$ROOT/patches/112-core-envelope-effect-role-inspection.patch"
  git -C "$PNX" apply --check "$ROOT/patches/114-core-native-envelope-dispatch.patch"
  git -C "$PNX" apply "$ROOT/patches/114-core-native-envelope-dispatch.patch"
  git -C "$PNX" apply --check "$ROOT/patches/115-core-native-envelope-held-settled.patch"
  git -C "$PNX" apply "$ROOT/patches/115-core-native-envelope-held-settled.patch"
  git -C "$PNX" apply --check "$ROOT/patches/117-core-native-envelope-group-release.patch"
  git -C "$PNX" apply "$ROOT/patches/117-core-native-envelope-group-release.patch"
  git -C "$PNX" apply --check "$ROOT/patches/118-core-native-envelope-warm.patch"
  git -C "$PNX" apply "$ROOT/patches/118-core-native-envelope-warm.patch"
  git -C "$PNX" apply --check "$ROOT/patches/119b-core-native-liquid-capture.patch"
  git -C "$PNX" apply "$ROOT/patches/119b-core-native-liquid-capture.patch"
  git -C "$PNX" apply --check "$ROOT/patches/119c-core-native-liquid-queue-seal.patch"
  git -C "$PNX" apply "$ROOT/patches/119c-core-native-liquid-queue-seal.patch"
  git -C "$PNX" apply --check "$ROOT/patches/120a-core-stable-waterlogged-schedule.patch"
  git -C "$PNX" apply "$ROOT/patches/120a-core-stable-waterlogged-schedule.patch"
  git -C "$PNX" apply --check "$ROOT/patches/122a-core-warm-pin-diagnostics.patch"
  git -C "$PNX" apply "$ROOT/patches/122a-core-warm-pin-diagnostics.patch"
  git -C "$PNX" apply --check "$ROOT/patches/122b-core-resource-pack-order.patch"
  git -C "$PNX" apply "$ROOT/patches/122b-core-resource-pack-order.patch"
  git -C "$PNX" apply --check "$ROOT/patches/123-core-frozen-exterior-beehive.patch"
  git -C "$PNX" apply "$ROOT/patches/123-core-frozen-exterior-beehive.patch"
  git -C "$PNX" apply --check "$ROOT/patches/124-core-actual-mixed-capture.patch"
  git -C "$PNX" apply "$ROOT/patches/124-core-actual-mixed-capture.patch"
  git -C "$PNX" apply --check "$ROOT/patches/125-core-fatal-world-admission.patch"
  git -C "$PNX" apply "$ROOT/patches/125-core-fatal-world-admission.patch"
  git -C "$PNX" apply --check "$ROOT/patches/126-core-actual-mixed-callback-witness.patch"
  git -C "$PNX" apply "$ROOT/patches/126-core-actual-mixed-callback-witness.patch"
  git -C "$PNX" apply --check "$ROOT/patches/127-core-actual-mixed-seal.patch"
  git -C "$PNX" apply "$ROOT/patches/127-core-actual-mixed-seal.patch"
  git -C "$PNX" apply --check "$ROOT/patches/128-core-actual-mixed-seasonal-metadata.patch"
  git -C "$PNX" apply "$ROOT/patches/128-core-actual-mixed-seasonal-metadata.patch"
  git -C "$PNX" apply --check "$ROOT/patches/129-core-actual-absent-actor-deletion-proof.patch"
  git -C "$PNX" apply "$ROOT/patches/129-core-actual-absent-actor-deletion-proof.patch"
  git -C "$PNX" apply --check "$ROOT/patches/130-core-actual-durable-member-seal.patch"
  git -C "$PNX" apply "$ROOT/patches/130-core-actual-durable-member-seal.patch"
  git -C "$PNX" apply --check "$ROOT/patches/131-core-cold-frozen-exterior-beehive.patch"
  git -C "$PNX" apply "$ROOT/patches/131-core-cold-frozen-exterior-beehive.patch"
  git -C "$PNX" apply --check "$ROOT/patches/132-core-native-cold-release-initialized-witness.patch"
  git -C "$PNX" apply "$ROOT/patches/132-core-native-cold-release-initialized-witness.patch"
  git -C "$PNX" apply --check "$ROOT/patches/133-core-native-held-admission-recovery-hook.patch"
  git -C "$PNX" apply "$ROOT/patches/133-core-native-held-admission-recovery-hook.patch"
  # Stage164 actual native two-view fresh and cold strict PASS, bound immutable only.
  git -C "$PNX" apply --check "$ROOT/patches/optional-scoped-player-view-stages.patch"
  git -C "$PNX" apply "$ROOT/patches/optional-scoped-player-view-stages.patch"
  git -C "$PNX" apply --check "$ROOT/patches/optional-scoped-view-request-priority.patch"
  git -C "$PNX" apply "$ROOT/patches/optional-scoped-view-request-priority.patch"
  git -C "$PNX" apply --check "$ROOT/patches/165-core-controlled-generation-shutdown.patch"
  git -C "$PNX" apply "$ROOT/patches/165-core-controlled-generation-shutdown.patch"
  git -C "$PNX" apply --check "$ROOT/patches/169-core-legacy-view-boundary.patch"
  git -C "$PNX" apply "$ROOT/patches/169-core-legacy-view-boundary.patch"
  # Stage181: fence ordinary durable generation physics before storage COMPLETE.
  git -C "$PNX" apply --check "$ROOT/patches/181-core-ordinary-physics-publication-fence.patch"
  git -C "$PNX" apply "$ROOT/patches/181-core-ordinary-physics-publication-fence.patch"
  # Stage234: keep valid optional skin NBT absent on disconnect.
  git -C "$PNX" apply --check "$ROOT/patches/234-core-optional-skin-storage.patch"
  git -C "$PNX" apply "$ROOT/patches/234-core-optional-skin-storage.patch"
  # Stage257 exact tested native geometry reservation/cache and target-local trial persistence.
  git -C "$PNX" apply --check "$ROOT/patches/257-core-native-trial-target-durable.patch"
  git -C "$PNX" apply "$ROOT/patches/257-core-native-trial-target-durable.patch"
  # Stage264 actual custom Terra biome selection and target-local ancient city Beardifier recovery.
  git -C "$PNX" apply --check "$ROOT/patches/264-core-ancient-target-terra-biome.patch"
  git -C "$PNX" apply "$ROOT/patches/264-core-ancient-target-terra-biome.patch"
  # Stage274 exact native detached reservation mask with signed halo and weighted cache.
  git -C "$PNX" apply --check "$ROOT/patches/274-core-native-reservation-bitmask.patch"
  git -C "$PNX" apply "$ROOT/patches/274-core-native-reservation-bitmask.patch"
  # Stage277 actual remote native outpost signed-height safety; full target-local outpost deferred.
  git -C "$PNX" apply --check "$ROOT/patches/277-core-native-outpost-signed-height.patch"
  git -C "$PNX" apply "$ROOT/patches/277-core-native-outpost-signed-height.patch"
  # The batch is already installed from the current canonical source at Stage71.
  cmp "$ROOT/../src/main/java/org/powernukkitx/level/OwnedNormalUpdateBatch.java" \
    "$PNX/src/main/java/org/powernukkitx/level/OwnedNormalUpdateBatch.java"
  install -D "$ROOT/../src/main/java/org/powernukkitx/level/format/GenerationPublicationHold.java" \
    "$PNX/src/main/java/org/powernukkitx/level/format/GenerationPublicationHold.java"
  install -D "$ROOT/../src/main/java/org/powernukkitx/level/format/GenerationEnvelopePhaseReceipt.java" \
    "$PNX/src/main/java/org/powernukkitx/level/format/GenerationEnvelopePhaseReceipt.java"
  for file in LevelDBStorage LevelDBProvider LevelChunkMetaDataDictionary LevelDBChunkSerializer LevelDBLimboEntities; do
    cmp "$ROOT/../src/main/java/org/powernukkitx/level/format/leveldb/$file.java" \
      "$PNX/src/main/java/org/powernukkitx/level/format/leveldb/$file.java"
  done
  break
done
# Candidate-owned receipt contract; parity checks must see the actual staged
# matching source, rather than allowing a missing Java file as reviewed drift.
for type in InitialPhysicsTicket InitialPhysicsOwnerClosure InitialPhysicsGroupReceipt ColdPendingNativePreflight NativeFrozenTickCheckpoint WalBoundColdPendingPreflight WarmPreparedNativeCheckpoint NativeEnvelopeDurableMemberProof NativeEnvelopeDurableRecoveryProof NativeEnvelopeDurableStartupRecovery; do
  install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/physics/$type.java" \
    "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/physics/$type.java"
  cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/physics/$type.java" \
    "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/physics/$type.java"
done

install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/physics/NativeFrontierCheckpoint.java" "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/physics/NativeFrontierCheckpoint.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/physics/NativeFrontierCheckpoint.java" "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/physics/NativeFrontierCheckpoint.java"
install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/physics/InitialPhysicsNativeFrontierReceipt.java" "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/physics/InitialPhysicsNativeFrontierReceipt.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/physics/InitialPhysicsNativeFrontierReceipt.java" "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/physics/InitialPhysicsNativeFrontierReceipt.java"
install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/physics/ColdBoundaryWalEvidence.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/physics/ColdBoundaryWalEvidence.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/physics/ColdBoundaryWalEvidence.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/physics/ColdBoundaryWalEvidence.java"
install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/finalize/FixtureWarmGroupPublication.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/finalize/FixtureWarmGroupPublication.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/finalize/FixtureWarmGroupPublication.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/finalize/FixtureWarmGroupPublication.java"
# Stage 51 persistence lifecycle sources are the canonical adapter implementation.
for file in \
  "crosschunk/runtime/PnxGenerationJournalRuntime.java" \
  "crosschunk/runtime/PnxLevelExecutor.java" \
  "crosschunk/scheduler/CrossChunkDependencyScheduler.java" \
  "crosschunk/finalize/ChunkFinalizationCoordinator.java" \
  "crosschunk/finalize/PnxCrossChunkFinalizer.java" \
  "crosschunk/finalize/RealTerraEnvelopeReadinessDiagnostic.java" \
  "crosschunk/lifecycle/PlacementScopeLifecycle.java" \
  "crosschunk/lifecycle/RuntimeCloseSequence.java"; do
  install -D "$ROOT/source/org/powernukkitx/terra/$file" \
    "$ADAPTER/src/main/java/org/powernukkitx/terra/$file"
done
for file in \
  "crosschunk/runtime/PnxGenerationJournalRuntime.java" \
  "crosschunk/runtime/PnxLevelExecutor.java" \
  "crosschunk/scheduler/CrossChunkDependencyScheduler.java" \
  "crosschunk/finalize/ChunkFinalizationCoordinator.java" \
  "crosschunk/finalize/PnxCrossChunkFinalizer.java" \
  "crosschunk/finalize/RealTerraEnvelopeReadinessDiagnostic.java" \
  "crosschunk/lifecycle/PlacementScopeLifecycle.java" \
  "crosschunk/lifecycle/RuntimeCloseSequence.java"; do
  cmp "$ROOT/source/org/powernukkitx/terra/$file" \
    "$ADAPTER/src/main/java/org/powernukkitx/terra/$file"
done

# Install canonical bounded-retention WAL, checkpoint bounds and placement fan-out guard.
install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/pnx/PnxStructureLoot.java" "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/pnx/PnxStructureLoot.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/pnx/PnxStructureLoot.java" "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/pnx/PnxStructureLoot.java"
install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/pnx/PnxBlockEntityNbtCodec.java" "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/pnx/PnxBlockEntityNbtCodec.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/pnx/PnxBlockEntityNbtCodec.java" "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/pnx/PnxBlockEntityNbtCodec.java"
install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/DeterministicStructureLoot.java" "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/DeterministicStructureLoot.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/DeterministicStructureLoot.java" "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/DeterministicStructureLoot.java"
install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java"
install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/PlacementRecord.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/PlacementRecord.java"
install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/JournalCheckpoint.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/JournalCheckpoint.java"
# Stage 51 adds these disk-backed journal implementations. They are canonical
# candidate sources and must be overlaid alongside PlacementJournal; otherwise
# the pinned adapter compiles references to classes that are absent upstream.
for journal_class in DiagnosticAnchorPlacementBuffer.java JournalDiskBudget.java JournalMaintenanceGate.java JournalCommittedDiskUsage.java JournalFileSystem.java JournalHeapBudget.java JournalShardGate.java JournalEventSpool.java JournalShardedIndex.java JournalTargetIndex.java RecoveryTargetBatch.java JournalCapacityException.java JournalEventExternalCompactor.java PlacementProjection.java PlacementDigest.java; do
  install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/$journal_class" \
    "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/$journal_class"
done
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/JournalDiskBudget.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/JournalDiskBudget.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/JournalMaintenanceGate.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/JournalMaintenanceGate.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/JournalCommittedDiskUsage.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/JournalCommittedDiskUsage.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/JournalFileSystem.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/JournalFileSystem.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/JournalHeapBudget.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/JournalHeapBudget.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/PlacementProjection.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/PlacementProjection.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/PlacementDigest.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/PlacementDigest.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/JournalShardGate.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/JournalShardGate.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/JournalEventSpool.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/JournalEventSpool.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/JournalTargetIndex.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/JournalTargetIndex.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/RecoveryTargetBatch.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/RecoveryTargetBatch.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/JournalCapacityException.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/JournalCapacityException.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/JournalEventExternalCompactor.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/JournalEventExternalCompactor.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/PlacementRecord.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/PlacementRecord.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/journal/JournalCheckpoint.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/JournalCheckpoint.java"

# Identity, receipt and explicit new-world preparation are candidate-owned
# production sources. Stage exactly the reviewed bytes rather than weakening
# the adapter source parity audit.
for identity_class in GenerationInputFingerprint.java GenerationPolicyReceipt.java LoadedGenerationInputs.java PrepareNewImmutableWorld.java; do
  install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/identity/$identity_class" \
    "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/identity/$identity_class"
  cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/identity/$identity_class" \
    "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/identity/$identity_class"
done

# Stage 11's synthetic finalization test relies on FakeChunk and mutable LevelDBStorage
# hooks that do not exist in the pinned production PNX checkout. Do not add that fixture
# to the real adapter's Gradle test source set; runtime finalization is covered by smoke.
rm -f "$ADAPTER/src/test/java/org/powernukkitx/terra/crosschunk/pnx/Stage11FinalizationContractTest.java"

# These adapter-side copies predate the journal package/API refactor. The
# canonical Stage 17/19/25/27 tests remain in candidate/tests and are compiled
# by run-core-tests.sh against the project-owned implementation. Compiling the
# stale copies against the pinned adapter creates duplicate, incompatible APIs.
for test in \
  Stage17DependencySchedulerTest.java \
  Stage19RecoveryTest.java \
  Stage25IntentFinalizationTest.java \
  Stage27EntitySpawnFinalizationTest.java \
  Stage27EntitySpawnJournalTest.java; do
  rm -f "$ADAPTER/src/test/java/org/powernukkitx/terra/crosschunk/$test"
done

# The server creates its default overworld before users can run /world create.
# Select Terra for that one default overworld; leave Nether and End generators unchanged.
python3 - "$PNX/src/main/java/org/powernukkitx/Server.java" <<'PY'
from pathlib import Path
import sys

path = Path(sys.argv[1])
source = path.read_text(encoding="utf-8")
old = '''generatorConfig.put(0,
                    new LevelConfig.GeneratorConfig("normal", seed, false, LevelConfig.AntiXrayMode.LOW, true,
                        DimensionEnum.OVERWORLD.getDimensionData(), Collections.emptyMap()));'''
new = '''generatorConfig.put(0,
                    new LevelConfig.GeneratorConfig("terra", seed, false, LevelConfig.AntiXrayMode.LOW, true,
                        DimensionEnum.OVERWORLD.getDimensionData(), Collections.emptyMap()));'''
if new in source:
    print("[PNX-Terra] Default overworld generator already set to terra")
elif source.count(old) == 1:
    path.write_text(source.replace(old, new, 1), encoding="utf-8")
    print("[PNX-Terra] Patched default overworld generator: normal -> terra")
else:
    raise SystemExit("Expected exactly one default-world generator declaration; refusing unsafe PNX patch")
PY

install -D "$ROOT/source/org/powernukkitx/terra/TerraGenerator.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/TerraGenerator.java"

# Stage 48 used to keep the older season-only entrypoint, silently losing the
# post-close placement counter required by the actual runtime smoke harness.
install -D "$ROOT/source/org/powernukkitx/terra/TerraPlugin.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/TerraPlugin.java"
cmp "$ROOT/source/org/powernukkitx/terra/TerraPlugin.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/TerraPlugin.java"

# Candidate pure journal records contain the validated identity and coordinate gates.
# Compiling them only in the component suite did not update the actual shaded adapter.
for file in PlacementKey.java EntitySpawnIntent.java; do
  src="$ROOT/source/org/powernukkitx/terra/crosschunk/journal/$file"
  dst="$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/journal/$file"
  install -D "$src" "$dst"
  cmp "$src" "$dst"
done

# Use the project-owned PNXPlatform lifecycle/data-folder bridge, not the
# upstream ./terra fallback. ConfigRegistry.loadAll() reads
# Platform.getDataFolder()/packs, which must be the plugin's data directory.
install -D "$ROOT/source/org/powernukkitx/terra/PNXPlatform.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/PNXPlatform.java"
cmp "$ROOT/source/org/powernukkitx/terra/PNXPlatform.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/PNXPlatform.java"

# Apply deterministic per-player seasonal weather from Terra's actual biome
# provider. This avoids the global PNX weather cycle and stores no transient
# climate state in chunks, LevelDB or the placement journal.
for file in SeasonalClimateModel.java SeasonalClimateController.java; do
  install -D "$ROOT/source/org/powernukkitx/terra/$file" \
    "$ADAPTER/src/main/java/org/powernukkitx/terra/$file"
  cmp "$ROOT/source/org/powernukkitx/terra/$file" \
    "$ADAPTER/src/main/java/org/powernukkitx/terra/$file"
done
install -D "$ROOT/tests/org/powernukkitx/terra/SeasonalClimateModelTest.java" \
  "$ADAPTER/src/test/java/org/powernukkitx/terra/SeasonalClimateModelTest.java"
cmp "$ROOT/tests/org/powernukkitx/terra/SeasonalClimateModelTest.java" \
  "$ADAPTER/src/test/java/org/powernukkitx/terra/SeasonalClimateModelTest.java"
# Current TerraPlugin owns seasonal task setup and finally-safe journal drain. The
# legacy string rewriter injected a second cleanup *after* this source was verified.
cmp "$ROOT/source/org/powernukkitx/terra/TerraPlugin.java" "$ADAPTER/src/main/java/org/powernukkitx/terra/TerraPlugin.java"

install -D "$ROOT/source/resources/terra_default_config.yml" \
  "$ADAPTER/src/main/resources/terra_default_config.yml"
cmp "$ROOT/source/resources/terra_default_config.yml" \
  "$ADAPTER/src/main/resources/terra_default_config.yml"
install -D "$ROOT/source/resources/resources.yml" \
  "$ADAPTER/src/main/resources/resources.yml"
cmp "$ROOT/source/resources/resources.yml" \
  "$ADAPTER/src/main/resources/resources.yml"

install -D "$ROOT/source/org/powernukkitx/terra/handles/PNXWorldHandle.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/handles/PNXWorldHandle.java"
install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/state/SpongeBlockStateSanitizer.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/state/SpongeBlockStateSanitizer.java"
install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/state/SpongeSnbtParser.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/state/SpongeSnbtParser.java"
cmp "$ROOT/source/org/powernukkitx/terra/TerraGenerator.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/TerraGenerator.java"
cmp "$ROOT/source/org/powernukkitx/terra/handles/PNXWorldHandle.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/handles/PNXWorldHandle.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/state/SpongeBlockStateSanitizer.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/state/SpongeBlockStateSanitizer.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/state/SpongeSnbtParser.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/state/SpongeSnbtParser.java"

install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/state/BlockStatePropertyBridge.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/state/BlockStatePropertyBridge.java"
install -D "$ROOT/source/org/powernukkitx/terra/delegate/PNXBlockStateDelegate.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/delegate/PNXBlockStateDelegate.java"
install -D "$ROOT/source/org/powernukkitx/terra/delegate/PNXBlockEntityState.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/delegate/PNXBlockEntityState.java"
install -D "$ROOT/source/org/powernukkitx/terra/delegate/PNXProtoChunk.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/delegate/PNXProtoChunk.java"
install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/state/CanonicalBlockState.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/state/CanonicalBlockState.java"
install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/water/WaterLayerPolicy.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/water/WaterLayerPolicy.java"
install -D "$ROOT/source/org/powernukkitx/terra/delegate/PNXServerWorld.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/delegate/PNXServerWorld.java"
install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/bounds/OrigenBoundsCatalog.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/bounds/OrigenBoundsCatalog.java"
install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/bounds/PinnedPackReach.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/bounds/PinnedPackReach.java"
install -D "$ROOT/source/org/powernukkitx/terra/crosschunk/validation/BoundsCatalogValidator.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/validation/BoundsCatalogValidator.java"

cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/state/BlockStatePropertyBridge.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/state/BlockStatePropertyBridge.java"
cmp "$ROOT/source/org/powernukkitx/terra/delegate/PNXBlockStateDelegate.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/delegate/PNXBlockStateDelegate.java"
cmp "$ROOT/source/org/powernukkitx/terra/delegate/PNXBlockEntityState.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/delegate/PNXBlockEntityState.java"
cmp "$ROOT/source/org/powernukkitx/terra/delegate/PNXProtoChunk.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/delegate/PNXProtoChunk.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/state/CanonicalBlockState.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/state/CanonicalBlockState.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/water/WaterLayerPolicy.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/water/WaterLayerPolicy.java"
cmp "$ROOT/source/org/powernukkitx/terra/delegate/PNXServerWorld.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/delegate/PNXServerWorld.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/bounds/OrigenBoundsCatalog.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/bounds/OrigenBoundsCatalog.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/bounds/PinnedPackReach.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/bounds/PinnedPackReach.java"
cmp "$ROOT/source/org/powernukkitx/terra/crosschunk/validation/BoundsCatalogValidator.java" \
  "$ADAPTER/src/main/java/org/powernukkitx/terra/crosschunk/validation/BoundsCatalogValidator.java"
# Direct native writes bypass placement transactions; retrying an already persisted
# generation entity must prepare/activate it without creating it a second time.
for adapter_source in delegate/PNXChunkDelegate.java crosschunk/journal/pnx/PnxEntitySpawnIntentApplier.java \
  PNXAdapter.java delegate/{PNXBiomeDelegate,PNXBlockType,PNXDamageableItemMeta,PNXEnchantmentDelegate,PNXItemDelegate,PNXItemMeta,PNXItemStack,PNXProtoWorld}.java handles/PNXItemHandle.java; do
  install -D "$ROOT/source/org/powernukkitx/terra/$adapter_source" "$ADAPTER/src/main/java/org/powernukkitx/terra/$adapter_source"
  cmp "$ROOT/source/org/powernukkitx/terra/$adapter_source" "$ADAPTER/src/main/java/org/powernukkitx/terra/$adapter_source"
done
git -C "$PNX" diff --check
git -C "$ADAPTER" diff --check

# Restore upstream spawn threshold without bypassing the standalone respawn handshake.
python3 - "$PNX/src/main/java/org/powernukkitx/Player.java" <<'PY'
from pathlib import Path
import sys
path = Path(sys.argv[1])
source = path.read_text(encoding="utf-8")
old = '''        if (!this.loggedIn || this.spawned || !this.initialRespawnReady) return false;
        if (this.playerChunkManager.getInitialLoadedChunksScore() <= INITIAL_SPAWN_CHUNK_LIMIT) return false;
        return this.playerChunkManager.getLevelChunksSentSinceStart() > INITIAL_SPAWN_CHUNK_LIMIT;'''
new = '''        // Restore the upstream configurable sent-chunk threshold while preserving
        // the standalone Core's respawn handshake and accepted-packet accounting.
        return this.loggedIn && !this.spawned && this.initialRespawnReady
                && this.chunkLoadCount >= this.spawnThreshold;'''
if source.count(old) != 1:
    raise SystemExit("Unexpected initial spawn gate; refusing unsafe compatibility change")
path.write_text(source.replace(old, new, 1), encoding="utf-8")
PY
git -C "$PNX" diff --check

echo "Stages 1–48 source overlays applied. Unknown structures are deny-all; full manifest certification remains open."

echo "[PNX-Terra] Stage 1–48 source overlay complete"
