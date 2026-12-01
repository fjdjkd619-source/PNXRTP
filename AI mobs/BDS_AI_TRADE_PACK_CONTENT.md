# BDS 1.26.66.1 — effective mob AI and villager trade data

Source: behavior-pack containers from the exact BDS ZIP. Versioned vanilla layers are collapsed by relative path, selecting the highest version present. Item-level trade contents are intentionally not listed.

## Coverage
- JSON files across all pack layers: 7625
- Parsed JSON files: 7625
- Entity definition files across layers: 1451
- Effective entity definitions after vanilla-layer overlay: 267
- Effective villager-related variants: 5
- Trade documents across layers: 117
- Effective trade documents after layer overlay: 33
- Aggregate tier entries in effective trade documents: 121
- Aggregate trade groups/offers in effective trade documents: 556
- Effective spawn-rule documents: 66
- Effective POI documents detected in JSON: 20

## Effective villager entity variants
### minecraft:villager
- Selected pack layer: vanilla_1.21.0
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.open_door, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.restrict_open_door, minecraft:behavior.share_items, minecraft:behavior.take_flower, minecraft:behavior.trade_with_player, minecraft:navigation.walk, minecraft:trade_table
- Components: 31; component groups: 20; events: 14

### minecraft:villager_v2
- Selected pack layer: vanilla_1.26.20
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.explore_outskirts, minecraft:behavior.fertilize_farm_block, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:behavior.work_composter, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Components: 39; component groups: 54; events: 38

### minecraft:wandering_trader
- Selected pack layer: vanilla_1.21.0
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.drink_milk, minecraft:behavior.drink_potion, minecraft:behavior.float, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.move_towards_home_restriction, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:economy_trade_table, minecraft:navigation.walk
- Components: 33; component groups: 3; events: 4

### minecraft:zombie_villager
- Selected pack layer: vanilla_1.20.80
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Components: 29; component groups: 19; events: 5

### minecraft:zombie_villager_v2
- Selected pack layer: vanilla_1.26.20
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Components: 33; component groups: 33; events: 9

