# BDS 1.26.66.1 — AI / villager / trading / spawn pack analysis

Source: exact behavior-pack files extracted from the BDS ZIP. Versioned vanilla layers are kept distinct. Compiled MCB files are summarized only after matching-schema decoding succeeds.

## Coverage
- JSON files inspected: 8069
- Villager-related definitions: 266
- Trade-table/trading definitions: 115
- Spawn-rule definitions: 153
- POI definitions: 0

## Villager entity definitions
### experimental_villager_trade/manifest.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### vanilla_1.20.10/trader_llama.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.breed, minecraft:behavior.float, minecraft:behavior.follow_caravan, minecraft:behavior.follow_parent, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.run_around_like_crazy, minecraft:behavior.tempt, minecraft:navigation.walk
- Component groups: minecraft:in_caravan, minecraft:llama_adult, minecraft:llama_angry, minecraft:llama_angry_wolf, minecraft:llama_baby, minecraft:llama_brown, minecraft:llama_chested, minecraft:llama_creamy, minecraft:llama_defend_trader, minecraft:llama_gray, minecraft:llama_persistence, minecraft:llama_tamed, minecraft:llama_unchested, minecraft:llama_wandering_trader, minecraft:llama_white, minecraft:llama_wild, minecraft:strength_1, minecraft:strength_2, minecraft:strength_3, minecraft:strength_4, minecraft:strength_5
- Events: minecraft:add_attributes, minecraft:ageable_grow_up, minecraft:become_angry, minecraft:defend_wandering_trader, minecraft:entity_born, minecraft:entity_spawned, minecraft:from_wandering_trader, minecraft:join_caravan, minecraft:leave_caravan, minecraft:mad_at_wolf, minecraft:on_calm, minecraft:on_chest, minecraft:on_tame, minecraft:remove_persistence, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.18.10/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.explore_outskirts, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, mason, minecraft:celebrate, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.18.10/entities/boat.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: minecraft:above_bubble_column_down, minecraft:above_bubble_column_up, minecraft:can_ride, minecraft:floating
- Events: minecraft:entered_bubble_column_down, minecraft:entered_bubble_column_up, minecraft:exited_bubble_column, minecraft:sink

### behavior_packs/vanilla_1.18.10/entities/villager.json
- Identifier: minecraft:villager
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.open_door, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.restrict_open_door, minecraft:behavior.share_items, minecraft:behavior.take_flower, minecraft:behavior.trade_with_player, minecraft:navigation.walk, minecraft:trade_table
- Component groups: adult, armorer, baby, become_villager_v2, become_witch, become_zombie, behavior_non_peasant, behavior_peasant, butcher, cartographer, cleric, farmer, fisherman, fletcher, leatherworker, librarian, minecraft:celebrate, shepherd, toolsmith, weaponsmith
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_cleric, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.18.10/trading/economy_trades/wandering_trader_trades.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/vanilla_1.21.10/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.explore_outskirts, minecraft:behavior.fertilize_farm_block, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:behavior.work_composter, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, make_and_receive_love, mason, minecraft:celebrate, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.21.10/entities/trader_llama.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.breed, minecraft:behavior.float, minecraft:behavior.follow_caravan, minecraft:behavior.follow_parent, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.run_around_like_crazy, minecraft:behavior.tempt, minecraft:navigation.walk
- Component groups: minecraft:in_caravan, minecraft:llama_adult, minecraft:llama_angry, minecraft:llama_angry_wolf, minecraft:llama_baby, minecraft:llama_brown, minecraft:llama_chested, minecraft:llama_creamy, minecraft:llama_defend_trader, minecraft:llama_gray, minecraft:llama_persistence, minecraft:llama_tamed, minecraft:llama_unchested, minecraft:llama_wandering_trader, minecraft:llama_white, minecraft:llama_wild, minecraft:strength_1, minecraft:strength_2, minecraft:strength_3, minecraft:strength_4, minecraft:strength_5
- Events: minecraft:add_attributes, minecraft:ageable_grow_up, minecraft:become_angry, minecraft:defend_wandering_trader, minecraft:entity_born, minecraft:entity_spawned, minecraft:from_wandering_trader, minecraft:join_caravan, minecraft:leave_caravan, minecraft:mad_at_wolf, minecraft:on_calm, minecraft:on_chest, minecraft:on_tame, minecraft:remove_persistence, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.19.10/entities/vindicator.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:default_targeting, minecraft:illager_squad_captain, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:raid_despawn, minecraft:raid_persistence, minecraft:vindicator_aggro, minecraft:vindicator_johnny
- Events: minecraft:become_aggro, minecraft:entity_spawned, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:raid_expired, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:start_johnny, minecraft:stop_aggro, minecraft:stop_celebrating, minecraft:stop_johnny

### behavior_packs/vanilla_1.19.10/entities/wandering_trader.json
- Identifier: minecraft:wandering_trader
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.drink_milk, minecraft:behavior.drink_potion, minecraft:behavior.float, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.move_towards_home_restriction, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:economy_trade_table, minecraft:navigation.walk
- Component groups: despawning, managed, minecraft:scared
- Events: minecraft:become_calm, minecraft:become_scared, minecraft:scheduled, minecraft:start_despawn

### behavior_packs/vanilla_1.19.10/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.explore_outskirts, minecraft:behavior.fertilize_farm_block, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:behavior.work_composter, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, mason, minecraft:celebrate, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.19.10/entities/trader_llama.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.breed, minecraft:behavior.float, minecraft:behavior.follow_caravan, minecraft:behavior.follow_parent, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.run_around_like_crazy, minecraft:navigation.walk
- Component groups: minecraft:in_caravan, minecraft:llama_adult, minecraft:llama_angry, minecraft:llama_angry_wolf, minecraft:llama_baby, minecraft:llama_brown, minecraft:llama_chested, minecraft:llama_creamy, minecraft:llama_defend_trader, minecraft:llama_gray, minecraft:llama_persistence, minecraft:llama_tamed, minecraft:llama_unchested, minecraft:llama_wandering_trader, minecraft:llama_white, minecraft:llama_wild, minecraft:strength_1, minecraft:strength_2, minecraft:strength_3, minecraft:strength_4, minecraft:strength_5
- Events: minecraft:add_attributes, minecraft:ageable_grow_up, minecraft:become_angry, minecraft:defend_wandering_trader, minecraft:entity_born, minecraft:entity_spawned, minecraft:from_wandering_trader, minecraft:join_caravan, minecraft:leave_caravan, minecraft:mad_at_wolf, minecraft:on_calm, minecraft:on_chest, minecraft:on_tame, minecraft:remove_persistence, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.19.10/entities/pillager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.charge_held_item, minecraft:behavior.equip_item, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hold_ground, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:illager_squad_captain, minecraft:melee_attack, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:raid_persistence, minecraft:ranged_attack
- Events: minecraft:calm, minecraft:entity_spawned, minecraft:melee_mode, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:raid_expired, minecraft:ranged_mode, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.26.30/spawn_rules/zombie.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/vanilla_1.26.30/entities/happy_ghast.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.float, minecraft:behavior.float_tempt, minecraft:behavior.float_wander, minecraft:behavior.follow_mob, minecraft:behavior.panic, minecraft:behavior.player_ride_tamed, minecraft:behavior.random_hover, minecraft:behavior.tempt, minecraft:navigation.float, minecraft:navigation.hover
- Component groups: minecraft:adult, minecraft:adult_harnessed, minecraft:adult_immobile, minecraft:adult_mobile, minecraft:adult_unharnessed, minecraft:adult_with_passengers, minecraft:adult_without_passengers, minecraft:baby
- Events: minecraft:ageable_grow_up, minecraft:become_immobile, minecraft:become_mobile, minecraft:entity_born, minecraft:entity_spawned, minecraft:on_harnessed, minecraft:on_passenger_dismount, minecraft:on_passenger_mount, minecraft:on_stop_tempting, minecraft:on_unharnessed, minecraft:on_unleashed, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.26.30/entities/chest_boat.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: minecraft:above_bubble_column_down, minecraft:above_bubble_column_up, minecraft:can_ride_bamboo, minecraft:can_ride_default, minecraft:floating
- Events: minecraft:add_can_ride, minecraft:entered_bubble_column_down, minecraft:entered_bubble_column_up, minecraft:entity_spawned, minecraft:exited_bubble_column, minecraft:sink

### behavior_packs/vanilla_1.26.30/entities/boat.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: minecraft:above_bubble_column_down, minecraft:above_bubble_column_up, minecraft:can_ride_bamboo, minecraft:can_ride_default, minecraft:floating
- Events: minecraft:add_can_ride, minecraft:entered_bubble_column_down, minecraft:entered_bubble_column_up, minecraft:entity_spawned, minecraft:exited_bubble_column, minecraft:sink

### behavior_packs/vanilla_1.26.30/entities/trader_llama.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.breed, minecraft:behavior.float, minecraft:behavior.follow_caravan, minecraft:behavior.follow_parent, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.run_around_like_crazy, minecraft:behavior.tempt, minecraft:navigation.walk
- Component groups: minecraft:in_caravan, minecraft:llama_adult, minecraft:llama_angry, minecraft:llama_angry_wolf, minecraft:llama_baby, minecraft:llama_brown, minecraft:llama_chested, minecraft:llama_creamy, minecraft:llama_defend_trader, minecraft:llama_gray, minecraft:llama_persistence, minecraft:llama_tamed, minecraft:llama_unchested, minecraft:llama_unleashed, minecraft:llama_wandering_trader, minecraft:llama_white, minecraft:llama_wild, minecraft:strength_1, minecraft:strength_2, minecraft:strength_3, minecraft:strength_4, minecraft:strength_5
- Events: minecraft:add_attributes, minecraft:ageable_grow_up, minecraft:become_angry, minecraft:defend_wandering_trader, minecraft:entity_born, minecraft:entity_spawned, minecraft:from_wandering_trader, minecraft:join_caravan, minecraft:leave_caravan, minecraft:mad_at_wolf, minecraft:on_calm, minecraft:on_chest, minecraft:on_leash, minecraft:on_tame, minecraft:on_unleash, minecraft:remove_persistence, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.26.30/trading/economy_trades/wandering_trader_trades.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/vanilla_1.19.20/entities/zombie_villager.json
- Identifier: minecraft:zombie_villager
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, become_zombie_villager_v2, butcher, can_break_doors, cartographer, cleric, farmer, fisherman, fletcher, from_abandoned_village, jockey, leatherworker, librarian, shepherd, to_villager, toolsmith, weaponsmith
- Events: from_village, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, villager_converted

### behavior_packs/vanilla_1.19.20/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:can_break_doors, minecraft:hunter_mode, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.19.20/entities/husk.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:convert_to_baby_zombie, minecraft:convert_to_zombie, minecraft:look_to_start_zombie_transformation, minecraft:start_zombie_transformation, minecraft:zombie_husk_adult, minecraft:zombie_husk_baby, minecraft:zombie_husk_jockey
- Events: minecraft:convert_to_zombie, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.19.20/entities/ravager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.delayed_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.knockback_roar, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:evoker_rider_for_raid, minecraft:hostile, minecraft:pillager_captain_rider, minecraft:pillager_rider, minecraft:pillager_rider_for_raid, minecraft:raid_configuration, minecraft:raid_persistence, minecraft:vindicator_captain_rider, minecraft:vindicator_rider, roaring, stunned
- Events: minecraft:become_stunned, minecraft:end_roar, minecraft:entity_spawned, minecraft:raid_expired, minecraft:spawn_for_raid, minecraft:spawn_for_raid_with_evoker_rider, minecraft:spawn_for_raid_with_pillager_rider, minecraft:spawn_with_pillager_captain_rider, minecraft:spawn_with_pillager_rider, minecraft:spawn_with_vindicator_captain_rider, minecraft:spawn_with_vindicator_rider, minecraft:start_celebrating, minecraft:start_roar, minecraft:stop_celebrating

### behavior_packs/vanilla_1.19.20/entities/zombie_villager_v2.json
- Identifier: minecraft:zombie_villager_v2
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, butcher, can_break_doors, cartographer, cleric, desert_villager, farmer, fisherman, fletcher, from_abandoned_village, jockey, jungle_villager, leatherworker, librarian, mason, nitwit, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, to_villager, toolsmith, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, weaponsmith
- Events: from_village, minecraft:add_biome_and_skin, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_skilled_adult, villager_converted

### behavior_packs/vanilla_1.19.20/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.explore_outskirts, minecraft:behavior.fertilize_farm_block, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:behavior.work_composter, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, mason, minecraft:celebrate, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.19.20/entities/zombie.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:can_have_equipment, minecraft:convert_to_baby_drowned, minecraft:convert_to_drowned, minecraft:look_to_start_drowned_transformation, minecraft:start_drowned_transformation, minecraft:zombie_adult, minecraft:zombie_baby, minecraft:zombie_jockey
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:convert_to_drowned, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.19.20/entities/vex.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.charge_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.nearest_attackable_target, minecraft:navigation.walk
- Component groups: none

### behavior_packs/vanilla_1.26.20/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:can_break_doors, minecraft:drowned_jockey, minecraft:drowned_rider, minecraft:hunter_mode, minecraft:melee_equipment, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_equipment, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:as_baby_jockey, minecraft:as_ranged_adult, minecraft:as_ranged_baby, minecraft:as_ranged_baby_jockey, minecraft:as_rider, minecraft:entity_born, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.26.20/entities/husk.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:behavior.use_kinetic_weapon, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:convert_to_baby_zombie, minecraft:convert_to_zombie, minecraft:look_to_start_zombie_transformation, minecraft:not_on_camel_husk, minecraft:on_camel_husk, minecraft:start_zombie_transformation, minecraft:zombie_husk_adult, minecraft:zombie_husk_baby, minecraft:zombie_husk_jockey, minecraft:zombie_husk_rider
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:as_baby_jockey, minecraft:convert_to_zombie, minecraft:entity_born, minecraft:entity_spawned, minecraft:on_start_riding_camel_husk, minecraft:on_stop_riding_camel_husk, minecraft:spawn_as_rider, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.26.20/entities/zombie_villager_v2.json
- Identifier: minecraft:zombie_villager_v2
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:behavior.use_kinetic_weapon, minecraft:navigation.walk
- Component groups: adult, armorer, baby, butcher, can_break_doors, cartographer, cleric, desert_villager, farmer, fisherman, fletcher, from_abandoned_village, jockey, jungle_villager, leatherworker, librarian, mason, nitwit, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, to_villager, toolsmith, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, weaponsmith
- Events: from_village, minecraft:add_biome_and_skin, minecraft:as_baby, minecraft:become_cleric, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_skilled_adult, villager_converted

### behavior_packs/vanilla_1.26.20/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.explore_outskirts, minecraft:behavior.fertilize_farm_block, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:behavior.work_composter, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, make_and_receive_love, mason, minecraft:celebrate, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.26.20/entities/zombie.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:behavior.use_kinetic_weapon, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:can_have_equipment, minecraft:convert_to_baby_drowned, minecraft:convert_to_drowned, minecraft:look_to_start_drowned_transformation, minecraft:not_on_zombie_horse, minecraft:on_zombie_horse, minecraft:start_drowned_transformation, minecraft:zombie_adult, minecraft:zombie_baby, minecraft:zombie_default, minecraft:zombie_jockey, minecraft:zombie_rider
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:as_baby_jockey, minecraft:convert_to_drowned, minecraft:entity_born, minecraft:entity_spawned, minecraft:on_start_riding_zombie_horse, minecraft:on_stop_riding_zombie_horse, minecraft:spawn_as_rider, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.14/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:hunter_mode, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.16.200/entities/boat.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: minecraft:above_bubble_column_down, minecraft:above_bubble_column_up, minecraft:can_ride, minecraft:floating
- Events: minecraft:entered_bubble_column_down, minecraft:entered_bubble_column_up, minecraft:exited_bubble_column, minecraft:sink

### behavior_packs/experimental_villager_trade/loot_tables/chests/ancient_city.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/experimental_villager_trade/loot_tables/chests/pillager_outpost.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/experimental_villager_trade/loot_tables/chests/abandoned_mineshaft.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/experimental_villager_trade/loot_tables/chests/jungle_temple.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/experimental_villager_trade/loot_tables/chests/desert_pyramid.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/experimental_villager_trade/trading/economy_trades/armorer_trades.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/experimental_villager_trade/trading/economy_trades/librarian_trades.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/vanilla_1.19.80/entities/chest_boat.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: minecraft:above_bubble_column_down, minecraft:above_bubble_column_up, minecraft:can_ride, minecraft:floating
- Events: minecraft:entered_bubble_column_down, minecraft:entered_bubble_column_up, minecraft:exited_bubble_column, minecraft:sink

### behavior_packs/vanilla_1.19.80/entities/boat.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: minecraft:above_bubble_column_down, minecraft:above_bubble_column_up, minecraft:can_ride, minecraft:floating
- Events: minecraft:entered_bubble_column_down, minecraft:entered_bubble_column_up, minecraft:exited_bubble_column, minecraft:sink

### behavior_packs/vanilla_1.21.50/entities/vindicator.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate, minecraft:behavior.equip_item, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:default_targeting, minecraft:illager_squad_captain, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:raid_despawn, minecraft:raid_persistence, minecraft:vindicator_aggro, minecraft:vindicator_johnny
- Events: minecraft:become_aggro, minecraft:entity_spawned, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:raid_expired, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:start_johnny, minecraft:stop_aggro, minecraft:stop_celebrating, minecraft:stop_johnny

