# Статический аудит контент-пака Fantasy R16 (2026-12-27)

Объект: `PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/` (+ `content-pack/apply-fantasy-pack.sh`).
Метод: локальный Python-скан без сети и без установки пакетов. PyYAML недоступен (`import yaml` → ModuleNotFoundError),
поэтому YAML проверен самописным валидатором (табы/чётность отступов, наличие `key:` у каждой строки, дубликаты ключей в маппинге,
BOM/CRLF, пустые файлы, ссылки `$file.yml:` и `<< meta.yml:`).

## 1. Метрики

| Метрика | Факт | Матрица (PNXRTP_ACCEPTANCE_MATRIX.md) | Совпадение |
|---|---|---|---|
| YAML-файлов в `content-pack/fantasy` | **165** (15 biomes + 150 features) | 1069 / 1064 (весь ZIP, все стадии) | не сравнимо: здесь только слой fantasy, не весь pack |
| из них биомов (`biomes/*.yml`) | **15**, все неабстрактные (0 `abstract: true`), 15 уникальных `id`, 0 extras вне 60 | — | — |
| из них feature-описаний (`features/fantasy/*.yml`) | **150** | — | — |
| Целевых ID биомов из 60 (список `validation/evidence/exact-r16-biomes/provider-declared.tsv`) | **15 / 60** присутствуют в `biomes/` | — | 45 отсутствуют (см. ниже) |
| TerraScript `.tesf` | **150**, все в `structures/fantasy/`, 150 уникальных стемов | 456 всего TESF / 169 fantasy | не совпадает по TESF: 150 vs 169 (в этом кандидате только 150; 169 — число из более раннего/полного варианта) |
| `manifest.json` | 150 features, 150 structures, 15 biomes — все совпадают с файлами | 155 архитектурных кандидатов / 169 корней | 150 ≠ 155/169 |
| YAML-синтаксис (базовый) | 0 табов, 0 ошибок чётности отступа, 0 дублей топ-ключей, 0 BOM/CRLF, 0 пустых | — | PASS (базовая проверка) |
| `features_note` в manifest | упоминает 150 feature / 150 script / 15 biome | — | согласовано с фактом |

## 2. Список структурных root-ов (`structures/fantasy/*.tesf`, 150 шт.)

