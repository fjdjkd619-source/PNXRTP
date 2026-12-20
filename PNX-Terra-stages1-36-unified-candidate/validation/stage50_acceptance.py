#!/usr/bin/env python3
"""Stage 50 static acceptance checks for the pinned Terra fantasy overlay."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import yaml

EXPECTED = {
    "FANTASY_FLOATING_ISLANDS": "fantasy_floating_island",
    "FANTASY_CRYSTAL_CLUSTERS": "fantasy_crystal_cluster",
    "FANTASY_RUINED_WATCHTOWERS": "fantasy_ruined_watchtower",
    "FANTASY_CASTLE_KEEPS": "fantasy_castle_keep",
    "FANTASY_HOMESTEADS": "fantasy_homestead",
    "FANTASY_UNDERGROUND_CRYPTS": "fantasy_underground_crypt",
    "FANTASY_ANCIENT_SANCTUARIES": "fantasy_ancient_sanctuary",
    "FANTASY_WATER_BRIDGES": "fantasy_water_bridge",
    "FANTASY_UNDERGROUND_HALLS": "fantasy_underground_hall",
    "FANTASY_UNDERGROUND_CATACOMBS": "fantasy_underground_catacombs",
    "FANTASY_VILLAGES": "fantasy_village",
    "FANTASY_ANCIENT_CITIES": "fantasy_ancient_city",
    "FANTASY_LAKES": "fantasy_lake",
    "FANTASY_COASTAL_BEACONS": "fantasy_coastal_beacon",
    "FANTASY_GRAIN_MARKETS": "fantasy_grain_market",
    "FANTASY_WINDMILLS": "fantasy_windmill",
    "FANTASY_AMPHITHEATRES": "fantasy_amphitheatre",
    "FANTASY_SNOW_SHELTERS": "fantasy_snow_shelter",
    "FANTASY_ASTRAL_GATES": "fantasy_astral_gate",
    "FANTASY_CARAVAN_CAMPS": "fantasy_caravan_camp",
    "FANTASY_AQUEDUCTS": "fantasy_aqueduct",
    "FANTASY_SAWMILLS": "fantasy_sawmill",
    "FANTASY_MOON_PAVILIONS": "fantasy_moon_pavilion",
    "FANTASY_WITCH_HUTS": "fantasy_witch_hut",
    "FANTASY_STONE_CIRCLES": "fantasy_stone_circle",
    "FANTASY_SUN_TOMBS": "fantasy_sun_tomb",
    "FANTASY_BURIAL_MOUNDS": "fantasy_burial_mound",
    "FANTASY_FORGES": "fantasy_forge",
    "FANTASY_GLASSHOUSES": "fantasy_glasshouse",
    "FANTASY_TIMBER_STOCKADES": "fantasy_timber_stockade",
    "FANTASY_SMOKEHOUSES": "fantasy_smokehouse",
    "FANTASY_HUNTING_LODGES": "fantasy_hunting_lodge",
    "FANTASY_HAY_BARNS": "fantasy_hay_barn",
    "FANTASY_BEACHED_CUTTERS": "fantasy_beached_cutter",
    "FANTASY_SALT_PANS": "fantasy_salt_pan",
    "FANTASY_DROWNED_COLONNADES": "fantasy_drowned_colonnade",
    "FANTASY_WRECKED_GALLEYS": "fantasy_wrecked_galley",
    "FANTASY_TIDE_TEMPLES": "fantasy_tide_temple",
    "FANTASY_WHALE_SKELETONS": "fantasy_whale_skeleton",
    "FANTASY_PEARL_VAULTS": "fantasy_pearl_vault",
    "FANTASY_VENT_FOUNDRIES": "fantasy_vent_foundry",
    "FANTASY_ABYSSAL_SPIRES": "fantasy_abyssal_spire",
    "FANTASY_SUBMERGED_LOCKS": "fantasy_submerged_lock",
    "FANTASY_FOSSIL_GALLERIES": "fantasy_fossil_gallery",
    "FANTASY_ROOT_LIBRARIES": "fantasy_root_library",
    "FANTASY_FROST_THRONES": "fantasy_frost_throne",
    "FANTASY_ABANDONED_MINES": "fantasy_abandoned_mine",
    "FANTASY_SILK_PRISONS": "fantasy_silk_prison",
    "FANTASY_MOSS_CISTERNS": "fantasy_moss_cistern",
    "FANTASY_MAGMA_CONDUITS": "fantasy_magma_conduit",
    "FANTASY_ALPINE_CHAPELS": "fantasy_alpine_chapel",
    "FANTASY_STAR_DOMES": "fantasy_star_dome",
    "FANTASY_QUARRY_CRANES": "fantasy_quarry_crane",
    "FANTASY_MOUNTAIN_VIADUCTS": "fantasy_mountain_viaduct",
    "FANTASY_BELL_TOWERS": "fantasy_bell_tower",
    "FANTASY_TERMITE_CATHEDRALS": "fantasy_termite_cathedral",
    "FANTASY_RAISED_GRANARIES": "fantasy_raised_granary",
    "FANTASY_ORCHID_CLOISTERS": "fantasy_orchid_cloister",
    "FANTASY_CAMEL_CORRALS": "fantasy_camel_corral",
    "FANTASY_SANDSTONE_MAZES": "fantasy_sandstone_maze",
    "FANTASY_FALCON_ROOSTS": "fantasy_falcon_roost",
    "FANTASY_JOUSTING_FIELDS": "fantasy_jousting_field",
    "FANTASY_ICE_DOCKS": "fantasy_ice_dock",
    "FANTASY_NET_LOFTS": "fantasy_net_loft",
    "FANTASY_BASALT_FURNACES": "fantasy_basalt_furnace",
    "FANTASY_STEPPED_ZIGGURATS": "fantasy_stepped_ziggurat",
    "FANTASY_RIVER_WEIRS": "fantasy_river_weir",
    "FANTASY_BAMBOO_DOJOS": "fantasy_bamboo_dojo",
    "FANTASY_HANGING_GARDENS": "fantasy_hanging_garden",
    "FANTASY_RAIN_COURTS": "fantasy_rain_court",
    "FANTASY_POTTER_WORKSHOPS": "fantasy_potter_workshop",
    "FANTASY_GLACIER_RIFTS": "fantasy_glacier_rift",
    "FANTASY_CARAVAN_SLEDS": "fantasy_caravan_sled",
    "FANTASY_SALT_BLOSSOM_FIELDS": "fantasy_salt_blossom_field",
    "FANTASY_CANYON_STATIONS": "fantasy_canyon_station",
    "FANTASY_SAND_ORACLES": "fantasy_sand_oracle",
    "FANTASY_WOODLAND_SCHOOLS": "fantasy_woodland_school",
    "FANTASY_FUR_TRADERS": "fantasy_fur_trader",
    "FANTASY_CANOPY_WALKS": "fantasy_canopy_walk",
    "FANTASY_SPORE_GARDENS": "fantasy_spore_garden",
    "FANTASY_GATEHOUSES": "fantasy_gatehouse",
    "FANTASY_BANDIT_DENS": "fantasy_bandit_den",
    "FANTASY_SUNDIAL_PLAZAS": "fantasy_sundial_plaza",
    "FANTASY_OLIVE_PRESSES": "fantasy_olive_press",
    "FANTASY_PEAT_CUTTINGS": "fantasy_peat_cutting",
    "FANTASY_APOTHECARY_HALLS": "fantasy_apothecary_hall",
    "FANTASY_ROPE_BRIDGES": "fantasy_rope_bridge",
    "FANTASY_PAPER_MILLS": "fantasy_paper_mill",
    "FANTASY_WINTER_ARENAS": "fantasy_winter_arena",
    "FANTASY_RANGER_OUTPOSTS": "fantasy_ranger_outpost",
    "FANTASY_RESIN_DISTILLERYS": "fantasy_resin_distillery",
    "FANTASY_ARCHERY_RANGES": "fantasy_archery_range",
    "FANTASY_ANCIENT_RIB_VAULTS": "fantasy_ancient_rib_vault",
    "FANTASY_FISHING_BLINDS": "fantasy_fishing_blind",
    "FANTASY_CLIFF_SIGNALS": "fantasy_cliff_signal",
    "FANTASY_WIND_HARPS": "fantasy_wind_harp",
    "FANTASY_TAR_EXTRACTORS": "fantasy_tar_extractor",
    "FANTASY_AVALANCHE_SHELTERS": "fantasy_avalanche_shelter",
    "FANTASY_HUNTING_PITS": "fantasy_hunting_pit",
    "FANTASY_DRAGON_ROOSTS": "fantasy_dragon_roost",
    "FANTASY_MIRAGE_POOLS": "fantasy_mirage_pool",
    "FANTASY_TOLL_BARRIERS": "fantasy_toll_barrier",
    "FANTASY_CHARCOAL_DEPOTS": "fantasy_charcoal_depot",
    "FANTASY_CLIFF_DWELLINGS": "fantasy_cliff_dwelling",
    "FANTASY_FAIRY_RINGS": "fantasy_fairy_ring",
    "FANTASY_PRISM_ENGINES": "fantasy_prism_engine",
    "FANTASY_OATH_HALLS": "fantasy_oath_hall",
    "FANTASY_SNOW_LABYRINTHS": "fantasy_snow_labyrinth",
    "FANTASY_TIDAL_TRAPS": "fantasy_tidal_trap",
    "FANTASY_REED_WEAVERS": "fantasy_reed_weaver",
    "FANTASY_MANGROVE_BOARDWALKS": "fantasy_mangrove_boardwalk",
    "FANTASY_WRECKERS_COVES": "fantasy_wreckers_cove",
    "FANTASY_SEA_ORGANS": "fantasy_sea_organ",
    "FANTASY_SUNKEN_FORUMS": "fantasy_sunken_forum",
    "FANTASY_ANCHOR_GRAVEYARDS": "fantasy_anchor_graveyard",
    "FANTASY_GLACIAL_CHIMNEYS": "fantasy_glacial_chimney",
    "FANTASY_DROWNED_GREENHOUSES": "fantasy_drowned_greenhouse",
    "FANTASY_MOSAIC_BATHS": "fantasy_mosaic_bath",
    "FANTASY_BASALT_CAUSEWAYS": "fantasy_basalt_causeway",
    "FANTASY_ICE_FANG_RINGS": "fantasy_ice_fang_ring",
    "FANTASY_PEARL_STAIRS": "fantasy_pearl_stair",
    "FANTASY_LEVIATHAN_CAGES": "fantasy_leviathan_cage",
    "FANTASY_SUNKEN_ASTROLABES": "fantasy_sunken_astrolabe",
    "FANTASY_CLAM_BEDS": "fantasy_clam_bed",
    "FANTASY_BROKEN_DRYDOCKS": "fantasy_broken_drydock",
    "FANTASY_FROST_SEALS": "fantasy_frost_seal",
    "FANTASY_ECHO_LABYRINTHS": "fantasy_echo_labyrinth",
    "FANTASY_RESIN_WORKSHOPS": "fantasy_resin_workshop",
    "FANTASY_CRYSTAL_CHOIRS": "fantasy_crystal_choir",
    "FANTASY_SPORE_TERRACES": "fantasy_spore_terrace",
    "FANTASY_ABYSS_CHECKPOINTS": "fantasy_abyss_checkpoint",
    "FANTASY_SPRING_BATHHOUSES": "fantasy_spring_bathhouse",
    "FANTASY_CACAO_DRYERS": "fantasy_cacao_dryer",
    "FANTASY_JAGUAR_COURTS": "fantasy_jaguar_court",
    "FANTASY_POLAR_SURVEY_CAMPS": "fantasy_polar_survey_camp",
    "FANTASY_AVALANCHE_FENCES": "fantasy_avalanche_fence",
    "FANTASY_DARK_CITADELS": "fantasy_dark_citadel",
    "FANTASY_HIDE_TANNERYS": "fantasy_hide_tannery",
    "FANTASY_SPORE_BELLS": "fantasy_spore_bell",
    "FANTASY_CARAVANSERAIS": "fantasy_caravanserai",
    "FANTASY_OIL_CISTERNS": "fantasy_oil_cistern",
    "FANTASY_TREE_FORTS": "fantasy_tree_fort",
    "FANTASY_SKY_BURIALS": "fantasy_sky_burial",
    "FANTASY_RUNE_LIBRARYS": "fantasy_rune_library",
    "FANTASY_HARVEST_FAIRS": "fantasy_harvest_fair",
    "FANTASY_ICE_BOATHOUSES": "fantasy_ice_boathouse",
    "FANTASY_CLIFF_KILNS": "fantasy_cliff_kiln",
    "FANTASY_PEARL_DIVER_CAMPS": "fantasy_pearl_diver_camp",
    "FANTASY_TIDAL_CLOCKS": "fantasy_tidal_clock",
    "FANTASY_CHARCOAL_KILNS": "fantasy_charcoal_kiln",
}
EXPECTED_BIOMES = {
    "BASALT_SMOKER_FIELD": "biomes/ocean/temperate/fantasy/basalt_smoker_field.yml",
    "MESQUITE_RIFTS": "biomes/land/dry/fantasy/mesquite_rifts.yml",
    "TIDAL_GROTTO_CLIFFS": "biomes/land/maritime/dry/fantasy/tidal_grotto_cliffs.yml",
    "CRYSTAL_HIGHLANDS": "biomes/land/temperate/oceanic/fantasy/crystal_highlands.yml",
    "ENCHANTED_GROVE": "biomes/land/temperate/oceanic/fantasy/enchanted_grove.yml",
    "ANCIENT_HIGHLANDS": "biomes/land/temperate/oceanic/fantasy/ancient_highlands.yml",
    "CRYSTAL_HIGHLANDS_MEDITERRANEAN": "biomes/land/temperate/mediterranean/fantasy/crystal_highlands_mediterranean.yml",
    "ANCIENT_HIGHLANDS_MEDITERRANEAN": "biomes/land/temperate/mediterranean/fantasy/ancient_highlands_mediterranean.yml",
    "ENCHANTED_GROVE_SUBTROPICAL": "biomes/land/temperate/subtropical_humid/fantasy/enchanted_grove_subtropical.yml",
    "FANTASY_CRYSTAL_CAVES": "biomes/cave/fantasy/fantasy_crystal_caves.yml",
    "FANTASY_MOSS_GROTTO": "biomes/cave/fantasy/fantasy_moss_grotto.yml",
    "FANTASY_DEEPSLATE_ABYSS": "biomes/cave/fantasy/fantasy_deepslate_abyss.yml",
    "FANTASY_CANYONLANDS": "biomes/land/temperate/mediterranean/fantasy/fantasy_canyonlands.yml",
    "FANTASY_WHISPERING_PLAINS": "biomes/land/temperate/oceanic/fantasy/whispering_plains.yml",
    "FANTASY_WHISPERING_VALLEYS": "biomes/land/temperate/oceanic/fantasy/whispering_valleys.yml",
}
EXPECTED_SURFACE_BIOMES = set(EXPECTED_BIOMES) - {"FANTASY_CRYSTAL_CAVES", "FANTASY_MOSS_GROTTO", "FANTASY_DEEPSLATE_ABYSS"}
EXPECTED_FANTASY_BOUNDS = {
    "fantasy_ancient_city": (-32, 0, -32, 32, 15, 32),
    "fantasy_ancient_sanctuary": (-10, -3, -10, 10, 13, 10),
    "fantasy_castle_keep": (-16, 0, -16, 16, 14, 16),
    "fantasy_coastal_beacon": (-4, 0, -3, 4, 13, 3),
    "fantasy_grain_market": (-4, 0, -3, 4, 6, 3),
    "fantasy_windmill": (-4, 0, -3, 4, 11, 3),
    "fantasy_amphitheatre": (-4, 0, -3, 4, 5, 3),
    "fantasy_snow_shelter": (-3, 0, -3, 4, 4, 3),
    "fantasy_astral_gate": (-4, 0, -3, 4, 7, 3),
    "fantasy_caravan_camp": (-4, 0, -3, 4, 4, 3),
    "fantasy_aqueduct": (-4, 0, -3, 4, 6, 3),
    "fantasy_sawmill": (-4, 0, -3, 4, 5, 3),
    "fantasy_moon_pavilion": (-4, 0, -3, 4, 7, 3),
    "fantasy_witch_hut": (-4, 0, -3, 4, 7, 3),
    "fantasy_stone_circle": (-4, 0, -3, 4, 4, 3),
    "fantasy_sun_tomb": (-4, 0, -3, 4, 4, 3),
    "fantasy_burial_mound": (-4, 0, -3, 4, 4, 3),
    "fantasy_forge": (-4, 0, -3, 4, 7, 3),
    "fantasy_glasshouse": (-4, 0, -3, 4, 6, 3),
    "fantasy_timber_stockade": (-4, 0, -3, 4, 5, 3),
    "fantasy_smokehouse": (-4, 0, -3, 4, 8, 3),
    "fantasy_hunting_lodge": (-4, 0, -3, 4, 6, 3),
    "fantasy_hay_barn": (-4, 0, -3, 4, 7, 3),
    "fantasy_beached_cutter": (-4, 0, -3, 4, 8, 3),
    "fantasy_salt_pan": (-4, 0, -3, 4, 4, 3),
    "fantasy_drowned_colonnade": (-4, 0, -2, 4, 5, 2),
    "fantasy_wrecked_galley": (-4, 0, -3, 4, 5, 3),
    "fantasy_tide_temple": (-4, 0, -3, 4, 6, 3),
    "fantasy_whale_skeleton": (-4, 0, -2, 4, 3, 2),
    "fantasy_pearl_vault": (-4, 0, -3, 4, 4, 3),
    "fantasy_vent_foundry": (-3, 0, -2, 3, 6, 2),
    "fantasy_abyssal_spire": (-3, 0, -3, 3, 8, 3),
    "fantasy_submerged_lock": (-4, 0, -2, 4, 5, 2),
    "fantasy_fossil_gallery": (-3, 0, -2, 3, 4, 2),
    "fantasy_root_library": (-3, 0, -2, 3, 4, 2),
    "fantasy_frost_throne": (-3, 0, -2, 3, 5, 2),
    "fantasy_abandoned_mine": (-3, 0, -2, 3, 4, 2),
    "fantasy_silk_prison": (-3, 0, -2, 3, 3, 2),
    "fantasy_moss_cistern": (-3, 0, -2, 3, 5, 2),
    "fantasy_magma_conduit": (-3, 0, -2, 3, 4, 2),
    "fantasy_alpine_chapel": (-3, 0, -4, 3, 8, 4),
    "fantasy_star_dome": (-4, 0, -4, 4, 7, 4),
    "fantasy_quarry_crane": (-4, 0, -3, 4, 7, 3),
    "fantasy_mountain_viaduct": (-5, 0, -2, 5, 6, 2),
    "fantasy_bell_tower": (-2, 0, -2, 2, 11, 2),
    "fantasy_termite_cathedral": (-5, 0, -3, 4, 9, 3),
    "fantasy_raised_granary": (-3, 0, -3, 3, 7, 4),
    "fantasy_orchid_cloister": (-4, 0, -4, 4, 4, 4),
    "fantasy_camel_corral": (-5, 0, -3, 5, 4, 3),
    "fantasy_sandstone_maze": (-5, 0, -4, 5, 3, 4),
    "fantasy_falcon_roost": (-4, 0, -2, 4, 4, 2),
    "fantasy_jousting_field": (-5, 0, -3, 5, 6, 3),
    "fantasy_ice_dock": (-4, 0, -3, 4, 5, 3),
    "fantasy_net_loft": (-4, 0, -3, 4, 6, 3),
    "fantasy_basalt_furnace": (-5, 0, -4, 5, 8, 4),
    "fantasy_stepped_ziggurat": (-6, 0, -6, 6, 9, 6),
    "fantasy_river_weir": (-5, 0, -2, 5, 5, 2),
    "fantasy_bamboo_dojo": (-5, 0, -4, 5, 8, 4),
    "fantasy_hanging_garden": (-4, 0, -3, 4, 8, 4),
    "fantasy_rain_court": (-4, 0, -4, 4, 6, 4),
    "fantasy_potter_workshop": (-4, 0, -3, 4, 6, 3),
    "fantasy_glacier_rift": (-5, 0, -4, 5, 9, 4),
    "fantasy_caravan_sled": (-4, 0, -2, 4, 5, 2),
    "fantasy_salt_blossom_field": (-6, 0, -3, 6, 6, 4),
    "fantasy_canyon_station": (-6, 0, -3, 6, 7, 3),
    "fantasy_sand_oracle": (-4, 0, -4, 4, 8, 4),
    "fantasy_woodland_school": (-4, 0, -4, 4, 7, 4),
    "fantasy_fur_trader": (-3, 0, -3, 3, 5, 3),
    "fantasy_canopy_walk": (-7, 0, -1, 7, 9, 1),
    "fantasy_spore_garden": (-4, 0, -3, 4, 8, 3),
    "fantasy_gatehouse": (-6, 0, -2, 6, 8, 2),
    "fantasy_bandit_den": (-5, 0, -5, 5, 5, 5),
    "fantasy_sundial_plaza": (-6, 0, -6, 6, 5, 6),
    "fantasy_olive_press": (-4, 0, -2, 4, 5, 2),
    "fantasy_peat_cutting": (-5, 0, -3, 5, 5, 3),
    "fantasy_apothecary_hall": (-4, 0, -3, 4, 8, 3),
    "fantasy_rope_bridge": (-8, 0, -1, 8, 6, 1),
    "fantasy_paper_mill": (-5, 0, -3, 5, 5, 3),
    "fantasy_winter_arena": (-6, 0, -6, 6, 3, 6),
    "fantasy_ranger_outpost": (-4, 0, -3, 4, 9, 3),
    "fantasy_resin_distillery": (-3, 0, -3, 3, 6, 3),
    "fantasy_archery_range": (-5, 0, -4, 5, 3, 4),
    "fantasy_ancient_rib_vault": (-5, 0, -3, 5, 5, 3),
    "fantasy_fishing_blind": (-4, 0, -2, 2, 6, 2),
    "fantasy_cliff_signal": (-3, 0, -2, 3, 7, 2),
    "fantasy_wind_harp": (-4, 0, -1, 4, 8, 1),
    "fantasy_tar_extractor": (-4, 0, -3, 4, 6, 3),
    "fantasy_avalanche_shelter": (-3, 0, -5, 2, 6, 5),
    "fantasy_hunting_pit": (-4, 0, -3, 4, 2, 3),
    "fantasy_dragon_roost": (-4, 0, -4, 4, 3, 4),
    "fantasy_mirage_pool": (-5, 0, -3, 5, 5, 3),
    "fantasy_toll_barrier": (-6, 0, -2, 6, 6, 2),
    "fantasy_charcoal_depot": (-5, 0, -3, 5, 6, 3),
    "fantasy_cliff_dwelling": (-6, 0, -3, 6, 6, 3),
    "fantasy_fairy_ring": (-5, 0, -5, 5, 4, 5),
    "fantasy_prism_engine": (-4, 0, -4, 4, 9, 4),
    "fantasy_oath_hall": (-4, 0, -6, 4, 8, 6),
    "fantasy_snow_labyrinth": (-5, 0, -5, 5, 2, 5),
    "fantasy_tidal_trap": (-4, 0, -3, 4, 2, 3),
    "fantasy_reed_weaver": (-4, 0, -2, 4, 5, 2),
    "fantasy_mangrove_boardwalk": (-7, 0, -4, 7, 5, 3),
    "fantasy_wreckers_cove": (-4, 0, -3, 4, 5, 3),
    "fantasy_sea_organ": (-5, 0, -2, 5, 8, 2),
    "fantasy_sunken_forum": (-6, 0, -4, 6, 6, 4),
    "fantasy_anchor_graveyard": (-6, 0, -3, 7, 8, 1),
    "fantasy_glacial_chimney": (-3, 0, -3, 3, 7, 3),
    "fantasy_drowned_greenhouse": (-4, 0, -3, 4, 4, 3),
    "fantasy_mosaic_bath": (-4, 0, -4, 4, 2, 4),
    "fantasy_basalt_causeway": (-7, 0, -1, 7, 7, 2),
    "fantasy_ice_fang_ring": (-5, 0, -5, 5, 8, 5),
    "fantasy_pearl_stair": (-3, 0, -4, 3, 8, 4),
    "fantasy_leviathan_cage": (-5, 0, -3, 5, 6, 3),
    "fantasy_sunken_astrolabe": (-5, 0, -5, 5, 5, 5),
    "fantasy_clam_bed": (-5, 0, -3, 5, 3, 3),
    "fantasy_broken_drydock": (-6, 0, -3, 6, 5, 3),
    "fantasy_frost_seal": (-4, 0, -2, 4, 5, 2),
    "fantasy_echo_labyrinth": (-6, 0, -4, 10, 8, 4),
    "fantasy_resin_workshop": (-4, 0, -2, 4, 4, 2),
    "fantasy_crystal_choir": (-5, 0, -2, 5, 6, 2),
    "fantasy_spore_terrace": (-4, 0, -3, 4, 4, 3),
    "fantasy_abyss_checkpoint": (-5, 0, -2, 5, 4, 2),
    "fantasy_spring_bathhouse": (-5, 0, -4, 5, 6, 4),
    "fantasy_cacao_dryer": (-4, 0, -3, 4, 4, 3),
    "fantasy_jaguar_court": (-6, 0, -4, 6, 6, 4),
    "fantasy_polar_survey_camp": (-4, 0, -3, 4, 6, 3),
    "fantasy_avalanche_fence": (-7, 0, -1, 7, 4, 3),
    "fantasy_dark_citadel": (-6, 0, -5, 6, 10, 5),
    "fantasy_hide_tannery": (-4, 0, -3, 4, 4, 3),
    "fantasy_spore_bell": (-4, 0, -4, 4, 8, 4),
    "fantasy_caravanserai": (-7, 0, -6, 7, 5, 6),
    "fantasy_oil_cistern": (-3, 0, -3, 3, 4, 3),
    "fantasy_tree_fort": (-4, 0, -4, 4, 11, 4),
    "fantasy_sky_burial": (-4, 0, -4, 4, 6, 4),
    "fantasy_rune_library": (-5, 0, -4, 5, 5, 4),
    "fantasy_harvest_fair": (-6, 0, -5, 6, 9, 5),
    "fantasy_ice_boathouse": (-3, 0, -4, 3, 6, 4),
    "fantasy_cliff_kiln": (-4, 0, -2, 4, 7, 2),
    "fantasy_pearl_diver_camp": (-4, 0, -3, 4, 5, 3),
    "fantasy_tidal_clock": (-4, 0, -1, 4, 9, 1),
    "fantasy_charcoal_kiln": (-7, 0, -5, 6, 8, 5),
    "fantasy_crystal_cluster": (-7, -7, -7, 7, 7, 7),
    "fantasy_floating_island": (-17, -23, -17, 17, 9, 17),
    "fantasy_homestead": (-8, 0, -8, 8, 7, 8),
    "fantasy_lake": (-7, -3, -8, 7, 1, 8),
    "fantasy_ruined_watchtower": (-5, 0, -5, 5, 20, 5),
    "fantasy_underground_crypt": (-18, -6, -8, 18, 2, 8),
    "fantasy_underground_hall": (-12, -5, -8, 12, 5, 8),
    "fantasy_underground_catacombs": (-14, -7, -9, 14, 0, 9),
    "fantasy_village": (-30, 0, -30, 30, 6, 30),
    "fantasy_water_bridge": (-18, -8, -4, 18, 2, 4),
}
EXPECTED_OVERLAP_COUNTS = {
    # (duplicate coordinates, conflicting block IDs, identical repeated writes)
    "fantasy_underground_catacombs": (42, 12, 30),
    "fantasy_village": (174, 165, 9),
}
EXPECTED_DISTRIBUTOR_LAYOUTS = {
    "FANTASY_ANCIENT_CITIES": (2048, 512),
    "FANTASY_ANCIENT_SANCTUARIES": (384, 64),
    "FANTASY_CASTLE_KEEPS": (640, 96),
    "FANTASY_COASTAL_BEACONS": (608, 128),
    "FANTASY_GRAIN_MARKETS": (704, 128),
    "FANTASY_WINDMILLS": (864, 128),
    "FANTASY_AMPHITHEATRES": (992, 128),
    "FANTASY_SNOW_SHELTERS": (640, 128),
    "FANTASY_ASTRAL_GATES": (1024, 128),
    "FANTASY_CARAVAN_CAMPS": (800, 128),
    "FANTASY_AQUEDUCTS": (896, 128),
    "FANTASY_SAWMILLS": (752, 128),
    "FANTASY_MOON_PAVILIONS": (928, 128),
    "FANTASY_WITCH_HUTS": (704, 128),
    "FANTASY_STONE_CIRCLES": (1008, 128),
    "FANTASY_SUN_TOMBS": (768, 128),
    "FANTASY_BURIAL_MOUNDS": (800, 128),
    "FANTASY_FORGES": (832, 128),
    "FANTASY_GLASSHOUSES": (864, 128),
    "FANTASY_TIMBER_STOCKADES": (896, 128),
    "FANTASY_SMOKEHOUSES": (928, 128),
    "FANTASY_HUNTING_LODGES": (960, 128),
    "FANTASY_HAY_BARNS": (992, 128),
    "FANTASY_BEACHED_CUTTERS": (1024, 128),
    "FANTASY_SALT_PANS": (1056, 128),
    "FANTASY_DROWNED_COLONNADES": (512, 128),
    "FANTASY_WRECKED_GALLEYS": (528, 128),
    "FANTASY_TIDE_TEMPLES": (544, 128),
    "FANTASY_WHALE_SKELETONS": (560, 128),
    "FANTASY_PEARL_VAULTS": (576, 128),
    "FANTASY_VENT_FOUNDRIES": (592, 128),
    "FANTASY_ABYSSAL_SPIRES": (608, 128),
    "FANTASY_SUBMERGED_LOCKS": (624, 128),
    "FANTASY_FOSSIL_GALLERIES": (640, 128),
    "FANTASY_ROOT_LIBRARIES": (656, 128),
    "FANTASY_FROST_THRONES": (672, 128),
    "FANTASY_ABANDONED_MINES": (688, 128),
    "FANTASY_SILK_PRISONS": (704, 128),
    "FANTASY_MOSS_CISTERNS": (720, 128),
    "FANTASY_MAGMA_CONDUITS": (736, 128),
    "FANTASY_ALPINE_CHAPELS": (1088, 128),
    "FANTASY_STAR_DOMES": (1088, 128),
    "FANTASY_QUARRY_CRANES": (1088, 128),
    "FANTASY_MOUNTAIN_VIADUCTS": (1088, 128),
    "FANTASY_BELL_TOWERS": (1088, 128),
    "FANTASY_TERMITE_CATHEDRALS": (1088, 128),
    "FANTASY_RAISED_GRANARIES": (1088, 128),
    "FANTASY_ORCHID_CLOISTERS": (1088, 128),
    "FANTASY_CAMEL_CORRALS": (1088, 128),
    "FANTASY_SANDSTONE_MAZES": (1088, 128),
    "FANTASY_FALCON_ROOSTS": (1088, 128),
    "FANTASY_JOUSTING_FIELDS": (1088, 128),
    "FANTASY_ICE_DOCKS": (1088, 128),
    "FANTASY_NET_LOFTS": (1088, 128),
    "FANTASY_BASALT_FURNACES": (1088, 128),
    "FANTASY_STEPPED_ZIGGURATS": (1088, 128),
    "FANTASY_RIVER_WEIRS": (1088, 128),
    "FANTASY_BAMBOO_DOJOS": (1088, 128),
    "FANTASY_HANGING_GARDENS": (1088, 128),
    "FANTASY_RAIN_COURTS": (1088, 128),
    "FANTASY_POTTER_WORKSHOPS": (1088, 128),
    "FANTASY_GLACIER_RIFTS": (1088, 128),
    "FANTASY_CARAVAN_SLEDS": (1088, 128),
    "FANTASY_SALT_BLOSSOM_FIELDS": (1088, 128),
    "FANTASY_CANYON_STATIONS": (1088, 128),
    "FANTASY_SAND_ORACLES": (1088, 128),
    "FANTASY_WOODLAND_SCHOOLS": (1088, 128),
    "FANTASY_FUR_TRADERS": (1088, 128),
    "FANTASY_CANOPY_WALKS": (1088, 128),
    "FANTASY_SPORE_GARDENS": (1088, 128),
    "FANTASY_GATEHOUSES": (1088, 128),
    "FANTASY_BANDIT_DENS": (1088, 128),
    "FANTASY_SUNDIAL_PLAZAS": (1088, 128),
    "FANTASY_OLIVE_PRESSES": (1088, 128),
    "FANTASY_PEAT_CUTTINGS": (1088, 128),
    "FANTASY_APOTHECARY_HALLS": (1088, 128),
    "FANTASY_ROPE_BRIDGES": (1088, 128),
    "FANTASY_PAPER_MILLS": (1088, 128),
    "FANTASY_WINTER_ARENAS": (1088, 128),
    "FANTASY_RANGER_OUTPOSTS": (1088, 128),
    "FANTASY_RESIN_DISTILLERYS": (1088, 128),
    "FANTASY_ARCHERY_RANGES": (1088, 128),
    "FANTASY_ANCIENT_RIB_VAULTS": (1088, 128),
    "FANTASY_FISHING_BLINDS": (1088, 128),
    "FANTASY_CLIFF_SIGNALS": (1088, 128),
    "FANTASY_WIND_HARPS": (1088, 128),
    "FANTASY_TAR_EXTRACTORS": (1088, 128),
    "FANTASY_AVALANCHE_SHELTERS": (1088, 128),
    "FANTASY_HUNTING_PITS": (1088, 128),
    "FANTASY_DRAGON_ROOSTS": (1088, 128),
    "FANTASY_MIRAGE_POOLS": (1088, 128),
    "FANTASY_TOLL_BARRIERS": (1088, 128),
    "FANTASY_CHARCOAL_DEPOTS": (1088, 128),
    "FANTASY_CLIFF_DWELLINGS": (1088, 128),
    "FANTASY_FAIRY_RINGS": (1088, 128),
    "FANTASY_PRISM_ENGINES": (1088, 128),
    "FANTASY_OATH_HALLS": (1088, 128),
    "FANTASY_SNOW_LABYRINTHS": (1088, 128),
    "FANTASY_TIDAL_TRAPS": (1088, 128),
    "FANTASY_REED_WEAVERS": (1088, 128),
    "FANTASY_MANGROVE_BOARDWALKS": (1088, 128),
    "FANTASY_WRECKERS_COVES": (1088, 128),
    "FANTASY_SEA_ORGANS": (1088, 128),
    "FANTASY_SUNKEN_FORUMS": (944, 128),
    "FANTASY_ANCHOR_GRAVEYARDS": (944, 128),
    "FANTASY_GLACIAL_CHIMNEYS": (944, 128),
    "FANTASY_DROWNED_GREENHOUSES": (944, 128),
    "FANTASY_MOSAIC_BATHS": (944, 128),
    "FANTASY_BASALT_CAUSEWAYS": (944, 128),
    "FANTASY_ICE_FANG_RINGS": (944, 128),
    "FANTASY_PEARL_STAIRS": (944, 128),
    "FANTASY_LEVIATHAN_CAGES": (944, 128),
    "FANTASY_SUNKEN_ASTROLABES": (944, 128),
    "FANTASY_CLAM_BEDS": (944, 128),
    "FANTASY_BROKEN_DRYDOCKS": (944, 128),
    "FANTASY_FROST_SEALS": (944, 128),
    "FANTASY_ECHO_LABYRINTHS": (944, 128),
    "FANTASY_RESIN_WORKSHOPS": (944, 128),
    "FANTASY_CRYSTAL_CHOIRS": (944, 128),
    "FANTASY_SPORE_TERRACES": (944, 128),
    "FANTASY_ABYSS_CHECKPOINTS": (944, 128),
    "FANTASY_SPRING_BATHHOUSES": (1088, 128),
    "FANTASY_CACAO_DRYERS": (1088, 128),
    "FANTASY_JAGUAR_COURTS": (1088, 128),
    "FANTASY_POLAR_SURVEY_CAMPS": (1088, 128),
    "FANTASY_AVALANCHE_FENCES": (1088, 128),
    "FANTASY_DARK_CITADELS": (1088, 128),
    "FANTASY_HIDE_TANNERYS": (1088, 128),
    "FANTASY_SPORE_BELLS": (1088, 128),
    "FANTASY_CARAVANSERAIS": (1088, 128),
    "FANTASY_OIL_CISTERNS": (1088, 128),
    "FANTASY_TREE_FORTS": (1088, 128),
    "FANTASY_SKY_BURIALS": (1088, 128),
    "FANTASY_RUNE_LIBRARYS": (1088, 128),
    "FANTASY_HARVEST_FAIRS": (1088, 128),
    "FANTASY_ICE_BOATHOUSES": (1088, 128),
    "FANTASY_CLIFF_KILNS": (1088, 128),
    "FANTASY_PEARL_DIVER_CAMPS": (1088, 128),
    "FANTASY_TIDAL_CLOCKS": (1088, 128),
    "FANTASY_CHARCOAL_KILNS": (768, 192),
    "FANTASY_CRYSTAL_CLUSTERS": (48, 20),
    "FANTASY_FLOATING_ISLANDS": (512, 64),
    "FANTASY_HOMESTEADS": (320, 64),
    "FANTASY_LAKES": (384, 64),
    "FANTASY_RUINED_WATCHTOWERS": (320, 64),
    "FANTASY_UNDERGROUND_CRYPTS": (192, 64),
    "FANTASY_UNDERGROUND_HALLS": (384, 96),
    "FANTASY_UNDERGROUND_CATACOMBS": (384, 96),
    "FANTASY_VILLAGES": (512, 96),
    "FANTASY_WATER_BRIDGES": (384, 64),
}
CAVE_LANDMARK_FEATURES = {
    "FANTASY_UNDERGROUND_CRYPTS",
    "FANTASY_UNDERGROUND_HALLS",
    "FANTASY_UNDERGROUND_CATACOMBS",
}
SEABED_SITES = {
    "DEEP_DEPTHS",
    "COLD_DEEP_DEPTHS",
    "FROZEN_DEEP_DEPTHS",
    "TROPICAL_DEEP_DEPTHS",
    "SUBTROPICAL_DEEP_DEPTHS",
    "COLD_OCEAN_SLOPES",
    "FROZEN_OCEAN_SLOPES",
    "SUBTROPICAL_OCEAN_SLOPES",
    "OCEAN_SLOPES",
    "TROPICAL_OCEAN_SLOPES",
    "SEAGRASS_MEADOW",
    "COLD_OCEAN_OVERHANGS",
    "FROZEN_OCEAN_OVERHANGS",
    "ROCKY_SHALLOW_OCEAN", "KELP_FOREST", "CORAL_OCEAN", "ICEBERG_OCEAN",
    "SUBTROPICAL_OCEAN", "DEEP_OCEAN_VENTS", "BASALT_SMOKER_FIELD", "OCEAN_OVERHANGS",
}
SUBSURFACE_SITES = {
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
SURFACE_SUPPORT_FEATURES = {
    "FANTASY_VILLAGES",
    "FANTASY_CASTLE_KEEPS",
    "FANTASY_HOMESTEADS",
    "FANTASY_ANCIENT_CITIES",
    "FANTASY_ANCIENT_SANCTUARIES",
    "FANTASY_RUINED_WATCHTOWERS",
    "FANTASY_LAKES",
    "FANTASY_COASTAL_BEACONS",
    "FANTASY_GRAIN_MARKETS",
    "FANTASY_WINDMILLS",
    "FANTASY_AMPHITHEATRES",
    "FANTASY_SNOW_SHELTERS",
    "FANTASY_ASTRAL_GATES",
    "FANTASY_CARAVAN_CAMPS",
    "FANTASY_AQUEDUCTS",
    "FANTASY_SAWMILLS",
    "FANTASY_MOON_PAVILIONS",
    "FANTASY_WITCH_HUTS",
    "FANTASY_STONE_CIRCLES",
    "FANTASY_SUN_TOMBS",
    "FANTASY_BURIAL_MOUNDS",
    "FANTASY_FORGES",
    "FANTASY_GLASSHOUSES",
    "FANTASY_TIMBER_STOCKADES",
    "FANTASY_SMOKEHOUSES",
    "FANTASY_HUNTING_LODGES",
    "FANTASY_HAY_BARNS",
    "FANTASY_BEACHED_CUTTERS",
    "FANTASY_SALT_PANS",
    "FANTASY_ALPINE_CHAPELS",
    "FANTASY_STAR_DOMES",
    "FANTASY_QUARRY_CRANES",
    "FANTASY_MOUNTAIN_VIADUCTS",
    "FANTASY_BELL_TOWERS",
    "FANTASY_TERMITE_CATHEDRALS",
    "FANTASY_RAISED_GRANARIES",
    "FANTASY_ORCHID_CLOISTERS",
    "FANTASY_CAMEL_CORRALS",
    "FANTASY_SANDSTONE_MAZES",
    "FANTASY_FALCON_ROOSTS",
    "FANTASY_JOUSTING_FIELDS",
    "FANTASY_ICE_DOCKS",
    "FANTASY_NET_LOFTS",
    "FANTASY_BASALT_FURNACES",
    "FANTASY_STEPPED_ZIGGURATS",
    "FANTASY_RIVER_WEIRS",
    "FANTASY_BAMBOO_DOJOS",
    "FANTASY_HANGING_GARDENS",
    "FANTASY_RAIN_COURTS",
    "FANTASY_POTTER_WORKSHOPS",
    "FANTASY_GLACIER_RIFTS",
    "FANTASY_CARAVAN_SLEDS",
    "FANTASY_SALT_BLOSSOM_FIELDS",
    "FANTASY_CANYON_STATIONS",
    "FANTASY_SAND_ORACLES",
    "FANTASY_WOODLAND_SCHOOLS",
    "FANTASY_FUR_TRADERS",
    "FANTASY_CANOPY_WALKS",
    "FANTASY_SPORE_GARDENS",
    "FANTASY_GATEHOUSES",
    "FANTASY_BANDIT_DENS",
    "FANTASY_SUNDIAL_PLAZAS",
    "FANTASY_OLIVE_PRESSES",
    "FANTASY_PEAT_CUTTINGS",
    "FANTASY_APOTHECARY_HALLS",
    "FANTASY_ROPE_BRIDGES",
    "FANTASY_PAPER_MILLS",
    "FANTASY_WINTER_ARENAS",
    "FANTASY_RANGER_OUTPOSTS",
    "FANTASY_RESIN_DISTILLERYS",
    "FANTASY_ARCHERY_RANGES",
    "FANTASY_ANCIENT_RIB_VAULTS",
    "FANTASY_FISHING_BLINDS",
    "FANTASY_CLIFF_SIGNALS",
    "FANTASY_WIND_HARPS",
    "FANTASY_TAR_EXTRACTORS",
    "FANTASY_AVALANCHE_SHELTERS",
    "FANTASY_HUNTING_PITS",
    "FANTASY_DRAGON_ROOSTS",
    "FANTASY_MIRAGE_POOLS",
    "FANTASY_TOLL_BARRIERS",
    "FANTASY_CHARCOAL_DEPOTS",
    "FANTASY_CLIFF_DWELLINGS",
    "FANTASY_FAIRY_RINGS",
    "FANTASY_PRISM_ENGINES",
    "FANTASY_OATH_HALLS",
    "FANTASY_SNOW_LABYRINTHS",
    "FANTASY_TIDAL_TRAPS",
    "FANTASY_REED_WEAVERS",
    "FANTASY_MANGROVE_BOARDWALKS",
    "FANTASY_WRECKERS_COVES",
    "FANTASY_SEA_ORGANS",
    "FANTASY_SPRING_BATHHOUSES",
    "FANTASY_CACAO_DRYERS",
    "FANTASY_JAGUAR_COURTS",
    "FANTASY_POLAR_SURVEY_CAMPS",
    "FANTASY_AVALANCHE_FENCES",
    "FANTASY_DARK_CITADELS",
    "FANTASY_HIDE_TANNERYS",
    "FANTASY_SPORE_BELLS",
    "FANTASY_CARAVANSERAIS",
    "FANTASY_OIL_CISTERNS",
    "FANTASY_TREE_FORTS",
    "FANTASY_SKY_BURIALS",
    "FANTASY_RUNE_LIBRARYS",
    "FANTASY_HARVEST_FAIRS",
    "FANTASY_ICE_BOATHOUSES",
    "FANTASY_CLIFF_KILNS",
    "FANTASY_PEARL_DIVER_CAMPS",
    "FANTASY_TIDAL_CLOCKS",
    "FANTASY_CHARCOAL_KILNS",
}

def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit("STAGE50 FAIL: " + message)


def padded_grid_layouts(value) -> list[tuple[int, int]]:
    """Collect PADDED_GRID width/padding pairs from nested distributor trees."""
    found = []
    if isinstance(value, dict):
        if value.get("type") == "PADDED_GRID":
            width, padding = value.get("width"), value.get("padding")
            if isinstance(width, int) and isinstance(padding, int):
                found.append((width, padding))
        for child in value.values():
            found.extend(padded_grid_layouts(child))
    elif isinstance(value, list):
        for child in value:
            found.extend(padded_grid_layouts(child))
    return found


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", required=True, type=Path)
    ap.add_argument("--terra-config", required=True, type=Path)
    ap.add_argument("--inventory", required=True, type=Path)
    ap.add_argument("--bounds-catalog", required=True, type=Path)
    ap.add_argument("--bounds-summary", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()

    candidate = args.candidate.resolve()
    config = args.terra_config.resolve()
    pack = candidate / "content-pack" / "fantasy"
    manifest = json.loads((pack / "manifest.json").read_text(encoding="utf-8"))
    inventory = json.loads(args.inventory.read_text(encoding="utf-8"))
    summary = json.loads(args.bounds_summary.read_text(encoding="utf-8"))
    catalog = args.bounds_catalog.read_text(encoding="utf-8")

    require(manifest.get("status") == "partial-stage49-content-slice",
            "manifest status unexpectedly claims a complete content pack")
    require(set(manifest.get("features", [])) == set(EXPECTED),
            "manifest feature inventory differs from the implemented fantasy feature roots")
    require(set(manifest.get("structures", [])) == set(EXPECTED.values()),
            "manifest structure inventory differs from the implemented fantasy structures")

    require(set(manifest.get("biomes", [])) == set(EXPECTED_BIOMES),
            "manifest fantasy biome inventory differs from the overlay")

    surface_scope_placement = manifest.get("surface_feature_scope", {}).get("placement", "")
    require("320–640 block active regions with 64–96 block gaps" in surface_scope_placement
            and "floating islands use 512/64" in surface_scope_placement
            and "ancient-city districts remain deliberately rare at 2048/512" in surface_scope_placement
            and "1024-block cells" not in surface_scope_placement
            and "3072-block cells" not in surface_scope_placement,
            "manifest surface feature density description is stale or differs from the installed PADDED_GRID layouts")

    # The previous field report showed an ocean-dominated world. Validate the
    # actual Terra continental controls after migration + overlay, not just the
    # manifest's aspirational land percentage.
    customization_text = (config / "customization.yml").read_text(encoding="utf-8")
    continental_values = {}
    for key in ("continental-offset", "continental-scale", "continental-spread"):
        matches = re.findall(rf"(?m)^{re.escape(key)}:\s*([^#\r\n]+)", customization_text)
        require(len(matches) == 1, f"{key}: expected exactly one active customization value")
        try:
            continental_values[key] = float(matches[0].strip())
        except ValueError as exc:
            raise SystemExit(f"STAGE50 FAIL: {key}: invalid numeric value {matches[0]!r}") from exc
    require(continental_values["continental-offset"] == 0,
            "continental-offset must remain at the runtime-probed value 0")
    require(continental_values["continental-scale"] == 2.0,
            "continental-scale must remain 2.0 for coherent large landmasses")
    require(continental_values["continental-spread"] == 1.0,
            "continental-spread must remain 1.0 to preserve the pinned continental value range")
    target_land_fraction_percent = 50.0 * (continental_values["continental-offset"] + 1.0)

    # Surface discoveries must not be restricted to the handful of new
    # temperate fantasy biomes. The overlay injects sparse medieval discovery
    # features into all concrete land biomes across climates.
    worldwide_land_features = (
        "FANTASY_FLOATING_ISLANDS",
        "FANTASY_RUINED_WATCHTOWERS",
        "FANTASY_CASTLE_KEEPS",
        "FANTASY_ANCIENT_SANCTUARIES",
        "FANTASY_VILLAGES",
        "FANTASY_HOMESTEADS",
        "FANTASY_ANCIENT_CITIES",
        "FANTASY_LAKES",
        "FANTASY_WATER_BRIDGES",
    )
    worldwide_land_feature_stages = {
        "FANTASY_FLOATING_ISLANDS": "landforms",
        "FANTASY_RUINED_WATCHTOWERS": "structures",
        "FANTASY_CASTLE_KEEPS": "structures",
        "FANTASY_ANCIENT_SANCTUARIES": "structures",
        "FANTASY_VILLAGES": "structures",
        "FANTASY_HOMESTEADS": "structures",
        "FANTASY_ANCIENT_CITIES": "structures",
        "FANTASY_LAKES": "structures",
        "FANTASY_WATER_BRIDGES": "structures",
    }
    manifest_surface_scope = manifest.get("surface_feature_scope", {})
    require(set(manifest_surface_scope.get("feature_roots", [])) == set(worldwide_land_features),
            "manifest worldwide surface feature roots differ from the installed land-biome overlay")
    regional_sites = {
        "FANTASY_WINDMILLS": {"TEMPERATE_GRASSLAND", "FANTASY_WHISPERING_PLAINS"},
        "FANTASY_AMPHITHEATRES": {"XERIC_SHRUBLAND", "DRYBRUSH", "GRASS_SAVANNA"},
        "FANTASY_SNOW_SHELTERS": {"TUNDRA", "SNOWY_PLAINS"},
        "FANTASY_ASTRAL_GATES": {"ENCHANTED_GROVE", "CRYSTAL_HIGHLANDS"},
        "FANTASY_CARAVAN_CAMPS": {"SAVANNA", "GRASS_SAVANNA", "XERIC_SHRUBLAND"},
        "FANTASY_AQUEDUCTS": {"ANCIENT_HIGHLANDS", "MESQUITE_RIFTS"},
        "FANTASY_SAWMILLS": {"OAK_FOREST", "BROADLEAF_FOREST"},
        "FANTASY_MOON_PAVILIONS": {"SAKURA_GROVE"},
        "FANTASY_WITCH_HUTS": {"DARK_FOREST", "SWAMP"},
        "FANTASY_STONE_CIRCLES": {"WOODED_BUTTES", "ROCKY_GRASSLAND"},
        "FANTASY_SUN_TOMBS": {"DESERT"},
        "FANTASY_BURIAL_MOUNDS": {"COLD_STEPPE"},
        "FANTASY_FORGES": {"ROCKY_GRASSLAND"},
        "FANTASY_GLASSHOUSES": {"FLOWERING_FOREST"},
        "FANTASY_TIMBER_STOCKADES": {"PINE_BARRENS"},
        "FANTASY_SMOKEHOUSES": {"SNOWY_TAIGA"},
        "FANTASY_HUNTING_LODGES": {"TAIGA_CLEARING"},
        "FANTASY_HAY_BARNS": {"SUNFLOWER_PRAIRIE"},
        "FANTASY_BEACHED_CUTTERS": {"PALM_BEACH"},
        "FANTASY_SALT_PANS": {"SHALE_BEACH"},
        "FANTASY_ALPINE_CHAPELS": {"SNOWY_MOUNTAINS"},
        "FANTASY_STAR_DOMES": {"DIKSAM_PLATEAU"},
        "FANTASY_QUARRY_CRANES": {"XERIC_MOUNTAINS"},
        "FANTASY_MOUNTAIN_VIADUCTS": {"TEMPERATE_ALPHA_MOUNTAINS"},
        "FANTASY_BELL_TOWERS": {"MOUNTAINS"},
        "FANTASY_TERMITE_CATHEDRALS": {"SAVANNA_OVERHANGS"},
        "FANTASY_RAISED_GRANARIES": {"WET_SAVANNA"},
        "FANTASY_ORCHID_CLOISTERS": {"CLOUD_FOREST"},
        "FANTASY_CAMEL_CORRALS": {"DESERT_TERRACES"},
        "FANTASY_SANDSTONE_MAZES": {"ROCKY_DESERT"},
        "FANTASY_FALCON_ROOSTS": {"STEPPE"},
        "FANTASY_JOUSTING_FIELDS": {"PRAIRIE"},
        "FANTASY_ICE_DOCKS": {"FROZEN_BEACH"},
        "FANTASY_NET_LOFTS": {"BEACH"},
        "FANTASY_BASALT_FURNACES": {"BLACK_SAND_BEACH"},
        "FANTASY_STEPPED_ZIGGURATS": {"TROPICAL_RAINFOREST"},
        "FANTASY_RIVER_WEIRS": {"TROPICAL_FLOODPLAIN"},
        "FANTASY_BAMBOO_DOJOS": {"BAMBOO_JUNGLE"},
        "FANTASY_HANGING_GARDENS": {"OVERGROWN_CLIFFS"},
        "FANTASY_RAIN_COURTS": {"MONSOON_FOREST"},
        "FANTASY_POTTER_WORKSHOPS": {"DRY_WOODLANDS"},
        "FANTASY_GLACIER_RIFTS": {"LAND_GLACIER"},
        "FANTASY_CARAVAN_SLEDS": {"SNOWY_DUNES"},
        "FANTASY_SALT_BLOSSOM_FIELDS": {"SALT_FLATS"},
        "FANTASY_CANYON_STATIONS": {"BADLANDS_BUTTES"},
        "FANTASY_SAND_ORACLES": {"DESERT_PILLARS"},
        "FANTASY_WOODLAND_SCHOOLS": {"ASPEN_FOREST"},
        "FANTASY_FUR_TRADERS": {"TAIGA"},
        "FANTASY_CANOPY_WALKS": {"SEQUOIA_FOREST"},
        "FANTASY_SPORE_GARDENS": {"TROPICAL_MUSHROOM_FIELDS"},
        "FANTASY_GATEHOUSES": {"HIGHLANDS"},
        "FANTASY_BANDIT_DENS": {"BADLANDS"},
        "FANTASY_SUNDIAL_PLAZAS": {"DESERT_SPIKES"},
        "FANTASY_OLIVE_PRESSES": {"CHAPARRAL"},
        "FANTASY_PEAT_CUTTINGS": {"MOORLAND"},
        "FANTASY_APOTHECARY_HALLS": {"AZALEA_FOREST"},
        "FANTASY_ROPE_BRIDGES": {"TEMPERATE_RAINFOREST"},
        "FANTASY_PAPER_MILLS": {"BIRCH_FOREST"},
        "FANTASY_WINTER_ARENAS": {"SNOWY_MEADOW"},
        "FANTASY_RANGER_OUTPOSTS": {"MONTANE_FOREST"},
        "FANTASY_RESIN_DISTILLERYS": {"PINE_CANOPY"},
        "FANTASY_ARCHERY_RANGES": {"FIR_FIELDS"},
        "FANTASY_ANCIENT_RIB_VAULTS": {"BOREAL_SHRUBLAND"},
        "FANTASY_FISHING_BLINDS": {"FROZEN_MARSH"},
        "FANTASY_CLIFF_SIGNALS": {"ROCKY_ARCHIPELAGO"},
        "FANTASY_WIND_HARPS": {"ARID_SPIKES"},
        "FANTASY_TAR_EXTRACTORS": {"TAR_PITS"},
        "FANTASY_AVALANCHE_SHELTERS": {"SNOWY_BADLANDS"},
        "FANTASY_HUNTING_PITS": {"DRY_FIR_FIELDS"},
        "FANTASY_DRAGON_ROOSTS": {"FIRMIHIN_FOREST"},
        "FANTASY_MIRAGE_POOLS": {"PEARLESCENT_DESERT"},
        "FANTASY_TOLL_BARRIERS": {"TEMPERATE_OVERPASS"},
        "FANTASY_CHARCOAL_DEPOTS": {"DENSELY_WOODED_HIGHLANDS"},
        "FANTASY_CLIFF_DWELLINGS": {"FANTASY_CANYONLANDS"},
        "FANTASY_FAIRY_RINGS": {"ENCHANTED_GROVE"},
        "FANTASY_PRISM_ENGINES": {"CRYSTAL_HIGHLANDS"},
        "FANTASY_OATH_HALLS": {"ANCIENT_HIGHLANDS"},
        "FANTASY_SNOW_LABYRINTHS": {"SNOWY_BIRCH_FOREST"},
        "FANTASY_TIDAL_TRAPS": {"MUDDY_COASTS"},
        "FANTASY_REED_WEAVERS": {"MARSH"},
        "FANTASY_MANGROVE_BOARDWALKS": {"MANGROVE_SWAMP"},
        "FANTASY_WRECKERS_COVES": {"ROCKY_SEA_CAVES"},
        "FANTASY_SEA_ORGANS": {"TEMPERATE_SEA_ARCHES"},
        "FANTASY_SPRING_BATHHOUSES": {"TRAVERTINE_TERRACES"},
        "FANTASY_CACAO_DRYERS": {"JUNGLE"},
        "FANTASY_JAGUAR_COURTS": {"ROCKY_JUNGLE"},
        "FANTASY_POLAR_SURVEY_CAMPS": {"ICE_CAPS"},
        "FANTASY_AVALANCHE_FENCES": {"SNOWY_TUFF_MOUNTAINS"},
        "FANTASY_DARK_CITADELS": {"SNOWY_BLACKSTONE_MOUNTAINS"},
        "FANTASY_HIDE_TANNERYS": {"TUNDRA"},
        "FANTASY_SPORE_BELLS": {"POLAR_MUSHROOM_FIELDS"},
        "FANTASY_CARAVANSERAIS": {"RED_DESERT"},
        "FANTASY_OIL_CISTERNS": {"RED_DRY_PALM_FOREST"},
        "FANTASY_TREE_FORTS": {"WOODED_BUTTES"},
        "FANTASY_SKY_BURIALS": {"DRY_TEMPERATE_MOUNTAINS"},
        "FANTASY_RUNE_LIBRARYS": {"FANTASY_WHISPERING_VALLEYS"},
        "FANTASY_HARVEST_FAIRS": {"FANTASY_WHISPERING_PLAINS"},
        "FANTASY_ICE_BOATHOUSES": {"SNOWY_SEA_CAVES"},
        "FANTASY_CLIFF_KILNS": {"TERRACOTTA_SEA_CAVES"},
        "FANTASY_PEARL_DIVER_CAMPS": {"SANDSTONE_ARCHIPELAGO"},
        "FANTASY_TIDAL_CLOCKS": {"TIDAL_GROTTO_CLIFFS"},
        "FANTASY_COASTAL_BEACONS": {"SHALE_BEACH", "SHRUB_BEACH", "PALM_BEACH"},
        "FANTASY_GRAIN_MARKETS": {"TEMPERATE_GRASSLAND", "FANTASY_WHISPERING_PLAINS", "OAK_SAVANNA"},
    }
    actual = {}
    for path in (config / "biomes").rglob("*.yml"):
        text = path.read_text(encoding="utf-8")
        for root in SUBSURFACE_SITES:
            if root not in text:
                continue
            profile = yaml.safe_load(text)
            require(root not in actual and profile["features"]["structures"].count(root) == 1,
                    f"{root}: repeated or misplaced structure")
            actual[root] = profile["id"]
    require(actual == SUBSURFACE_SITES, f"Unexpected subsurface routes {actual}")
    installed_sites = {key: set() for key in regional_sites}
    worldwide_land_biome_count = 0
    for biome_path in sorted((config / "biomes" / "land").rglob("*.yml")):
        biome_text = biome_path.read_text(encoding="utf-8")
        if re.search(r"(?m)^type:\s*BIOME\s*$", biome_text) is None:
            continue
        if re.search(r"(?m)^abstract:\s*true\s*$", biome_text) is not None:
            continue
        for feature_id, stage in worldwide_land_feature_stages.items():
            stage_match = re.search(rf"(?ms)^  {stage}:\s*\n((?:(?!^  [A-Za-z0-9_-]+:).)*)", biome_text)
            require(stage_match is not None and re.search(rf"(?m)^    - {feature_id}\s*$", stage_match.group(1)) is not None,
                    f"{biome_path.relative_to(config)}: worldwide {stage} feature {feature_id} missing")
        for root in regional_sites:
            if root in biome_text:
                profile = yaml.safe_load(biome_text)
                require(profile["features"]["structures"].count(root) == 1, f"{root}: duplicate or misplaced route")
                installed_sites[root].add(profile["id"])
        worldwide_land_biome_count += 1
    require(installed_sites == regional_sites, f"Unexpected regional sites {installed_sites}")
    require(worldwide_land_biome_count >= 100,
            f"worldwide medieval feature wiring covers only {worldwide_land_biome_count} land biomes")
    for biome_id, relative_path in EXPECTED_BIOMES.items():
        biome_path = config / relative_path
        require(biome_path.is_file(), f"{biome_id}: biome config missing")
        biome_data = yaml.safe_load(biome_path.read_text(encoding="utf-8")) or {}
        require(biome_data.get("id") == biome_id and biome_data.get("type") == "BIOME",
                f"{biome_id}: biome definition has an invalid id/type")
        require(biome_data.get("color") == f"$biomes/colors.yml:{biome_id}",
                f"{biome_id}: biome color reference is missing")
    colors_text = (config / "biomes" / "colors.yml").read_text(encoding="utf-8")
    climate_text = (config / "biome-distribution" / "stages" / "set_biomes_in_climates.yml").read_text(encoding="utf-8")
    for biome_id in EXPECTED_BIOMES:
        require(re.search(rf"(?m)^{biome_id}:\s*0x[0-9a-fA-F]+$", colors_text) is not None,
                f"{biome_id}: color palette entry missing")
    for biome_id in EXPECTED_SURFACE_BIOMES:
        require(re.search(rf"(?m)^\s+- {biome_id}: 1$", climate_text) is not None,
                f"{biome_id}: climate distribution entry missing")

    for bucket in ("temperate-hot-flat", "temperate-warm-flat", "temperate-cold-flat"):
        bucket_match = re.search(
            rf"(?m)^      {re.escape(bucket)}:\n((?:        - [^\n]+\n)+)",
            climate_text,
        )
        require(bucket_match is not None and
                re.search(r"(?m)^        - FANTASY_WHISPERING_PLAINS: 1$", bucket_match.group(1)) is not None,
                f"FANTASY_WHISPERING_PLAINS: flat elevation climate bucket {bucket} missing")
    for bucket in ("temperate-hot", "temperate-warm"):
        bucket_match = re.search(
            rf"(?m)^      {re.escape(bucket)}:\n((?:        - [^\n]+\n)+)",
            climate_text,
        )
        require(bucket_match is not None and
                re.search(r"(?m)^        - ENCHANTED_GROVE_SUBTROPICAL: 1$", bucket_match.group(1)) is not None,
                f"ENCHANTED_GROVE_SUBTROPICAL: suitable climate bucket {bucket} missing")
    cold_bucket = re.search(
        r"(?m)^      temperate-cold:\n((?:        - [^\n]+\n)+)",
        climate_text,
    )
    require(cold_bucket is not None and
            re.search(r"(?m)^        - ENCHANTED_GROVE_SUBTROPICAL:", cold_bucket.group(1)) is None,
            "ENCHANTED_GROVE_SUBTROPICAL must not be assigned to the cold temperate bucket")
    cave_extrusion = (config / "biome-distribution" / "extrusions" / "add_cave_biomes.yml").read_text(encoding="utf-8")
    land_caves_match = re.search(
        r"(?ms)^  - type: REPLACE\n(?:(?!^  - type: REPLACE\n).)*?^    from: LAND_CAVES\n"
        r"(?:(?!^  - type: REPLACE\n).)*?(?=^  - type: REPLACE\n|\Z)",
        cave_extrusion,
    )
    require(land_caves_match is not None,
            "pinned LAND_CAVES replacement block is missing or ambiguous")
    land_caves_block = land_caves_match.group(0)
    for cave_id in ("FANTASY_CRYSTAL_CAVES", "FANTASY_MOSS_GROTTO", "FANTASY_DEEPSLATE_ABYSS"):
        require(re.search(rf"(?m)^\s+- {cave_id}: 1$", land_caves_block) is not None,
                f"{cave_id}: LAND_CAVES extrusion entry missing from LAND_CAVES block")

    cave_biome = yaml.safe_load((config / EXPECTED_BIOMES["FANTASY_CRYSTAL_CAVES"]).read_text(encoding="utf-8")) or {}
    require({"CAVE", "BASE"}.issubset(set(cave_biome.get("extends", []))),
            "FANTASY_CRYSTAL_CAVES: CAVE/BASE inheritance missing")
    cave_features = cave_biome.get("features", {})
    require("LUSH_CAVE_WATER_POOLS" not in cave_features.get("preprocessors", []),
            "FANTASY_CRYSTAL_CAVES: clay-dependent lush-cave water pools cannot target ancient-cave palette")
    require("FANTASY_CRYSTAL_CLUSTERS" in cave_features.get("landforms", []),
            "FANTASY_CRYSTAL_CAVES: crystal clusters missing")
    for feature_id in ("CAVE_SPORE_BLOSSOMS", "CAVE_GLOW_BERRIES", "SMALL_DRIPLEAF_CAVES", "BIG_DRIPLEAF_CAVES"):
        require(feature_id in cave_features.get("flora", []),
                f"FANTASY_CRYSTAL_CAVES: native cave flora {feature_id} missing")
    base_biome = yaml.safe_load((config / "biomes/abstract/base.yml").read_text(encoding="utf-8")) or {}
    require("CAVE_GLOW_LICHEN" in base_biome.get("features", {}).get("global-preprocessors", []),
            "pinned BASE must retain the global CAVE_GLOW_LICHEN route")
    for relative, delegate in (("biomes/land/polar/tundra/plain/snowy_plains.yml", "minecraft:snowy_slopes"),
                              ("biomes/land/maritime/frozen/frozen_archipelago.yml", "minecraft:frozen_river")):
        native_profile = yaml.safe_load((config / relative).read_text(encoding="utf-8")) or {}
        require(native_profile.get("vanilla") == delegate,
                f"{native_profile.get('id', relative)}: cold Bedrock delegate mapping is incompatible")
    for cave_id in ("FANTASY_CRYSTAL_CAVES", "FANTASY_MOSS_GROTTO"):
        cave_data = yaml.safe_load((config / EXPECTED_BIOMES[cave_id]).read_text(encoding="utf-8")) or {}
        require("CAVE_GLOW_LICHEN" not in cave_data.get("features", {}).get("flora", []),
                f"{cave_id}: duplicate CAVE_GLOW_LICHEN direct route")
    for feature_id in ("FANTASY_UNDERGROUND_CRYPTS", "FANTASY_UNDERGROUND_HALLS", "FANTASY_UNDERGROUND_CATACOMBS"):
        require(feature_id in cave_features.get("structures", []),
                f"FANTASY_CRYSTAL_CAVES: underground landmark {feature_id} missing")

    moss_grotto = yaml.safe_load((config / EXPECTED_BIOMES["FANTASY_MOSS_GROTTO"]).read_text(encoding="utf-8")) or {}
    require({"CAVE", "BASE"}.issubset(set(moss_grotto.get("extends", []))),
            "FANTASY_MOSS_GROTTO: CAVE/BASE inheritance missing")
    moss_features = moss_grotto.get("features", {})
    require("LUSH_CAVE_WATER_POOLS" in moss_features.get("preprocessors", []),
            "FANTASY_MOSS_GROTTO: native water pools missing")
    lush_palette = yaml.safe_load((config / "palettes/cave/lush-caves/lush_caves.yml").read_text(encoding="utf-8")) or {}
    require("minecraft:clay" in str(lush_palette) and "minecraft:moss_block" in str(lush_palette),
            "FANTASY_MOSS_GROTTO: lush palette no longer supplies water-pool/dripleaf substrates")
    for feature_id in ("GREAT_AZALEA_TREES", "MOSS_CARPET", "CAVE_GLOW_BERRIES",
                       "CAVE_SPORE_BLOSSOMS", "SMALL_DRIPLEAF_CAVES", "BIG_DRIPLEAF_CAVES"):
        require(feature_id in moss_features.get("landforms", []) + moss_features.get("flora", []),
                f"FANTASY_MOSS_GROTTO: native lush-cave feature {feature_id} missing")

    abyss = yaml.safe_load((config / EXPECTED_BIOMES["FANTASY_DEEPSLATE_ABYSS"]).read_text(encoding="utf-8")) or {}
    require({"CAVE", "BASE"}.issubset(set(abyss.get("extends", []))),
            "FANTASY_DEEPSLATE_ABYSS: CAVE/BASE inheritance missing")
    abyss_features = abyss.get("features", {})
    require(any("ANCIENT_CAVES_DEEPSLATE" in entry for entry in (abyss.get("palette") or [])),
            "FANTASY_DEEPSLATE_ABYSS: deepslate palette missing")
    for feature_id in ("FOSSILS", "FANTASY_CRYSTAL_CLUSTERS"):
        require(feature_id in abyss_features.get("landforms", []),
                f"FANTASY_DEEPSLATE_ABYSS: landform {feature_id} missing")
    for feature_id in ("TRIAL_RUIN_REMNANTS", "SUSPICIOUS_SAND", "SUSPICIOUS_GRAVEL"):
        require(feature_id in abyss_features.get("postprocessors", []),
                f"FANTASY_DEEPSLATE_ABYSS: ancient cave processor {feature_id} missing")
    for feature_id in ("FANTASY_UNDERGROUND_CRYPTS", "FANTASY_UNDERGROUND_CATACOMBS"):
        require(feature_id in abyss_features.get("structures", []),
                f"FANTASY_DEEPSLATE_ABYSS: underground landmark {feature_id} missing")

    # Validate that large underground structures fit a real chamber, not arbitrary stone.
    underground_clearance = {
        "underground_crypts.yml": (5, 6),
        "underground_halls.yml": (4, 5),
        "underground_catacombs.yml": (6, 7),
    }
    for feature_file, (air_depth, floor_depth) in underground_clearance.items():
        feature_data = yaml.safe_load((config / "features" / "fantasy" / feature_file).read_text(encoding="utf-8")) or {}
        locators = feature_data.get("locator", {}).get("locators", [])
        pattern_locator = next((entry for entry in locators if entry.get("type") == "PATTERN"), None)
        adjacent_locator = next((entry for entry in locators if entry.get("type") == "ADJACENT_PATTERN"), None)
        require(pattern_locator is not None, f"{feature_file}: PATTERN locator missing")
        require(adjacent_locator is not None,
                f"{feature_file}: ADJACENT_PATTERN must require a natural cave opening beside the anchor")
        adjacent_pattern = adjacent_locator.get("pattern", {})
        require(adjacent_pattern.get("type") == "MATCH_AIR",
                f"{feature_file}: adjacent cave locator must match air")
        require(adjacent_locator.get("match-all", False) is False,
                f"{feature_file}: at least one cardinal cave-air neighbor must be sufficient")
        expected_adjacent_ranges = {
            "underground_catacombs.yml": (-5, -2),
            "underground_halls.yml": (-3, 0),
            "underground_crypts.yml": (-3, -1),
        }
        expected_adjacent_range = expected_adjacent_ranges[feature_file]
        require(adjacent_pattern.get("offset") == {
                    "min": expected_adjacent_range[0], "max": expected_adjacent_range[1]},
                f"{feature_file}: adjacent air clearance does not match the authored entrance height")
        patterns = pattern_locator.get("pattern", {}).get("patterns", [])
        pattern_pairs = {(entry.get("type"), entry.get("offset")) for entry in patterns}
        require(("MATCH_SOLID", 0) in pattern_pairs,
                f"{feature_file}: solid ceiling anchor missing")
        for depth in range(1, air_depth + 1):
            require(("MATCH_AIR", -depth) in pattern_pairs,
                    f"{feature_file}: chamber clearance at offset -{depth} missing")
        require(("MATCH_SOLID", -floor_depth) in pattern_pairs,
                f"{feature_file}: solid chamber floor at offset -{floor_depth} missing")

    meta_text = (config / "meta.yml").read_text(encoding="utf-8")
    floating_anchor = re.search(r"(?m)^floating-island-max-y:\s*(\d+)", meta_text)
    require(floating_anchor is not None, "floating-island-max-y metadata key missing")
    floating_script = (config / "structures" / "fantasy" / "fantasy_floating_island.tesf").read_text(encoding="utf-8")
    floating_y = [int(value) for value in re.findall(r"block\(-?\d+,\s*(-?\d+),\s*-?\d+,", floating_script)]
    require(bool(floating_y), "floating island script has no literal block coordinates")
    require(int(floating_anchor.group(1)) + max(floating_y) <= 280,
            "floating island geometry can exceed the configured world ceiling Y=280")

    for biome_id in ("ENCHANTED_GROVE", "ENCHANTED_GROVE_SUBTROPICAL"):
        biome_data = yaml.safe_load((config / EXPECTED_BIOMES[biome_id]).read_text(encoding="utf-8")) or {}
        structure_features = biome_data.get("features", {}).get("structures", [])
        require("FANTASY_VILLAGES" in structure_features,
                f"{biome_id}: medieval village feature is not wired into the biome")

    require("FANTASY_CHARCOAL_KILNS" in (yaml.safe_load((config / EXPECTED_BIOMES["ENCHANTED_GROVE"]).read_text(encoding="utf-8")) or {}).get("features", {}).get("structures", []),
            "ENCHANTED_GROVE: charcoal kiln feature is not wired")
    kiln_data = yaml.safe_load((config / "features" / "fantasy" / "charcoal_kilns.yml").read_text(encoding="utf-8")) or {}
    require(kiln_data.get("id") == "FANTASY_CHARCOAL_KILNS", "charcoal kiln feature ID mismatch")
    kiln_distribution = kiln_data.get("distributor", {})
    require(kiln_distribution.get("type") == "PADDED_GRID"
            and (kiln_distribution.get("width"), kiln_distribution.get("padding")) == (768, 192),
            "charcoal kiln must remain a low-frequency separated surface landmark")
    kiln_script = (config / "structures" / "fantasy" / "fantasy_charcoal_kiln.tesf").read_text(encoding="utf-8")
    kiln_writes = {(int(x), int(y), int(z)): block for x, y, z, block in re.findall(
        r'block\((-?\d+),\s*(-?\d+),\s*(-?\d+),\s*"(minecraft:[a-z0-9_]+)"\);', kiln_script)}
    require(kiln_writes.get((3, 1, 0)) is None and kiln_writes.get((3, 2, 0)) is None,
            "charcoal kiln furnace arch must retain a two-block entrance")
    require(kiln_writes.get((0, 8, 0)) == "minecraft:bricks",
            "charcoal kiln chimney must terminate at Y=8")
    require({"minecraft:bricks", "minecraft:stone_bricks", "minecraft:spruce_log", "minecraft:coal_block"}
            <= set(kiln_writes.values()), "charcoal kiln is missing distinct masonry, timber or charcoal materials")
    require(len(kiln_writes) == len(re.findall(r'(?m)^block\(', kiln_script)),
            "charcoal kiln script contains duplicate coordinates")

    for biome_id in ("ENCHANTED_GROVE", "FANTASY_CANYONLANDS"):
        biome_data = yaml.safe_load((config / EXPECTED_BIOMES[biome_id]).read_text(encoding="utf-8")) or {}
        structure_features = biome_data.get("features", {}).get("structures", [])
        require("FANTASY_LAKES" in structure_features,
                f"{biome_id}: natural lake feature is not wired into the biome")

    for biome, stage, feature in (
        ("ANCIENT_HIGHLANDS", "flora", "FERNS"),
        ("CRYSTAL_HIGHLANDS", "trees", "SPARSE_FALLEN_OAK_TREES"),
        ("FANTASY_CANYONLANDS", "landforms", "SMALL_SANDSTONE_BOULDER_PATCHES"),
    ):
        profile = yaml.safe_load((config / EXPECTED_BIOMES[biome]).read_text(encoding="utf-8"))
        require(profile["features"][stage].count(feature) == 1, f"{biome}: missing or duplicate {feature}")

    plains_data = yaml.safe_load((config / EXPECTED_BIOMES["FANTASY_WHISPERING_PLAINS"]).read_text(encoding="utf-8")) or {}
    require("EQ_FLAT_BUMPY" in plains_data.get("extends", []),
            "FANTASY_WHISPERING_PLAINS: pinned EQ_FLAT_BUMPY terrain inheritance missing")
    require(plains_data["features"]["trees"].count("SPARSE_OAK_TREES") == 1, "Whispering Plains sparse oak route")
    plains_structures = plains_data.get("features", {}).get("structures", [])
    for feature_id in ("FANTASY_LAKES", "FANTASY_VILLAGES", "FANTASY_HOMESTEADS", "FANTASY_WATER_BRIDGES"):
        require(feature_id in plains_structures,
                f"FANTASY_WHISPERING_PLAINS: {feature_id} is not wired")

    valleys_data = yaml.safe_load((config / EXPECTED_BIOMES["FANTASY_WHISPERING_VALLEYS"]).read_text(encoding="utf-8")) or {}
    require("EQ_ERODED_MOUNTAINS" in valleys_data.get("extends", []),
            "FANTASY_WHISPERING_VALLEYS: pinned EQ_ERODED_MOUNTAINS terrain inheritance missing")
    require("USE_RIVER" in valleys_data.get("tags", []),
            "FANTASY_WHISPERING_VALLEYS: river integration tag missing")
    valleys_features = valleys_data.get("features", {})
    require(valleys_features["landforms"].count("SMALL_MOSSY_BOULDER_PATCHES") == 1, "Whispering Valleys boulder route")
    require("TRAVERTINE_WATER" in valleys_features.get("preprocessors", []),
            "FANTASY_WHISPERING_VALLEYS: waterfall water preprocessor missing")
    require("TRAVERTINE_WATERFALLS" in valleys_features.get("postprocessors", []),
            "FANTASY_WHISPERING_VALLEYS: waterfall postprocessor missing")
    for feature_id in ("FANTASY_LAKES", "FANTASY_VILLAGES", "FANTASY_WATER_BRIDGES", "FANTASY_RUINED_WATCHTOWERS", "FANTASY_ANCIENT_SANCTUARIES"):
        require(feature_id in valleys_features.get("structures", []),
                f"FANTASY_WHISPERING_VALLEYS: {feature_id} is not wired")

    for biome_id in ("ANCIENT_HIGHLANDS", "ANCIENT_HIGHLANDS_MEDITERRANEAN"):
        biome_data = yaml.safe_load((config / EXPECTED_BIOMES[biome_id]).read_text(encoding="utf-8")) or {}
        structure_features = biome_data.get("features", {}).get("structures", [])
        require("FANTASY_ANCIENT_CITIES" in structure_features,
                f"{biome_id}: ancient city feature is not wired into the biome")

    canyon_data = yaml.safe_load((config / EXPECTED_BIOMES["FANTASY_CANYONLANDS"]).read_text(encoding="utf-8")) or {}
    require("EQ_ROCKY_BUTTES" in canyon_data.get("extends", []),
            "FANTASY_CANYONLANDS: pinned EQ_ROCKY_BUTTES terrain inheritance missing")
    require("USE_RIVER" in canyon_data.get("tags", []),
            "FANTASY_CANYONLANDS: river integration tag missing")
    canyon_features = canyon_data.get("features", {})
    canyon_landforms = canyon_features.get("landforms", [])
    canyon_structures = canyon_features.get("structures", [])
    require("FANTASY_CRYSTAL_CLUSTERS" in canyon_landforms,
            "FANTASY_CANYONLANDS: crystal landform feature missing")
    for feature_id in ("FANTASY_ANCIENT_CITIES", "FANTASY_RUINED_WATCHTOWERS", "FANTASY_WATER_BRIDGES"):
        require(feature_id in canyon_structures,
                f"FANTASY_CANYONLANDS: {feature_id} is not wired")

    require("BADLANDS_WAVY_STRATA" in (config / "biomes" / "abstract" / "terrain" / "land" / "eq_rocky_buttes.yml").read_text(encoding="utf-8") or
            "BADLANDS_WAVY_STRATA" in (config / "biomes" / "land" / "dry" / "desert" / "red" / "badlands_buttes.yml").read_text(encoding="utf-8"),
            "FANTASY_CANYONLANDS: expected pinned badlands strata dependency missing")

    script_records = {
        item.get("id"): item for item in inventory.get("scripts", [])
    }
    catalog_ids = set(re.findall(r'Map\.entry\("([^"]+)", profile\("', catalog))
    feature_root_ids = {
        structure_id
        for feature in inventory.get("features", [])
        for structure_id in feature.get("structure_ids", [])
        if isinstance(structure_id, str)
    }

    # Cave landmarks are anchored to a solid ceiling with open cave air beneath.
    for feature_id in CAVE_LANDMARK_FEATURES:
        matches = []
        for feature_path in sorted((config / "features" / "fantasy").glob("*.yml")):
            feature_data = yaml.safe_load(feature_path.read_text(encoding="utf-8")) or {}
            if feature_data.get("id") == feature_id:
                matches.append(feature_data)
        require(len(matches) == 1, f"{feature_id}: expected exactly one cave landmark feature")
        locator = matches[0].get("locator", {})
        locators = locator.get("locators", []) if isinstance(locator, dict) else []
        random_locator = next((item for item in locators if item.get("type") == "RANDOM"), {})
        pattern_locator = next((item for item in locators if item.get("type") == "PATTERN"), {})
        pattern = pattern_locator.get("pattern", {}) if isinstance(pattern_locator, dict) else {}
        patterns = pattern.get("patterns", []) if isinstance(pattern, dict) else []
        require(random_locator.get("amount") == 12,
                f"{feature_id}: must sample twelve candidate cave heights")
        require(any(item.get("type") == "MATCH_SOLID" and item.get("offset") == 0 for item in patterns),
                f"{feature_id}: solid ceiling anchor missing")
        require(any(item.get("type") == "MATCH_AIR" and item.get("offset") == -1 for item in patterns),
                f"{feature_id}: open cave clearance below anchor missing")

    checks = []
    by_id = {}
    for path in sorted((config / "features" / "fantasy").glob("*.yml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        by_id.setdefault(data.get("id"), []).append((path, data))
    for feature_id, structure_id in EXPECTED.items():
        matched = by_id.get(feature_id, [])
        require(len(matched) == 1, f"{feature_id}: expected exactly one YAML feature definition")
        path, data = matched[0]
        require(data.get("type") == "FEATURE", f"{feature_id}: type must be FEATURE")
        if feature_id in SUBSURFACE_SITES:
            sea = SUBSURFACE_SITES[feature_id] in SEABED_SITES
            top = EXPECTED_FANTASY_BOUNDS[structure_id][4]
            span = {"min": "${meta.yml:bottom-y} + 8",
                    "max": "${meta.yml:ocean-level} - " + str(top + 2 if sea else 12)}
            footing = {"type": "MATCH_SOLID", "offset": -1}
            column = [{"type": "MATCH", "block": "minecraft:water", "offset": y}
                      if sea else {"type": "MATCH_AIR", "offset": y} for y in range(top + 1)]
            expected = {"type": "AND", "locators": [
                {"type": "PATTERN", "range": span,
                 "pattern": {"type": "AND", "patterns": [footing, *column]}},
                {"type": "ADJACENT_PATTERN", "range": span, "match-all": True, "pattern": footing}
            ]}
            require(data.get("locator") == expected, f"{feature_id}: unsafe substrate or clearance")
        if feature_id in SURFACE_SUPPORT_FEATURES:
            locator = data.get("locator", {})
            locators = locator.get("locators", []) if isinstance(locator, dict) else []
            surface_locator = next((item for item in locators if item.get("type") == "SURFACE"), {})
            adjacent_locator = next((item for item in locators if item.get("type") == "ADJACENT_PATTERN"), {})
            support_pattern = adjacent_locator.get("pattern", {}) if isinstance(adjacent_locator, dict) else {}
            require(locator.get("type") == "AND",
                    f"{feature_id}: surface and footing locators must be intersected")
            require(surface_locator.get("type") == "SURFACE",
                    f"{feature_id}: surface locator missing")
            require(adjacent_locator.get("type") == "ADJACENT_PATTERN",
                    f"{feature_id}: four-sided footing locator missing")
            require(adjacent_locator.get("match-all") is True,
                    f"{feature_id}: all four cardinal support columns must match")
            require(support_pattern.get("type") == "MATCH_SOLID"
                    and support_pattern.get("offset") == -1,
                    f"{feature_id}: each cardinal neighbor must have solid ground immediately below the surface")
            require(adjacent_locator.get("range") == surface_locator.get("range"),
                    f"{feature_id}: footing and surface locator search ranges must match")
        if feature_id == "FANTASY_WATER_BRIDGES":
            locator = data.get("locator", {})
            water_range = locator.get("range", {}) if isinstance(locator, dict) else {}
            water_pattern = locator.get("pattern", {}) if isinstance(locator, dict) else {}
            require(locator.get("type") == "PATTERN",
                    "FANTASY_WATER_BRIDGES: water-surface pattern locator missing")
            require(water_range.get("min") == "${meta.yml:ocean-level} - 1"
                    and water_range.get("max") == "$meta.yml:top-y",
                    "FANTASY_WATER_BRIDGES: locator must search from sea level through elevated surface rivers")
            require(water_pattern.get("type") == "MATCH"
                    and water_pattern.get("block") == "minecraft:water"
                    and water_pattern.get("offset") == 0,
                    "FANTASY_WATER_BRIDGES: locator must anchor directly on a water block")
        if EXPECTED_DISTRIBUTOR_LAYOUTS[feature_id] == (944, 128):
            require(data["distributor"] == {"type": "PADDED_GRID", "width": 944, "padding": 128, "salt": 48600},
                    f"{feature_id}: unexpected underwater or cave grid")
        if EXPECTED_DISTRIBUTOR_LAYOUTS[feature_id] == (1088, 128):
            require(data["distributor"] == {"type": "PADDED_GRID", "width": 1088, "padding": 128, "salt": 48500},
                    f"{feature_id}: must share the regional grid to avoid competing anchors")
        grid_layouts = padded_grid_layouts(data.get("distributor", {}))
        require(EXPECTED_DISTRIBUTOR_LAYOUTS[feature_id] in grid_layouts,
                f"{feature_id}: expected PADDED_GRID layout {EXPECTED_DISTRIBUTOR_LAYOUTS[feature_id]}, found {grid_layouts}")
        structure_config = data.get("structures")
        require(isinstance(structure_config, dict),
                f"{feature_id}: structures configuration must be a mapping")
        require(structure_config.get("structures") == structure_id,
                f"{feature_id}: structure target must be {structure_id}")
        require(structure_id in script_records, f"{structure_id}: script missing from audit inventory")
        require(script_records[structure_id].get("has_root_feature_reference") is True,
                f"{structure_id}: no root feature reference recorded")
        require(structure_id in catalog_ids, f"{structure_id}: no placement bounds profile")
        entry_start = catalog.find(f'Map.entry("{structure_id}", profile("{structure_id}",')
        require(entry_start >= 0, f"{structure_id}: profile entry missing")
        entry_end = catalog.find("\n            Map.entry(", entry_start + 1)
        if entry_end < 0:
            entry_end = catalog.find("\n    );", entry_start)
        entry_text = catalog[entry_start:entry_end if entry_end >= 0 else len(catalog)]
        static_proof = "generated static interval proof" in entry_text
        bounded_fallback = (
            "RUNTIME_BOUNDED_FALLBACK radius=256" in entry_text
            and "write_budget=2000000" in entry_text
            and "read_budget=2000000" in entry_text
            and "entity_budget=128" in entry_text
        )
        require(static_proof,
                f"{structure_id}: custom fantasy structure must have a static interval proof; bounded fallback is not accepted")
        bounds_match = re.search(
            rf'profile\("{re.escape(structure_id)}",\s*(-?\d+),\s*(-?\d+),\s*(-?\d+),'
            rf'\s*(-?\d+),\s*(-?\d+),\s*(-?\d+),',
            entry_text,
        )
        require(bounds_match is not None,
                f"{structure_id}: generated static write bounds are not parseable")
        actual_bounds = tuple(int(value) for value in bounds_match.groups())
        require(actual_bounds == EXPECTED_FANTASY_BOUNDS[structure_id],
                f"{structure_id}: generated write bounds {actual_bounds} differ from audited literal bounds "
                f"{EXPECTED_FANTASY_BOUNDS[structure_id]}")
        profile_numbers = re.search(
            rf'profile\("{re.escape(structure_id)}",'
            rf'\s*(-?\d+),\s*(-?\d+),\s*(-?\d+),'
            rf'\s*(-?\d+),\s*(-?\d+),\s*(-?\d+),'
            rf'\s*(-?\d+),\s*(-?\d+),\s*(-?\d+),'
            rf'\s*(-?\d+),\s*(-?\d+),\s*(-?\d+),'
            rf'\s*(\d+),\s*(\d+),\s*(\d+),',
            entry_text,
        )
        require(profile_numbers is not None,
                f"{structure_id}: generated read bounds and operation budgets are not parseable")
        profile_values = tuple(int(value) for value in profile_numbers.groups())
        write_bounds = profile_values[:6]
        read_bounds = profile_values[6:12]
        write_budget, read_budget, entity_budget = profile_values[12:15]
        require(all(read_bounds[i] <= write_bounds[i] and
                    read_bounds[i + 3] >= write_bounds[i + 3] for i in range(3)),
                f"{structure_id}: read envelope must enclose the complete write envelope")
        require(write_budget > 0 and read_budget > 0 and entity_budget >= 0,
                f"{structure_id}: generated runtime operation budgets are invalid")
        require(write_budget <= 2_000_000 and read_budget <= 2_000_000 and entity_budget <= 128,
                f"{structure_id}: generated runtime operation budgets exceed the fail-closed caps")
        script_path = config / "structures" / "fantasy" / (structure_id + ".tesf")
        require(script_path.is_file(), f"{structure_id}: TerraScript source missing")
        require(script_path.stat().st_size > 0, f"{structure_id}: TerraScript source is empty")

        # Independently recompute the literal geometry envelope. This prevents
        # a future script edit from silently outgrowing the checked-in bounds
        # expectations or the generated catalog profile.
        script_text = script_path.read_text(encoding="utf-8")
        all_block_calls = len(re.findall(r"\bblock\s*\(", script_text))
        literal_blocks = re.findall(
            r"\bblock\s*\(\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,",
            script_text,
        )
        require(all_block_calls > 0 and len(literal_blocks) == all_block_calls,
                f"{structure_id}: every block() coordinate must remain statically literal for the approved proof")
        coordinates = [tuple(int(value) for value in match) for match in literal_blocks]
        writes_by_coordinate: dict[tuple[int, int, int], list[str]] = {}
        for match in re.finditer(
            r'\bblock\s*\(\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*"([^"]+)"\s*\)',
            script_text,
        ):
            coordinate = tuple(int(value) for value in match.groups()[:3])
            writes_by_coordinate.setdefault(coordinate, []).append(match.group(4))
        duplicate_coordinates = [writes for writes in writes_by_coordinate.values() if len(writes) > 1]
        conflicting_duplicates = sum(1 for writes in duplicate_coordinates if len(set(writes)) > 1)
        identical_duplicates = len(duplicate_coordinates) - conflicting_duplicates
        expected_overlaps = EXPECTED_OVERLAP_COUNTS.get(structure_id, (0, 0, 0))
        actual_overlaps = (len(duplicate_coordinates), conflicting_duplicates, identical_duplicates)
        require(actual_overlaps == expected_overlaps,
                f"{structure_id}: duplicate-write profile {actual_overlaps} differs from approved "
                f"overlap profile {expected_overlaps}")
        final_block_by_coordinate = {
            coordinate: writes[-1] for coordinate, writes in writes_by_coordinate.items()
        }
        if feature_id in SUBSURFACE_SITES:
            if SUBSURFACE_SITES[feature_id] in SEABED_SITES:
                require("minecraft:air" not in final_block_by_coordinate.values(),
                        f"{structure_id}: must not drain the surrounding sea")
        if feature_id in SUBSURFACE_SITES or feature_id in {
            "FANTASY_SPRING_BATHHOUSES",
            "FANTASY_CACAO_DRYERS",
            "FANTASY_JAGUAR_COURTS",
            "FANTASY_POLAR_SURVEY_CAMPS",
            "FANTASY_AVALANCHE_FENCES",
            "FANTASY_DARK_CITADELS",
            "FANTASY_HIDE_TANNERYS",
            "FANTASY_SPORE_BELLS",
            "FANTASY_CARAVANSERAIS",
            "FANTASY_OIL_CISTERNS",
            "FANTASY_TREE_FORTS",
            "FANTASY_SKY_BURIALS",
            "FANTASY_RUNE_LIBRARYS",
            "FANTASY_HARVEST_FAIRS",
            "FANTASY_ICE_BOATHOUSES",
            "FANTASY_CLIFF_KILNS",
            "FANTASY_PEARL_DIVER_CAMPS",
            "FANTASY_TIDAL_CLOCKS",
            "FANTASY_WIND_HARPS", "FANTASY_TAR_EXTRACTORS", "FANTASY_AVALANCHE_SHELTERS",
            "FANTASY_HUNTING_PITS", "FANTASY_DRAGON_ROOSTS", "FANTASY_MIRAGE_POOLS",
            "FANTASY_TOLL_BARRIERS", "FANTASY_CHARCOAL_DEPOTS", "FANTASY_CLIFF_DWELLINGS",
            "FANTASY_FAIRY_RINGS", "FANTASY_PRISM_ENGINES", "FANTASY_OATH_HALLS",
            "FANTASY_SNOW_LABYRINTHS", "FANTASY_TIDAL_TRAPS", "FANTASY_REED_WEAVERS",
            "FANTASY_MANGROVE_BOARDWALKS", "FANTASY_WRECKERS_COVES", "FANTASY_SEA_ORGANS",
        }:
            # Every connected component needs at least one base contact.
            solid = {pos for pos, block in final_block_by_coordinate.items() if block != "minecraft:air"}
            pending = {pos for pos in solid if pos[1] == 0}
            seen = set()
            while pending:
                x, y, z = pos = pending.pop()
                seen.add(pos)
                for neighbor in ((x-1,y,z), (x+1,y,z), (x,y-1,z), (x,y+1,z), (x,y,z-1), (x,y,z+1)):
                    if neighbor in solid and neighbor not in seen:
                        pending.add(neighbor)
            require(len(seen) == len(solid), f"{structure_id}: floating component")
        if structure_id in {"fantasy_sandstone_maze", "fantasy_snow_labyrinth", "fantasy_echo_labyrinth"}:
            # Check two-block headroom along a connected west-east route.
            snow = structure_id == "fantasy_snow_labyrinth"
            echo = structure_id == "fantasy_echo_labyrinth"
            frontier = {(0, 5) if snow else (-5, 3) if echo else (-5, -3)}
            reached = set()
            while frontier:
                x, z = frontier.pop()
                if (x, z) in reached or any(final_block_by_coordinate.get((x, y, z)) != "minecraft:air"
                                            for y in (1, 2)):
                    continue
                reached.add((x, z))
                frontier.update(((x+1,z), (x-1,z), (x,z+1), (x,z-1)))
            require(((0, 0) if snow else (5, -3) if echo else (5, 3)) in reached, f"{structure_id}: goal unreachable")
        if structure_id == "fantasy_echo_labyrinth":
            # Walk on solid floors with two empty blocks above. No mining or diagonal jumps.
            def traverse(blocked=None):
                frontier = {(-5, 0, 3)}
                visited = set()
                while frontier:
                    x, y, z = pos = frontier.pop()
                    if pos in visited or pos == blocked:
                        continue
                    if final_block_by_coordinate.get(pos) in (None, "minecraft:air"):
                        continue
                    if any(final_block_by_coordinate.get((x, y+h, z)) != "minecraft:air" for h in (1, 2)):
                        continue
                    visited.add(pos)
                    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        for dy in (-1, 0, 1):
                            low_x, low_z = (x+dx, z+dz) if dy < 0 else (x, z)
                            if dy and final_block_by_coordinate.get((low_x, min(y,y+dy)+3, low_z)) != "minecraft:air":
                                continue
                            frontier.add((x+dx, y+dy, z+dz))
                return visited
            goal = (-4, 4, -3)
            require(goal in traverse(), "Echo labyrinth upper goal unreachable")
            for point in ((7, 2, -3), (6, 4, 1), (2, 4, -2), (-2, 4, 2)):
                require(goal not in traverse(point), f"Echo route bypasses {point}")
        if structure_id == "fantasy_canopy_walk":
            for x in range(-7, 8):
                deck = min(6, 7 - abs(x))
                require(final_block_by_coordinate.get((x, deck, 0)) == "minecraft:oak_planks"
                        and all(final_block_by_coordinate.get((x, deck+y, 0)) == "minecraft:air"
                                for y in (1, 2)), f"Canopy route blocked at {x}")
        if structure_id == "fantasy_glacier_rift":
            require(all(final_block_by_coordinate.get((x, y, z)) == "minecraft:air"
                        for x in range(-5, 6) for z in range(-1, 2) for y in (1, 2)),
                    "Glacier passage obstructed")
        if structure_id == "fantasy_stepped_ziggurat":
            require(all(final_block_by_coordinate.get((0, 6-z, z)) == "minecraft:chiseled_stone_bricks"
                        for z in range(2, 7)), "Broken ziggurat stair")
        if structure_id == "fantasy_tree_fort":
            require(all(final_block_by_coordinate.get((0, y, 2)) == "minecraft:ladder[waterlogged=false,facing=south]"
                        and final_block_by_coordinate.get((0, y, 1)) in {"minecraft:oak_log", "minecraft:oak_planks"}
                        for y in range(1, 7)), "Tree fort ladder has no backing")
            require(all(final_block_by_coordinate.get((0, y, 3)) == "minecraft:air" for y in (6, 7)),
                    "Tree fort exit obstructed")
        landmarks = {
            "fantasy_spring_bathhouse": ((0, 0, 0), "light_blue_stained_glass"),
            "fantasy_cacao_dryer": ((0, 3, 0), "brown_wool"),
            "fantasy_jaguar_court": ((0, 5, -4), "air"),
            "fantasy_polar_survey_camp": ((3, 6, 0), "oak_log"),
            "fantasy_avalanche_fence": ((0, 4, 0), "snow_block"),
            "fantasy_dark_citadel": ((0, 2, 4), "air"),
            "fantasy_hide_tannery": ((2, 2, 2), "white_wool"),
            "fantasy_spore_bell": ((0, 8, 0), "brown_mushroom_block"),
            "fantasy_caravanserai": ((0, 2, 6), "air"),
            "fantasy_oil_cistern": ((1, 2, 0), "black_stained_glass"),
            "fantasy_sky_burial": ((0, 4, 0), "quartz_block"),
            "fantasy_rune_library": ((0, 3, -3), "glowstone"),
            "fantasy_harvest_fair": ((4, 3, 3), "orange_wool"),
            "fantasy_ice_boathouse": ((0, 0, 0), "packed_ice"),
            "fantasy_cliff_kiln": ((3, 7, 0), "bricks"),
            "fantasy_pearl_diver_camp": ((3, 2, 0), "sea_lantern"),
            "fantasy_tidal_clock": ((0, 8, 1), "blackstone"),
            "fantasy_wind_harp": ((0, 5, 0), "iron_bars"),
            "fantasy_tar_extractor": ((0, 5, 0), "iron_bars"),
            "fantasy_avalanche_shelter": ((0, 6, 0), "snow_block"),
            "fantasy_hunting_pit": ((0, 1, 0), "hay_block"),
            "fantasy_dragon_roost": ((0, 3, -1), "obsidian"),
            "fantasy_mirage_pool": ((0, 0, 0), "light_blue_stained_glass"),
            "fantasy_toll_barrier": ((0, 2, 0), "white_wool"),
            "fantasy_charcoal_depot": ((1, 3, 0), "black_wool"),
            "fantasy_cliff_dwelling": ((0, 2, 1), "air"),
            "fantasy_fairy_ring": ((0, 3, 0), "glowstone"),
            "fantasy_prism_engine": ((0, 5, 0), "glowstone"),
            "fantasy_oath_hall": ((0, 2, -5), "quartz_block"),
            "fantasy_snow_labyrinth": ((0, 0, 0), "sea_lantern"),
            "fantasy_tidal_trap": ((-3, 1, 0), "cobweb"),
            "fantasy_reed_weaver": ((0, 4, -1), "green_wool"),
            "fantasy_mangrove_boardwalk": ((0, 2, 0), "oak_planks"),
            "fantasy_wreckers_cove": ((2, 2, 1), "crafting_table"),
            "fantasy_sea_organ": ((5, 8, 0), "sea_lantern"),
            "fantasy_gatehouse": ((0, 4, 0), "oak_log[axis=x]"),
            "fantasy_bandit_den": ((-2, 5, 0), "air"),
            "fantasy_sundial_plaza": ((0, 5, 0), "obsidian"),
            "fantasy_olive_press": ((0, 3, 0), "iron_block"),
            "fantasy_peat_cutting": ((-3, 3, -1), "packed_mud"),
            "fantasy_apothecary_hall": ((0, 2, 0), "crafting_table"),
            "fantasy_rope_bridge": ((0, 3, 0), "oak_planks"),
            "fantasy_paper_mill": ((-1, 4, 0), "white_wool"),
            "fantasy_winter_arena": ((0, 0, 0), "packed_ice"),
            "fantasy_ranger_outpost": ((2, 9, 0), "red_wool"),
            "fantasy_resin_distillery": ((0, 5, 0), "iron_block"),
            "fantasy_archery_range": ((0, 2, -3), "red_wool"),
            "fantasy_ancient_rib_vault": ((0, 5, 0), "chiseled_stone_bricks"),
            "fantasy_fishing_blind": ((-3, 1, 0), "oak_planks"),
            "fantasy_cliff_signal": ((0, 4, 0), "red_wool"),
            "fantasy_stepped_ziggurat": ((0, 9, 0), "glowstone"),
            "fantasy_river_weir": ((0, 5, 0), "oak_log[axis=x]"),
            "fantasy_bamboo_dojo": ((0, 0, 0), "red_wool"),
            "fantasy_hanging_garden": ((2, 4, 3), "blue_orchid"),
            "fantasy_rain_court": ((0, 0, 0), "clay"),
            "fantasy_potter_workshop": ((4, 1, 0), "crafting_table"),
            "fantasy_glacier_rift": ((0, 8, 3), "packed_ice"),
            "fantasy_caravan_sled": ((4, 1, 1), "oak_planks"),
            "fantasy_salt_blossom_field": ((3, 6, -2), "quartz_block"),
            "fantasy_canyon_station": ((0, 6, 0), "oak_log[axis=x]"),
            "fantasy_sand_oracle": ((0, 5, 0), "glowstone"),
            "fantasy_woodland_school": ((0, 3, -3), "black_wool"),
            "fantasy_fur_trader": ((-2, 2, 1), "crafting_table"),
            "fantasy_canopy_walk": ((0, 6, 0), "oak_planks"),
            "fantasy_spore_garden": ((2, 8, 1), "red_mushroom_block"),
            "fantasy_alpine_chapel": ((0, 1, -3), "quartz_block"),
            "fantasy_star_dome": ((0, 6, 3), "glass"),
            "fantasy_quarry_crane": ((2, 4, 3), "iron_block"),
            "fantasy_mountain_viaduct": ((0, 6, 0), "oak_log[axis=z]"),
            "fantasy_bell_tower": ((0, 5, 0), "iron_block"),
            "fantasy_termite_cathedral": ((0, 9, 0), "red_terracotta"),
            "fantasy_raised_granary": ((1, 4, 0), "hay_block"),
            "fantasy_orchid_cloister": ((2, 1, 0), "blue_orchid"),
            "fantasy_camel_corral": ((-4, 4, 0), "red_wool"),
            "fantasy_sandstone_maze": ((1, 3, 0), "sandstone"),
            "fantasy_falcon_roost": ((1, 2, 0), "oak_log[axis=x]"),
            "fantasy_jousting_field": ((4, 6, 3), "red_wool"),
            "fantasy_ice_dock": ((1, 3, 0), "iron_block"),
            "fantasy_net_loft": ((1, 3, 2), "cobweb"),
            "fantasy_basalt_furnace": ((0, 8, 0), "bricks"),

            "fantasy_sun_tomb": ((0, 1, -1), "chiseled_sandstone"),
            "fantasy_burial_mound": ((0, 4, 0), "grass_block"),
            "fantasy_forge": ((3, 7, 0), "bricks"),
            "fantasy_glasshouse": ((1, 6, 0), "glass"),
            "fantasy_timber_stockade": ((4, 5, 3), "oak_log"),
            "fantasy_smokehouse": ((0, 8, -1), "bricks"),
            "fantasy_hunting_lodge": ((-3, 1, -2), "crafting_table"),
            "fantasy_hay_barn": ((0, 3, 2), "hay_block"),
            "fantasy_beached_cutter": ((1, 8, 0), "oak_log"),
            "fantasy_salt_pan": ((-3, 1, 2), "crafting_table"),
        }
        if structure_id in landmarks:
            point, material = landmarks[structure_id]
            require(final_block_by_coordinate.get(point) == "minecraft:" + material,
                    f"{structure_id}: missing landmark at {point}")
            if structure_id == "fantasy_beached_cutter":
                require(all(final_block_by_coordinate.get((0, 2, z)) == "minecraft:oak_planks"
                            for z in (-3, 3)), "Missing hull sides")
            elif structure_id in {"fantasy_glasshouse", "fantasy_hay_barn", "fantasy_burial_mound"}:
                require(all(final_block_by_coordinate.get((x, y, 0)) == "minecraft:air"
                            for x in range(5) for y in (1, 2)), f"{structure_id}: blocked aisle")
            elif structure_id in {"fantasy_sun_tomb", "fantasy_smokehouse", "fantasy_timber_stockade"}:
                require(all(final_block_by_coordinate.get((0, y, 3)) == "minecraft:air"
                            for y in (1, 2)), f"{structure_id}: blocked entrance")
        if structure_id == "fantasy_sawmill":
            require(all(final_block_by_coordinate.get((1, y, -1)) == "minecraft:iron_block"
                        for y in range(2, 5)), "Saw blade incomplete")
            require(all(final_block_by_coordinate.get((x, y, 0)) == "minecraft:air"
                        for x in range(-4, 5) for y in (1, 2)), "Sawmill aisle blocked")
        if structure_id in {"fantasy_moon_pavilion", "fantasy_witch_hut"}:
            require(all(final_block_by_coordinate.get((0, y, z)) == "minecraft:air"
                        for z in range(-2, 3) for y in (1, 2)), "Central passage blocked")
        if structure_id == "fantasy_stone_circle":
            require(all(final_block_by_coordinate.get((x, 3, z)) == "minecraft:stone_bricks"
                        for x in range(-1, 2) for z in (-3, 3)), "Broken lintel")
        if structure_id == "fantasy_snow_shelter":
            require(all(final_block_by_coordinate.get((x, y, 0)) == "minecraft:air"
                        for x in range(5) for y in (1, 2)), "Snow tunnel blocked")
        if structure_id == "fantasy_astral_gate":
            require(all(final_block_by_coordinate.get((x, y, 0)) == "minecraft:air"
                        for x in (-1, 0, 1) for y in range(2, 7)), "Astral ring obstructed")
        if structure_id == "fantasy_caravan_camp":
            require(all(final_block_by_coordinate.get((0, y, z)) == "minecraft:air"
                        for z in range(-3, 4) for y in range(1, 4)), "Camp aisle blocked")
        if structure_id == "fantasy_aqueduct":
            require(all(final_block_by_coordinate.get((x, y, z)) == "minecraft:air"
                        for x in (-2, 2) for y in range(1, 5) for z in (-1, 0, 1)),
                    "Aqueduct arch blocked")
            require(all(final_block_by_coordinate.get((x, 5, 0)) == "minecraft:bricks"
                        for x in range(-4, 5)), "Aqueduct channel discontinuous")
        if structure_id == "fantasy_windmill":
            require(all(final_block_by_coordinate.get(pos) == "minecraft:oak_log"
                        for i in range(-4, 5) for pos in ((i, 7, -3), (0, 7 + i, -3), (0, 7, -2))),
                    "Windmill rotor or axle interrupted")
            require(all(final_block_by_coordinate.get((0, y, z)) == "minecraft:air"
                        for z in range(3) for y in (1, 2)), "Windmill doorway obstructed")
        if structure_id == "fantasy_amphitheatre":
            require(all(final_block_by_coordinate.get((x, tier, -tier)) == "minecraft:bricks"
                        for tier in range(1, 4) for x in (-1, 1)), "Missing stepped seating")
            require(all(final_block_by_coordinate.get((0, y, z)) == "minecraft:air"
                        for z in range(-3, 2) for y in (1, 2)), "Amphitheatre aisle obstructed")
            require(all(final_block_by_coordinate.get((x, 1, 2)) == "minecraft:oak_planks"
                        for x in range(-2, 3)), "Stage interrupted")
        if structure_id == "fantasy_coastal_beacon":
            require(all(final_block_by_coordinate.get((-1, y, 0)) == "minecraft:ladder[waterlogged=false,facing=east]"
                        and final_block_by_coordinate.get((-2, y, 0)) in {"minecraft:stone_bricks", "minecraft:bricks"}
                        for y in range(1, 11)), "Beacon ladder or backing missing")
            require(all(final_block_by_coordinate.get((x, y, 0)) == "minecraft:air"
                        for x in range(3) for y in (1, 2)) and final_block_by_coordinate.get((0, 12, 0)) == "minecraft:glowstone",
                    "Beacon entrance or light missing")
        if structure_id == "fantasy_grain_market":
            require(all(final_block_by_coordinate.get((x, y, z)) == "minecraft:air"
                        for x in range(-4, 5) for z in range(-1, 2) for y in (1, 2, 3)), "Market aisle blocked")
            require(all(final_block_by_coordinate.get((x, y, z)) == "minecraft:oak_log"
                        for x in (-3, 0, 3) for z in (-2, 2) for y in range(1, 5)), "Missing market roof supports")
        literal_bounds = (
            min(point[0] for point in coordinates),
            min(point[1] for point in coordinates),
            min(point[2] for point in coordinates),
            max(point[0] for point in coordinates),
            max(point[1] for point in coordinates),
            max(point[2] for point in coordinates),
        )
        require(literal_bounds == EXPECTED_FANTASY_BOUNDS[structure_id],
                f"{structure_id}: literal script geometry {literal_bounds} differs from approved bounds "
                f"{EXPECTED_FANTASY_BOUNDS[structure_id]}")
        if structure_id == "fantasy_ruined_watchtower":
            ladder_cells = {(-4, y, 1) for y in range(1, 19)}
            require(all(final_block_by_coordinate.get(cell) == "minecraft:ladder[waterlogged=false,facing=east]"
                        for cell in ladder_cells),
                    "fantasy_ruined_watchtower: continuous wall-facing ladder must reach the upper parapet")
            require(all(final_block_by_coordinate.get((-5, y, 1))
                        == ("minecraft:stone_brick_wall" if y == 18 else "minecraft:stone_bricks")
                        for y in range(1, 19)),
                    "fantasy_ruined_watchtower: every ladder rung must have a solid west-side backing block")
            entrance_cells = {(5, y, z) for y in (1, 2) for z in (0, 1)}
            require(all(final_block_by_coordinate.get(cell) == "minecraft:air"
                        for cell in entrance_cells),
                    "fantasy_ruined_watchtower: east-wall entrance must remain two blocks wide and two blocks high")
            require(all(final_block_by_coordinate.get((5, 0, z)) == "minecraft:stone_bricks"
                        for z in (0, 1)),
                    "fantasy_ruined_watchtower: entrance must retain its stone-brick sill")
            require(all(final_block_by_coordinate.get((x, y, 1)) in (None, "minecraft:air")
                        for x in range(-3, 5) for y in (1, 2)),
                    "fantasy_ruined_watchtower: interior ground-floor route from entrance to ladder must stay clear")
            require(all(final_block_by_coordinate.get((-2, y, z)) != "minecraft:ladder"
                        for y in range(1, 17) for z in (0, 1)),
                    "fantasy_ruined_watchtower: obsolete unsupported central ladder columns must stay removed")
        if structure_id == "fantasy_homestead":
            lantern_cells = {
                (-3, 1, -2), (3, 1, -2), (-3, 1, 2), (3, 1, 2),
            }
            require(all(final_block_by_coordinate.get(cell) == "minecraft:lantern"
                        for cell in lantern_cells),
                    "fantasy_homestead: all four interior floor lanterns must remain present")
            require(all(final_block_by_coordinate.get((x, y - 1, z)) == "minecraft:cobblestone"
                        for x, y, z in lantern_cells),
                    "fantasy_homestead: each floor lantern must remain supported by the cobblestone floor")
        if structure_id in ("fantasy_lake", "fantasy_underground_crypt"):
            basin = final_block_by_coordinate
            sources = [pos for pos,b in basin.items() if b == "minecraft:water"]
            require(len(sources) == (147 if structure_id == "fantasy_lake" else 15), "basin volume drift")
            for x,y,z in sources:
                for dx,dy,dz in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,-1,0)):
                    require(basin.get((x+dx,y+dy,z+dz)) not in (None, "minecraft:air"),
                            f"open basin next to {x,y,z}")
            for (x,y,z),b in basin.items():
                if b == "minecraft:gravel":
                    require(basin.get((x,y-1,z)) not in (None, "minecraft:air", "minecraft:water"),
                            "unsupported gravel")
        if structure_id == "fantasy_floating_island":
            island = final_block_by_coordinate
            spring = {pos for pos, b in island.items() if b == "minecraft:water"}
            require(len(spring) == 13, "island spring size")
            for x,y,z in spring:
                require(island.get((x,y-1,z)) in ("minecraft:grass_block","minecraft:moss_block"),
                        "missing spring floor")
                for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
                    require(island.get((x+dx,y,z+dz)) in ("minecraft:water","minecraft:stone_bricks"),
                            f"open spring rim at {x+dx},{z+dz}")
            roots = {(x,z) for (x,y,z),b in island.items() if b.startswith("minecraft:pointed_dripstone")}
            require(len(roots) == 7, "island dripstone count")
            for x,z in roots:
                bottom = min(y for i,y,k in island if i == x and k == z)
                require(all(island.get((x,y,z)) in ("minecraft:stone","minecraft:andesite","minecraft:dripstone_block")
                            for y in range(-16,-3)), "detached island root")
                for y in range(-17,bottom-1,-1):
                    kind = "tip" if y == bottom else "frustum" if y == bottom+1 else "base" if y == -17 else "middle"
                    require(island[x,y,z] == f"minecraft:pointed_dripstone[vertical_direction=down,thickness={kind}]",
                            "incorrect stalactite orientation or taper")
        if structure_id == "fantasy_ancient_city":
            gravel_cells = {
                tuple(int(value) for value in match.groups())
                for match in re.finditer(
                    r'\bblock\s*\(\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*"minecraft:gravel"\s*\)',
                    script_text,
                )
            }
            expected_road_cells = {
                (x, 0, z)
                for x in range(-1, 2)
                for z in (*range(15, 33), *range(-32, -14))
            } | {
                (x, 0, z)
                for z in range(-1, 2)
                for x in (*range(15, 33), *range(-32, -14))
            }
            require(expected_road_cells.issubset(gravel_cells),
                    "fantasy_ancient_city: four continuous three-wide regional approach roads are incomplete")
            require(all(final_block_by_coordinate.get(cell) == "minecraft:gravel"
                        for cell in expected_road_cells),
                    "fantasy_ancient_city: a regional approach road cell is overwritten after gravel placement")
        cave_corridor_layouts = {
            "fantasy_underground_catacombs": (14, 9, -5, -3),
            "fantasy_underground_hall": (12, 8, -3, -1),
            "fantasy_underground_crypt": (18, 8, -3, -2),
        }
        if structure_id in cave_corridor_layouts:
            corridor_x, corridor_z, corridor_min_y, corridor_max_y = cave_corridor_layouts[structure_id]
            corridor_cells = {
                (x, y, z)
                for y in range(corridor_min_y, corridor_max_y + 1)
                for x in range(-1, 2)
                for z in range(-corridor_z, corridor_z + 1)
            } | {
                (x, y, z)
                for y in range(corridor_min_y, corridor_max_y + 1)
                for z in range(-1, 2)
                for x in range(-corridor_x, corridor_x + 1)
            }
            require(all(final_block_by_coordinate.get(cell) == "minecraft:air"
                        for cell in corridor_cells),
                    f"{structure_id}: one or more cave corridors or four cardinal portals are blocked")
            portal_cells = {
                (x, y, z)
                for y in range(corridor_min_y, corridor_max_y + 1)
                for x in (-corridor_x, corridor_x)
                for z in range(-1, 2)
            } | {
                (x, y, z)
                for y in range(corridor_min_y, corridor_max_y + 1)
                for z in (-corridor_z, corridor_z)
                for x in range(-1, 2)
            }
            expected_portal_count = 36 if structure_id != "fantasy_underground_crypt" else 24
            require(len(portal_cells) == expected_portal_count,
                    f"{structure_id}: four cardinal portal geometry is incomplete")
        if structure_id == "fantasy_underground_crypt":
            # The central burial hall must connect to both side chambers through
            # two-block-high, three-wide openings at x=-10 and x=10.
            crypt_doorway_cells = {
                (x, y, z)
                for x in (-10, 10)
                for y in (-3, -2)
                for z in range(-1, 2)
            }
            require(all(final_block_by_coordinate.get(cell) == "minecraft:air"
                        for cell in crypt_doorway_cells),
                    "fantasy_underground_crypt: one or more side-chamber connectors are blocked")
            crypt_lintel_cells = {
                (x, -1, z)
                for x in (-10, 10)
                for z in range(-1, 2)
            }
            require(all(final_block_by_coordinate.get(cell) == "minecraft:deepslate_bricks"
                        for cell in crypt_lintel_cells),
                    "fantasy_underground_crypt: connector lintels are missing or altered")
        if structure_id == "fantasy_underground_hall":
            blocks = final_block_by_coordinate
            for x in range(-11, -7):
                for z in (-3, -2):
                    require(blocks[x,x+8,z] == ("minecraft:chiseled_deepslate" if x == -8 else "minecraft:polished_deepslate")
                            and all(blocks[x,x+8+h,z] == "minecraft:air" for h in (1,2,3)),
                            f"broken west stair at {x},{z}")
            previous_z = -3
            for x,z in ((-8,-3),(-5,-2),(-2,-1),(1,0),(4,1),(7,2),(10,2)):
                require(abs(z-previous_z) <= 1, "jump lacks aligned lane")
                for u in (x,x+1):
                    for v in (z,z+1):
                        require(blocks[u,0,v] not in ("minecraft:air", "minecraft:water")
                                and blocks[u,1,v] in ("minecraft:air","minecraft:stone_pressure_plate")
                                and all(blocks[u,h,v] == "minecraft:air" for h in (2,3,4)),
                                f"blocked trial platform {u},{v}")
                if x != -8:
                    require(all(blocks[x-1,h,z] == "minecraft:air" for h in range(5)),
                            f"jump gap blocked at {x-1},{z}")
                if x not in (-8,10):
                    require(blocks[x,0,z] == "minecraft:redstone_lamp"
                            and blocks[x,1,z] == "minecraft:stone_pressure_plate", "missing trial signal")
                previous_z = z
            # The inlay opposite each plate gives the next orthogonal mosaic step.
            paths = [((4,2),)]
            for x,z in ((-5,-2),(-2,-1),(1,0),(4,1),(7,2)):
                key = blocks[x+1,0,z+1]
                paths = [path + ((u,v),) for path in paths
                         for a,b in (path[-1],)
                         for u,v in ((a+1,b),(a-1,b),(a,b+1),(a,b-1))
                         if 2 <= u <= 6 and 1 <= v <= 3 and (u,v) not in path
                         and blocks[u,v,-5] == key]
            require(blocks[4,2,-5] == "minecraft:amethyst_block" and len(paths) == 1
                    and paths[0][-2:] == ((6,2),(6,1)), f"ambiguous vault path: {paths}")
            gallery = ([(10,z) for z in range(-4,3)] + [(x,-4) for x in range(2,10)]
                       + [(x,-6) for x in range(3,7)])
            require(all(blocks[x,0,z] != "minecraft:air" and
                        all(blocks[x,y,z] == "minecraft:air" for y in (1,2))
                        for x,z in gallery), "vault access blocked")
            require(blocks[3,1,-7] == "minecraft:gold_block", "missing vault reward")
        if structure_id in ("fantasy_castle_keep", "fantasy_ancient_city", "fantasy_underground_catacombs", "fantasy_underground_crypt"):
            castle = structure_id == "fantasy_castle_keep"
            city = structure_id == "fantasy_ancient_city"
            def check_routes(layout, side):
                def clear(x, y, z):
                    block = layout.get((x,y,z))
                    return block == "minecraft:air" or ((castle or city) and block is None)

                # Feet positions. Check the higher head clearance during a one-block step.
                reachable = set()
                pending = [(0,1,-15)] if castle else [(0,-6,-8)]
                if structure_id == "fantasy_underground_crypt":
                    pending = [(0,-3,8)]
                if city:
                    pending = [(0,1,-32)]
                while pending:
                    x,y,z = pending.pop()
                    if (x,y,z) in reachable or not clear(x,y,z) or not clear(x,y+1,z):
                        continue
                    floor = layout.get((x,y-1,z))
                    if floor in (None, "minecraft:air", "minecraft:water", "minecraft:lantern",
                                 "minecraft:stone_brick_wall", "minecraft:oak_sign", "minecraft:iron_bars"):
                        continue
                    reachable.add((x,y,z))
                    for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
                        for dy in (-1,0,1):
                            if dy == 1 and not clear(x,y+2,z):
                                continue
                            if dy == -1 and not clear(x+dx,y+1,z+dz):
                                continue
                            pending.append((x+dx,y+dy,z+dz))
                if city:
                    goals = {(0,1,32),(-32,1,0),(32,1,0),(0,4,0),(0,9,0),(0,14,-3)}
                    goals.update((x,1,z) for x in (-25,25) for z in (-9,9))
                    goals.update((side*24,y,-side*25) for y in (1,5,9))
                    require((-side*24,0,side*25) not in layout, "two royal precincts selected")
                    goals.update((x,1,z) for x in (-9,9) for z in (-22,-9,9,22))
                elif structure_id == "fantasy_underground_crypt":
                    goals = {(0,-3,-8),(-18,-3,0),(18,-3,0),(-16,-4,2),(16,-4,2)}
                elif castle:
                    goals = {(0,2,-3),(0,6,0),(0,10,0),(-13,8,0),(13,8,0)}
                    goals.update((x,y,z) for x in (-13,13) for z in (-12,12) for y in (4,8,12))
                else:
                    goals = {(0,-6,8),(-13,-6,1),(13,-6,1),(-12,-2,5),(12,-2,5)}
                require(goals <= reachable, f"{structure_id} inaccessible: {goals - reachable}")
            if city:
                common, variants = script_text.split("num court = randomInt(2);")
                require(variants.strip().startswith("if (court == 0) {") and variants.strip().endswith("}"),
                        "missing royal precinct selector")
                west, east = variants.split("} else {")
                for side, branch in ((-1, west), (1, east)):
                    layout = {}
                    for match in re.finditer(r'block\((-?\d+), (-?\d+), (-?\d+), "([^"]+)"\);', common + branch):
                        layout[tuple(map(int, match.groups()[:3]))] = match[4]
                    check_routes(layout, side)
            else:
                check_routes(final_block_by_coordinate, 0)
        if structure_id == "fantasy_underground_catacombs":
            placed_coordinates = set(coordinates)
            # The three chambers must remain joined by two unobstructed,
            # three-wide doorways through the full six-block interior height.
            for doorway_x in (-5, 5):
                doorway_cells = {
                    (doorway_x, y, z)
                    for y in range(-1, -7, -1)
                    for z in range(-1, 2)
                }
                require(all(cell not in placed_coordinates
                            or final_block_by_coordinate.get(cell) == "minecraft:air"
                            for cell in doorway_cells),
                        f"fantasy_underground_catacombs: chamber connector at x={doorway_x} is obstructed")
                partition_wall_cells = {
                    (doorway_x, y, z)
                    for y in range(-1, -7, -1)
                    for z in (*range(-9, -1), *range(2, 10))
                }
                require(partition_wall_cells.issubset(placed_coordinates),
                        f"fantasy_underground_catacombs: chamber partition at x={doorway_x} is incomplete")
        if structure_id == "fantasy_village":
            # Evaluate the two mutually exclusive layouts separately, never their union.
            common, branches = script_text.split("num district = randomInt(2);")
            require(branches.strip().startswith("if (district == 0) {") and branches.strip().endswith("}"),
                    "missing seeded district selector")
            west, east = branches.split("} else {")
            for side, branch in ((-1, west), (1, east)):
                layout = {}
                for match in re.finditer(r'block\((-?\d+), (-?\d+), (-?\d+), "([^"]+)"\);', common + branch):
                    layout[tuple(map(int, match.groups()[:3]))] = match[4]
                require((-side*25,0,-9) not in layout, "both outer districts active")
                # Walk the final placement with two blocks of clearance and a continuous floor.
                reached = set()
                pending = [(0, -30)]
                while pending:
                    x, z = pending.pop()
                    if (x, z) in reached or layout.get((x, 0, z)) in (None, "minecraft:air"):
                        continue
                    if any(layout.get((x, y, z)) not in (None, "minecraft:air") for y in (1, 2)):
                        continue
                    reached.add((x, z))
                    pending.extend(((x+1,z),(x-1,z),(x,z+1),(x,z-1)))
                destinations = {(side*25,-9),(30,0),(-30,0),(0,30),(-12,-11),(12,-11),(0,13)}
                destinations.update((x,z) for x in (-12,12) for z in (-22,22))
                require(destinations <= reached, f"village disconnected: {destinations - reached}")
            gravel_cells = {
                tuple(int(value) for value in match.groups())
                for match in re.finditer(
                    r'\bblock\s*\(\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*"minecraft:gravel"\s*\)',
                    script_text,
                )
            }
            expected_road_cells = {
                (x, 0, z)
                for x in (*range(20, 31), *range(-30, -19))
                for z in range(-1, 2)
            } | {
                (x, 0, z)
                for z in (*range(20, 31), *range(-30, -19))
                for x in range(-1, 2)
            }
            require(expected_road_cells.issubset(gravel_cells),
                    "fantasy_village: four continuous three-wide gravel approach roads are incomplete")
            require(all(final_block_by_coordinate.get(cell) == "minecraft:gravel"
                        for cell in expected_road_cells),
                    "fantasy_village: a gravel approach road cell is overwritten after road placement")
        checks.append({
            "feature": feature_id,
            "structure": structure_id,
            "feature_file": path.relative_to(config).as_posix(),
            "script_file": script_path.relative_to(config).as_posix(),
            "literal_block_calls": len(literal_blocks),
            "unique_block_coordinates": len(writes_by_coordinate),
            "duplicate_coordinates": len(duplicate_coordinates),
            "conflicting_duplicate_coordinates": conflicting_duplicates,
            "identical_duplicate_coordinates": identical_duplicates,
            "literal_bounds": list(literal_bounds),
            "bounds_profile": "static" if static_proof else "runtime-bounded",
            "runtime_guard_required": bounded_fallback,
            "padded_grid_layout": list(EXPECTED_DISTRIBUTOR_LAYOUTS[feature_id]),
        })

    require(summary.get("static_profiles", 0) >= len(EXPECTED),
            "fewer than the expected fantasy static bounds profiles were generated")
    require(summary.get("yaml_parse_errors", 0) == 0,
            "bounds generator reported YAML definition errors")
    require(summary.get("yaml_static_profiles", 0) == 24,
            "all 24 concrete Terra ORE YAML roots must have static profiles")
    require(summary.get("profiles_generated", 0) ==
            summary.get("static_profiles", 0) + summary.get("runtime_bounded_profiles", 0),
            "static/runtime-bounded profile accounting does not balance")
    require(summary.get("unverified_deny_all_profiles", 0) == 0,
            "an enabled feature root still has a deny-all profile")
    require(len(summary.get("runtime_bounded_reasons", [])) ==
            summary.get("runtime_bounded_profiles", 0),
            "runtime-bounded profile rejection reasons are incomplete")
    block_audit = inventory.get("summary", {})
    require("dynamic_block_unknown_identifier_count" in block_audit,
            "block audit is stale: dynamic block identifier compatibility field is missing")
    require("unresolved_dynamic_block_expression_count" in block_audit,
            "block audit is stale: unresolved dynamic block expression field is missing")
    require("fantasy_unresolved_dynamic_block_expression_count" in block_audit,
            "block audit is stale: fantasy dynamic block expression field is missing")
    require(block_audit.get("block_identifier_mismatches", 0) == 0,
            "one or more static block identifiers are absent from the pinned PNX registry")
    require(block_audit.get("dynamic_block_unknown_identifier_count", 0) == 0,
            "one or more dynamically assembled TerraScript block states use identifiers absent from the pinned PNX registry")
    require(block_audit.get("fantasy_unresolved_dynamic_block_expression_count", -1) == 0,
            "one or more enabled fantasy overlay scripts construct block identifiers dynamically without an auditable literal PNX identifier")
    require(block_audit.get("block_state_unmatched_property_variants", 0) == 0,
            "one or more static block-state property variants are incompatible with PNX")
    require(block_audit.get("sponge_schematic_count", 0) > 0,
            "pinned ConfigPack Sponge schematics were not inventoried")
    require(block_audit.get("sponge_schematic_parse_error_count", 0) == 0,
            "one or more Sponge schematics could not be parsed for compatibility")
    require(block_audit.get("sponge_schematic_palette_state_count", 0) > 0,
            "Sponge schematic palettes were not included in the PNX block-state audit")
    world_handle = candidate / "source" / "org" / "powernukkitx" / "terra" / "handles" / "PNXWorldHandle.java"
    apply_script = candidate / "apply-stages1-48.sh"
    require(world_handle.is_file(), "PNXWorldHandle SNBT compatibility overlay is missing")
    terra_generator = candidate / "source" / "org" / "powernukkitx" / "terra" / "TerraGenerator.java"
    runtime_smoke = candidate / "validation" / "run-runtime-smoke.sh"
    require(terra_generator.is_file(), "TerraGenerator source is missing")
    generator_text = terra_generator.read_text(encoding="utf-8")
    smoke_text = runtime_smoke.read_text(encoding="utf-8")
    chunk_finalizer_text = (candidate / "source" / "org" / "powernukkitx" / "terra" / "crosschunk" / "finalize" / "PnxChunkHandle.java").read_text(encoding="utf-8")
    coordinator_text = (candidate / "source" / "org" / "powernukkitx" / "terra" / "crosschunk" / "finalize" / "ChunkFinalizationCoordinator.java").read_text(encoding="utf-8")
    finalization_test_text = (candidate / "tests" / "org" / "powernukkitx" / "terra" / "crosschunk" / "Stage18FinalizationTest.java").read_text(encoding="utf-8")
    require("catch (Throwable failure)" in coordinator_text
            and "pending.chunk.rollbackEntitySpawnIntents();" in coordinator_text
            and "pending.chunk.rollbackBlockEntityIntents();" in coordinator_text
            and "failure.addSuppressed(cleanupFailure)" in coordinator_text
            and "if (failure instanceof Error error) throw error;" in coordinator_text,
            "pre-save finalization failures of every type must roll back staged intents without masking the original failure")
    require("both staged intent families roll back after a fatal pre-save failure" in finalization_test_text
            and "rollback failures are suppressed on the original fatal intent failure" in finalization_test_text,
            "finalization regression test must cover fatal failure rollback and suppressed cleanup errors")
    placement_text = (candidate / "source" / "org" / "powernukkitx" / "terra" / "delegate" / "PNXServerWorld.java").read_text(encoding="utf-8")
    placement_record_factory_text = (candidate / "source" / "org" / "powernukkitx" / "terra" / "crosschunk" / "journal" / "pnx" / "PnxPlacementRecordFactory.java").read_text(encoding="utf-8")
    water_policy_text = (candidate / "source" / "org" / "powernukkitx" / "terra" / "crosschunk" / "water" / "WaterLayerPolicy.java").read_text(encoding="utf-8")
    water_test_text = (candidate / "tests" / "org" / "powernukkitx" / "terra" / "crosschunk" / "Stage23WaterPhysicsTest.java").read_text(encoding="utf-8")
    require("WaterLayerPolicy.resolve(identifier" in placement_text
            and "getWaterloggingLevel() > 0" in placement_text
            and "tx.staged.setBlockStateAt(x, y, z, 1," in placement_text
            and "else if (oldLayerOneFluid)" in placement_text
            and "block.layer" in placement_record_factory_text,
            "PNX Terra placement must preserve explicit/intrinsic water layers, clear stale fluid, and journal the exact PNX layer")
    require("canonicalWaterState=canonicalWaterState==null?null:canonicalWaterState.clone()" in water_policy_text
            and "return canonicalWaterState==null?null:canonicalWaterState.clone()" in water_policy_text
            and "policy copies caller-owned canonical water bytes" in water_test_text
            and "policy returns defensive copies of canonical water bytes" in water_test_text
            and "intrinsic water plants retain the water layer" in water_test_text,
            "water-layer policy must preserve payload ownership and cover intrinsic-water regressions")
    block_entity_applier_text = (candidate / "source" / "org" / "powernukkitx" / "terra" / "crosschunk" / "journal" / "pnx" / "PnxBlockEntityIntentApplier.java").read_text(encoding="utf-8")
    require("position.y() > chunk.getDimensionData().getMaxHeight()" in block_entity_applier_text,
            "BlockEntity intent validation must honor PNX's inclusive maximum dimension Y")
    block_entity_applier_text = (candidate / "source" / "org" / "powernukkitx" / "terra" / "crosschunk" / "journal" / "pnx" / "PnxBlockEntityIntentApplier.java").read_text(encoding="utf-8")
    require("Throwable firstFailure = null;" in block_entity_applier_text
            and "catch (Throwable rollbackFailure)" in block_entity_applier_text
            and "if (firstFailure instanceof Error error) throw error;" in block_entity_applier_text,
            "BlockEntity rollback must continue closing every staged object and preserve cleanup failures")
    entity_applier_text = (candidate / "source" / "org" / "powernukkitx" / "terra" / "crosschunk" / "journal" / "pnx" / "PnxEntitySpawnIntentApplier.java").read_text(encoding="utf-8")
    entity_confirm_start = entity_applier_text.index("public static void confirm(Batch batch)")
    entity_confirm_end = entity_applier_text.index("public static void rollback(Batch batch)", entity_confirm_start)
    entity_confirm_text = entity_applier_text[entity_confirm_start:entity_confirm_end]
    entity_patch_text = (candidate / "patches" / "36-pnx-deferred-entity-api.patch").read_text(encoding="utf-8")
    lifecycle_patch_text = (candidate / "patches" / "36-stage36-deferred-entity-lifecycle.patch").read_text(encoding="utf-8")
    require("batch.stagedToActivate()" in entity_confirm_text
            and "entity.spawnToAll()" not in entity_confirm_text
            and "this.spawnToAll();" in entity_patch_text
            and "this.generationActivationComplete = true;" in entity_patch_text
            and "batch.stagedToActivate()" in lifecycle_patch_text
            and "for (Entity entity : batch.created()) entity.spawnToAll();" not in lifecycle_patch_text,
            "deferred entity activation must publish once inside the idempotent PNX activation path")
    require("pos.y() > chunk.getDimensionData().getMaxHeight()" in chunk_finalizer_text
            and "neighbourY > maxHeight" in chunk_finalizer_text
            and "intent.y() > chunk.getDimensionData().getMaxHeight()" in entity_applier_text,
            "PNX dimension maximum Y is inclusive across block, physics-neighbour and entity finalization")
    require("for (int y = maxY; y >= minY; y--)" in generator_text
            and "level.getMaxHeight()" in generator_text
            and "minHeight,maxHeight+1" in generator_text
            and "for(int y=fromY;y<toY;y++)" in generator_text,
            "Terra terrain sampling and biome assignment must include the inclusive maximum Y layer")
    populate_stage = generator_text[generator_text.index("class PopulateStage"):]
    require("catch(Throwable failure)" in populate_stage
            and "anchorSession.close()" in populate_stage
            and "failure.addSuppressed(cleanupFailure)" in populate_stage
            and "if (failure instanceof Error error) throw error;" in populate_stage,
            "PopulateStage must close its anchor session for every failure type without masking the original failure")
    runtime_text = (candidate / "source" / "org" / "powernukkitx" / "terra" / "crosschunk" / "runtime" / "PnxGenerationJournalRuntime.java").read_text(encoding="utf-8")
    finalizer_text = (candidate / "source" / "org" / "powernukkitx" / "terra" / "crosschunk" / "finalize" / "PnxCrossChunkFinalizer.java").read_text(encoding="utf-8")
    require("Prepared<PnxChunkHandle> retained = runtime.getPendingFinalization(target);" in finalizer_text
            and "retained.chunk().chunk() != generatingChunk" in finalizer_text
            and "currentDigest.equals(retained.digest())" in finalizer_text
            and "return CompletableFuture.completedFuture(null);" in finalizer_text
            and "if (!runtime.discardStaleFinalization(target, retained)" in finalizer_text
            and "runtime.<PnxChunkHandle>getPendingFinalization(target) == retained" in finalizer_text
            and "Stale target finalization is still pending while persistence or shutdown prevents invalidation" in finalizer_text,
            "retry must reuse a matching prepared chunk, reject replaced chunk instances, and reprepare only after projection changes")
    require("activeTargetFinalizations" in runtime_text
            and "startTargetFinalization(" in runtime_text
            and "if (existing != null) return existing;" in runtime_text
            and "activeTargetFinalizations.remove(target, created);" in runtime_text
            and "return runtime.startTargetFinalization(target, () -> {" in finalizer_text,
            "concurrent PNX callbacks for one target must share a single prepare future instead of racing chunk mutation")
    require("getPendingFinalization(target)" in finalizer_text
            and "runtime.clearPendingFinalization(target, prepared);" in finalizer_text
            and finalizer_text.index("coordinator.persist(prepared") < finalizer_text.index("runtime.clearPendingFinalization(target, prepared);")
            and "pendingFinalizations.remove(target, prepared)" in runtime_text,
            "prepared target finalization must remain available after save/ack failure and clear only after durable persistence succeeds")
    projection_test_text = (candidate / "tests" / "org" / "powernukkitx" / "terra" / "crosschunk" / "Stage33ProjectionDeterminismTest.java").read_text(encoding="utf-8")
    require("BlockEntity winner is independent of anchor append order" in projection_test_text
            and "physics duplicates merge deterministically with logical OR" in projection_test_text
            and "entity spawn intents resolve in stable UUID order" in projection_test_text
            and "entity spawn order is canonical" in projection_test_text,
            "all cross-chunk intent families must have deterministic append-order regression coverage")
    projection_text = (candidate / "source" / "org" / "powernukkitx" / "terra" / "crosschunk" / "journal" / "PlacementProjection.java").read_text(encoding="utf-8")
    digest_text = (candidate / "source" / "org" / "powernukkitx" / "terra" / "crosschunk" / "journal" / "PlacementDigest.java").read_text(encoding="utf-8")
    require("public static List<PlacementRecord> orderedRecords(Collection<PlacementRecord> records)" in projection_text
            and "Conflicting placement records share stable identity" in projection_text
            and "PlacementProjection.orderedRecords(records)" in digest_text
            and "repeated identical WAL records are canonicalized" in projection_test_text
            and "same stable placement identity with different content fails closed" in projection_test_text
            and "digest refuses ambiguous duplicate stable identities" in projection_test_text,
            "projection and digest must deduplicate identical placement identities and reject conflicting identity reuse")
    require("stableOrder = new TreeMap<>()" in projection_text
            and "local.put(new Position(write.x(),write.y(),write.z(),write.layer()),write)" in projection_text
            and "winners.putIfAbsent(cell.getKey()" in projection_text
            and "forward.equals(reverse)" in projection_test_text
            and "forwardDigest.equals(reverseDigest)" in projection_test_text
            and "out.writeByte(write.layer())" in digest_text,
            "cross-chunk projection and target digest must remain deterministic across anchor order and Bedrock layers")
    scheduler_path = candidate / "source" / "org" / "powernukkitx" / "terra" / "crosschunk" / "scheduler" / "CrossChunkDependencyScheduler.java"
    scheduler_text = scheduler_path.read_text(encoding="utf-8")
    scheduler_test_text = (candidate / "tests" / "org" / "powernukkitx" / "terra" / "crosschunk" / "Stage17DependencySchedulerTest.java").read_text(encoding="utf-8")
    require("lock.lock();try{\n            ensureOpen();\n            barrier=targets.get(target);" in scheduler_text
            and "lock.lock();try{\n            ensureOpen();\n            if(journal.isAnchorCompleted(worldKey,anchor))" in scheduler_text
            and "lock.lock();try{ensureOpen();barrier=targets.get(target);}" in scheduler_text,
            "scheduler target registration, activation and anchor opening must recheck closed state under the lifecycle lock")
    require("target registration is rejected after scheduler close" in scheduler_test_text
            and "anchor sessions cannot open after scheduler close" in scheduler_test_text
            and "target activation is rejected after scheduler close" in scheduler_test_text,
            "scheduler closed-state regression tests must cover registration, activation and anchor opening")
    require("Continental biome sample" in generator_text and "gridSize = 16" in generator_text
            and "spacing = 2048" in generator_text,
            "TerraGenerator must emit the deterministic 256-point sample over the original footprint")
    require("landPercent" in generator_text and "getID().toLowerCase(Locale.ROOT)" in generator_text,
            "continental sample must classify actual Terra biome-provider IDs")
    require("minimum_accepted_land_percent" in smoke_text
            and "land + 0 < 55.0 || land + 0 > 80.0" in smoke_text
            and "continental_land_percent" in smoke_text,
            "runtime smoke must parse the live biome-provider sample and reject extreme ocean/land imbalance")
    require("sampleGeneratedTerrainColumns(chunk)" in generator_text
            and "terrainSurfaceSampledChunks" in generator_text
            and "chunk.getBlockState(x, y, z)" in generator_text
            and "Generated terrain column sample" in generator_text,
            "TerraGenerator must sample actual generated block columns separately from biome IDs")
    require("terrain_column_count >= 1280" in smoke_text
            and "terrain_column_blocks_sampled" in smoke_text
            and "world_scale_representative" in smoke_text,
            "runtime smoke must require a minimum actual block-column sample and label its local scope")
    require("land + ocean != columns" in smoke_text
            and "calculated = 100.0 * land / columns" in smoke_text
            and "terrain-column counts or land percentage are inconsistent" in smoke_text
            and '"scope_note": "biome-provider sampling only; actual generated blocks are reported separately below"' in smoke_text,
            "runtime smoke must reconcile generated terrain counts and clearly separate biome-only sampling")
    require("fantasy_biome_count" in smoke_text and "fantasy_biome_sample_count" in smoke_text,
            "runtime smoke must confirm that fantasy biomes are actually selected by Terra's biome provider")
    require("placement skipped (fail-closed)" in smoke_text
            and "Structure has no usable identifier" in smoke_text,
            "runtime smoke must fail if a feature root is rejected for missing bounds/structure identity")
    deployment_script = (candidate / "deployment" / "configure-terra-world.sh").read_text(encoding="utf-8")
    require('load_phase != "STARTUP"' in deployment_script,
            "deployment must reject an adapter that loads after the default world generator is created")
    require("Generation diagnostic severity={}" in generator_text and "diagnostic -> log.warn" in generator_text,
            "PNXServerWorld placement diagnostics must be wired into runtime logs")
    placement_adapter = candidate / "source" / "org" / "powernukkitx" / "terra" / "delegate" / "PNXServerWorld.java"
    placement_text = placement_adapter.read_text(encoding="utf-8")
    require("Structure placement committed" in placement_text
            and "committed_structure_placement_count" in smoke_text,
            "runtime smoke must report successfully committed Terra structures")
    setup_cleanup = (
        "try {\n            journalTicket = anchorSession == null ? null : anchorSession.beginPlacement();",
        "journalTicket.abort();",
        "guard.abort();",
        "guardScope.close();",
        "throw setupFailure;",
    )
    require(all(fragment in placement_text for fragment in setup_cleanup),
            "root placement setup failure must abort its ticket, abort the guard, and restore the thread-local scope")
    entity_intent = candidate / "source" / "org" / "powernukkitx" / "terra" / "crosschunk" / "journal" / "EntitySpawnIntent.java"
    entity_intent_text = entity_intent.read_text(encoding="utf-8")
    staged_entity = candidate / "source" / "org" / "powernukkitx" / "terra" / "delegate" / "PNXStagedEntityDelegate.java"
    staged_entity_text = staged_entity.read_text(encoding="utf-8")
    require("y < Integer.MIN_VALUE || y > Integer.MAX_VALUE" in entity_intent_text
            and "y < Integer.MIN_VALUE || y > Integer.MAX_VALUE" in staged_entity_text
            and "assertInvalidVerticalCoordinate(key" in (candidate / "tests" / "org" / "powernukkitx" / "terra" / "crosschunk" / "Stage27EntitySpawnJournalTest.java").read_text(encoding="utf-8"),
            "entity spawn intents and staged delegates must reject vertical coordinates that overflow block-coordinate guards")
    placement_journal = candidate / "source" / "org" / "powernukkitx" / "terra" / "crosschunk" / "journal" / "PlacementJournal.java"
    placement_journal_text = placement_journal.read_text(encoding="utf-8")
    entity_journal_test = candidate / "tests" / "org" / "powernukkitx" / "terra" / "crosschunk" / "Stage27EntitySpawnJournalTest.java"
    entity_journal_test_text = entity_journal_test.read_text(encoding="utf-8")
    placement_record = candidate / "source" / "org" / "powernukkitx" / "terra" / "crosschunk" / "journal" / "PlacementRecord.java"
    placement_record_text = placement_record.read_text(encoding="utf-8")
    require("spawnIds.add(spawn.stableUuid())" in placement_record_text
            and "Duplicate entity UUID inside one placement" in placement_record_text
            and "duplicate entity UUID inside one placement accepted" in entity_journal_test_text
            and "catch (IllegalArgumentException expected)" in entity_journal_test_text,
            "placement record must reject duplicate entity UUIDs at construction and cover the fail-closed behavior with a regression test")
    require("Set<BlockEntityPosition> blockEntityPositions = new HashSet<>()" in placement_record_text
            and "Duplicate BlockEntity coordinate inside one placement" in placement_record_text
            and "duplicate BlockEntity coordinates inside one placement accepted" in (candidate / "tests" / "org" / "powernukkitx" / "terra" / "crosschunk" / "Stage25IntentFinalizationTest.java").read_text(encoding="utf-8"),
            "placement record must reject duplicate BlockEntity coordinates and cover the invariant with a regression test")
    nested_merge = placement_text[placement_text.index("private PlacementGuardHost.PlacementScope scopeFor"):]
    require("for (BlockEntityIntent intent : transaction.blockEntities)" in nested_merge
            and "recordBlockEntityIntent(transaction.parent, intent)" in nested_merge,
            "nested placement merge must preserve last-write-wins BlockEntity intents without creating duplicate positions")
    require("IOException | RuntimeException | Error journalFailure" in nested_merge
            and "journalFailure.addSuppressed(cleanupFailure)" in nested_merge
            and "abort();" in nested_merge,
            "root placement commit failures must abort the scope and preserve the original failure")
    require("if (guardState.state() != PlacementRuntimeGuard.State.OPEN)" in nested_merge
            and "catch (RuntimeException | Error commitFailure)" in nested_merge
            and "commitFailure.addSuppressed(cleanupFailure)" in nested_merge
            and "if (!finished)" in nested_merge,
            "all placement commit paths must abort and close unfinished scopes after post-WAL publication failures")
    require("catch (RuntimeException | Error nestedMergeFailure)" in nested_merge
            and "transaction.guard.abort()" in nested_merge
            and "partially merged child state can never" in nested_merge,
            "a partially failed nested merge must poison the shared root guard")
    chunk_adapter = candidate / "source" / "org" / "powernukkitx" / "terra" / "delegate" / "PNXChunkDelegate.java"
    chunk_adapter_text = chunk_adapter.read_text(encoding="utf-8")
    require("world.setBlockState(x, y, z, blockState, physics)" in chunk_adapter_text
            and "world.setBlockState(x, y, z, blockState, false)" in chunk_adapter_text
            and "world.getBlockState(x, y, z)" in chunk_adapter_text
            and "chunk.setBlockState(" not in chunk_adapter_text
            and "chunk.getBlockState(" not in chunk_adapter_text,
            "Terra chunk facade must route reads/writes through the guarded staged world adapter")
    deployment_config = candidate / "deployment" / "configure-terra-world.sh"
    deployment_text = deployment_config.read_text(encoding="utf-8")
    require('field("load") != "STARTUP"' in deployment_text,
            "deployment must require STARTUP plugin loading before PNX initializes worlds")
    require("Terra-common-*.jar" in deployment_text,
            "deployment preflight must reject standalone Terra-common plugin JARs")
    for required_class in ("TerraPlugin.class", "PNXPlatform.class", "TerraGenerator.class"):
        require(required_class in deployment_text,
                f"deployment JAR preflight must require {required_class}")
    require('overworld["name"] = "terra"' in deployment_text
            and 'preset["pack"] = "overworld"' in deployment_text,
            "deployment must select Terra and the OVERWORLD ConfigPack for dimension zero")
    sanitizer = candidate / "source" / "org" / "powernukkitx" / "terra" / "crosschunk" / "state" / "SpongeBlockStateSanitizer.java"
    require(sanitizer.is_file(), "Sponge block-entity SNBT sanitizer is missing")
    require("stripBlockEntityNbt" in sanitizer.read_text(encoding="utf-8"),
            "Sponge block-entity SNBT sanitizer method is missing")
    world_handle_text = world_handle.read_text(encoding="utf-8")
    require("SpongeBlockStateSanitizer.splitBlockEntityNbt(normalized)" in world_handle_text
            and "new PNXBlockEntityState(finalState, parts[1])" in world_handle_text,
            "PNXWorldHandle must normalize Sponge palette SNBT while preserving its BlockEntity payload")
    require("handles/PNXWorldHandle.java" in apply_script.read_text(encoding="utf-8"),
            "PNXWorldHandle compatibility overlay is not installed into the adapter")
    full_overlay_runner = candidate / "apply-stages1-55.sh"
    require(full_overlay_runner.is_file(), "full Stage 1–55 upstream overlay runner is missing")
    full_overlay_text = full_overlay_runner.read_text(encoding="utf-8")
    require('"$ROOT/apply-stages1-48.sh" "$@"' in full_overlay_text
            and "54-sponge-blockentity-capture.patch" in full_overlay_text
            and "55-terra-placement-guard-wiring.patch" in full_overlay_text,
            "full upstream overlay runner must apply the Stage 54 and 55 Terra integrations after Stage 1–48")
    fantasy_installer = candidate / "content-pack" / "apply-fantasy-pack.sh"
    require(fantasy_installer.is_file(), "fantasy ConfigPack installer is missing")
    fantasy_installer_text = fantasy_installer.read_text(encoding="utf-8")
    require("from hashlib import sha256" in fantasy_installer_text
            and "byte-identical installation" in fantasy_installer_text
            and "len(feature_names) != 150" in fantasy_installer_text
            and "len(structure_names) != 150" in fantasy_installer_text,
            "fantasy installer must verify all one hundred fifty feature and structure assets by SHA-256")
    bounds_generator = candidate / "tools" / "generate_bounds_profiles.py"
    require(bounds_generator.is_file(), "Origen bounds generator is missing")
    bounds_generator_text = bounds_generator.read_text(encoding="utf-8")
    require('public static ScriptBoundsProfile resolveRuntimeProfile(String featureId, String structureId)' in bounds_generator_text
            and "com.dfsek.terra.addons.palette.shortcut.block.SingletonStructure" in bounds_generator_text
            and "com.dfsek.terra.addons.ore.ores.VanillaOre" in bounds_generator_text,
            "bounds generator must preserve audited profile resolution for Terra wrapper types")
    require('ap.add_argument("--minimum-roots", type=int, default=228' in bounds_generator_text
            and "expected at least {args.minimum_roots}" in bounds_generator_text,
            "Origen bounds generation must reject incomplete post-overlay inventories below 228 roots")
    bounds_tests = (candidate / "validation" / "test_bounds_expression_analyzer.py").read_text(encoding="utf-8")
    require("unresolved = set()" in bounds_generator_text
            and "env.pop(name, None)" in bounds_generator_text
            and "unresolved.add(name)" in bounds_generator_text
            and "test_unresolved_conditional_reassignment_invalidates_previous_bound" in bounds_tests,
            "Origen bounds analysis must invalidate stale intervals after unresolved conditional reassignment")
    require("def bound_low(v: float)" in bounds_generator_text
            and "return math.floor(v)" in bounds_generator_text
            and "def bound_high(v: float)" in bounds_generator_text
            and "return math.ceil(v)" in bounds_generator_text
            and "test_generated_profile_rounds_interval_bounds_outward" in bounds_tests,
            "generated Origen profiles must round fractional interval endpoints outward on all axes")
    require("def count_for_headers(source: str)" in bounds_generator_text
            and "declared_loop_count = count_for_headers(source)" in bounds_generator_text
            and "unsupported for-loop syntax requires runtime-bounded analysis" in bounds_generator_text
            and "test_unsupported_for_loop_syntax_fails_closed" in bounds_tests
            and "test_loop_scanner_ignores_for_text_inside_strings" in bounds_tests,
            "Origen bounds analysis must reject unrecognized TerraScript loops without treating quoted text as executable code")
    require('def iter_calls(source: str)' in bounds_generator_text
            and "Yield executable Terra calls, ignoring call-like text inside quoted strings" in bounds_generator_text
            and "test_call_scanner_ignores_call_like_text_inside_strings" in bounds_tests,
            "Origen bounds analysis must ignore fake block/read/entity calls embedded in TerraScript strings")
    require("def mask_string_literals(source: str)" in bounds_generator_text
            and "masked = mask_string_literals(source)" in bounds_generator_text
            and "test_variable_and_loop_validation_ignore_quoted_code" in bounds_tests,
            "Origen bounds analysis must exclude quoted source fragments from numeric assignments and control-flow checks")
    for required_root in (
        "fantasy_ancient_city", "fantasy_ancient_sanctuary", "fantasy_castle_keep",
        "fantasy_crystal_cluster", "fantasy_floating_island", "fantasy_homestead",
        "fantasy_lake", "fantasy_ruined_watchtower", "fantasy_underground_crypt",
        "fantasy_underground_hall", "fantasy_underground_catacombs",
        "fantasy_village", "fantasy_coastal_beacon", "fantasy_grain_market", "fantasy_windmill", "fantasy_amphitheatre", "fantasy_snow_shelter", "fantasy_astral_gate", "fantasy_caravan_camp", "fantasy_aqueduct", "fantasy_sawmill", "fantasy_moon_pavilion", "fantasy_witch_hut", "fantasy_stone_circle", "fantasy_sun_tomb", "fantasy_burial_mound", "fantasy_forge", "fantasy_glasshouse", "fantasy_timber_stockade", "fantasy_smokehouse", "fantasy_hunting_lodge", "fantasy_hay_barn", "fantasy_beached_cutter", "fantasy_salt_pan", "fantasy_drowned_colonnade", "fantasy_wrecked_galley", "fantasy_tide_temple", "fantasy_whale_skeleton", "fantasy_pearl_vault", "fantasy_vent_foundry", "fantasy_abyssal_spire", "fantasy_submerged_lock", "fantasy_fossil_gallery", "fantasy_root_library", "fantasy_frost_throne", "fantasy_abandoned_mine", "fantasy_silk_prison", "fantasy_moss_cistern", "fantasy_magma_conduit", "fantasy_alpine_chapel", "fantasy_star_dome", "fantasy_quarry_crane", "fantasy_mountain_viaduct", "fantasy_bell_tower", "fantasy_termite_cathedral", "fantasy_raised_granary", "fantasy_orchid_cloister", "fantasy_camel_corral", "fantasy_sandstone_maze", "fantasy_falcon_roost", "fantasy_jousting_field", "fantasy_ice_dock", "fantasy_net_loft", "fantasy_basalt_furnace", "fantasy_stepped_ziggurat", "fantasy_river_weir", "fantasy_bamboo_dojo", "fantasy_hanging_garden", "fantasy_rain_court", "fantasy_potter_workshop", "fantasy_glacier_rift", "fantasy_caravan_sled", "fantasy_salt_blossom_field", "fantasy_canyon_station", "fantasy_sand_oracle", "fantasy_woodland_school", "fantasy_fur_trader", "fantasy_canopy_walk", "fantasy_spore_garden", "fantasy_gatehouse", "fantasy_bandit_den", "fantasy_sundial_plaza", "fantasy_olive_press", "fantasy_peat_cutting", "fantasy_apothecary_hall", "fantasy_rope_bridge", "fantasy_paper_mill", "fantasy_winter_arena", "fantasy_ranger_outpost", "fantasy_resin_distillery", "fantasy_archery_range", "fantasy_ancient_rib_vault", "fantasy_fishing_blind", "fantasy_cliff_signal", "fantasy_wind_harp", "fantasy_tar_extractor", "fantasy_avalanche_shelter", "fantasy_hunting_pit", "fantasy_dragon_roost", "fantasy_mirage_pool", "fantasy_toll_barrier", "fantasy_charcoal_depot", "fantasy_cliff_dwelling", "fantasy_fairy_ring", "fantasy_prism_engine", "fantasy_oath_hall", "fantasy_snow_labyrinth", "fantasy_tidal_trap", "fantasy_reed_weaver", "fantasy_mangrove_boardwalk", "fantasy_wreckers_cove", "fantasy_sea_organ", "fantasy_sunken_forum", "fantasy_anchor_graveyard", "fantasy_glacial_chimney", "fantasy_drowned_greenhouse", "fantasy_mosaic_bath", "fantasy_basalt_causeway", "fantasy_ice_fang_ring", "fantasy_pearl_stair", "fantasy_leviathan_cage", "fantasy_sunken_astrolabe", "fantasy_clam_bed", "fantasy_broken_drydock", "fantasy_frost_seal", "fantasy_echo_labyrinth", "fantasy_resin_workshop", "fantasy_crystal_choir", "fantasy_spore_terrace", "fantasy_abyss_checkpoint", "fantasy_spring_bathhouse", "fantasy_cacao_dryer", "fantasy_jaguar_court", "fantasy_polar_survey_camp", "fantasy_avalanche_fence", "fantasy_dark_citadel", "fantasy_hide_tannery", "fantasy_spore_bell", "fantasy_caravanserai", "fantasy_oil_cistern", "fantasy_tree_fort", "fantasy_sky_burial", "fantasy_rune_library", "fantasy_harvest_fair", "fantasy_ice_boathouse", "fantasy_cliff_kiln", "fantasy_pearl_diver_camp", "fantasy_tidal_clock", "fantasy_water_bridge", "fantasy_charcoal_kiln",
    ):
        require(required_root in bounds_generator_text,
                f"Origen bounds generator static-root gate is missing {required_root}")
    require("--minimum-roots 228" in (candidate.parent / ".github" / "workflows" / "build.yml").read_text(encoding="utf-8"),
            "R16 build workflow must pass the 228-root inventory floor to bounds generation")
    require("--minimum-roots 228" in (candidate.parent / ".github" / "workflows" / "r16-stage50-acceptance.yml").read_text(encoding="utf-8"),
            "R16 acceptance workflow must pass the 228-root inventory floor to bounds generation")
    for biome_file in (
        "crystal_highlands.yml", "enchanted_grove.yml", "ancient_highlands.yml",
        "whispering_plains.yml", "whispering_valleys.yml",
        "crystal_highlands_mediterranean.yml", "ancient_highlands_mediterranean.yml",
        "enchanted_grove_subtropical.yml", "fantasy_canyonlands.yml",
        "fantasy_crystal_caves.yml", "fantasy_moss_grotto.yml", "fantasy_deepslate_abyss.yml",
    ):
        require(f'"{biome_file}"' in fantasy_installer_text,
                f"fantasy installer SHA-256 manifest is missing biome {biome_file}")
    require(len(feature_root_ids) >= 228,
            f"post-overlay inventory contains only {len(feature_root_ids)} feature roots; all 228 are required")
    require(summary.get("feature_roots", 0) >= 228 and summary.get("profiles_generated", 0) >= 228,
            "bounds generator did not produce profiles for all 228 Terra structure roots")
    require(catalog_ids == feature_root_ids,
            f"catalog coverage mismatch: missing={sorted(feature_root_ids-catalog_ids)[:12]}, "
            f"extra={sorted(catalog_ids-feature_root_ids)[:12]}")
    require("RUNTIME_BOUNDED_FALLBACK" in catalog,
            "catalog is missing explicit runtime-bounded profiles")
    require("UNVERIFIED_DENY_ALL; unknown structure id" in catalog,
            "catalog must retain deny-all behavior for IDs outside the pinned inventory")
    require('Map.entry("<unverified-deny-all>"' not in catalog,
            "unknown-ID deny-all sentinel must never be admitted as an inventory root")
    require(inventory.get("summary", {}).get("duplicate_script_id_count", 0) == 0,
            "duplicate TerraScript IDs found")
    require(not inventory.get("unmatched_feature_root_ids"),
            "feature roots reference missing scripts/definitions")
    require(not inventory.get("unresolved_feature_yaml"),
            "unresolved feature YAML found")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = {
        "stage": 50,
        "status": "PASS",
        "checks": checks,
        "world_balance": {
            "worldwide_land_biome_count": worldwide_land_biome_count,
            "worldwide_land_feature_roots": list(worldwide_land_features),
            "continental_offset": continental_values["continental-offset"],
            "continental_scale": continental_values["continental-scale"],
            "continental_spread": continental_values["continental-spread"],
            "documented_target_land_fraction_percent": target_land_fraction_percent,
            "runtime_land_fraction_certified": False,
        },
        "bounds": {
            "feature_roots": summary.get("feature_roots"),
            "static_profiles": summary.get("static_profiles"),
            "runtime_bounded_profiles": summary.get("runtime_bounded_profiles"),
            "unverified_deny_all_profiles": summary.get("unverified_deny_all_profiles"),
        },
        "compatibility": {
            "terra_config_head": block_audit.get("config_pack_head"),
            "pnx_head": block_audit.get("pnx_head"),
            "terra_script_count": block_audit.get("terra_script_count"),
            "structure_yaml_definition_count": block_audit.get("structure_yaml_definition_count"),
            "dynamic_nested_target_script_count": block_audit.get("dynamic_nested_target_script_count"),
            "block_state_literal_count": block_audit.get("block_state_literal_count"),
            "block_identifier_mismatches": block_audit.get("block_identifier_mismatches"),
            "block_state_unmatched_property_variants": block_audit.get("block_state_unmatched_property_variants"),
            "dynamic_block_state_expression_count": block_audit.get("dynamic_block_state_expression_count"),
            "unresolved_dynamic_block_expression_count": block_audit.get("unresolved_dynamic_block_expression_count"),
            "fantasy_unresolved_dynamic_block_expression_count": block_audit.get("fantasy_unresolved_dynamic_block_expression_count"),
        },
        "scope": "all feature roots have a static proof or finite runtime guard; runtime guard aborts on envelope/budget violations. Dynamic block-state expressions and actual world placement still require runtime acceptance.",
    }
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