## AI component coverage across effective entity definitions
- Distinct behavior, memory, navigation and trade component keys: 178
- minecraft:behavior.look_at_player — used by 72 effective entity definitions
- minecraft:navigation.walk — used by 69 effective entity definitions
- minecraft:behavior.random_stroll — used by 67 effective entity definitions
- minecraft:behavior.random_look_around — used by 58 effective entity definitions
- minecraft:behavior.nearest_attackable_target — used by 52 effective entity definitions
- minecraft:behavior.float — used by 49 effective entity definitions
- minecraft:behavior.hurt_by_target — used by 45 effective entity definitions
- minecraft:behavior.panic — used by 37 effective entity definitions
- minecraft:behavior.melee_box_attack — used by 35 effective entity definitions
- minecraft:behavior.tempt — used by 31 effective entity definitions
- minecraft:behavior.mount_pathing — used by 29 effective entity definitions
- minecraft:behavior.avoid_mob_type — used by 28 effective entity definitions
- minecraft:behavior.breed — used by 26 effective entity definitions
- minecraft:behavior.follow_parent — used by 24 effective entity definitions
- minecraft:behavior.pickup_items — used by 23 effective entity definitions
- minecraft:behavior.equip_item — used by 20 effective entity definitions
- minecraft:behavior.ranged_attack — used by 15 effective entity definitions
- minecraft:navigation.generic — used by 14 effective entity definitions
- minecraft:behavior.random_swim — used by 12 effective entity definitions
- minecraft:behavior.find_mount — used by 11 effective entity definitions
- minecraft:behavior.player_ride_tamed — used by 10 effective entity definitions
- minecraft:behavior.stomp_turtle_egg — used by 9 effective entity definitions
- minecraft:behavior.flee_sun — used by 7 effective entity definitions
- minecraft:behavior.swim_idle — used by 6 effective entity definitions
- minecraft:behavior.run_around_like_crazy — used by 6 effective entity definitions
- minecraft:behavior.swim_wander — used by 6 effective entity definitions
- minecraft:behavior.follow_owner — used by 5 effective entity definitions
- minecraft:behavior.leap_at_target — used by 5 effective entity definitions
- minecraft:behavior.celebrate — used by 5 effective entity definitions
- minecraft:behavior.move_to_village — used by 5 effective entity definitions
- minecraft:behavior.move_to_water — used by 4 effective entity definitions
- minecraft:behavior.stay_while_sitting — used by 4 effective entity definitions
- minecraft:behavior.teleport_to_owner — used by 4 effective entity definitions
- minecraft:behavior.move_towards_home_restriction — used by 4 effective entity definitions
- minecraft:behavior.timer_flag_1 — used by 4 effective entity definitions
- minecraft:behavior.look_at_entity — used by 4 effective entity definitions
- minecraft:behavior.go_home — used by 3 effective entity definitions
- minecraft:behavior.random_hover — used by 3 effective entity definitions
- minecraft:navigation.hover — used by 3 effective entity definitions
- minecraft:behavior.slime_float — used by 3 effective entity definitions
- minecraft:behavior.slime_keep_on_jumping — used by 3 effective entity definitions
- minecraft:behavior.slime_random_direction — used by 3 effective entity definitions
- minecraft:behavior.move_towards_dwelling_restriction — used by 3 effective entity definitions
- minecraft:behavior.look_at_trading_player — used by 3 effective entity definitions
- minecraft:behavior.take_flower — used by 3 effective entity definitions
- minecraft:behavior.trade_with_player — used by 3 effective entity definitions
- minecraft:behavior.random_look_around_and_sit — used by 3 effective entity definitions
- minecraft:behavior.float_wander — used by 3 effective entity definitions
- minecraft:navigation.float — used by 3 effective entity definitions
- minecraft:behavior.nearest_prioritized_attackable_target — used by 3 effective entity definitions
- minecraft:behavior.controlled_by_player — used by 2 effective entity definitions
- minecraft:behavior.squid_dive — used by 2 effective entity definitions
- minecraft:behavior.squid_flee — used by 2 effective entity definitions
- minecraft:behavior.squid_idle — used by 2 effective entity definitions
- minecraft:behavior.squid_move_away_from_ground — used by 2 effective entity definitions
- minecraft:behavior.squid_out_of_water — used by 2 effective entity definitions
- minecraft:behavior.ocelot_sit_on_block — used by 2 effective entity definitions
- minecraft:behavior.ocelotattack — used by 2 effective entity definitions
- minecraft:behavior.slime_attack — used by 2 effective entity definitions
- minecraft:behavior.avoid_block — used by 2 effective entity definitions
- minecraft:behavior.follow_mob — used by 2 effective entity definitions
- minecraft:behavior.celebrate_survive — used by 2 effective entity definitions
- minecraft:behavior.harvest_farm_block — used by 2 effective entity definitions
- minecraft:behavior.make_love — used by 2 effective entity definitions
- minecraft:behavior.move_indoors — used by 2 effective entity definitions
- minecraft:behavior.move_outdoors — used by 2 effective entity definitions
- minecraft:behavior.play — used by 2 effective entity definitions
- minecraft:behavior.receive_love — used by 2 effective entity definitions
- minecraft:behavior.share_items — used by 2 effective entity definitions
- minecraft:behavior.trade_interest — used by 2 effective entity definitions
- minecraft:economy_trade_table — used by 2 effective entity definitions
- minecraft:behavior.jump_to_block — used by 2 effective entity definitions
- minecraft:behavior.place_block — used by 2 effective entity definitions
- minecraft:behavior.follow_caravan — used by 2 effective entity definitions
- minecraft:behavior.follow_target_captain — used by 2 effective entity definitions
- minecraft:behavior.move_to_random_block — used by 2 effective entity definitions
- minecraft:behavior.lay_egg — used by 2 effective entity definitions
- minecraft:behavior.move_to_land — used by 2 effective entity definitions
- minecraft:behavior.drink_potion — used by 2 effective entity definitions
- minecraft:behavior.charge_held_item — used by 2 effective entity definitions
- minecraft:behavior.aquatic_charge_attack — used by 2 effective entity definitions
- minecraft:behavior.raid_garden — used by 2 effective entity definitions
- minecraft:navigation.climb — used by 2 effective entity definitions
- minecraft:behavior.guardian_attack — used by 2 effective entity definitions
- minecraft:behavior.find_underwater_treasure — used by 1 effective entity definitions
- minecraft:behavior.random_breach — used by 1 effective entity definitions
- minecraft:behavior.swim_up_for_breath — used by 1 effective entity definitions
- minecraft:behavior.swim_with_entity — used by 1 effective entity definitions
- minecraft:behavior.beg — used by 1 effective entity definitions
- minecraft:behavior.owner_hurt_by_target — used by 1 effective entity definitions
- minecraft:behavior.owner_hurt_target — used by 1 effective entity definitions
- minecraft:behavior.move_to_block — used by 1 effective entity definitions
- minecraft:behavior.move_to_liquid — used by 1 effective entity definitions
- minecraft:behavior.rise_to_liquid_level — used by 1 effective entity definitions
- minecraft:behavior.lay_down — used by 1 effective entity definitions
- minecraft:behavior.random_sitting — used by 1 effective entity definitions
- minecraft:behavior.roll — used by 1 effective entity definitions
- minecraft:behavior.scared — used by 1 effective entity definitions
- minecraft:behavior.snacking — used by 1 effective entity definitions
- minecraft:behavior.sneeze — used by 1 effective entity definitions

## Interpretation
- Legacy minecraft:villager and minecraft:villager_v2 are separate definitions with different trade component paths.
- The effective villager_v2 definition exposes player-trading interest/interaction, work/schedule behaviors, an economy trade table, and trade resupply.
- The effective legacy villager definition exposes a legacy trade-table path. Both paths exist in the same BDS build.
- Wandering traders use the economy trade-table path and share player-trading interaction behaviors.
- Version-layer selection is a static overlay approximation; the BDS runtime pack stack remains the final authority.
- POI definitions were not identified by the current JSON path/key scan; POI registry types are present in the native executable and need function-level tracing.
- MCB documents that fail schema restoration remain unparsed; aggregate counts are reported separately.

## Exact-version schema/runtime result
PASS: exact-version JSON schemas exported; schema files=2155.


## Schema ID deduplication
source_schema_files=2155
unique_schema_ids=2154
duplicate_id_groups=1
identical_duplicate_groups=0
conflicting_duplicate_groups=1
schemas_without_id=0
invalid_json_schemas=0
kept_schema_files=2154
selection_priority=server,client_server,client,protocol,other

## MCB restoration status
exit_code=0

## MCB restoration counts
mcb_documents=312
restored_json=312
still_binary=0
changed_non_json=0
missing=0