### behavior_packs/vanilla_1.21.50/entities/evocation_illager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate, minecraft:behavior.equip_item, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_stroll, minecraft:behavior.send_event, minecraft:behavior.summon_entity, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:raid_configuration, minecraft:raid_despawn, minecraft:raid_persistence
- Events: minecraft:raid_expired, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.21.50/entities/ravager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.delayed_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.knockback_roar, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:evoker_rider_for_raid, minecraft:hostile, minecraft:pillager_captain_rider, minecraft:pillager_rider, minecraft:pillager_rider_for_raid, minecraft:raid_configuration, minecraft:raid_persistence, minecraft:vindicator_captain_rider, minecraft:vindicator_rider, roaring, stunned
- Events: minecraft:become_stunned, minecraft:end_roar, minecraft:entity_spawned, minecraft:raid_expired, minecraft:spawn_for_raid, minecraft:spawn_for_raid_with_evoker_rider, minecraft:spawn_for_raid_with_pillager_rider, minecraft:spawn_with_pillager_captain_rider, minecraft:spawn_with_pillager_rider, minecraft:spawn_with_vindicator_captain_rider, minecraft:spawn_with_vindicator_rider, minecraft:start_celebrating, minecraft:start_roar, minecraft:stop_celebrating

### behavior_packs/vanilla_1.21.50/entities/vex.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.charge_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.nearest_attackable_target, minecraft:navigation.walk
- Component groups: minecraft:periodic_damage, minecraft:start_damage_timer
- Events: minecraft:add_damage_timer, minecraft:add_periodic_damage

### behavior_packs/vanilla_1.21.50/entities/pillager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate, minecraft:behavior.charge_held_item, minecraft:behavior.equip_item, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hold_ground, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:illager_squad_captain, minecraft:melee_attack, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:raid_persistence, minecraft:ranged_attack
- Events: minecraft:calm, minecraft:entity_spawned, minecraft:melee_mode, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:raid_expired, minecraft:ranged_mode, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.21.40/entities/ravager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.delayed_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.knockback_roar, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:evoker_rider_for_raid, minecraft:hostile, minecraft:pillager_captain_rider, minecraft:pillager_rider, minecraft:pillager_rider_for_raid, minecraft:raid_configuration, minecraft:raid_persistence, minecraft:vindicator_captain_rider, minecraft:vindicator_rider, roaring, stunned
- Events: minecraft:become_stunned, minecraft:end_roar, minecraft:entity_spawned, minecraft:raid_expired, minecraft:spawn_for_raid, minecraft:spawn_for_raid_with_evoker_rider, minecraft:spawn_for_raid_with_pillager_rider, minecraft:spawn_with_pillager_captain_rider, minecraft:spawn_with_pillager_rider, minecraft:spawn_with_vindicator_captain_rider, minecraft:spawn_with_vindicator_rider, minecraft:start_celebrating, minecraft:start_roar, minecraft:stop_celebrating

### behavior_packs/vanilla_1.21.40/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.explore_outskirts, minecraft:behavior.fertilize_farm_block, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:behavior.work_composter, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, make_and_receive_love, mason, minecraft:celebrate, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.20.50/entities/vindicator.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.equip_item, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:default_targeting, minecraft:illager_squad_captain, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:raid_despawn, minecraft:raid_persistence, minecraft:vindicator_aggro, minecraft:vindicator_johnny
- Events: minecraft:become_aggro, minecraft:entity_spawned, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:raid_expired, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:start_johnny, minecraft:stop_aggro, minecraft:stop_celebrating, minecraft:stop_johnny

### behavior_packs/vanilla_1.20.50/entities/zombie_villager.json
- Identifier: minecraft:zombie_villager
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, become_zombie_villager_v2, butcher, can_break_doors, cartographer, cleric, farmer, fisherman, fletcher, from_abandoned_village, jockey, leatherworker, librarian, shepherd, to_villager, toolsmith, weaponsmith
- Events: from_village, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, villager_converted

### behavior_packs/vanilla_1.20.50/entities/evocation_illager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate, minecraft:behavior.equip_item, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_stroll, minecraft:behavior.send_event, minecraft:behavior.summon_entity, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:raid_configuration, minecraft:raid_despawn, minecraft:raid_persistence
- Events: minecraft:raid_expired, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.20.50/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:can_break_doors, minecraft:hunter_mode, minecraft:melee_equipment, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_equipment, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.20.50/entities/husk.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:convert_to_baby_zombie, minecraft:convert_to_zombie, minecraft:look_to_start_zombie_transformation, minecraft:start_zombie_transformation, minecraft:zombie_husk_adult, minecraft:zombie_husk_baby, minecraft:zombie_husk_jockey
- Events: minecraft:convert_to_zombie, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.20.50/entities/ravager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.delayed_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.knockback_roar, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:evoker_rider_for_raid, minecraft:hostile, minecraft:pillager_captain_rider, minecraft:pillager_rider, minecraft:pillager_rider_for_raid, minecraft:raid_configuration, minecraft:raid_persistence, minecraft:vindicator_captain_rider, minecraft:vindicator_rider, roaring, stunned
- Events: minecraft:become_stunned, minecraft:end_roar, minecraft:entity_spawned, minecraft:raid_expired, minecraft:spawn_for_raid, minecraft:spawn_for_raid_with_evoker_rider, minecraft:spawn_for_raid_with_pillager_rider, minecraft:spawn_with_pillager_captain_rider, minecraft:spawn_with_pillager_rider, minecraft:spawn_with_vindicator_captain_rider, minecraft:spawn_with_vindicator_rider, minecraft:start_celebrating, minecraft:start_roar, minecraft:stop_celebrating

### behavior_packs/vanilla_1.20.50/entities/zombie_villager_v2.json
- Identifier: minecraft:zombie_villager_v2
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, butcher, can_break_doors, cartographer, cleric, desert_villager, farmer, fisherman, fletcher, from_abandoned_village, jockey, jungle_villager, leatherworker, librarian, mason, nitwit, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, to_villager, toolsmith, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, weaponsmith
- Events: from_village, minecraft:add_biome_and_skin, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_skilled_adult, villager_converted

### behavior_packs/vanilla_1.20.50/entities/zombie.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:can_have_equipment, minecraft:convert_to_baby_drowned, minecraft:convert_to_drowned, minecraft:look_to_start_drowned_transformation, minecraft:start_drowned_transformation, minecraft:zombie_adult, minecraft:zombie_baby, minecraft:zombie_jockey
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:convert_to_drowned, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.20.50/entities/pillager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.charge_held_item, minecraft:behavior.equip_item, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hold_ground, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:illager_squad_captain, minecraft:melee_attack, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:raid_persistence, minecraft:ranged_attack
- Events: minecraft:calm, minecraft:entity_spawned, minecraft:melee_mode, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:raid_expired, minecraft:ranged_mode, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.26.10/entities/happy_ghast.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.float, minecraft:behavior.float_tempt, minecraft:behavior.float_wander, minecraft:behavior.follow_mob, minecraft:behavior.panic, minecraft:behavior.player_ride_tamed, minecraft:behavior.random_hover, minecraft:behavior.tempt, minecraft:navigation.float, minecraft:navigation.hover
- Component groups: minecraft:adult, minecraft:adult_harnessed, minecraft:adult_immobile, minecraft:adult_mobile, minecraft:adult_unharnessed, minecraft:adult_with_passengers, minecraft:adult_without_passengers, minecraft:baby
- Events: minecraft:ageable_grow_up, minecraft:become_immobile, minecraft:become_mobile, minecraft:entity_born, minecraft:entity_spawned, minecraft:on_harnessed, minecraft:on_passenger_dismount, minecraft:on_passenger_mount, minecraft:on_stop_tempting, minecraft:on_unharnessed, minecraft:on_unleashed, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.26.10/entities/trader_llama.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.breed, minecraft:behavior.float, minecraft:behavior.follow_caravan, minecraft:behavior.follow_parent, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.run_around_like_crazy, minecraft:behavior.tempt, minecraft:navigation.walk
- Component groups: minecraft:in_caravan, minecraft:llama_adult, minecraft:llama_angry, minecraft:llama_angry_wolf, minecraft:llama_baby, minecraft:llama_brown, minecraft:llama_chested, minecraft:llama_creamy, minecraft:llama_defend_trader, minecraft:llama_gray, minecraft:llama_persistence, minecraft:llama_tamed, minecraft:llama_unchested, minecraft:llama_unleashed, minecraft:llama_wandering_trader, minecraft:llama_white, minecraft:llama_wild, minecraft:strength_1, minecraft:strength_2, minecraft:strength_3, minecraft:strength_4, minecraft:strength_5
- Events: minecraft:add_attributes, minecraft:ageable_grow_up, minecraft:become_angry, minecraft:defend_wandering_trader, minecraft:entity_born, minecraft:entity_spawned, minecraft:from_wandering_trader, minecraft:join_caravan, minecraft:leave_caravan, minecraft:mad_at_wolf, minecraft:on_calm, minecraft:on_chest, minecraft:on_leash, minecraft:on_tame, minecraft:on_unleash, minecraft:remove_persistence, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.26.10/trading/economy_trades/wandering_trader_trades.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/vanilla_1.21.100/entities/happy_ghast.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.float, minecraft:behavior.float_tempt, minecraft:behavior.float_wander, minecraft:behavior.follow_mob, minecraft:behavior.panic, minecraft:behavior.player_ride_tamed, minecraft:behavior.random_hover, minecraft:behavior.tempt, minecraft:navigation.float, minecraft:navigation.hover
- Component groups: minecraft:adult, minecraft:adult_harnessed, minecraft:adult_immobile, minecraft:adult_mobile, minecraft:adult_unharnessed, minecraft:adult_with_passengers, minecraft:adult_without_passengers, minecraft:baby
- Events: minecraft:ageable_grow_up, minecraft:become_immobile, minecraft:become_mobile, minecraft:entity_spawned, minecraft:on_harnessed, minecraft:on_passenger_dismount, minecraft:on_passenger_mount, minecraft:on_stop_tempting, minecraft:on_unharnessed, minecraft:on_unleashed, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.20.0/entities/chest_boat.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: minecraft:above_bubble_column_down, minecraft:above_bubble_column_up, minecraft:can_ride_bamboo, minecraft:can_ride_default, minecraft:floating
- Events: minecraft:add_can_ride, minecraft:entered_bubble_column_down, minecraft:entered_bubble_column_up, minecraft:entity_spawned, minecraft:exited_bubble_column, minecraft:sink

### behavior_packs/vanilla_1.20.0/entities/boat.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: minecraft:above_bubble_column_down, minecraft:above_bubble_column_up, minecraft:can_ride_bamboo, minecraft:can_ride_default, minecraft:floating
- Events: minecraft:add_can_ride, minecraft:entered_bubble_column_down, minecraft:entered_bubble_column_up, minecraft:entity_spawned, minecraft:exited_bubble_column, minecraft:sink

### behavior_packs/vanilla_1.18.30/entities/ravager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.delayed_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.knockback_roar, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:evoker_rider_for_raid, minecraft:hostile, minecraft:pillager_captain_rider, minecraft:pillager_rider, minecraft:pillager_rider_for_raid, minecraft:raid_configuration, minecraft:raid_persistence, minecraft:vindicator_captain_rider, minecraft:vindicator_rider, roaring, stunned
- Events: minecraft:become_stunned, minecraft:end_roar, minecraft:entity_spawned, minecraft:raid_expired, minecraft:spawn_for_raid, minecraft:spawn_for_raid_with_evoker_rider, minecraft:spawn_for_raid_with_pillager_rider, minecraft:spawn_with_pillager_captain_rider, minecraft:spawn_with_pillager_rider, minecraft:spawn_with_vindicator_captain_rider, minecraft:spawn_with_vindicator_rider, minecraft:start_celebrating, minecraft:start_roar, minecraft:stop_celebrating

### behavior_packs/vanilla_1.18.30/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.explore_outskirts, minecraft:behavior.fertilize_farm_block, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:behavior.work_composter, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, mason, minecraft:celebrate, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.26.50/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:can_break_doors, minecraft:drowned_jockey, minecraft:drowned_rider, minecraft:hunter_mode, minecraft:melee_equipment, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_equipment, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:as_baby_jockey, minecraft:as_ranged_adult, minecraft:as_ranged_baby, minecraft:as_ranged_baby_jockey, minecraft:as_rider, minecraft:entity_born, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.26.50/entities/husk.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:behavior.use_kinetic_weapon, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:convert_to_baby_zombie, minecraft:convert_to_zombie, minecraft:look_to_start_transformations, minecraft:not_on_camel_husk, minecraft:on_camel_husk, minecraft:start_zombie_transformation, minecraft:zombie_husk_adult, minecraft:zombie_husk_baby, minecraft:zombie_husk_jockey, minecraft:zombie_husk_rider
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:as_baby_jockey, minecraft:convert_to_zombie, minecraft:entity_born, minecraft:entity_spawned, minecraft:on_start_riding_camel_husk, minecraft:on_stop_riding_camel_husk, minecraft:spawn_as_rider, minecraft:start_transforming_into_zombie, minecraft:stop_transforming

### behavior_packs/vanilla_1.26.50/entities/zombie.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:behavior.use_kinetic_weapon, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:can_have_equipment, minecraft:convert_to_baby_drowned, minecraft:convert_to_drowned, minecraft:look_to_start_transformations, minecraft:not_on_zombie_horse, minecraft:on_zombie_horse, minecraft:start_drowned_transformation, minecraft:zombie_adult, minecraft:zombie_baby, minecraft:zombie_default, minecraft:zombie_jockey, minecraft:zombie_rider
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:as_baby_jockey, minecraft:convert_to_drowned, minecraft:entity_born, minecraft:entity_spawned, minecraft:on_start_riding_zombie_horse, minecraft:on_stop_riding_zombie_horse, minecraft:spawn_as_rider, minecraft:start_transforming_into_drowned, minecraft:stop_transforming

### behavior_packs/vanilla_1.26.50/trading/economy_trades/wandering_trader_trades.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/vanilla_1.16/entities/vindicator.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:default_targeting, minecraft:illager_squad_captain, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:vindicator_aggro, minecraft:vindicator_johnny
- Events: minecraft:become_aggro, minecraft:entity_spawned, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:start_johnny, minecraft:stop_aggro, minecraft:stop_celebrating, minecraft:stop_johnny

### behavior_packs/vanilla_1.16/entities/zombie_villager.json
- Identifier: minecraft:zombie_villager
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, become_zombie_villager_v2, butcher, cartographer, cleric, farmer, fisherman, fletcher, from_abandoned_village, jockey, leatherworker, librarian, shepherd, to_villager, toolsmith, weaponsmith
- Events: from_village, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, villager_converted

### behavior_packs/vanilla_1.16/entities/evocation_illager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:behavior.send_event, minecraft:behavior.summon_entity, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:raid_configuration
- Events: minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.16/entities/llama.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.breed, minecraft:behavior.float, minecraft:behavior.follow_caravan, minecraft:behavior.follow_parent, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.run_around_like_crazy, minecraft:navigation.walk
- Component groups: minecraft:in_caravan, minecraft:llama_adult, minecraft:llama_angry, minecraft:llama_angry_wolf, minecraft:llama_baby, minecraft:llama_brown, minecraft:llama_chested, minecraft:llama_creamy, minecraft:llama_defend_trader, minecraft:llama_gray, minecraft:llama_tamed, minecraft:llama_unchested, minecraft:llama_wandering_trader, minecraft:llama_white, minecraft:llama_wild, minecraft:strength_1, minecraft:strength_2, minecraft:strength_3, minecraft:strength_4, minecraft:strength_5
- Events: minecraft:ageable_grow_up, minecraft:become_angry, minecraft:defend_wandering_trader, minecraft:entity_born, minecraft:entity_spawned, minecraft:from_wandering_trader, minecraft:join_caravan, minecraft:leave_caravan, minecraft:mad_at_wolf, minecraft:on_calm, minecraft:on_chest, minecraft:on_tame

### behavior_packs/vanilla_1.16/entities/wandering_trader.json
- Identifier: minecraft:wandering_trader
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.drink_potion, minecraft:behavior.float, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.open_door, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.restrict_open_door, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:economy_trade_table, minecraft:navigation.walk
- Component groups: despawning, managed, minecraft:scared
- Events: minecraft:become_calm, minecraft:become_scared, minecraft:scheduled, minecraft:start_despawn

### behavior_packs/vanilla_1.16/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:hunter_mode, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.16/entities/husk.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:convert_to_baby_zombie, minecraft:convert_to_zombie, minecraft:look_to_start_zombie_transformation, minecraft:start_zombie_transformation, minecraft:zombie_husk_adult, minecraft:zombie_husk_baby, minecraft:zombie_husk_jockey
- Events: minecraft:convert_to_zombie, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.16/entities/ravager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.delayed_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.knockback_roar, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:evoker_rider_for_raid, minecraft:hostile, minecraft:pillager_captain_rider, minecraft:pillager_rider, minecraft:pillager_rider_for_raid, minecraft:raid_configuration, minecraft:vindicator_captain_rider, minecraft:vindicator_rider, roaring, stunned
- Events: minecraft:become_stunned, minecraft:end_roar, minecraft:entity_spawned, minecraft:spawn_for_raid, minecraft:spawn_for_raid_with_evoker_rider, minecraft:spawn_for_raid_with_pillager_rider, minecraft:spawn_with_pillager_captain_rider, minecraft:spawn_with_pillager_rider, minecraft:spawn_with_vindicator_captain_rider, minecraft:spawn_with_vindicator_rider, minecraft:start_celebrating, minecraft:start_roar, minecraft:stop_celebrating

