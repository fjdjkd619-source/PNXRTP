#!/usr/bin/env python3
"""Verify the applied PNX villager, natural-spawn and AI-diagnostic fixes."""
from __future__ import annotations

import argparse
from pathlib import Path


def require(source: str, needle: str, label: str) -> None:
    if needle not in source:
        raise SystemExit(f"FAIL: {label}: missing {needle!r}")


def forbid(source: str, needle: str, label: str) -> None:
    if needle in source:
        raise SystemExit(f"FAIL: {label}: stale implementation {needle!r}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pnx-root", required=True, type=Path)
    root = parser.parse_args().pnx_root.resolve()

    villager = (root / "src/main/java/org/powernukkitx/entity/passive/EntityVillagerV2.java").read_text(encoding="utf-8")
    builder = (root / "src/main/java/org/powernukkitx/utils/TradeRecipeBuildUtils.java").read_text(encoding="utf-8")
    level = (root / "src/main/java/org/powernukkitx/level/Level.java").read_text(encoding="utf-8")
    chunk = (root / "src/main/java/org/powernukkitx/level/format/Chunk.java").read_text(encoding="utf-8")
    behavior_group = (root / "src/main/java/org/powernukkitx/entity/ai/behaviorgroup/BehaviorGroup.java").read_text(encoding="utf-8")
    route_task = (root / "src/main/java/org/powernukkitx/entity/ai/route/RouteFindingManager.java").read_text(encoding="utf-8")
    move_target = (root / "src/main/java/org/powernukkitx/entity/ai/executor/MoveToTargetExecutor.java").read_text(encoding="utf-8")

    # Villager lifecycle: profession is restored before the default trade state is derived.
    profession_load = villager.index('setProfession(nbtMap.getInt("profession"), false);')
    trade_default = villager.index('this.setCanTrade(!(profession == 0 || profession == 14));')
    if profession_load >= trade_default:
        raise SystemExit("FAIL: villager profession must be restored before default canTrade")
    require(villager, "applyProfession();", "persisted villager recipe reconstruction")
    require(villager, "this.getTradeNetIds().clear();", "stale trade net-id cleanup")
    require(villager, "TradeRecipeBuildUtils.RECIPE_MAP.get(netId)", "direct recipe lookup")
    require(villager, "this.setDataProperty(ActorDataTypes.TRADE_EXPERIENCE, tradeExp);", "trade XP actor property")
    require(villager, 'this.nbt.putInt("tradeExp", tradeExp);', "trade XP NBT")
    require(villager, "this.setDataProperty(ActorDataTypes.MAX_TRADE_TIER, maxTradeTier);", "maximum trade tier actor property")
    require(villager, 'this.nbt.putInt("maxTradeTier", maxTradeTier);', "maximum trade tier NBT")
    require(builder, '.putInt("buyCountB", buyB.getCount())', "second trade input count")
    forbid(builder, '.putInt("buyCountA", buyB.getCount())', "second trade input key")

    # Natural spawning: one shared budget is passed through the synchronous level pass.
    require(level, "int[] globalSpawnBudget = {", "level spawn-budget initialization")
    require(level, "doMobSpawningNearPlayers(globalSpawnBudget)", "level spawn-budget dispatch")
    require(level, "concreteChunk.doMobSpawning(globalSpawnBudget)", "concrete chunk budget dispatch")
    require(chunk, "public void doMobSpawning(int[] globalSpawnBudget)", "budget-aware chunk spawn entry")
    require(chunk, "if (globalSpawnBudget != null) globalSpawnBudget[0]--;", "budget decrement after successful spawn")
    require(chunk, "if (spawnedHerd) {", "single successful herd per column attempt")
    forbid(chunk, "stream().filter(\n                e -> e.despawnable", "per-attempt entity stream allocation")

    # AI exceptions must no longer disappear silently; repeats are suppressed by entity type.
    require(level, "AI_PREPARE_FAILURE_TYPES = ConcurrentHashMap.newKeySet()", "AI diagnostic throttle")
    require(level, "AI_PREPARE_FAILURE_TYPES.add(entityType)", "AI diagnostic first-failure gate")
    require(level, "log.warn(", "AI exception diagnostic")
    # Pathfinding runs on a separate pool; its callback may publish completion only.
    require(behavior_group, "protected volatile boolean routeResultReady;", "AI route completion publication")
    require(behavior_group, "protected volatile long routeRetryAfterTick;", "pathfinding retry cooldown state")
    require(behavior_group, "routeRetryAfterTick = Server.getInstance().getNextTick() + 20;", "pathfinding failure backoff")
    require(behavior_group, "Server.getInstance().getNextTick() >= routeRetryAfterTick", "pathfinding retry gate")
    require(behavior_group, "routeFinder, task -> routeResultReady = true", "non-mutating route callback")
    require(behavior_group, "if (routeFindingTask != null && routeFindingTask.getFinished() && routeResultReady)", "AI-tick route result handoff")
    forbid(behavior_group, "task -> {\n                    updateMoveDirection(entity);", "entity mutation from pathfinder callback")
    require(route_task, "private volatile RuntimeException failure;", "pathfinder failure publication")
    require(route_task, "Entity pathfinding task failed", "pathfinder failure diagnostic")
    require(route_task, "finally {\n                setFinished(true);", "pathfinder completion on failure")
    require(behavior_group, "routeFindingTask = null;\n            routeResultReady = false;\n            routeRetryAfterTick = Server.getInstance().getNextTick() + 20;\n            setForceUpdateRoute(true);", "failed path retry with cooldown")
    require(move_target, "if (oldTarget == null || !oldTarget.equals(floor))", "repath only after target changes")
    forbid(move_target, "if (oldTarget == null || oldTarget.equals(floor))", "repeated path recalculation for unchanged target")
    print("PNX_MOB_OPTIMIZATION_VALIDATION=PASS")
    print("villager lifecycle/trades, shared spawn cap, herd bound, AI diagnostics, thread-safe route handoff and failed-path recovery and target-change-only repathing verified")


if __name__ == "__main__":
    main()