fantasy_abandoned_mine, fantasy_abyss_checkpoint, fantasy_abyssal_spire, fantasy_alpine_chapel, fantasy_amphitheatre,
fantasy_anchor_graveyard, fantasy_ancient_city, fantasy_ancient_rib_vault, fantasy_ancient_sanctuary, fantasy_apothecary_hall,
fantasy_aqueduct, fantasy_archery_range, fantasy_astral_gate, fantasy_avalanche_fence, fantasy_avalanche_shelter,
fantasy_bamboo_dojo, fantasy_bandit_den, fantasy_basalt_causeway, fantasy_basalt_furnace, fantasy_beached_cutter,
fantasy_bell_tower, fantasy_broken_drydock, fantasy_burial_mound, fantasy_cacao_dryer, fantasy_camel_corral,
fantasy_canopy_walk, fantasy_canyon_station, fantasy_caravan_camp, fantasy_caravan_sled, fantasy_caravanserai,
fantasy_castle_keep, fantasy_charcoal_depot, fantasy_charcoal_kiln, fantasy_clam_bed, fantasy_cliff_dwelling,
fantasy_cliff_kiln, fantasy_cliff_signal, fantasy_coastal_beacon, fantasy_crystal_choir, fantasy_crystal_cluster,
fantasy_dark_citadel, fantasy_dragon_roost, fantasy_drowned_colonnade, fantasy_drowned_greenhouse, fantasy_echo_labyrinth,
fantasy_fairy_ring, fantasy_falcon_roost, fantasy_fishing_blind, fantasy_floating_island, fantasy_forge,
fantasy_fossil_gallery, fantasy_frost_seal, fantasy_frost_throne, fantasy_fur_trader, fantasy_gatehouse,
fantasy_glacial_chimney, fantasy_glacier_rift, fantasy_glasshouse, fantasy_grain_market, fantasy_hanging_garden,
fantasy_harvest_fair, fantasy_hay_barn, fantasy_hide_tannery, fantasy_homestead, fantasy_hunting_lodge,
fantasy_hunting_pit, fantasy_ice_boathouse, fantasy_ice_dock, fantasy_ice_fang_ring, fantasy_jaguar_court,
fantasy_jousting_field, fantasy_lake, fantasy_leviathan_cage, fantasy_magma_conduit, fantasy_mangrove_boardwalk,
fantasy_mirage_pool, fantasy_moon_pavilion, fantasy_mosaic_bath, fantasy_moss_cistern, fantasy_mountain_viaduct,
fantasy_net_loft, fantasy_oath_hall, fantasy_oil_cistern, fantasy_olive_press, fantasy_orchid_cloister,
fantasy_paper_mill, fantasy_pearl_diver_camp, fantasy_pearl_stair, fantasy_pearl_vault, fantasy_peat_cutting,
fantasy_polar_survey_camp, fantasy_potter_workshop, fantasy_prism_engine, fantasy_quarry_crane, fantasy_rain_court,
fantasy_raised_granary, fantasy_ranger_outpost, fantasy_reed_weaver, fantasy_resin_distillery, fantasy_resin_workshop,
fantasy_river_weir, fantasy_root_library, fantasy_rope_bridge, fantasy_ruined_watchtower, fantasy_rune_library,
fantasy_salt_blossom_field, fantasy_salt_pan, fantasy_sand_oracle, fantasy_sandstone_maze, fantasy_sawmill,
fantasy_sea_organ, fantasy_silk_prison, fantasy_sky_burial, fantasy_smokehouse, fantasy_snow_labyrinth,
fantasy_snow_shelter, fantasy_spore_bell, fantasy_spore_garden, fantasy_spore_terrace, fantasy_spring_bathhouse,
fantasy_star_dome, fantasy_stepped_ziggurat, fantasy_stone_circle, fantasy_submerged_lock, fantasy_sun_tomb,
fantasy_sundial_plaza, fantasy_sunken_astrolabe, fantasy_sunken_forum, fantasy_tar_extractor, fantasy_termite_cathedral,
fantasy_tidal_clock, fantasy_tidal_trap, fantasy_tide_temple, fantasy_timber_stockade, fantasy_toll_barrier,
fantasy_tree_fort, fantasy_underground_catacombs, fantasy_underground_crypt, fantasy_underground_hall, fantasy_vent_foundry,
fantasy_village, fantasy_water_bridge, fantasy_whale_skeleton, fantasy_wind_harp, fantasy_windmill,
fantasy_winter_arena, fantasy_witch_hut, fantasy_woodland_school, fantasy_wrecked_galley, fantasy_wreckers_cove

## 3. Найденные проблемы (не более 20 строк)

1. PyYAML недоступен — YAML проверен эвристически, не полноценным парсером.
2. Биомов 15/60 целевых: отсутствуют 45 (ARCHIPELAGO, ARID_*, BADLANDS*, DESERT*, FOREST*, BOREAL_*, EMBERGLASS_VENTS, LUMEN_MYCOGLEN, …).
3. TESF 150 ≠ 169 (матрица) и структурных кандидатов 150 ≠ 155/169.
4. `biomes/*.yml` ссылаются на `biomes/colors.yml` (15 файлов) — файла в `content-pack/fantasy/` нет (ожидается после применения к базовому Terra-паку).
5. 110 ссылок `$meta.yml:` / `<< meta.yml:` — `meta.yml` в пакете отсутствует; ключ `floating-island-max-y` не входит в pinned upstream meta, добавляется скриптом `apply-fantasy-pack.sh`.
6. 150 feature-YAML ссылаются на `structures/fantasy/*.tesf` — проверено: 0 битых ссылок.
7. 88 ссылок на `FANTASY_*` feature ID в YAML — все определены в `features/fantasy/`, 0 битых.
8. Дубликатов имён файлов и `id` нет; пустых `.yml`/`.tesf` нет; минимальный `.tesf` > 200 байт.
9. В `content-pack/fantasy` нет `pack.yml` (ожидаемо: только файлы слоя, устанавливаемые скриптом в базовый pack).

## 4. Вывод
Пакет внутренне согласован (150 feature ↔ 150 TESF ↔ manifest ↔ 15 биомов, 0 битых ссылок, 0 дублей),
но по цифрам не совпадает с полной матрицей (169/155/60): в этом кандидате только 15/60 биомов и 150 TESF.
Базовая синтаксическая проверка YAML чистая; полноценная YAML-валидация не выполнена (PyYAML отсутствует, установка не производилась).