### behavior_packs/vanilla_1.16/entities/zombie_villager_v2.json
- Identifier: minecraft:zombie_villager_v2
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, butcher, cartographer, cleric, desert_villager, farmer, fisherman, fletcher, from_abandoned_village, jockey, jungle_villager, leatherworker, librarian, mason, nitwit, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, to_villager, toolsmith, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, weaponsmith
- Events: from_village, minecraft:add_biome_and_skin, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_skilled_adult, villager_converted

### behavior_packs/vanilla_1.16/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.explore_outskirts, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, mason, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian

### behavior_packs/vanilla_1.16/entities/boat.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: minecraft:above_bubble_column_down, minecraft:above_bubble_column_up, minecraft:can_ride, minecraft:floating
- Events: minecraft:entered_bubble_column_down, minecraft:entered_bubble_column_up, minecraft:exited_bubble_column, minecraft:sink

### behavior_packs/vanilla_1.16/entities/zombie.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_have_equipment, minecraft:convert_to_baby_drowned, minecraft:convert_to_drowned, minecraft:look_to_start_drowned_transformation, minecraft:start_drowned_transformation, minecraft:zombie_adult, minecraft:zombie_baby, minecraft:zombie_jockey
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:convert_to_drowned, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.16/entities/vex.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.charge_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.nearest_attackable_target, minecraft:navigation.walk
- Component groups: none

### behavior_packs/vanilla_1.16/entities/villager.json
- Identifier: minecraft:villager
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.move_indoors, minecraft:behavior.open_door, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.restrict_open_door, minecraft:behavior.share_items, minecraft:behavior.take_flower, minecraft:behavior.trade_with_player, minecraft:navigation.walk, minecraft:trade_table
- Component groups: adult, armorer, baby, become_villager_v2, become_witch, become_zombie, behavior_non_peasant, behavior_peasant, butcher, cartographer, cleric, farmer, fisherman, fletcher, leatherworker, librarian, shepherd, toolsmith, weaponsmith
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_cleric, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_librarian

### behavior_packs/vanilla_1.16/entities/pillager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.charge_held_item, minecraft:behavior.equip_item, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hold_ground, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:illager_squad_captain, minecraft:melee_attack, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:ranged_attack
- Events: minecraft:calm, minecraft:entity_spawned, minecraft:melee_mode, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:ranged_mode, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.16/trading/economy_trades/wandering_trader_trades.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/vanilla_1.21.120/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:can_break_doors, minecraft:hunter_mode, minecraft:melee_equipment, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_equipment, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.26.0/entities/happy_ghast.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.float, minecraft:behavior.float_tempt, minecraft:behavior.float_wander, minecraft:behavior.follow_mob, minecraft:behavior.panic, minecraft:behavior.player_ride_tamed, minecraft:behavior.random_hover, minecraft:behavior.tempt, minecraft:navigation.float, minecraft:navigation.hover
- Component groups: minecraft:adult, minecraft:adult_harnessed, minecraft:adult_immobile, minecraft:adult_mobile, minecraft:adult_unharnessed, minecraft:adult_with_passengers, minecraft:adult_without_passengers, minecraft:baby
- Events: minecraft:ageable_grow_up, minecraft:become_immobile, minecraft:become_mobile, minecraft:entity_born, minecraft:entity_spawned, minecraft:on_harnessed, minecraft:on_passenger_dismount, minecraft:on_passenger_mount, minecraft:on_stop_tempting, minecraft:on_unharnessed, minecraft:on_unleashed, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.26.0/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:can_break_doors, minecraft:drowned_jockey, minecraft:drowned_rider, minecraft:hunter_mode, minecraft:melee_equipment, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_equipment, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:as_baby_jockey, minecraft:as_ranged_adult, minecraft:as_ranged_baby, minecraft:as_ranged_baby_jockey, minecraft:as_rider, minecraft:entity_born, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.26.0/entities/husk.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:behavior.use_kinetic_weapon, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:convert_to_baby_zombie, minecraft:convert_to_zombie, minecraft:look_to_start_zombie_transformation, minecraft:not_on_camel_husk, minecraft:on_camel_husk, minecraft:start_zombie_transformation, minecraft:zombie_husk_adult, minecraft:zombie_husk_baby, minecraft:zombie_husk_jockey, minecraft:zombie_husk_rider
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:as_baby_jockey, minecraft:convert_to_zombie, minecraft:entity_born, minecraft:entity_spawned, minecraft:on_start_riding_camel_husk, minecraft:on_stop_riding_camel_husk, minecraft:spawn_as_rider, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.26.0/entities/zombie_villager_v2.json
- Identifier: minecraft:zombie_villager_v2
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:behavior.use_kinetic_weapon, minecraft:navigation.walk
- Component groups: adult, armorer, baby, butcher, can_break_doors, cartographer, cleric, desert_villager, farmer, fisherman, fletcher, from_abandoned_village, jockey, jungle_villager, leatherworker, librarian, mason, nitwit, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, to_villager, toolsmith, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, weaponsmith
- Events: from_village, minecraft:add_biome_and_skin, minecraft:as_baby, minecraft:become_cleric, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_skilled_adult, villager_converted

### behavior_packs/vanilla_1.26.0/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.explore_outskirts, minecraft:behavior.fertilize_farm_block, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:behavior.work_composter, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, make_and_receive_love, mason, minecraft:celebrate, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.26.0/entities/zombie.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:behavior.use_kinetic_weapon, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:can_have_equipment, minecraft:convert_to_baby_drowned, minecraft:convert_to_drowned, minecraft:look_to_start_drowned_transformation, minecraft:not_on_zombie_horse, minecraft:on_zombie_horse, minecraft:start_drowned_transformation, minecraft:zombie_adult, minecraft:zombie_baby, minecraft:zombie_default, minecraft:zombie_jockey, minecraft:zombie_rider
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:as_baby_jockey, minecraft:convert_to_drowned, minecraft:entity_born, minecraft:entity_spawned, minecraft:on_start_riding_zombie_horse, minecraft:on_stop_riding_zombie_horse, minecraft:spawn_as_rider, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.26.0/entities/trader_llama.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.breed, minecraft:behavior.float, minecraft:behavior.follow_caravan, minecraft:behavior.follow_parent, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.run_around_like_crazy, minecraft:behavior.tempt, minecraft:navigation.walk
- Component groups: minecraft:in_caravan, minecraft:llama_adult, minecraft:llama_angry, minecraft:llama_angry_wolf, minecraft:llama_baby, minecraft:llama_brown, minecraft:llama_chested, minecraft:llama_creamy, minecraft:llama_defend_trader, minecraft:llama_gray, minecraft:llama_persistence, minecraft:llama_tamed, minecraft:llama_unchested, minecraft:llama_unleashed, minecraft:llama_wandering_trader, minecraft:llama_white, minecraft:llama_wild, minecraft:strength_1, minecraft:strength_2, minecraft:strength_3, minecraft:strength_4, minecraft:strength_5
- Events: minecraft:add_attributes, minecraft:ageable_grow_up, minecraft:become_angry, minecraft:defend_wandering_trader, minecraft:entity_born, minecraft:entity_spawned, minecraft:from_wandering_trader, minecraft:join_caravan, minecraft:leave_caravan, minecraft:mad_at_wolf, minecraft:on_calm, minecraft:on_chest, minecraft:on_leash, minecraft:on_tame, minecraft:on_unleash, minecraft:remove_persistence, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.20.10/entities/zombie_villager.json
- Identifier: minecraft:zombie_villager
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, become_zombie_villager_v2, butcher, can_break_doors, cartographer, cleric, farmer, fisherman, fletcher, from_abandoned_village, jockey, leatherworker, librarian, shepherd, to_villager, toolsmith, weaponsmith
- Events: from_village, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, villager_converted

### behavior_packs/vanilla_1.20.10/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:can_break_doors, minecraft:hunter_mode, minecraft:melee_equipment, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_equipment, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.20.10/entities/husk.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:convert_to_baby_zombie, minecraft:convert_to_zombie, minecraft:look_to_start_zombie_transformation, minecraft:start_zombie_transformation, minecraft:zombie_husk_adult, minecraft:zombie_husk_baby, minecraft:zombie_husk_jockey
- Events: minecraft:convert_to_zombie, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.20.10/entities/zombie_villager_v2.json
- Identifier: minecraft:zombie_villager_v2
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, butcher, can_break_doors, cartographer, cleric, desert_villager, farmer, fisherman, fletcher, from_abandoned_village, jockey, jungle_villager, leatherworker, librarian, mason, nitwit, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, to_villager, toolsmith, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, weaponsmith
- Events: from_village, minecraft:add_biome_and_skin, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_skilled_adult, villager_converted

### behavior_packs/vanilla_1.20.10/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.explore_outskirts, minecraft:behavior.fertilize_farm_block, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:behavior.work_composter, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, make_and_receive_love, mason, minecraft:celebrate, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.20.10/entities/zombie.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:can_have_equipment, minecraft:convert_to_baby_drowned, minecraft:convert_to_drowned, minecraft:look_to_start_drowned_transformation, minecraft:start_drowned_transformation, minecraft:zombie_adult, minecraft:zombie_baby, minecraft:zombie_jockey
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:convert_to_drowned, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.16.220/entities/llama.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.breed, minecraft:behavior.float, minecraft:behavior.follow_caravan, minecraft:behavior.follow_parent, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.run_around_like_crazy, minecraft:navigation.walk
- Component groups: minecraft:in_caravan, minecraft:llama_adult, minecraft:llama_angry, minecraft:llama_angry_wolf, minecraft:llama_baby, minecraft:llama_brown, minecraft:llama_chested, minecraft:llama_creamy, minecraft:llama_defend_trader, minecraft:llama_gray, minecraft:llama_tamed, minecraft:llama_unchested, minecraft:llama_wandering_trader, minecraft:llama_white, minecraft:llama_wild, minecraft:strength_1, minecraft:strength_2, minecraft:strength_3, minecraft:strength_4, minecraft:strength_5
- Events: minecraft:add_attributes, minecraft:ageable_grow_up, minecraft:become_angry, minecraft:defend_wandering_trader, minecraft:entity_born, minecraft:entity_spawned, minecraft:from_wandering_trader, minecraft:join_caravan, minecraft:leave_caravan, minecraft:mad_at_wolf, minecraft:on_calm, minecraft:on_chest, minecraft:on_tame, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.16.220/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:hunter_mode, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.20.40/entities/zombie_villager_v2.json
- Identifier: minecraft:zombie_villager_v2
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, butcher, can_break_doors, cartographer, cleric, desert_villager, farmer, fisherman, fletcher, from_abandoned_village, jockey, jungle_villager, leatherworker, librarian, mason, nitwit, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, to_villager, toolsmith, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, weaponsmith
- Events: from_village, minecraft:add_biome_and_skin, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_skilled_adult, villager_converted

### behavior_packs/vanilla_1.19.50/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.explore_outskirts, minecraft:behavior.fertilize_farm_block, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:behavior.work_composter, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, make_and_receive_love, mason, minecraft:celebrate, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.19.50/entities/villager.json
- Identifier: minecraft:villager
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.open_door, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.restrict_open_door, minecraft:behavior.share_items, minecraft:behavior.take_flower, minecraft:behavior.trade_with_player, minecraft:navigation.walk, minecraft:trade_table
- Component groups: adult, armorer, baby, become_villager_v2, become_witch, become_zombie, behavior_non_peasant, behavior_peasant, butcher, cartographer, cleric, farmer, fisherman, fletcher, leatherworker, librarian, minecraft:celebrate, shepherd, toolsmith, weaponsmith
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_cleric, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla/spawn_rules/zombie.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/vanilla/entities/vindicator.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:default_targeting, minecraft:illager_squad_captain, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:vindicator_aggro, minecraft:vindicator_johnny
- Events: minecraft:become_aggro, minecraft:entity_spawned, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:start_johnny, minecraft:stop_aggro, minecraft:stop_celebrating, minecraft:stop_johnny

### behavior_packs/vanilla/entities/zombie_villager.json
- Identifier: minecraft:zombie_villager
- AI/trade component keys: minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, become_zombie_villager_v2, butcher, cartographer, cleric, farmer, fisherman, fletcher, from_abandoned_village, jockey, leatherworker, librarian, shepherd, to_villager, toolsmith, weaponsmith
- Events: from_village, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, villager_converted

### behavior_packs/vanilla/entities/evocation_illager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:behavior.send_event, minecraft:behavior.summon_entity, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:raid_configuration
- Events: minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla/entities/llama.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.breed, minecraft:behavior.float, minecraft:behavior.follow_caravan, minecraft:behavior.follow_parent, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.run_around_like_crazy, minecraft:navigation.walk
- Component groups: minecraft:in_caravan, minecraft:llama_adult, minecraft:llama_angry, minecraft:llama_angry_wolf, minecraft:llama_baby, minecraft:llama_brown, minecraft:llama_chested, minecraft:llama_creamy, minecraft:llama_defend_trader, minecraft:llama_gray, minecraft:llama_tamed, minecraft:llama_unchested, minecraft:llama_wandering_trader, minecraft:llama_white, minecraft:llama_wild, minecraft:strength_1, minecraft:strength_2, minecraft:strength_3, minecraft:strength_4, minecraft:strength_5
- Events: minecraft:ageable_grow_up, minecraft:become_angry, minecraft:defend_wandering_trader, minecraft:entity_born, minecraft:entity_spawned, minecraft:from_wandering_trader, minecraft:join_caravan, minecraft:leave_caravan, minecraft:mad_at_wolf, minecraft:on_calm, minecraft:on_chest, minecraft:on_tame

### behavior_packs/vanilla/entities/wandering_trader.json
- Identifier: minecraft:wandering_trader
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.drink_potion, minecraft:behavior.float, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.open_door, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.restrict_open_door, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:economy_trade_table, minecraft:navigation.walk
- Component groups: despawning, managed, minecraft:scared
- Events: minecraft:become_calm, minecraft:become_scared, minecraft:scheduled, minecraft:start_despawn

### behavior_packs/vanilla/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:hunter_mode, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla/entities/husk.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:convert_to_baby_zombie, minecraft:convert_to_zombie, minecraft:look_to_start_zombie_transformation, minecraft:start_zombie_transformation, minecraft:zombie_husk_adult, minecraft:zombie_husk_baby, minecraft:zombie_husk_jockey
- Events: minecraft:convert_to_zombie, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla/entities/ravager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.delayed_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.knockback_roar, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:evoker_rider_for_raid, minecraft:hostile, minecraft:pillager_captain_rider, minecraft:pillager_rider, minecraft:pillager_rider_for_raid, minecraft:raid_configuration, minecraft:vindicator_captain_rider, minecraft:vindicator_rider, roaring, stunned
- Events: minecraft:become_stunned, minecraft:end_roar, minecraft:entity_spawned, minecraft:spawn_for_raid, minecraft:spawn_for_raid_with_evoker_rider, minecraft:spawn_for_raid_with_pillager_rider, minecraft:spawn_with_pillager_captain_rider, minecraft:spawn_with_pillager_rider, minecraft:spawn_with_vindicator_captain_rider, minecraft:spawn_with_vindicator_rider, minecraft:start_celebrating, minecraft:start_roar, minecraft:stop_celebrating

### behavior_packs/vanilla/entities/zombie_villager_v2.json
- Identifier: minecraft:zombie_villager_v2
- AI/trade component keys: minecraft:behavior.break_door, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, butcher, cartographer, cleric, desert_villager, farmer, fisherman, fletcher, from_abandoned_village, jockey, jungle_villager, leatherworker, librarian, mason, nitwit, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, to_villager, toolsmith, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, weaponsmith
- Events: from_village, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, villager_converted

### behavior_packs/vanilla/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.explore_outskirts, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, mason, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian

### behavior_packs/vanilla/entities/zombie.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_have_equipment, minecraft:convert_to_baby_drowned, minecraft:convert_to_drowned, minecraft:look_to_start_drowned_transformation, minecraft:start_drowned_transformation, minecraft:zombie_adult, minecraft:zombie_baby, minecraft:zombie_jockey
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:convert_to_drowned, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla/entities/vex.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.charge_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.nearest_attackable_target, minecraft:navigation.walk
- Component groups: none

### behavior_packs/vanilla/entities/villager.json
- Identifier: minecraft:villager
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.move_indoors, minecraft:behavior.open_door, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.restrict_open_door, minecraft:behavior.share_items, minecraft:behavior.take_flower, minecraft:behavior.trade_with_player, minecraft:navigation.walk, minecraft:trade_table
- Component groups: adult, armorer, baby, become_villager_v2, become_witch, become_zombie, behavior_non_peasant, behavior_peasant, butcher, cartographer, cleric, farmer, fisherman, fletcher, leatherworker, librarian, shepherd, toolsmith, weaponsmith
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_cleric, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_librarian

### behavior_packs/vanilla/entities/pillager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.charge_held_item, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hold_ground, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:illager_squad_captain, minecraft:melee_attack, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:ranged_attack
- Events: minecraft:calm, minecraft:entity_spawned, minecraft:melee_mode, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:ranged_mode, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla/trading/economy_trades/wandering_trader_trades.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/vanilla_1.15/spawn_rules/zombie.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/vanilla_1.15/entities/vindicator.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:default_targeting, minecraft:illager_squad_captain, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:vindicator_aggro, minecraft:vindicator_johnny
- Events: minecraft:become_aggro, minecraft:entity_spawned, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:start_johnny, minecraft:stop_aggro, minecraft:stop_celebrating, minecraft:stop_johnny

### behavior_packs/vanilla_1.15/entities/zombie_villager.json
- Identifier: minecraft:zombie_villager
- AI/trade component keys: minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, become_zombie_villager_v2, butcher, cartographer, cleric, farmer, fisherman, fletcher, from_abandoned_village, jockey, leatherworker, librarian, shepherd, to_villager, toolsmith, weaponsmith
- Events: from_village, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, villager_converted

### behavior_packs/vanilla_1.15/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:hunter_mode, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.15/entities/husk.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:convert_to_baby_zombie, minecraft:convert_to_zombie, minecraft:look_to_start_zombie_transformation, minecraft:start_zombie_transformation, minecraft:zombie_husk_adult, minecraft:zombie_husk_baby, minecraft:zombie_husk_jockey
- Events: minecraft:convert_to_zombie, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.15/entities/ravager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.delayed_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.knockback_roar, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:evoker_rider_for_raid, minecraft:hostile, minecraft:pillager_captain_rider, minecraft:pillager_rider, minecraft:pillager_rider_for_raid, minecraft:raid_configuration, minecraft:vindicator_captain_rider, minecraft:vindicator_rider, roaring, stunned
- Events: minecraft:become_stunned, minecraft:end_roar, minecraft:entity_spawned, minecraft:spawn_for_raid, minecraft:spawn_for_raid_with_evoker_rider, minecraft:spawn_for_raid_with_pillager_rider, minecraft:spawn_with_pillager_captain_rider, minecraft:spawn_with_pillager_rider, minecraft:spawn_with_vindicator_captain_rider, minecraft:spawn_with_vindicator_rider, minecraft:start_celebrating, minecraft:start_roar, minecraft:stop_celebrating

### behavior_packs/vanilla_1.15/entities/zombie_villager_v2.json
- Identifier: minecraft:zombie_villager_v2
- AI/trade component keys: minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, butcher, cartographer, cleric, desert_villager, farmer, fisherman, fletcher, from_abandoned_village, jockey, jungle_villager, leatherworker, librarian, mason, nitwit, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, to_villager, toolsmith, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, weaponsmith
- Events: from_village, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, villager_converted

### behavior_packs/vanilla_1.15/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.explore_outskirts, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, mason, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian

### behavior_packs/vanilla_1.15/entities/zombie.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_have_equipment, minecraft:convert_to_baby_drowned, minecraft:convert_to_drowned, minecraft:look_to_start_drowned_transformation, minecraft:start_drowned_transformation, minecraft:zombie_adult, minecraft:zombie_baby, minecraft:zombie_jockey
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:convert_to_drowned, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.15/entities/pillager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.charge_held_item, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hold_ground, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:illager_squad_captain, minecraft:melee_attack, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:ranged_attack
- Events: minecraft:calm, minecraft:entity_spawned, minecraft:melee_mode, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:ranged_mode, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.21.60/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:can_break_doors, minecraft:hunter_mode, minecraft:melee_equipment, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_equipment, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.21.60/entities/zombie_villager_v2.json
- Identifier: minecraft:zombie_villager_v2
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, butcher, can_break_doors, cartographer, cleric, desert_villager, farmer, fisherman, fletcher, from_abandoned_village, jockey, jungle_villager, leatherworker, librarian, mason, nitwit, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, to_villager, toolsmith, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, weaponsmith
- Events: from_village, minecraft:add_biome_and_skin, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_skilled_adult, villager_converted

### behavior_packs/vanilla_1.17.0/entities/vindicator.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:default_targeting, minecraft:illager_squad_captain, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:vindicator_aggro, minecraft:vindicator_johnny
- Events: minecraft:become_aggro, minecraft:entity_spawned, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:start_johnny, minecraft:stop_aggro, minecraft:stop_celebrating, minecraft:stop_johnny

### behavior_packs/vanilla_1.17.0/entities/zombie_villager.json
- Identifier: minecraft:zombie_villager
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, become_zombie_villager_v2, butcher, cartographer, cleric, farmer, fisherman, fletcher, from_abandoned_village, jockey, leatherworker, librarian, shepherd, to_villager, toolsmith, weaponsmith
- Events: from_village, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, villager_converted

### behavior_packs/vanilla_1.17.0/entities/evocation_illager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:behavior.send_event, minecraft:behavior.summon_entity, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:raid_configuration
- Events: minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.17.0/entities/llama.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.breed, minecraft:behavior.float, minecraft:behavior.follow_caravan, minecraft:behavior.follow_parent, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.run_around_like_crazy, minecraft:navigation.walk
- Component groups: minecraft:in_caravan, minecraft:llama_adult, minecraft:llama_angry, minecraft:llama_angry_wolf, minecraft:llama_baby, minecraft:llama_brown, minecraft:llama_chested, minecraft:llama_creamy, minecraft:llama_defend_trader, minecraft:llama_gray, minecraft:llama_tamed, minecraft:llama_unchested, minecraft:llama_wandering_trader, minecraft:llama_white, minecraft:llama_wild, minecraft:strength_1, minecraft:strength_2, minecraft:strength_3, minecraft:strength_4, minecraft:strength_5
- Events: minecraft:add_attributes, minecraft:ageable_grow_up, minecraft:become_angry, minecraft:defend_wandering_trader, minecraft:entity_born, minecraft:entity_spawned, minecraft:from_wandering_trader, minecraft:join_caravan, minecraft:leave_caravan, minecraft:mad_at_wolf, minecraft:on_calm, minecraft:on_chest, minecraft:on_tame, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.17.0/entities/wandering_trader.json
- Identifier: minecraft:wandering_trader
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.drink_potion, minecraft:behavior.float, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.open_door, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.restrict_open_door, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:economy_trade_table, minecraft:navigation.walk
- Component groups: despawning, managed, minecraft:scared
- Events: minecraft:become_calm, minecraft:become_scared, minecraft:scheduled, minecraft:start_despawn

### behavior_packs/vanilla_1.17.0/entities/husk.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:convert_to_baby_zombie, minecraft:convert_to_zombie, minecraft:look_to_start_zombie_transformation, minecraft:start_zombie_transformation, minecraft:zombie_husk_adult, minecraft:zombie_husk_baby, minecraft:zombie_husk_jockey
- Events: minecraft:convert_to_zombie, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.17.0/entities/ravager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.delayed_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.knockback_roar, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:evoker_rider_for_raid, minecraft:hostile, minecraft:pillager_captain_rider, minecraft:pillager_rider, minecraft:pillager_rider_for_raid, minecraft:raid_configuration, minecraft:vindicator_captain_rider, minecraft:vindicator_rider, roaring, stunned
- Events: minecraft:become_stunned, minecraft:end_roar, minecraft:entity_spawned, minecraft:spawn_for_raid, minecraft:spawn_for_raid_with_evoker_rider, minecraft:spawn_for_raid_with_pillager_rider, minecraft:spawn_with_pillager_captain_rider, minecraft:spawn_with_pillager_rider, minecraft:spawn_with_vindicator_captain_rider, minecraft:spawn_with_vindicator_rider, minecraft:start_celebrating, minecraft:start_roar, minecraft:stop_celebrating

### behavior_packs/vanilla_1.17.0/entities/zombie_villager_v2.json
- Identifier: minecraft:zombie_villager_v2
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, butcher, cartographer, cleric, desert_villager, farmer, fisherman, fletcher, from_abandoned_village, jockey, jungle_villager, leatherworker, librarian, mason, nitwit, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, to_villager, toolsmith, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, weaponsmith
- Events: from_village, minecraft:add_biome_and_skin, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_skilled_adult, villager_converted

### behavior_packs/vanilla_1.17.0/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.explore_outskirts, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, mason, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian

### behavior_packs/vanilla_1.17.0/entities/zombie.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_have_equipment, minecraft:convert_to_baby_drowned, minecraft:convert_to_drowned, minecraft:look_to_start_drowned_transformation, minecraft:start_drowned_transformation, minecraft:zombie_adult, minecraft:zombie_baby, minecraft:zombie_jockey
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:convert_to_drowned, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.17.0/entities/vex.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.charge_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.nearest_attackable_target, minecraft:navigation.walk
- Component groups: none

### behavior_packs/vanilla_1.17.0/entities/villager.json
- Identifier: minecraft:villager
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.move_indoors, minecraft:behavior.open_door, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.restrict_open_door, minecraft:behavior.share_items, minecraft:behavior.take_flower, minecraft:behavior.trade_with_player, minecraft:navigation.walk, minecraft:trade_table
- Component groups: adult, armorer, baby, become_villager_v2, become_witch, become_zombie, behavior_non_peasant, behavior_peasant, butcher, cartographer, cleric, farmer, fisherman, fletcher, leatherworker, librarian, shepherd, toolsmith, weaponsmith
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_cleric, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_librarian

### behavior_packs/vanilla_1.17.0/entities/pillager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.charge_held_item, minecraft:behavior.equip_item, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hold_ground, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:illager_squad_captain, minecraft:melee_attack, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:ranged_attack
- Events: minecraft:calm, minecraft:entity_spawned, minecraft:melee_mode, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:ranged_mode, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.17.0/trading/economy_trades/wandering_trader_trades.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/vanilla_1.19.40/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:can_break_doors, minecraft:hunter_mode, minecraft:melee_equipment, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_equipment, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.19.40/entities/ravager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.delayed_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.knockback_roar, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:evoker_rider_for_raid, minecraft:hostile, minecraft:pillager_captain_rider, minecraft:pillager_rider, minecraft:pillager_rider_for_raid, minecraft:raid_configuration, minecraft:raid_persistence, minecraft:vindicator_captain_rider, minecraft:vindicator_rider, roaring, stunned
- Events: minecraft:become_stunned, minecraft:end_roar, minecraft:entity_spawned, minecraft:raid_expired, minecraft:spawn_for_raid, minecraft:spawn_for_raid_with_evoker_rider, minecraft:spawn_for_raid_with_pillager_rider, minecraft:spawn_with_pillager_captain_rider, minecraft:spawn_with_pillager_rider, minecraft:spawn_with_vindicator_captain_rider, minecraft:spawn_with_vindicator_rider, minecraft:start_celebrating, minecraft:start_roar, minecraft:stop_celebrating

### behavior_packs/vanilla_1.19.40/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.explore_outskirts, minecraft:behavior.fertilize_farm_block, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:behavior.work_composter, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, make_and_receive_love, mason, minecraft:celebrate, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.26.60/entities/trader_llama.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.breed, minecraft:behavior.float, minecraft:behavior.follow_caravan, minecraft:behavior.follow_parent, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.run_around_like_crazy, minecraft:behavior.tempt, minecraft:navigation.walk
- Component groups: minecraft:in_caravan, minecraft:llama_adult, minecraft:llama_angry, minecraft:llama_angry_wolf, minecraft:llama_baby, minecraft:llama_brown, minecraft:llama_chested, minecraft:llama_creamy, minecraft:llama_defend_trader, minecraft:llama_gray, minecraft:llama_persistence, minecraft:llama_tamed, minecraft:llama_unchested, minecraft:llama_unleashed, minecraft:llama_wandering_trader, minecraft:llama_white, minecraft:llama_wild, minecraft:strength_1, minecraft:strength_2, minecraft:strength_3, minecraft:strength_4, minecraft:strength_5
- Events: minecraft:add_attributes, minecraft:ageable_grow_up, minecraft:become_angry, minecraft:defend_wandering_trader, minecraft:entity_born, minecraft:entity_spawned, minecraft:from_wandering_trader, minecraft:join_caravan, minecraft:leave_caravan, minecraft:mad_at_wolf, minecraft:on_calm, minecraft:on_chest, minecraft:on_leash, minecraft:on_tame, minecraft:on_unleash, minecraft:remove_persistence, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.21.110/entities/happy_ghast.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.float, minecraft:behavior.float_tempt, minecraft:behavior.float_wander, minecraft:behavior.follow_mob, minecraft:behavior.panic, minecraft:behavior.player_ride_tamed, minecraft:behavior.random_hover, minecraft:behavior.tempt, minecraft:navigation.float, minecraft:navigation.hover
- Component groups: minecraft:adult, minecraft:adult_harnessed, minecraft:adult_immobile, minecraft:adult_mobile, minecraft:adult_unharnessed, minecraft:adult_with_passengers, minecraft:adult_without_passengers, minecraft:baby
- Events: minecraft:ageable_grow_up, minecraft:become_immobile, minecraft:become_mobile, minecraft:entity_spawned, minecraft:on_harnessed, minecraft:on_passenger_dismount, minecraft:on_passenger_mount, minecraft:on_stop_tempting, minecraft:on_unharnessed, minecraft:on_unleashed, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.21.110/entities/chest_boat.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: minecraft:above_bubble_column_down, minecraft:above_bubble_column_up, minecraft:can_ride_bamboo, minecraft:can_ride_default, minecraft:floating
- Events: minecraft:add_can_ride, minecraft:entered_bubble_column_down, minecraft:entered_bubble_column_up, minecraft:entity_spawned, minecraft:exited_bubble_column, minecraft:sink

### behavior_packs/vanilla_1.21.110/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:can_break_doors, minecraft:hunter_mode, minecraft:melee_equipment, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_equipment, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.21.110/entities/husk.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:convert_to_baby_zombie, minecraft:convert_to_zombie, minecraft:look_to_start_zombie_transformation, minecraft:start_zombie_transformation, minecraft:zombie_husk_adult, minecraft:zombie_husk_baby, minecraft:zombie_husk_jockey
- Events: minecraft:convert_to_zombie, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.21.110/entities/zombie_villager_v2.json
- Identifier: minecraft:zombie_villager_v2
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, butcher, can_break_doors, cartographer, cleric, desert_villager, farmer, fisherman, fletcher, from_abandoned_village, jockey, jungle_villager, leatherworker, librarian, mason, nitwit, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, to_villager, toolsmith, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, weaponsmith
- Events: from_village, minecraft:add_biome_and_skin, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_skilled_adult, villager_converted

### behavior_packs/vanilla_1.21.110/entities/boat.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: minecraft:above_bubble_column_down, minecraft:above_bubble_column_up, minecraft:can_ride_bamboo, minecraft:can_ride_default, minecraft:floating
- Events: minecraft:add_can_ride, minecraft:entered_bubble_column_down, minecraft:entered_bubble_column_up, minecraft:entity_spawned, minecraft:exited_bubble_column, minecraft:sink

### behavior_packs/vanilla_1.21.110/entities/zombie.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:can_have_equipment, minecraft:convert_to_baby_drowned, minecraft:convert_to_drowned, minecraft:look_to_start_drowned_transformation, minecraft:start_drowned_transformation, minecraft:zombie_adult, minecraft:zombie_baby, minecraft:zombie_jockey
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:convert_to_drowned, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.21.110/entities/trader_llama.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.breed, minecraft:behavior.float, minecraft:behavior.follow_caravan, minecraft:behavior.follow_parent, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.run_around_like_crazy, minecraft:behavior.tempt, minecraft:navigation.walk
- Component groups: minecraft:in_caravan, minecraft:llama_adult, minecraft:llama_angry, minecraft:llama_angry_wolf, minecraft:llama_baby, minecraft:llama_brown, minecraft:llama_chested, minecraft:llama_creamy, minecraft:llama_defend_trader, minecraft:llama_gray, minecraft:llama_persistence, minecraft:llama_tamed, minecraft:llama_unchested, minecraft:llama_unleashed, minecraft:llama_wandering_trader, minecraft:llama_white, minecraft:llama_wild, minecraft:strength_1, minecraft:strength_2, minecraft:strength_3, minecraft:strength_4, minecraft:strength_5
- Events: minecraft:add_attributes, minecraft:ageable_grow_up, minecraft:become_angry, minecraft:defend_wandering_trader, minecraft:entity_born, minecraft:entity_spawned, minecraft:from_wandering_trader, minecraft:join_caravan, minecraft:leave_caravan, minecraft:mad_at_wolf, minecraft:on_calm, minecraft:on_chest, minecraft:on_leash, minecraft:on_tame, minecraft:on_unleash, minecraft:remove_persistence, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.18.20/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.explore_outskirts, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, mason, minecraft:celebrate, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.18.20/entities/villager.json
- Identifier: minecraft:villager
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.open_door, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.restrict_open_door, minecraft:behavior.share_items, minecraft:behavior.take_flower, minecraft:behavior.trade_with_player, minecraft:navigation.walk, minecraft:trade_table
- Component groups: adult, armorer, baby, become_villager_v2, become_witch, become_zombie, behavior_non_peasant, behavior_peasant, butcher, cartographer, cleric, farmer, fisherman, fletcher, leatherworker, librarian, minecraft:celebrate, shepherd, toolsmith, weaponsmith
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_cleric, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.19.60/entities/wandering_trader.json
- Identifier: minecraft:wandering_trader
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.drink_milk, minecraft:behavior.drink_potion, minecraft:behavior.float, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.move_towards_home_restriction, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:economy_trade_table, minecraft:navigation.walk
- Component groups: despawning, managed, minecraft:scared
- Events: minecraft:become_calm, minecraft:become_scared, minecraft:scheduled, minecraft:start_despawn

### behavior_packs/vanilla_1.19.60/entities/husk.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:convert_to_baby_zombie, minecraft:convert_to_zombie, minecraft:look_to_start_zombie_transformation, minecraft:start_zombie_transformation, minecraft:zombie_husk_adult, minecraft:zombie_husk_baby, minecraft:zombie_husk_jockey
- Events: minecraft:convert_to_zombie, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.19.60/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.explore_outskirts, minecraft:behavior.fertilize_farm_block, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:behavior.work_composter, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, make_and_receive_love, mason, minecraft:celebrate, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.19.60/entities/villager.json
- Identifier: minecraft:villager
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.open_door, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.restrict_open_door, minecraft:behavior.share_items, minecraft:behavior.take_flower, minecraft:behavior.trade_with_player, minecraft:navigation.walk, minecraft:trade_table
- Component groups: adult, armorer, baby, become_villager_v2, become_witch, become_zombie, behavior_non_peasant, behavior_peasant, butcher, cartographer, cleric, farmer, fisherman, fletcher, leatherworker, librarian, minecraft:celebrate, shepherd, toolsmith, weaponsmith
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_cleric, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.19.60/trading/economy_trades/wandering_trader_trades.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/vanilla_1.21.20/entities/ravager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.delayed_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.knockback_roar, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:evoker_rider_for_raid, minecraft:hostile, minecraft:pillager_captain_rider, minecraft:pillager_rider, minecraft:pillager_rider_for_raid, minecraft:raid_configuration, minecraft:raid_persistence, minecraft:vindicator_captain_rider, minecraft:vindicator_rider, roaring, stunned
- Events: minecraft:become_stunned, minecraft:end_roar, minecraft:entity_spawned, minecraft:raid_expired, minecraft:spawn_for_raid, minecraft:spawn_for_raid_with_evoker_rider, minecraft:spawn_for_raid_with_pillager_rider, minecraft:spawn_with_pillager_captain_rider, minecraft:spawn_with_pillager_rider, minecraft:spawn_with_vindicator_captain_rider, minecraft:spawn_with_vindicator_rider, minecraft:start_celebrating, minecraft:start_roar, minecraft:stop_celebrating

### behavior_packs/vanilla_1.21.20/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.explore_outskirts, minecraft:behavior.fertilize_farm_block, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:behavior.work_composter, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, make_and_receive_love, mason, minecraft:celebrate, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.21.20/trading/economy_trades/wandering_trader_trades.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/vanilla_1.17.20/entities/zombie_villager.json
- Identifier: minecraft:zombie_villager
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, become_zombie_villager_v2, butcher, cartographer, cleric, farmer, fisherman, fletcher, from_abandoned_village, jockey, leatherworker, librarian, shepherd, to_villager, toolsmith, weaponsmith
- Events: from_village, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, villager_converted

### behavior_packs/vanilla_1.17.20/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:hunter_mode, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.17.20/entities/husk.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:convert_to_baby_zombie, minecraft:convert_to_zombie, minecraft:look_to_start_zombie_transformation, minecraft:start_zombie_transformation, minecraft:zombie_husk_adult, minecraft:zombie_husk_baby, minecraft:zombie_husk_jockey
- Events: minecraft:convert_to_zombie, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.17.20/entities/ravager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.delayed_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.knockback_roar, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:evoker_rider_for_raid, minecraft:hostile, minecraft:pillager_captain_rider, minecraft:pillager_rider, minecraft:pillager_rider_for_raid, minecraft:raid_configuration, minecraft:vindicator_captain_rider, minecraft:vindicator_rider, roaring, stunned
- Events: minecraft:become_stunned, minecraft:end_roar, minecraft:entity_spawned, minecraft:spawn_for_raid, minecraft:spawn_for_raid_with_evoker_rider, minecraft:spawn_for_raid_with_pillager_rider, minecraft:spawn_with_pillager_captain_rider, minecraft:spawn_with_pillager_rider, minecraft:spawn_with_vindicator_captain_rider, minecraft:spawn_with_vindicator_rider, minecraft:start_celebrating, minecraft:start_roar, minecraft:stop_celebrating

### behavior_packs/vanilla_1.17.20/entities/zombie_villager_v2.json
- Identifier: minecraft:zombie_villager_v2
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, butcher, cartographer, cleric, desert_villager, farmer, fisherman, fletcher, from_abandoned_village, jockey, jungle_villager, leatherworker, librarian, mason, nitwit, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, to_villager, toolsmith, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, weaponsmith
- Events: from_village, minecraft:add_biome_and_skin, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_skilled_adult, villager_converted

### behavior_packs/vanilla_1.17.20/entities/zombie.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_have_equipment, minecraft:convert_to_baby_drowned, minecraft:convert_to_drowned, minecraft:look_to_start_drowned_transformation, minecraft:start_drowned_transformation, minecraft:zombie_adult, minecraft:zombie_baby, minecraft:zombie_jockey
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:convert_to_drowned, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.20.80/entities/vindicator.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.equip_item, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:default_targeting, minecraft:illager_squad_captain, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:raid_despawn, minecraft:raid_persistence, minecraft:vindicator_aggro, minecraft:vindicator_johnny
- Events: minecraft:become_aggro, minecraft:entity_spawned, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:raid_expired, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:start_johnny, minecraft:stop_aggro, minecraft:stop_celebrating, minecraft:stop_johnny

### behavior_packs/vanilla_1.20.80/entities/zombie_villager.json
- Identifier: minecraft:zombie_villager
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, become_zombie_villager_v2, butcher, can_break_doors, cartographer, cleric, farmer, fisherman, fletcher, from_abandoned_village, jockey, leatherworker, librarian, shepherd, to_villager, toolsmith, weaponsmith
- Events: from_village, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, villager_converted

### behavior_packs/vanilla_1.20.80/entities/evocation_illager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate, minecraft:behavior.equip_item, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_stroll, minecraft:behavior.send_event, minecraft:behavior.summon_entity, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:raid_configuration, minecraft:raid_despawn, minecraft:raid_persistence
- Events: minecraft:raid_expired, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.20.80/entities/wandering_trader.json
- Identifier: minecraft:wandering_trader
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.drink_milk, minecraft:behavior.drink_potion, minecraft:behavior.float, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.move_towards_home_restriction, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:economy_trade_table, minecraft:navigation.walk
- Component groups: despawning, managed, minecraft:scared
- Events: minecraft:become_calm, minecraft:become_scared, minecraft:scheduled, minecraft:start_despawn

### behavior_packs/vanilla_1.20.80/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:can_break_doors, minecraft:hunter_mode, minecraft:melee_equipment, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_equipment, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.20.80/entities/husk.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:convert_to_baby_zombie, minecraft:convert_to_zombie, minecraft:look_to_start_zombie_transformation, minecraft:start_zombie_transformation, minecraft:zombie_husk_adult, minecraft:zombie_husk_baby, minecraft:zombie_husk_jockey
- Events: minecraft:convert_to_zombie, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.20.80/entities/ravager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.delayed_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.knockback_roar, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:evoker_rider_for_raid, minecraft:hostile, minecraft:pillager_captain_rider, minecraft:pillager_rider, minecraft:pillager_rider_for_raid, minecraft:raid_configuration, minecraft:raid_persistence, minecraft:vindicator_captain_rider, minecraft:vindicator_rider, roaring, stunned
- Events: minecraft:become_stunned, minecraft:end_roar, minecraft:entity_spawned, minecraft:raid_expired, minecraft:spawn_for_raid, minecraft:spawn_for_raid_with_evoker_rider, minecraft:spawn_for_raid_with_pillager_rider, minecraft:spawn_with_pillager_captain_rider, minecraft:spawn_with_pillager_rider, minecraft:spawn_with_vindicator_captain_rider, minecraft:spawn_with_vindicator_rider, minecraft:start_celebrating, minecraft:start_roar, minecraft:stop_celebrating

### behavior_packs/vanilla_1.20.80/entities/zombie.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:can_have_equipment, minecraft:convert_to_baby_drowned, minecraft:convert_to_drowned, minecraft:look_to_start_drowned_transformation, minecraft:start_drowned_transformation, minecraft:zombie_adult, minecraft:zombie_baby, minecraft:zombie_jockey
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:convert_to_drowned, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.20.80/entities/vex.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.charge_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.nearest_attackable_target, minecraft:navigation.walk
- Component groups: none

### behavior_packs/vanilla_1.20.80/entities/trader_llama.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.breed, minecraft:behavior.float, minecraft:behavior.follow_caravan, minecraft:behavior.follow_parent, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.run_around_like_crazy, minecraft:behavior.tempt, minecraft:navigation.walk
- Component groups: minecraft:in_caravan, minecraft:llama_adult, minecraft:llama_angry, minecraft:llama_angry_wolf, minecraft:llama_baby, minecraft:llama_brown, minecraft:llama_chested, minecraft:llama_creamy, minecraft:llama_defend_trader, minecraft:llama_gray, minecraft:llama_persistence, minecraft:llama_tamed, minecraft:llama_unchested, minecraft:llama_wandering_trader, minecraft:llama_white, minecraft:llama_wild, minecraft:strength_1, minecraft:strength_2, minecraft:strength_3, minecraft:strength_4, minecraft:strength_5
- Events: minecraft:add_attributes, minecraft:ageable_grow_up, minecraft:become_angry, minecraft:defend_wandering_trader, minecraft:entity_born, minecraft:entity_spawned, minecraft:from_wandering_trader, minecraft:join_caravan, minecraft:leave_caravan, minecraft:mad_at_wolf, minecraft:on_calm, minecraft:on_chest, minecraft:on_tame, minecraft:remove_persistence, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.20.80/entities/pillager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.charge_held_item, minecraft:behavior.equip_item, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hold_ground, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:illager_squad_captain, minecraft:melee_attack, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:raid_persistence, minecraft:ranged_attack
- Events: minecraft:calm, minecraft:entity_spawned, minecraft:melee_mode, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:raid_expired, minecraft:ranged_mode, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.20.80/trading/economy_trades/wandering_trader_trades.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/vanilla_1.19.0/entities/vindicator.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:default_targeting, minecraft:illager_squad_captain, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:raid_despawn, minecraft:raid_persistence, minecraft:vindicator_aggro, minecraft:vindicator_johnny
- Events: minecraft:become_aggro, minecraft:entity_spawned, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:raid_expired, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:start_johnny, minecraft:stop_aggro, minecraft:stop_celebrating, minecraft:stop_johnny

### behavior_packs/vanilla_1.19.0/entities/evocation_illager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:behavior.send_event, minecraft:behavior.summon_entity, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:raid_configuration, minecraft:raid_despawn, minecraft:raid_persistence
- Events: minecraft:raid_expired, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.19.0/entities/llama.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.breed, minecraft:behavior.float, minecraft:behavior.follow_caravan, minecraft:behavior.follow_parent, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.run_around_like_crazy, minecraft:navigation.walk
- Component groups: minecraft:in_caravan, minecraft:llama_adult, minecraft:llama_angry, minecraft:llama_angry_wolf, minecraft:llama_baby, minecraft:llama_brown, minecraft:llama_chested, minecraft:llama_creamy, minecraft:llama_defend_trader, minecraft:llama_gray, minecraft:llama_persistence, minecraft:llama_tamed, minecraft:llama_unchested, minecraft:llama_wandering_trader, minecraft:llama_white, minecraft:llama_wild, minecraft:strength_1, minecraft:strength_2, minecraft:strength_3, minecraft:strength_4, minecraft:strength_5
- Events: minecraft:add_attributes, minecraft:ageable_grow_up, minecraft:become_angry, minecraft:defend_wandering_trader, minecraft:entity_born, minecraft:entity_spawned, minecraft:from_wandering_trader, minecraft:join_caravan, minecraft:leave_caravan, minecraft:mad_at_wolf, minecraft:on_calm, minecraft:on_chest, minecraft:on_tame, minecraft:remove_persistence, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.19.0/entities/chest_boat.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: minecraft:above_bubble_column_down, minecraft:above_bubble_column_up, minecraft:can_ride, minecraft:floating
- Events: minecraft:entered_bubble_column_down, minecraft:entered_bubble_column_up, minecraft:exited_bubble_column, minecraft:sink

### behavior_packs/vanilla_1.19.0/entities/wandering_trader.json
- Identifier: minecraft:wandering_trader
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.drink_potion, minecraft:behavior.float, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.move_towards_home_restriction, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:economy_trade_table, minecraft:navigation.walk
- Component groups: despawning, managed, minecraft:scared
- Events: minecraft:become_calm, minecraft:become_scared, minecraft:scheduled, minecraft:start_despawn

### behavior_packs/vanilla_1.19.0/entities/ravager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.delayed_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.knockback_roar, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:evoker_rider_for_raid, minecraft:hostile, minecraft:pillager_captain_rider, minecraft:pillager_rider, minecraft:pillager_rider_for_raid, minecraft:raid_configuration, minecraft:raid_persistence, minecraft:vindicator_captain_rider, minecraft:vindicator_rider, roaring, stunned
- Events: minecraft:become_stunned, minecraft:end_roar, minecraft:entity_spawned, minecraft:raid_expired, minecraft:spawn_for_raid, minecraft:spawn_for_raid_with_evoker_rider, minecraft:spawn_for_raid_with_pillager_rider, minecraft:spawn_with_pillager_captain_rider, minecraft:spawn_with_pillager_rider, minecraft:spawn_with_vindicator_captain_rider, minecraft:spawn_with_vindicator_rider, minecraft:start_celebrating, minecraft:start_roar, minecraft:stop_celebrating

### behavior_packs/vanilla_1.19.0/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.explore_outskirts, minecraft:behavior.fertilize_farm_block, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:behavior.work_composter, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, mason, minecraft:celebrate, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.19.0/entities/pillager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.charge_held_item, minecraft:behavior.equip_item, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hold_ground, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:illager_squad_captain, minecraft:melee_attack, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:raid_persistence, minecraft:ranged_attack
- Events: minecraft:calm, minecraft:entity_spawned, minecraft:melee_mode, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:raid_expired, minecraft:ranged_mode, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.19.0/trading/economy_trades/wandering_trader_trades.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/vanilla_1.21.70/entities/chest_boat.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: minecraft:above_bubble_column_down, minecraft:above_bubble_column_up, minecraft:can_ride_bamboo, minecraft:can_ride_default, minecraft:floating
- Events: minecraft:add_can_ride, minecraft:entered_bubble_column_down, minecraft:entered_bubble_column_up, minecraft:entity_spawned, minecraft:exited_bubble_column, minecraft:sink

### behavior_packs/vanilla_1.21.70/entities/ravager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.delayed_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.knockback_roar, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:evoker_rider_for_raid, minecraft:hostile, minecraft:pillager_captain_rider, minecraft:pillager_rider, minecraft:pillager_rider_for_raid, minecraft:raid_configuration, minecraft:raid_persistence, minecraft:vindicator_captain_rider, minecraft:vindicator_rider, roaring, stunned
- Events: minecraft:become_stunned, minecraft:end_roar, minecraft:entity_spawned, minecraft:raid_expired, minecraft:spawn_for_raid, minecraft:spawn_for_raid_with_evoker_rider, minecraft:spawn_for_raid_with_pillager_rider, minecraft:spawn_with_pillager_captain_rider, minecraft:spawn_with_pillager_rider, minecraft:spawn_with_vindicator_captain_rider, minecraft:spawn_with_vindicator_rider, minecraft:start_celebrating, minecraft:start_roar, minecraft:stop_celebrating

### behavior_packs/vanilla_1.21.70/entities/boat.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: minecraft:above_bubble_column_down, minecraft:above_bubble_column_up, minecraft:can_ride_bamboo, minecraft:can_ride_default, minecraft:floating
- Events: minecraft:add_can_ride, minecraft:entered_bubble_column_down, minecraft:entered_bubble_column_up, minecraft:entity_spawned, minecraft:exited_bubble_column, minecraft:sink

### behavior_packs/vanilla_1.21.70/trading/economy_trades/wandering_trader_trades.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/vanilla_1.21.130/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:can_break_doors, minecraft:drowned_rider, minecraft:hunter_mode, minecraft:melee_equipment, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_equipment, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:as_ranged_adult, minecraft:as_rider, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.21.130/entities/husk.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:behavior.use_kinetic_weapon, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:convert_to_baby_zombie, minecraft:convert_to_zombie, minecraft:look_to_start_zombie_transformation, minecraft:not_on_camel_husk, minecraft:on_camel_husk, minecraft:start_zombie_transformation, minecraft:zombie_husk_adult, minecraft:zombie_husk_baby, minecraft:zombie_husk_jockey, minecraft:zombie_husk_rider
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:as_baby_jockey, minecraft:convert_to_zombie, minecraft:entity_spawned, minecraft:on_start_riding_camel_husk, minecraft:on_stop_riding_camel_husk, minecraft:spawn_as_rider, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.21.130/entities/zombie_villager_v2.json
- Identifier: minecraft:zombie_villager_v2
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:behavior.use_kinetic_weapon, minecraft:navigation.walk
- Component groups: adult, armorer, baby, butcher, can_break_doors, cartographer, cleric, desert_villager, farmer, fisherman, fletcher, from_abandoned_village, jockey, jungle_villager, leatherworker, librarian, mason, nitwit, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, to_villager, toolsmith, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, weaponsmith
- Events: from_village, minecraft:add_biome_and_skin, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_skilled_adult, villager_converted

### behavior_packs/vanilla_1.21.130/entities/zombie.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:behavior.use_kinetic_weapon, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:can_have_equipment, minecraft:convert_to_baby_drowned, minecraft:convert_to_drowned, minecraft:look_to_start_drowned_transformation, minecraft:not_on_zombie_horse, minecraft:on_zombie_horse, minecraft:start_drowned_transformation, minecraft:zombie_adult, minecraft:zombie_baby, minecraft:zombie_default, minecraft:zombie_jockey, minecraft:zombie_rider
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:as_baby_jockey, minecraft:convert_to_drowned, minecraft:entity_spawned, minecraft:on_start_riding_zombie_horse, minecraft:on_stop_riding_zombie_horse, minecraft:spawn_as_rider, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.21.130/entities/trader_llama.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.breed, minecraft:behavior.float, minecraft:behavior.follow_caravan, minecraft:behavior.follow_parent, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.run_around_like_crazy, minecraft:behavior.tempt, minecraft:navigation.walk
- Component groups: minecraft:in_caravan, minecraft:llama_adult, minecraft:llama_angry, minecraft:llama_angry_wolf, minecraft:llama_baby, minecraft:llama_brown, minecraft:llama_chested, minecraft:llama_creamy, minecraft:llama_defend_trader, minecraft:llama_gray, minecraft:llama_persistence, minecraft:llama_tamed, minecraft:llama_unchested, minecraft:llama_unleashed, minecraft:llama_wandering_trader, minecraft:llama_white, minecraft:llama_wild, minecraft:strength_1, minecraft:strength_2, minecraft:strength_3, minecraft:strength_4, minecraft:strength_5
- Events: minecraft:add_attributes, minecraft:ageable_grow_up, minecraft:become_angry, minecraft:defend_wandering_trader, minecraft:entity_born, minecraft:entity_spawned, minecraft:from_wandering_trader, minecraft:join_caravan, minecraft:leave_caravan, minecraft:mad_at_wolf, minecraft:on_calm, minecraft:on_chest, minecraft:on_leash, minecraft:on_tame, minecraft:on_unleash, minecraft:remove_persistence, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.21.90/entities/happy_ghast.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.float, minecraft:behavior.float_tempt, minecraft:behavior.float_wander, minecraft:behavior.follow_mob, minecraft:behavior.panic, minecraft:behavior.player_ride_tamed, minecraft:behavior.random_hover, minecraft:behavior.tempt, minecraft:navigation.float, minecraft:navigation.hover
- Component groups: minecraft:adult, minecraft:adult_harnessed, minecraft:adult_immobile, minecraft:adult_mobile, minecraft:adult_unharnessed, minecraft:adult_with_passengers, minecraft:adult_without_passengers, minecraft:baby
- Events: minecraft:ageable_grow_up, minecraft:become_immobile, minecraft:become_mobile, minecraft:entity_spawned, minecraft:on_harnessed, minecraft:on_passenger_dismount, minecraft:on_passenger_mount, minecraft:on_stop_tempting, minecraft:on_unharnessed, minecraft:on_unleashed, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.21.90/entities/chest_boat.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: minecraft:above_bubble_column_down, minecraft:above_bubble_column_up, minecraft:can_ride_bamboo, minecraft:can_ride_default, minecraft:floating
- Events: minecraft:add_can_ride, minecraft:entered_bubble_column_down, minecraft:entered_bubble_column_up, minecraft:entity_spawned, minecraft:exited_bubble_column, minecraft:sink

### behavior_packs/vanilla_1.21.90/entities/husk.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:convert_to_baby_zombie, minecraft:convert_to_zombie, minecraft:look_to_start_zombie_transformation, minecraft:start_zombie_transformation, minecraft:zombie_husk_adult, minecraft:zombie_husk_baby, minecraft:zombie_husk_jockey
- Events: minecraft:convert_to_zombie, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.21.90/entities/ravager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.delayed_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.knockback_roar, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:evoker_rider_for_raid, minecraft:hostile, minecraft:pillager_captain_rider, minecraft:pillager_rider, minecraft:pillager_rider_for_raid, minecraft:raid_configuration, minecraft:raid_persistence, minecraft:vindicator_captain_rider, minecraft:vindicator_rider, roaring, stunned
- Events: minecraft:become_stunned, minecraft:end_roar, minecraft:entity_spawned, minecraft:raid_expired, minecraft:spawn_for_raid, minecraft:spawn_for_raid_with_evoker_rider, minecraft:spawn_for_raid_with_pillager_rider, minecraft:spawn_with_pillager_captain_rider, minecraft:spawn_with_pillager_rider, minecraft:spawn_with_vindicator_captain_rider, minecraft:spawn_with_vindicator_rider, minecraft:start_celebrating, minecraft:start_roar, minecraft:stop_celebrating

### behavior_packs/vanilla_1.21.90/entities/zombie_villager_v2.json
- Identifier: minecraft:zombie_villager_v2
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, butcher, can_break_doors, cartographer, cleric, desert_villager, farmer, fisherman, fletcher, from_abandoned_village, jockey, jungle_villager, leatherworker, librarian, mason, nitwit, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, to_villager, toolsmith, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, weaponsmith
- Events: from_village, minecraft:add_biome_and_skin, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_skilled_adult, villager_converted

### behavior_packs/vanilla_1.21.90/entities/boat.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: minecraft:above_bubble_column_down, minecraft:above_bubble_column_up, minecraft:can_ride_bamboo, minecraft:can_ride_default, minecraft:floating
- Events: minecraft:add_can_ride, minecraft:entered_bubble_column_down, minecraft:entered_bubble_column_up, minecraft:entity_spawned, minecraft:exited_bubble_column, minecraft:sink

### behavior_packs/vanilla_1.21.90/entities/zombie.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:can_have_equipment, minecraft:convert_to_baby_drowned, minecraft:convert_to_drowned, minecraft:look_to_start_drowned_transformation, minecraft:start_drowned_transformation, minecraft:zombie_adult, minecraft:zombie_baby, minecraft:zombie_jockey
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:convert_to_drowned, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.21.90/entities/trader_llama.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.breed, minecraft:behavior.float, minecraft:behavior.follow_caravan, minecraft:behavior.follow_parent, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.run_around_like_crazy, minecraft:behavior.tempt, minecraft:navigation.walk
- Component groups: minecraft:in_caravan, minecraft:llama_adult, minecraft:llama_angry, minecraft:llama_angry_wolf, minecraft:llama_baby, minecraft:llama_brown, minecraft:llama_chested, minecraft:llama_creamy, minecraft:llama_defend_trader, minecraft:llama_gray, minecraft:llama_persistence, minecraft:llama_tamed, minecraft:llama_unchested, minecraft:llama_unleashed, minecraft:llama_wandering_trader, minecraft:llama_white, minecraft:llama_wild, minecraft:strength_1, minecraft:strength_2, minecraft:strength_3, minecraft:strength_4, minecraft:strength_5
- Events: minecraft:add_attributes, minecraft:ageable_grow_up, minecraft:become_angry, minecraft:defend_wandering_trader, minecraft:entity_born, minecraft:entity_spawned, minecraft:from_wandering_trader, minecraft:join_caravan, minecraft:leave_caravan, minecraft:mad_at_wolf, minecraft:on_calm, minecraft:on_chest, minecraft:on_leash, minecraft:on_tame, minecraft:on_unleash, minecraft:remove_persistence, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/experimental_y_2026_drop_4/spawn_rules/zombie.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/experimental_y_2026_drop_4/entities/husk.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:behavior.use_kinetic_weapon, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:convert_to_baby_frostbite, minecraft:convert_to_baby_zombie, minecraft:convert_to_frostbite, minecraft:convert_to_zombie, minecraft:look_to_start_transformations, minecraft:not_on_camel_husk, minecraft:on_camel_husk, minecraft:start_frostbite_transformation, minecraft:start_zombie_transformation, minecraft:zombie_husk_adult, minecraft:zombie_husk_baby, minecraft:zombie_husk_jockey, minecraft:zombie_husk_rider
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:as_baby_jockey, minecraft:convert_to_frostbite, minecraft:convert_to_zombie, minecraft:entity_born, minecraft:entity_spawned, minecraft:on_start_riding_camel_husk, minecraft:on_stop_riding_camel_husk, minecraft:spawn_as_rider, minecraft:start_transforming_into_frostbite, minecraft:start_transforming_into_zombie, minecraft:stop_transforming

### behavior_packs/experimental_y_2026_drop_4/entities/frostbite.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:adult_frostbite, minecraft:baby_frostbite, minecraft:baby_frostbite_jockey, minecraft:can_break_doors, minecraft:convert_to_baby_zombie, minecraft:convert_to_zombie, minecraft:look_to_start_transformations, minecraft:melee_mode, minecraft:melee_mode_easy, minecraft:melee_mode_hard, minecraft:melee_mode_normal, minecraft:mode_switcher, minecraft:ranged_equipment, minecraft:ranged_mode, minecraft:ranged_mode_easy, minecraft:ranged_mode_hard, minecraft:ranged_mode_normal, minecraft:start_zombie_transformation
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:as_baby_jockey, minecraft:as_ranged_adult, minecraft:as_ranged_baby, minecraft:as_ranged_baby_jockey, minecraft:convert_to_zombie, minecraft:disable_mode_switcher, minecraft:enable_mode_switcher, minecraft:entity_born, minecraft:entity_spawned, minecraft:start_transforming_into_zombie, minecraft:stop_transforming, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/experimental_y_2026_drop_4/entities/zombie.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:behavior.use_kinetic_weapon, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:can_have_equipment, minecraft:convert_to_baby_drowned, minecraft:convert_to_baby_frostbite, minecraft:convert_to_drowned, minecraft:convert_to_frostbite, minecraft:look_to_start_transformations, minecraft:not_on_zombie_horse, minecraft:on_zombie_horse, minecraft:start_drowned_transformation, minecraft:start_frostbite_transformation, minecraft:zombie_adult, minecraft:zombie_baby, minecraft:zombie_default, minecraft:zombie_jockey, minecraft:zombie_rider
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:as_baby_jockey, minecraft:convert_to_drowned, minecraft:convert_to_frostbite, minecraft:entity_born, minecraft:entity_spawned, minecraft:on_start_riding_zombie_horse, minecraft:on_stop_riding_zombie_horse, minecraft:spawn_as_rider, minecraft:start_transforming_into_drowned, minecraft:start_transforming_into_frostbite, minecraft:stop_transforming

### behavior_packs/experimental_y_2026_drop_4/trading/economy_trades/wandering_trader_trades.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/vanilla_1.20.30/entities/vindicator.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.equip_item, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:default_targeting, minecraft:illager_squad_captain, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:raid_despawn, minecraft:raid_persistence, minecraft:vindicator_aggro, minecraft:vindicator_johnny
- Events: minecraft:become_aggro, minecraft:entity_spawned, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:raid_expired, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:start_johnny, minecraft:stop_aggro, minecraft:stop_celebrating, minecraft:stop_johnny

### behavior_packs/vanilla_1.20.30/entities/zombie_villager.json
- Identifier: minecraft:zombie_villager
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, become_zombie_villager_v2, butcher, can_break_doors, cartographer, cleric, farmer, fisherman, fletcher, from_abandoned_village, jockey, leatherworker, librarian, shepherd, to_villager, toolsmith, weaponsmith
- Events: from_village, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, villager_converted

### behavior_packs/vanilla_1.20.30/entities/evocation_illager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate, minecraft:behavior.equip_item, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_stroll, minecraft:behavior.send_event, minecraft:behavior.summon_entity, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:raid_configuration, minecraft:raid_despawn, minecraft:raid_persistence
- Events: minecraft:raid_expired, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.20.30/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:can_break_doors, minecraft:hunter_mode, minecraft:melee_equipment, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_equipment, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.20.30/entities/husk.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:convert_to_baby_zombie, minecraft:convert_to_zombie, minecraft:look_to_start_zombie_transformation, minecraft:start_zombie_transformation, minecraft:zombie_husk_adult, minecraft:zombie_husk_baby, minecraft:zombie_husk_jockey
- Events: minecraft:convert_to_zombie, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.20.30/entities/zombie_villager_v2.json
- Identifier: minecraft:zombie_villager_v2
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, butcher, can_break_doors, cartographer, cleric, desert_villager, farmer, fisherman, fletcher, from_abandoned_village, jockey, jungle_villager, leatherworker, librarian, mason, nitwit, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, to_villager, toolsmith, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, weaponsmith
- Events: from_village, minecraft:add_biome_and_skin, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_skilled_adult, villager_converted

### behavior_packs/vanilla_1.20.30/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.explore_outskirts, minecraft:behavior.fertilize_farm_block, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:behavior.work_composter, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, make_and_receive_love, mason, minecraft:celebrate, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.20.30/entities/zombie.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:can_have_equipment, minecraft:convert_to_baby_drowned, minecraft:convert_to_drowned, minecraft:look_to_start_drowned_transformation, minecraft:start_drowned_transformation, minecraft:zombie_adult, minecraft:zombie_baby, minecraft:zombie_jockey
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:convert_to_drowned, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.17.10/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:hunter_mode, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.20.20/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:can_break_doors, minecraft:hunter_mode, minecraft:melee_equipment, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_equipment, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.20.20/entities/zombie_villager_v2.json
- Identifier: minecraft:zombie_villager_v2
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, butcher, can_break_doors, cartographer, cleric, desert_villager, farmer, fisherman, fletcher, from_abandoned_village, jockey, jungle_villager, leatherworker, librarian, mason, nitwit, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, to_villager, toolsmith, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, weaponsmith
- Events: from_village, minecraft:add_biome_and_skin, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_skilled_adult, villager_converted

### behavior_packs/vanilla_1.20.20/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.explore_outskirts, minecraft:behavior.fertilize_farm_block, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:behavior.work_composter, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, make_and_receive_love, mason, minecraft:celebrate, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.20.20/entities/trader_llama.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.breed, minecraft:behavior.float, minecraft:behavior.follow_caravan, minecraft:behavior.follow_parent, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.run_around_like_crazy, minecraft:behavior.tempt, minecraft:navigation.walk
- Component groups: minecraft:in_caravan, minecraft:llama_adult, minecraft:llama_angry, minecraft:llama_angry_wolf, minecraft:llama_baby, minecraft:llama_brown, minecraft:llama_chested, minecraft:llama_creamy, minecraft:llama_defend_trader, minecraft:llama_gray, minecraft:llama_persistence, minecraft:llama_tamed, minecraft:llama_unchested, minecraft:llama_wandering_trader, minecraft:llama_white, minecraft:llama_wild, minecraft:strength_1, minecraft:strength_2, minecraft:strength_3, minecraft:strength_4, minecraft:strength_5
- Events: minecraft:add_attributes, minecraft:ageable_grow_up, minecraft:become_angry, minecraft:defend_wandering_trader, minecraft:entity_born, minecraft:entity_spawned, minecraft:from_wandering_trader, minecraft:join_caravan, minecraft:leave_caravan, minecraft:mad_at_wolf, minecraft:on_calm, minecraft:on_chest, minecraft:on_tame, minecraft:remove_persistence, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.20.20/trading/economy_trades/wandering_trader_trades.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### behavior_packs/vanilla_1.18.0/entities/vindicator.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:default_targeting, minecraft:illager_squad_captain, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:raid_despawn, minecraft:raid_persistence, minecraft:vindicator_aggro, minecraft:vindicator_johnny
- Events: minecraft:become_aggro, minecraft:entity_spawned, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:raid_expired, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:start_johnny, minecraft:stop_aggro, minecraft:stop_celebrating, minecraft:stop_johnny

### behavior_packs/vanilla_1.18.0/entities/evocation_illager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:behavior.send_event, minecraft:behavior.summon_entity, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:raid_configuration, minecraft:raid_despawn, minecraft:raid_persistence
- Events: minecraft:raid_expired, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.18.0/entities/llama.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.breed, minecraft:behavior.float, minecraft:behavior.follow_caravan, minecraft:behavior.follow_parent, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.run_around_like_crazy, minecraft:navigation.walk
- Component groups: minecraft:in_caravan, minecraft:llama_adult, minecraft:llama_angry, minecraft:llama_angry_wolf, minecraft:llama_baby, minecraft:llama_brown, minecraft:llama_chested, minecraft:llama_creamy, minecraft:llama_defend_trader, minecraft:llama_gray, minecraft:llama_tamed, minecraft:llama_unchested, minecraft:llama_wandering_trader, minecraft:llama_white, minecraft:llama_wild, minecraft:strength_1, minecraft:strength_2, minecraft:strength_3, minecraft:strength_4, minecraft:strength_5
- Events: minecraft:add_attributes, minecraft:ageable_grow_up, minecraft:become_angry, minecraft:defend_wandering_trader, minecraft:entity_born, minecraft:entity_spawned, minecraft:from_wandering_trader, minecraft:join_caravan, minecraft:leave_caravan, minecraft:mad_at_wolf, minecraft:on_calm, minecraft:on_chest, minecraft:on_tame, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.18.0/entities/ravager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.delayed_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.knockback_roar, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:evoker_rider_for_raid, minecraft:hostile, minecraft:pillager_captain_rider, minecraft:pillager_rider, minecraft:pillager_rider_for_raid, minecraft:raid_configuration, minecraft:raid_persistence, minecraft:vindicator_captain_rider, minecraft:vindicator_rider, roaring, stunned
- Events: minecraft:become_stunned, minecraft:end_roar, minecraft:entity_spawned, minecraft:raid_expired, minecraft:spawn_for_raid, minecraft:spawn_for_raid_with_evoker_rider, minecraft:spawn_for_raid_with_pillager_rider, minecraft:spawn_with_pillager_captain_rider, minecraft:spawn_with_pillager_rider, minecraft:spawn_with_vindicator_captain_rider, minecraft:spawn_with_vindicator_rider, minecraft:start_celebrating, minecraft:start_roar, minecraft:stop_celebrating

### behavior_packs/vanilla_1.18.0/entities/pillager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.charge_held_item, minecraft:behavior.equip_item, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hold_ground, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:illager_squad_captain, minecraft:melee_attack, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:raid_persistence, minecraft:ranged_attack
- Events: minecraft:calm, minecraft:entity_spawned, minecraft:melee_mode, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:raid_expired, minecraft:ranged_mode, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.16.100/entities/vindicator.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:default_targeting, minecraft:illager_squad_captain, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:vindicator_aggro, minecraft:vindicator_johnny
- Events: minecraft:become_aggro, minecraft:entity_spawned, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:start_johnny, minecraft:stop_aggro, minecraft:stop_celebrating, minecraft:stop_johnny

### behavior_packs/vanilla_1.16.100/entities/zombie_villager.json
- Identifier: minecraft:zombie_villager
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, become_zombie_villager_v2, butcher, cartographer, cleric, farmer, fisherman, fletcher, from_abandoned_village, jockey, leatherworker, librarian, shepherd, to_villager, toolsmith, weaponsmith
- Events: from_village, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, villager_converted

### behavior_packs/vanilla_1.16.100/entities/evocation_illager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:behavior.send_event, minecraft:behavior.summon_entity, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:raid_configuration
- Events: minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.16.100/entities/llama.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.breed, minecraft:behavior.float, minecraft:behavior.follow_caravan, minecraft:behavior.follow_parent, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.run_around_like_crazy, minecraft:navigation.walk
- Component groups: minecraft:in_caravan, minecraft:llama_adult, minecraft:llama_angry, minecraft:llama_angry_wolf, minecraft:llama_baby, minecraft:llama_brown, minecraft:llama_chested, minecraft:llama_creamy, minecraft:llama_defend_trader, minecraft:llama_gray, minecraft:llama_tamed, minecraft:llama_unchested, minecraft:llama_wandering_trader, minecraft:llama_white, minecraft:llama_wild, minecraft:strength_1, minecraft:strength_2, minecraft:strength_3, minecraft:strength_4, minecraft:strength_5
- Events: minecraft:ageable_grow_up, minecraft:become_angry, minecraft:defend_wandering_trader, minecraft:entity_born, minecraft:entity_spawned, minecraft:from_wandering_trader, minecraft:join_caravan, minecraft:leave_caravan, minecraft:mad_at_wolf, minecraft:on_calm, minecraft:on_chest, minecraft:on_tame

### behavior_packs/vanilla_1.16.100/entities/wandering_trader.json
- Identifier: minecraft:wandering_trader
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.drink_potion, minecraft:behavior.float, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.open_door, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.restrict_open_door, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:economy_trade_table, minecraft:navigation.walk
- Component groups: despawning, managed, minecraft:scared
- Events: minecraft:become_calm, minecraft:become_scared, minecraft:scheduled, minecraft:start_despawn

### behavior_packs/vanilla_1.16.100/entities/drowned.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.generic
- Component groups: minecraft:adult_drowned, minecraft:baby_drowned, minecraft:hunter_mode, minecraft:melee_mode, minecraft:mode_switcher, minecraft:ranged_mode, minecraft:wander_mode
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:entity_spawned, minecraft:has_target, minecraft:lost_target, minecraft:switch_to_melee, minecraft:switch_to_ranged

### behavior_packs/vanilla_1.16.100/entities/husk.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:convert_to_baby_zombie, minecraft:convert_to_zombie, minecraft:look_to_start_zombie_transformation, minecraft:start_zombie_transformation, minecraft:zombie_husk_adult, minecraft:zombie_husk_baby, minecraft:zombie_husk_jockey
- Events: minecraft:convert_to_zombie, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.16.100/entities/ravager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.delayed_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.knockback_roar, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:evoker_rider_for_raid, minecraft:hostile, minecraft:pillager_captain_rider, minecraft:pillager_rider, minecraft:pillager_rider_for_raid, minecraft:raid_configuration, minecraft:vindicator_captain_rider, minecraft:vindicator_rider, roaring, stunned
- Events: minecraft:become_stunned, minecraft:end_roar, minecraft:entity_spawned, minecraft:spawn_for_raid, minecraft:spawn_for_raid_with_evoker_rider, minecraft:spawn_for_raid_with_pillager_rider, minecraft:spawn_with_pillager_captain_rider, minecraft:spawn_with_pillager_rider, minecraft:spawn_with_vindicator_captain_rider, minecraft:spawn_with_vindicator_rider, minecraft:start_celebrating, minecraft:start_roar, minecraft:stop_celebrating

### behavior_packs/vanilla_1.16.100/entities/zombie_villager_v2.json
- Identifier: minecraft:zombie_villager_v2
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.flee_sun, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: adult, armorer, baby, butcher, cartographer, cleric, desert_villager, farmer, fisherman, fletcher, from_abandoned_village, jockey, jungle_villager, leatherworker, librarian, mason, nitwit, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, to_villager, toolsmith, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, weaponsmith
- Events: from_village, minecraft:add_biome_and_skin, minecraft:become_cleric, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_skilled_adult, villager_converted

### behavior_packs/vanilla_1.16.100/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.explore_outskirts, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, mason, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian

### behavior_packs/vanilla_1.16.100/entities/boat.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: minecraft:above_bubble_column_down, minecraft:above_bubble_column_up, minecraft:can_ride, minecraft:floating
- Events: minecraft:entered_bubble_column_down, minecraft:entered_bubble_column_up, minecraft:entity_spawned, minecraft:exited_bubble_column, minecraft:sink

### behavior_packs/vanilla_1.16.100/entities/zombie.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_have_equipment, minecraft:convert_to_baby_drowned, minecraft:convert_to_drowned, minecraft:look_to_start_drowned_transformation, minecraft:start_drowned_transformation, minecraft:zombie_adult, minecraft:zombie_baby, minecraft:zombie_jockey
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:convert_to_drowned, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.16.100/entities/vex.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.charge_attack, minecraft:behavior.float, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_entity, minecraft:behavior.look_at_player, minecraft:behavior.nearest_attackable_target, minecraft:navigation.walk
- Component groups: none

### behavior_packs/vanilla_1.16.100/entities/villager.json
- Identifier: minecraft:villager
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.move_indoors, minecraft:behavior.open_door, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.restrict_open_door, minecraft:behavior.share_items, minecraft:behavior.take_flower, minecraft:behavior.trade_with_player, minecraft:navigation.walk, minecraft:trade_table
- Component groups: adult, armorer, baby, become_villager_v2, become_witch, become_zombie, behavior_non_peasant, behavior_peasant, butcher, cartographer, cleric, farmer, fisherman, fletcher, leatherworker, librarian, shepherd, toolsmith, weaponsmith
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_cleric, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_librarian

### behavior_packs/vanilla_1.16.100/entities/pillager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.charge_held_item, minecraft:behavior.equip_item, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hold_ground, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:illager_squad_captain, minecraft:melee_attack, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:ranged_attack
- Events: minecraft:calm, minecraft:entity_spawned, minecraft:melee_mode, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:ranged_mode, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.21.0/entities/vindicator.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.equip_item, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_stroll, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:default_targeting, minecraft:illager_squad_captain, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:raid_despawn, minecraft:raid_persistence, minecraft:vindicator_aggro, minecraft:vindicator_johnny
- Events: minecraft:become_aggro, minecraft:entity_spawned, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:raid_expired, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:start_johnny, minecraft:stop_aggro, minecraft:stop_celebrating, minecraft:stop_johnny

### behavior_packs/vanilla_1.21.0/entities/wandering_trader.json
- Identifier: minecraft:wandering_trader
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.drink_milk, minecraft:behavior.drink_potion, minecraft:behavior.float, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.move_towards_home_restriction, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:economy_trade_table, minecraft:navigation.walk
- Component groups: despawning, managed, minecraft:scared
- Events: minecraft:become_calm, minecraft:become_scared, minecraft:scheduled, minecraft:start_despawn

### behavior_packs/vanilla_1.21.0/entities/husk.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:convert_to_baby_zombie, minecraft:convert_to_zombie, minecraft:look_to_start_zombie_transformation, minecraft:start_zombie_transformation, minecraft:zombie_husk_adult, minecraft:zombie_husk_baby, minecraft:zombie_husk_jockey
- Events: minecraft:convert_to_zombie, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.21.0/entities/villager_v2.json
- Identifier: minecraft:villager_v2
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.explore_outskirts, minecraft:behavior.fertilize_farm_block, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.hide, minecraft:behavior.inspect_bookshelf, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.mingle, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.move_towards_dwelling_restriction, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.share_items, minecraft:behavior.sleep, minecraft:behavior.take_flower, minecraft:behavior.trade_interest, minecraft:behavior.trade_with_player, minecraft:behavior.work, minecraft:behavior.work_composter, minecraft:economy_trade_table, minecraft:navigation.walk, minecraft:trade_resupply
- Component groups: adult, armorer, baby, basic_schedule, become_witch, become_zombie, bed_schedule_villager, behavior_non_peasant, behavior_peasant, butcher, cartographer, child_schedule, cleric, desert_villager, farmer, farmer_schedule, fisher_schedule, fisherman, fletcher, gather_schedule_villager, home_schedule_villager, job_specific_goals, jobless_schedule, jungle_villager, leatherworker, librarian, librarian_schedule, make_and_receive_love, mason, minecraft:celebrate, nitwit, play_schedule_villager, savanna_villager, shepherd, snow_villager, swamp_villager, taiga_villager, toolsmith, trade_components, trade_resupply_component_group, unskilled, villager_skin_0, villager_skin_1, villager_skin_2, villager_skin_3, villager_skin_4, villager_skin_5, wander_schedule_villager, weaponsmith, work_schedule, work_schedule_farmer, work_schedule_fisher, work_schedule_librarian, work_schedule_villager
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_armorer, minecraft:become_butcher, minecraft:become_cartographer, minecraft:become_cleric, minecraft:become_farmer, minecraft:become_fisherman, minecraft:become_fletcher, minecraft:become_leatherworker, minecraft:become_librarian, minecraft:become_mason, minecraft:become_sheperd, minecraft:become_toolsmith, minecraft:become_unskilled, minecraft:become_weaponsmith, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:resupply_trades, minecraft:schedule_bed_villager, minecraft:schedule_gather_villager, minecraft:schedule_home_villager, minecraft:schedule_play_villager, minecraft:schedule_wander_villager, minecraft:schedule_work_farmer, minecraft:schedule_work_fisher, minecraft:schedule_work_librarian, minecraft:schedule_work_pro_villager, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_from_village, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.21.0/entities/zombie.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.equip_item, minecraft:behavior.find_mount, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.stomp_turtle_egg, minecraft:navigation.walk
- Component groups: minecraft:can_break_doors, minecraft:can_have_equipment, minecraft:convert_to_baby_drowned, minecraft:convert_to_drowned, minecraft:look_to_start_drowned_transformation, minecraft:start_drowned_transformation, minecraft:zombie_adult, minecraft:zombie_baby, minecraft:zombie_jockey
- Events: minecraft:as_adult, minecraft:as_baby, minecraft:convert_to_drowned, minecraft:entity_spawned, minecraft:start_transforming, minecraft:stop_transforming

### behavior_packs/vanilla_1.21.0/entities/villager.json
- Identifier: minecraft:villager
- AI/trade component keys: minecraft:behavior.avoid_mob_type, minecraft:behavior.celebrate_survive, minecraft:behavior.float, minecraft:behavior.harvest_farm_block, minecraft:behavior.look_at_player, minecraft:behavior.look_at_trading_player, minecraft:behavior.make_love, minecraft:behavior.move_indoors, minecraft:behavior.move_outdoors, minecraft:behavior.open_door, minecraft:behavior.panic, minecraft:behavior.pickup_items, minecraft:behavior.play, minecraft:behavior.random_stroll, minecraft:behavior.receive_love, minecraft:behavior.restrict_open_door, minecraft:behavior.share_items, minecraft:behavior.take_flower, minecraft:behavior.trade_with_player, minecraft:navigation.walk, minecraft:trade_table
- Component groups: adult, armorer, baby, become_villager_v2, become_witch, become_zombie, behavior_non_peasant, behavior_peasant, butcher, cartographer, cleric, farmer, fisherman, fletcher, leatherworker, librarian, minecraft:celebrate, shepherd, toolsmith, weaponsmith
- Events: become_witch, become_zombie, minecraft:ageable_grow_up, minecraft:become_cleric, minecraft:entity_born, minecraft:entity_spawned, minecraft:entity_transformed, minecraft:spawn_armorer, minecraft:spawn_butcher, minecraft:spawn_cleric, minecraft:spawn_farmer, minecraft:spawn_librarian, minecraft:start_celebrating, minecraft:stop_celebrating

### behavior_packs/vanilla_1.21.0/entities/trader_llama.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.breed, minecraft:behavior.float, minecraft:behavior.follow_caravan, minecraft:behavior.follow_parent, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.mount_pathing, minecraft:behavior.nearest_attackable_target, minecraft:behavior.panic, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:behavior.run_around_like_crazy, minecraft:behavior.tempt, minecraft:navigation.walk
- Component groups: minecraft:in_caravan, minecraft:llama_adult, minecraft:llama_angry, minecraft:llama_angry_wolf, minecraft:llama_baby, minecraft:llama_brown, minecraft:llama_chested, minecraft:llama_creamy, minecraft:llama_defend_trader, minecraft:llama_gray, minecraft:llama_persistence, minecraft:llama_tamed, minecraft:llama_unchested, minecraft:llama_wandering_trader, minecraft:llama_white, minecraft:llama_wild, minecraft:strength_1, minecraft:strength_2, minecraft:strength_3, minecraft:strength_4, minecraft:strength_5
- Events: minecraft:add_attributes, minecraft:ageable_grow_up, minecraft:become_angry, minecraft:defend_wandering_trader, minecraft:entity_born, minecraft:entity_spawned, minecraft:from_wandering_trader, minecraft:join_caravan, minecraft:leave_caravan, minecraft:mad_at_wolf, minecraft:on_calm, minecraft:on_chest, minecraft:on_tame, minecraft:remove_persistence, minecraft:spawn_adult, minecraft:spawn_baby

### behavior_packs/vanilla_1.21.0/entities/pillager.json
- Identifier: not found
- AI/trade component keys: minecraft:behavior.celebrate, minecraft:behavior.charge_held_item, minecraft:behavior.equip_item, minecraft:behavior.float, minecraft:behavior.follow_target_captain, minecraft:behavior.hold_ground, minecraft:behavior.hurt_by_target, minecraft:behavior.look_at_player, minecraft:behavior.melee_box_attack, minecraft:behavior.move_to_random_block, minecraft:behavior.move_to_village, minecraft:behavior.nearest_attackable_target, minecraft:behavior.pickup_items, minecraft:behavior.random_look_around, minecraft:behavior.random_stroll, minecraft:behavior.ranged_attack, minecraft:navigation.walk
- Component groups: minecraft:celebrate, minecraft:illager_squad_captain, minecraft:melee_attack, minecraft:patrol_captain, minecraft:patrol_follower, minecraft:raid_configuration, minecraft:raid_persistence, minecraft:ranged_attack
- Events: minecraft:calm, minecraft:entity_spawned, minecraft:melee_mode, minecraft:promote_to_illager_captain, minecraft:promote_to_patrol_captain, minecraft:raid_expired, minecraft:ranged_mode, minecraft:spawn_as_illager_captain, minecraft:spawn_as_patrol_follower, minecraft:spawn_for_raid, minecraft:start_celebrating, minecraft:stop_celebrating

### experimental_villager_trade/loot_tables/chests/ancient_city.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### experimental_villager_trade/loot_tables/chests/pillager_outpost.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### experimental_villager_trade/loot_tables/chests/abandoned_mineshaft.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### experimental_villager_trade/loot_tables/chests/jungle_temple.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

### experimental_villager_trade/loot_tables/chests/desert_pyramid.json
- Identifier: not found
- AI/trade component keys: none detected
- Component groups: none
- Events: none

## Trading definition structure
- behavior_packs/vanilla_1.18.10/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.18.10/entities/villager.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.18.10/trading/economy_trades/cartographer_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.18.10/trading/economy_trades/librarian_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.18.10/trading/economy_trades/wandering_trader_trades.json — top-level keys: tiers; tiers: 1; direct trade groups/offers: 0
- behavior_packs/vanilla_1.21.10/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.19.10/entities/wandering_trader.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.19.10/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.26.30/trading/economy_trades/wandering_trader_trades.json — top-level keys: tiers; tiers: 1; direct trade groups/offers: 0
- behavior_packs/vanilla_1.19.20/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.26.20/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/experimental_villager_trade/trading/economy_trades/armorer_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/experimental_villager_trade/trading/economy_trades/librarian_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.21.40/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.21.40/trading/economy_trades/shepherd_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.26.10/trading/economy_trades/librarian_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.26.10/trading/economy_trades/wandering_trader_trades.json — top-level keys: tiers; tiers: 1; direct trade groups/offers: 0
- behavior_packs/vanilla_1.18.30/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.18.30/trading/economy_trades/cartographer_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.26.50/trading/economy_trades/wandering_trader_trades.json — top-level keys: tiers; tiers: 1; direct trade groups/offers: 0
- behavior_packs/vanilla_1.16/entities/wandering_trader.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.16/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.16/entities/villager.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.16/loot_tables/entities/piglin_gear_ranged.json — top-level keys: pools; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.16/loot_tables/entities/piglin_gear_melee.json — top-level keys: pools; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.16/trading/economy_trades/fletcher_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.16/trading/economy_trades/shepherd_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.16/trading/economy_trades/armorer_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.16/trading/economy_trades/cartographer_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.16/trading/economy_trades/tool_smith_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.16/trading/economy_trades/librarian_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.16/trading/economy_trades/farmer_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.16/trading/economy_trades/weapon_smith_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.16/trading/economy_trades/wandering_trader_trades.json — top-level keys: tiers; tiers: 1; direct trade groups/offers: 0
- behavior_packs/vanilla_1.16/trading/economy_trades/leather_worker_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.16/trading/economy_trades/fisherman_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.26.0/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.26.0/loot_tables/entities/zombie_rider_equipment.json — top-level keys: pools; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.20.10/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.20.40/trading/economy_trades/cartographer_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.20.40/trading/economy_trades/fisherman_trades.json — top-level keys: format_version, tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.21.30/trading/economy_trades/fletcher_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.19.50/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.19.50/entities/villager.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla/entities/wandering_trader.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla/entities/villager.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla/trading/armorer_trades.json — top-level keys: tiers; tiers: 4; direct trade groups/offers: 0
- behavior_packs/vanilla/trading/cartographer_trades.json — top-level keys: tiers; tiers: 4; direct trade groups/offers: 0
- behavior_packs/vanilla/trading/tool_smith_trades.json — top-level keys: tiers; tiers: 3; direct trade groups/offers: 0
- behavior_packs/vanilla/trading/librarian_trades.json — top-level keys: tiers; tiers: 6; direct trade groups/offers: 0
- behavior_packs/vanilla/trading/weapon_smith_trades.json — top-level keys: tiers; tiers: 3; direct trade groups/offers: 0
- behavior_packs/vanilla/trading/leather_worker_trades.json — top-level keys: tiers; tiers: 3; direct trade groups/offers: 0
- behavior_packs/vanilla/trading/fisherman_trades.json — top-level keys: tiers; tiers: 2; direct trade groups/offers: 0
- behavior_packs/vanilla/loot_tables/entities/skeleton_gear.json — top-level keys: pools; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla/loot_tables/entities/zombie_equipment.json — top-level keys: pools; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla/trading/economy_trades/fletcher_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla/trading/economy_trades/armorer_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla/trading/economy_trades/cartographer_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla/trading/economy_trades/tool_smith_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla/trading/economy_trades/librarian_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla/trading/economy_trades/weapon_smith_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla/trading/economy_trades/wandering_trader_trades.json — top-level keys: tiers; tiers: 1; direct trade groups/offers: 0
- behavior_packs/vanilla/trading/economy_trades/leather_worker_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla/trading/economy_trades/fisherman_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.15/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.17.0/entities/wandering_trader.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.17.0/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.17.0/entities/villager.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.17.0/trading/economy_trades/wandering_trader_trades.json — top-level keys: tiers; tiers: 1; direct trade groups/offers: 0
- behavior_packs/vanilla_1.19.40/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.21.110/loot_tables/entities/skeleton_gear.json — top-level keys: pools; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.21.110/loot_tables/entities/zombie_equipment.json — top-level keys: pools; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.18.20/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.18.20/entities/villager.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.18.20/trading/economy_trades/armorer_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.18.20/trading/economy_trades/weapon_smith_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.18.20/trading/economy_trades/fisherman_trades.json — top-level keys: format_version, tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.19.60/entities/wandering_trader.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.19.60/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.19.60/entities/villager.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.19.60/trading/economy_trades/wandering_trader_trades.json — top-level keys: tiers; tiers: 1; direct trade groups/offers: 0
- behavior_packs/vanilla_1.21.20/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.21.20/trading/economy_trades/wandering_trader_trades.json — top-level keys: tiers; tiers: 1; direct trade groups/offers: 0
- behavior_packs/vanilla_1.20.80/entities/wandering_trader.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.20.80/trading/economy_trades/wandering_trader_trades.json — top-level keys: tiers; tiers: 1; direct trade groups/offers: 0
- behavior_packs/vanilla_1.19.0/entities/wandering_trader.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.19.0/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.19.0/trading/economy_trades/wandering_trader_trades.json — top-level keys: tiers; tiers: 1; direct trade groups/offers: 0
- behavior_packs/vanilla_1.21.70/trading/economy_trades/cartographer_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- behavior_packs/vanilla_1.21.70/trading/economy_trades/wandering_trader_trades.json — top-level keys: tiers; tiers: 1; direct trade groups/offers: 0
- behavior_packs/vanilla_1.21.130/loot_tables/entities/zombie_rider_equipment.json — top-level keys: pools; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.21.130/loot_tables/entities/piglin_gear_melee.json — top-level keys: pools; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.21.130/loot_tables/entities/zombie_equipment.json — top-level keys: pools; tiers: 0; direct trade groups/offers: 0
- behavior_packs/experimental_y_2026_drop_4/trading/economy_trades/wandering_trader_trades.json — top-level keys: tiers; tiers: 1; direct trade groups/offers: 0
- behavior_packs/vanilla_1.20.30/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.20.20/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.20.20/trading/economy_trades/wandering_trader_trades.json — top-level keys: tiers; tiers: 1; direct trade groups/offers: 0
- behavior_packs/vanilla_1.16.100/entities/wandering_trader.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.16.100/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.16.100/entities/villager.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.21.0/entities/wandering_trader.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.21.0/entities/villager_v2.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.21.0/entities/villager.json — top-level keys: format_version, minecraft:entity; tiers: 0; direct trade groups/offers: 0
- behavior_packs/vanilla_1.21.0/trading/economy_trades/cartographer_trades.json — top-level keys: tiers; tiers: 5; direct trade groups/offers: 0
- vanilla_1.16/loot_tables/entities/piglin_gear_ranged.json — top-level keys: pools; tiers: 0; direct trade groups/offers: 0
- vanilla_1.16/loot_tables/entities/piglin_gear_melee.json — top-level keys: pools; tiers: 0; direct trade groups/offers: 0
- vanilla_1.26.0/loot_tables/entities/zombie_rider_equipment.json — top-level keys: pools; tiers: 0; direct trade groups/offers: 0
- vanilla/loot_tables/entities/skeleton_gear.json — top-level keys: pools; tiers: 0; direct trade groups/offers: 0
- vanilla/loot_tables/entities/zombie_equipment.json — top-level keys: pools; tiers: 0; direct trade groups/offers: 0
- vanilla_1.21.110/loot_tables/entities/skeleton_gear.json — top-level keys: pools; tiers: 0; direct trade groups/offers: 0
- vanilla_1.21.110/loot_tables/entities/zombie_equipment.json — top-level keys: pools; tiers: 0; direct trade groups/offers: 0
- vanilla_1.21.130/loot_tables/entities/zombie_rider_equipment.json — top-level keys: pools; tiers: 0; direct trade groups/offers: 0
- vanilla_1.21.130/loot_tables/entities/piglin_gear_melee.json — top-level keys: pools; tiers: 0; direct trade groups/offers: 0
- vanilla_1.21.130/loot_tables/entities/zombie_equipment.json — top-level keys: pools; tiers: 0; direct trade groups/offers: 0

## Spawn and POI coverage
- Spawn rules: vanilla_1.19.60/tropicalfish.json
- Spawn rules: behavior_packs/vanilla_1.21.10/spawn_rules/drowned.json
- Spawn rules: behavior_packs/vanilla_1.26.30/spawn_rules/sulfur_cube.json
- Spawn rules: behavior_packs/vanilla_1.26.30/spawn_rules/creeper.json
- Spawn rules: behavior_packs/vanilla_1.26.30/spawn_rules/cave_spider.json
- Spawn rules: behavior_packs/vanilla_1.26.30/spawn_rules/witch.json
- Spawn rules: behavior_packs/vanilla_1.26.30/spawn_rules/spider.json
- Spawn rules: behavior_packs/vanilla_1.26.30/spawn_rules/zombie.json
- Spawn rules: behavior_packs/vanilla_1.26.30/spawn_rules/skeleton.json
- Spawn rules: behavior_packs/vanilla_1.14/spawn_rules/bee.json
- Spawn rules: behavior_packs/vanilla_1.14/spawn_rules/pillager_patrol.json
- Spawn rules: behavior_packs/vanilla_1.21.40/spawn_rules/pig.json
- Spawn rules: behavior_packs/vanilla_1.21.40/spawn_rules/sheep.json
- Spawn rules: behavior_packs/vanilla_1.21.40/spawn_rules/horse.json
- Spawn rules: behavior_packs/vanilla_1.21.40/spawn_rules/panda.json
- Spawn rules: behavior_packs/vanilla_1.21.40/spawn_rules/llama.json
- Spawn rules: behavior_packs/vanilla_1.21.40/spawn_rules/chicken.json
- Spawn rules: behavior_packs/vanilla_1.21.40/spawn_rules/cow.json
- Spawn rules: behavior_packs/vanilla_1.21.40/spawn_rules/ocelot.json
- Spawn rules: behavior_packs/vanilla_1.21.40/spawn_rules/rabbit.json
- Spawn rules: behavior_packs/vanilla_1.21.40/spawn_rules/donkey.json
- Spawn rules: behavior_packs/vanilla_1.21.40/spawn_rules/parrot.json
- Spawn rules: behavior_packs/vanilla_1.21.40/spawn_rules/goat.json
- Spawn rules: behavior_packs/vanilla_1.21.40/spawn_rules/bat.json
- Spawn rules: behavior_packs/vanilla_1.20.60/spawn_rules/wolf.json
- Spawn rules: behavior_packs/vanilla_1.20.0/spawn_rules/pig.json
- Spawn rules: behavior_packs/vanilla_1.20.0/spawn_rules/sheep.json
- Spawn rules: behavior_packs/vanilla_1.20.0/spawn_rules/rabbit.json
- Spawn rules: behavior_packs/vanilla_1.26.50/spawn_rules/wolf.json
- Spawn rules: behavior_packs/vanilla_1.26.50/spawn_rules/fox.json
- Spawn rules: behavior_packs/vanilla_1.26.50/spawn_rules/rabbit.json
- Spawn rules: behavior_packs/vanilla_1.26.50/spawn_rules/bat.json
- Spawn rules: behavior_packs/vanilla_1.16/spawn_rules/ghast.json
- Spawn rules: behavior_packs/vanilla_1.16/spawn_rules/strider.json
- Spawn rules: behavior_packs/vanilla_1.16/spawn_rules/zombie_pigman.json
- Spawn rules: behavior_packs/vanilla_1.16/spawn_rules/piglin.json
- Spawn rules: behavior_packs/vanilla_1.16/spawn_rules/hoglin.json
- Spawn rules: behavior_packs/vanilla_1.16/spawn_rules/magma_cube.json
- Spawn rules: behavior_packs/vanilla_1.16/spawn_rules/enderman.json
- Spawn rules: behavior_packs/vanilla_1.16/spawn_rules/skeleton.json
- Spawn rules: behavior_packs/vanilla_1.26.0/spawn_rules/camel_husk.json
- Spawn rules: behavior_packs/vanilla_1.26.0/spawn_rules/zombie_horse.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/phantom.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/pig.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/sheep.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/dolphin.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/ghast.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/wolf.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/creeper.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/cod.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/stray.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/horse.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/zombie_pigman.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/pufferfish.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/panda.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/llama.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/chicken.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/squid.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/witch.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/cow.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/ocelot.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/fox.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/mooshroom.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/slime.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/drowned.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/salmon.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/rabbit.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/pillager_patrol.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/tropicalfish.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/donkey.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/cat.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/husk.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/guardian.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/parrot.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/spider.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/zombie.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/turtle.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/blaze.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/magma_cube.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/wither_skeleton.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/pillager.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/polar_bear.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/bat.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/enderman.json
- Spawn rules: behavior_packs/vanilla/spawn_rules/skeleton.json
- Spawn rules: behavior_packs/vanilla_1.15/spawn_rules/wolf.json
- Spawn rules: behavior_packs/vanilla_1.15/spawn_rules/horse.json
- Spawn rules: behavior_packs/vanilla_1.15/spawn_rules/panda.json
- Spawn rules: behavior_packs/vanilla_1.15/spawn_rules/llama.json
- Spawn rules: behavior_packs/vanilla_1.15/spawn_rules/squid.json
- Spawn rules: behavior_packs/vanilla_1.15/spawn_rules/rabbit.json
- Spawn rules: behavior_packs/vanilla_1.15/spawn_rules/pillager_patrol.json
- Spawn rules: behavior_packs/vanilla_1.15/spawn_rules/zombie.json
- Spawn rules: behavior_packs/vanilla_1.15/spawn_rules/turtle.json
- Spawn rules: behavior_packs/vanilla_1.15/spawn_rules/polar_bear.json
- Spawn rules: behavior_packs/vanilla_1.21.60/spawn_rules/skeleton.json
- Spawn rules: behavior_packs/vanilla_1.17.0/spawn_rules/glow_squid.json
- Spawn rules: behavior_packs/vanilla_1.17.0/spawn_rules/goat.json
- Spawn rules: behavior_packs/vanilla_1.17.0/spawn_rules/axolotl.json
- Spawn rules: behavior_packs/vanilla_1.17.0/spawn_rules/bat.json
- Spawn rules: behavior_packs/vanilla_1.19.70/spawn_rules/zombie_pigman.json
- Spawn rules: behavior_packs/vanilla_1.19.70/spawn_rules/tropicalfish.json
- Spawn rules: behavior_packs/vanilla_1.18.20/spawn_rules/dolphin.json
- Spawn rules: behavior_packs/vanilla_1.18.20/spawn_rules/cod.json
- Spawn rules: behavior_packs/vanilla_1.18.20/spawn_rules/pufferfish.json
- Spawn rules: behavior_packs/vanilla_1.18.20/spawn_rules/salmon.json
- Spawn rules: behavior_packs/vanilla_1.18.20/spawn_rules/tropicalfish.json
- Spawn rules: behavior_packs/vanilla_1.21.20/spawn_rules/wolf.json
- Spawn rules: behavior_packs/vanilla_1.21.20/spawn_rules/armadillo.json
- Spawn rules: behavior_packs/vanilla_1.17.20/spawn_rules/axolotl.json
- Spawn rules: behavior_packs/vanilla_1.20.80/spawn_rules/wolf.json
- Spawn rules: behavior_packs/vanilla_1.20.80/spawn_rules/fox.json
- Spawn rules: behavior_packs/vanilla_1.20.80/spawn_rules/rabbit.json
- Spawn rules: behavior_packs/vanilla_1.20.80/spawn_rules/armadillo.json
- Spawn rules: behavior_packs/vanilla_1.19.0/spawn_rules/frog.json
- Spawn rules: behavior_packs/vanilla_1.19.0/spawn_rules/slime.json
- Spawn rules: behavior_packs/vanilla_1.19.0/spawn_rules/tropicalfish.json
- Spawn rules: behavior_packs/vanilla_1.21.70/spawn_rules/camel.json
- Spawn rules: behavior_packs/vanilla_1.21.70/spawn_rules/rabbit.json
- Spawn rules: behavior_packs/vanilla_1.21.70/spawn_rules/donkey.json
- Spawn rules: behavior_packs/vanilla_1.21.130/spawn_rules/dolphin.json
- Spawn rules: behavior_packs/vanilla_1.21.130/spawn_rules/camel_husk.json
- Spawn rules: behavior_packs/vanilla_1.21.130/spawn_rules/nautilus.json
- Spawn rules: behavior_packs/vanilla_1.21.130/spawn_rules/pufferfish.json
- Spawn rules: behavior_packs/vanilla_1.21.130/spawn_rules/drowned.json
- Spawn rules: behavior_packs/vanilla_1.21.130/spawn_rules/zombie_horse.json
- Spawn rules: behavior_packs/vanilla_1.21.130/spawn_rules/parched.json
- Spawn rules: behavior_packs/vanilla_1.21.130/spawn_rules/skeleton.json
- Spawn rules: behavior_packs/experimental_y_2026_drop_4/spawn_rules/stray.json
- Spawn rules: behavior_packs/experimental_y_2026_drop_4/spawn_rules/frostbite.json
- Spawn rules: behavior_packs/experimental_y_2026_drop_4/spawn_rules/spider.json
- Spawn rules: behavior_packs/experimental_y_2026_drop_4/spawn_rules/zombie.json
- Spawn rules: behavior_packs/experimental_y_2026_drop_4/spawn_rules/skeleton.json
- Spawn rules: behavior_packs/vanilla_1.17.10/spawn_rules/axolotl.json
- Spawn rules: behavior_packs/vanilla_1.18.0/spawn_rules/sheep.json
- Spawn rules: behavior_packs/vanilla_1.18.0/spawn_rules/dolphin.json
- Spawn rules: behavior_packs/vanilla_1.18.0/spawn_rules/wolf.json
- Spawn rules: behavior_packs/vanilla_1.18.0/spawn_rules/cod.json
- Spawn rules: behavior_packs/vanilla_1.18.0/spawn_rules/pufferfish.json
- Spawn rules: behavior_packs/vanilla_1.18.0/spawn_rules/fox.json
- Spawn rules: behavior_packs/vanilla_1.18.0/spawn_rules/drowned.json
- Spawn rules: behavior_packs/vanilla_1.18.0/spawn_rules/salmon.json
- Spawn rules: behavior_packs/vanilla_1.18.0/spawn_rules/rabbit.json
- Spawn rules: behavior_packs/vanilla_1.18.0/spawn_rules/pillager_patrol.json
- Spawn rules: behavior_packs/vanilla_1.18.0/spawn_rules/tropicalfish.json
- Spawn rules: behavior_packs/vanilla_1.18.0/spawn_rules/donkey.json
- Spawn rules: behavior_packs/vanilla_1.18.0/spawn_rules/glow_squid.json
- Spawn rules: behavior_packs/vanilla_1.18.0/spawn_rules/goat.json
- Spawn rules: behavior_packs/vanilla_1.18.0/spawn_rules/axolotl.json
- Spawn rules: behavior_packs/vanilla_1.16.100/spawn_rules/piglin.json

## Interpretation limits
- These files describe data-driven definitions and parameters; they do not reveal native C++ execution order by themselves.
- Missing entries can be in another version layer, an MCB file that did not decode, or a non-JSON binary asset.
- The report summarizes trade structure without enumerating item identifiers.

## Exact-version schema/runtime result
No schema/runtime status file.

Schema files copied from BDS docs/json_schemas are in schema-root/metadata/json_schemas.
