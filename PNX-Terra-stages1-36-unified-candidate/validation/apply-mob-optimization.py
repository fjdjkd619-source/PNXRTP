#!/usr/bin/env python3
"""Apply the first correctness/performance fixes to the pinned PowerNukkitX checkout.

The script is deliberately strict: it only edits the exact upstream revision pinned
by R16 and fails closed if any expected source fragment is missing or ambiguous.
"""
from __future__ import annotations

import argparse
from pathlib import Path


def replace_once(path: Path, source: str, old: str, new: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected exactly one source anchor, found {count}: {old[:100]!r}")
    return source.replace(old, new, 1)


def edit(root: Path, relative: str, transformations: list[tuple[str, str]]) -> None:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Missing pinned PNX source file: {path}")
    source = path.read_text(encoding="utf-8")
    for old, new in transformations:
        source = replace_once(path, source, old, new)
    path.write_text(source, encoding="utf-8", newline="\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pnx-root", required=True, type=Path)
    args = parser.parse_args()
    root = args.pnx_root.resolve()
    if not (root / ".git").is_dir():
        raise SystemExit(f"Not a PNX git checkout: {root}")

    villager = "src/main/java/org/powernukkitx/entity/passive/EntityVillagerV2.java"
    edit(root, villager, [
        (
            '''        if (!nbtMap.contains("canTrade")) {
            this.setCanTrade(!(profession == 0 || profession == 14));
        } else {
            this.canTrade =nbtMap.getBoolean("canTrade");
        }
''',
            ""
        ),
        (
            '''        if (nbtMap.contains("profession")) {
            setProfession(nbtMap.getInt("profession"), false);
        }
''',
            '''        // Restore profession before deriving the default trade state. The old order
        // evaluated canTrade while profession was still its Java default (0).
        if (nbtMap.contains("profession")) {
            setProfession(nbtMap.getInt("profession"), false);
        }
        if (!nbtMap.contains("canTrade")) {
            this.setCanTrade(!(profession == 0 || profession == 14));
        } else {
            this.canTrade = nbtMap.getBoolean("canTrade");
        }
'''
        ),
        (
            '''    public List<CompoundTag> getRecipes() {
        return new ObjectArrayList<>(TradeRecipeBuildUtils.RECIPE_MAP.entrySet().stream().filter(t -> getTradeNetIds().contains(t.getKey())).toList().stream().map(Map.Entry::getValue).toList());
    }
''',
            '''    public List<CompoundTag> getRecipes() {
        // Resolve only this villager's offers instead of scanning the global recipe map.
        List<CompoundTag> recipes = new ObjectArrayList<>(getTradeNetIds().size());
        for (int netId : getTradeNetIds()) {
            CompoundTag recipe = TradeRecipeBuildUtils.RECIPE_MAP.get(netId);
            if (recipe != null) recipes.add(recipe);
        }
        return recipes;
    }
'''
        ),
        (
            '''    public void applyProfession() {
        if (this.profession == 0) {
            this.setCanTrade(false);
        } else {
            this.getTradeNetIds().forEach(TradeRecipeBuildUtils.RECIPE_MAP::remove);
            Profession profession = Profession.getProfession(this.profession);
            setDisplayName(profession.getName());
            for (CompoundTag trade : profession.buildTrades(getTradeSeed()).getAll()) {
                this.getTradeNetIds().add(trade.getInt("netId"));
            }
            this.setCanTrade(true);
            if (tradeInventory == null) {
                tradeInventory = new TradeInventory(this);
            }
        }
    }
''',
            '''    public void applyProfession() {
        // Remove old runtime recipe registrations before rebuilding this profession.
        this.getTradeNetIds().forEach(TradeRecipeBuildUtils.RECIPE_MAP::remove);
        this.getTradeNetIds().clear();
        if (this.profession == 0 || this.profession == 14) {
            this.setCanTrade(false);
            return;
        }
        Profession profession = Profession.getProfession(this.profession);
        if (profession == null) {
            this.setCanTrade(false);
            return;
        }
        setDisplayName(profession.getName());
        for (CompoundTag trade : profession.buildTrades(getTradeSeed()).getAll()) {
            this.getTradeNetIds().add(trade.getInt("netId"));
        }
        this.setCanTrade(true);
        if (tradeInventory == null) {
            tradeInventory = new TradeInventory(this);
        }
    }
'''
        ),
        (
            '''        if (canTrade) {
            tradeInventory = new TradeInventory(this);
        }
        if (!isBaby() && getProfession() == 0 && getVillageUuid() == null) {
            List<Profession> professions = new ArrayList<>();
            for (Profession profession : Profession.getProfessions().values()) {
                if (profession.getIndex() > 0 && profession.getIndex() < 14) {
                    professions.add(profession);
                }
            }
            if (!professions.isEmpty()) {
                Profession profession = professions.get(ThreadLocalRandom.current().nextInt(professions.size()));
                setProfession(profession.getIndex(), true);
            }
        }
''',
            '''        if (!isBaby() && getProfession() == 0 && getVillageUuid() == null) {
            List<Profession> professions = new ArrayList<>();
            for (Profession profession : Profession.getProfessions().values()) {
                if (profession.getIndex() > 0 && profession.getIndex() < 14) {
                    professions.add(profession);
                }
            }
            if (!professions.isEmpty()) {
                Profession profession = professions.get(ThreadLocalRandom.current().nextInt(professions.size()));
                setProfession(profession.getIndex(), true);
            }
        } else if (canTrade && getProfession() > 0 && getProfession() < 14) {
            // Trade net IDs are process-local and are not persisted in NBT. Rebuild them
            // whenever a previously assigned profession is loaded from disk.
            applyProfession();
        }
        if (canTrade && tradeInventory == null) {
            tradeInventory = new TradeInventory(this);
        }
'''
        ),
        (
            '''    public void setTradeExp(int tradeExp) {
        this.tradeExp = tradeExp;
        this.setDataProperty(ActorDataTypes.TRADE_EXPERIENCE, 10);
        this.nbt.putInt("tradeExp", this.tradeTier);
    }
''',
            '''    public void setTradeExp(int tradeExp) {
        this.tradeExp = tradeExp;
        this.setDataProperty(ActorDataTypes.TRADE_EXPERIENCE, tradeExp);
        this.nbt.putInt("tradeExp", tradeExp);
    }
'''
        ),
        (
            '''    public void setMaxTradeTier(int maxTradeTier) {
        this.maxTradeTier = maxTradeTier;
        this.setDataProperty(ActorDataTypes.MAX_TRADE_TIER, 5);
        this.nbt.putInt("maxTradeTier", this.tradeTier);
    }
''',
            '''    public void setMaxTradeTier(int maxTradeTier) {
        this.maxTradeTier = maxTradeTier;
        this.setDataProperty(ActorDataTypes.MAX_TRADE_TIER, maxTradeTier);
        this.nbt.putInt("maxTradeTier", maxTradeTier);
    }
'''
        ),
        (
            '''        this.nbt.putInt("profession", this.getProfession())
                .putBoolean("isTrade", this.canTrade())
                .putString("displayName", this.getDisplayName())''',
            '''        this.nbt.putInt("profession", this.getProfession())
                .putBoolean("isTrade", this.canTrade())
                .putBoolean("canTrade", this.canTrade())
                .putString("displayName", this.getDisplayName())'''
        ),
    ])

    # Install focused runtime regression coverage in the pinned PNX checkout.
    test_source = Path(__file__).with_name("VillagerTradeRegressionTest.java")
    test_target = root / "src/test/java/org/powernukkitx/entity/passive/VillagerTradeRegressionTest.java"
    if not test_source.is_file():
        raise SystemExit(f"Missing regression test source: {test_source}")
    test_target.parent.mkdir(parents=True, exist_ok=True)
    test_target.write_text(test_source.read_text(encoding="utf-8"), encoding="utf-8")

    trade_builder = "src/main/java/org/powernukkitx/utils/TradeRecipeBuildUtils.java"
    edit(root, trade_builder, [
        (
            '.putInt("buyCountA", buyA.getCount())\n                .putInt("buyCountA", buyB.getCount())',
            '.putInt("buyCountA", buyA.getCount())\n                .putInt("buyCountB", buyB.getCount())'
        )
    ])

    level = "src/main/java/org/powernukkitx/level/Level.java"
    edit(root, level, [
        (
            """    private static final ThreadLocal<Entity[]> ENTITY_BUFFER = ThreadLocal.withInitial(() -> new Entity[512]);""",
            """    private static final ThreadLocal<Entity[]> ENTITY_BUFFER = ThreadLocal.withInitial(() -> new Entity[512]);
    // Log the first async AI failure per entity type; repeated per-tick failures are suppressed.
    private static final Set<String> AI_PREPARE_FAILURE_TYPES = ConcurrentHashMap.newKeySet();"""
        ),
        (
            """                                } catch (Exception e) {
                                }""",
            """                                } catch (Exception e) {
                                    String entityType = entity.getClass().getName();
                                    if (AI_PREPARE_FAILURE_TYPES.add(entityType)) {
                                        log.warn("Entity AI asyncPrepare failed for type {} (entityId={}, level={}, tick={}); subsequent failures of this type will be suppressed",
                                                entityType, entity.getId(), Level.this.getName(), getTick(), e);
                                    }
                                }"""
        ),
        (
            """            if (gameplaySettings.enableEntitySpawning() && getGameRules().getBoolean(GameRule.DO_MOB_SPAWNING)) {
                if (countDespawnableEntities() < Server.getInstance().getSettings().levelSettings().entitySpawnCap()) {
                    doMobSpawningNearPlayers();
                }
            }""",
            """            if (gameplaySettings.enableEntitySpawning() && getGameRules().getBoolean(GameRule.DO_MOB_SPAWNING)) {
                int[] globalSpawnBudget = {
                        Math.max(0, Server.getInstance().getSettings().levelSettings().entitySpawnCap()
                                - countDespawnableEntities())
                };
                if (globalSpawnBudget[0] > 0) {
                    doMobSpawningNearPlayers(globalSpawnBudget);
                }
            }"""
        ),
        (
            """    private void doMobSpawningNearPlayers() {
        if (this.players.isEmpty()) return;""",
            """    private void doMobSpawningNearPlayers(int[] globalSpawnBudget) {
        if (this.players.isEmpty() || globalSpawnBudget[0] <= 0) return;"""
        ),
        (
            """                    if (!visited.add(chunkHash(cx, cz))) continue;
                    final IChunk chunk = getChunkIfLoaded(cx, cz);
                    if (chunk != null) chunk.doMobSpawning();""",
            """                    if (globalSpawnBudget[0] <= 0) return;
                    if (!visited.add(chunkHash(cx, cz))) continue;
                    final IChunk chunk = getChunkIfLoaded(cx, cz);
                    if (chunk instanceof Chunk concreteChunk) {
                        concreteChunk.doMobSpawning(globalSpawnBudget);
                    }"""
        )
    ])

    move_target = "src/main/java/org/powernukkitx/entity/ai/executor/MoveToTargetExecutor.java"
    edit(root, move_target, [
        (
            """            if (oldTarget == null || oldTarget.equals(floor))
                entity.getBehaviorGroup().setForceUpdateRoute(true);""",
            """            // Recalculate only when the target block changes; the previous equality
            // check forced repeated path searches while following a stationary target.
            if (oldTarget == null || !oldTarget.equals(floor))
                entity.getBehaviorGroup().setForceUpdateRoute(true);"""
        )
    ])

    route_task = "src/main/java/org/powernukkitx/entity/ai/route/RouteFindingManager.java"
    edit(root, route_task, [
        (
            """        private final AtomicBoolean finished;
        private final FinishCallback onFinish;""",
            """        private final AtomicBoolean finished;
        private final FinishCallback onFinish;
        private volatile RuntimeException failure;"""
        ),
        (
            """        public long getStartTime() {
            return startTime.get();
        }""",
            """        public RuntimeException getFailure() {
            return failure;
        }

        public long getStartTime() {
            return startTime.get();
        }"""
        ),
        (
            """        protected void compute() {
            setStarted(true);
            routeFinder.setStart(start);
            routeFinder.setTarget(target);
            routeFinder.search();
            setFinished(true);
            onFinish.onFinish(this);
        }""",
            """        protected void compute() {
            setStarted(true);
            try {
                routeFinder.setStart(start);
                routeFinder.setTarget(target);
                routeFinder.search();
            } catch (RuntimeException exception) {
                failure = exception;
                Server.getInstance().getLogger().error(
                        "Entity pathfinding task failed (start=" + start + ", target=" + target + ")", exception);
            } finally {
                setFinished(true);
                onFinish.onFinish(this);
            }
        }"""
        )
    ])

    behavior_group = "src/main/java/org/powernukkitx/entity/ai/behaviorgroup/BehaviorGroup.java"
    edit(root, behavior_group, [
        (
            """    protected RouteFindingManager.RouteFindingTask routeFindingTask;

    protected long blockChangeCache;""",
            """    protected RouteFindingManager.RouteFindingTask routeFindingTask;

    // Pathfinding runs on a separate pool. Its completion callback must never mutate
    // the entity; publish completion and apply route results from asyncPrepare instead.
    protected volatile boolean routeResultReady;
    // Avoid resubmitting a failing path search on every AI tick.
    protected volatile long routeRetryAfterTick;

    protected long blockChangeCache;"""
        ),
        (
            """        Vector3 target = entity.getMoveTarget();
        if (target == null) {""",
            """        if (routeFindingTask != null && routeFindingTask.getFinished() && routeFindingTask.getFailure() != null) {
            // A failed search must not leave the entity waiting forever on a finished task.
            routeFindingTask = null;
            routeResultReady = false;
            routeRetryAfterTick = Server.getInstance().getNextTick() + 20;
            setForceUpdateRoute(true);
        }
        // Consume pathfinder output on the entity AI tick, not on a RouteFindingThread.
        // This avoids concurrent writes to movement direction, controller flags and chunk state.
        if (routeFindingTask != null && routeFindingTask.getFinished() && routeResultReady) {
            updateMoveDirection(entity);
            entity.setShouldUpdateMoveDirection(false);
            setForceUpdateRoute(false);
            cacheSectionBlockChange(entity.level,
                    calPassByChunkSections(routeFinder.getRoute().stream().map(Node::getVector3).toList(), entity.level));
            routeResultReady = false;
        }
        Vector3 target = entity.getMoveTarget();
        if (target == null) {"""
        ),
        (
            """                RouteFindingManager.getInstance().submit(routeFindingTask = new RouteFindingManager.RouteFindingTask(routeFinder, task -> {
                    updateMoveDirection(entity);
                    entity.setShouldUpdateMoveDirection(false);
                    setForceUpdateRoute(false);
                    //write the section change record
                    cacheSectionBlockChange(entity.level, calPassByChunkSections(this.routeFinder.getRoute().stream().map(Node::getVector3).toList(), entity.level));
                }).setStart(entity.clone()).setTarget(target));""",
            """                routeResultReady = false;
                RouteFindingManager.getInstance().submit(routeFindingTask = new RouteFindingManager.RouteFindingTask(
                        routeFinder, task -> routeResultReady = true
                ).setStart(entity.clone()).setTarget(target));"""
        ),
        (
            """        if (isForceUpdateRoute() || (reachUpdateCycle && shouldUpdateRoute(entity))) {""",
            """        if ((isForceUpdateRoute() || (reachUpdateCycle && shouldUpdateRoute(entity)))
                && Server.getInstance().getNextTick() >= routeRetryAfterTick) {"""
        )
    ])

    chunk = "src/main/java/org/powernukkitx/level/format/Chunk.java"
    edit(root, chunk, [
        (
            """    public void doMobSpawning() {
        Level level = getProvider().getLevel();
        if (!isLoaded() || !isGenerated() || !isLightPopulated()) return;""",
            """    public void doMobSpawning() {
        doMobSpawning(null);
    }

    /**
     * Performs one natural-spawn attempt using the level's shared per-cycle budget.
     * The array is owned by the synchronous level spawn pass and is decremented only
     * after an entity has actually been spawned.
     */
    public void doMobSpawning(int[] globalSpawnBudget) {
        Level level = getProvider().getLevel();
        if (globalSpawnBudget != null && globalSpawnBudget[0] <= 0) return;
        if (!isLoaded() || !isGenerated() || !isLightPopulated()) return;"""
        ),
        (
            """        var chunkEntities = level.getChunkEntities(getX(), getZ());
        Collection<Entity> spawnedEntities = chunkEntities.values().stream().filter(
                e -> e.despawnable && e.isAlive() && !e.closed
        ).toList();

        // Spawning
        if (Utils.rand(0, 4) == 0 && spawnedEntities.size() < Server.getInstance().getSettings().chunkSettings().spawnLimit()) {""",
            """        var chunkEntities = level.getChunkEntities(getX(), getZ());
        int spawnedEntityCount = 0;
        for (Entity entity : chunkEntities.values()) {
            if (entity.despawnable && entity.isAlive() && !entity.closed) {
                spawnedEntityCount++;
            }
        }

        // Spawning
        int maxEntityCount = Server.getInstance().getSettings().chunkSettings().spawnLimit();
        if (Utils.rand(0, 4) == 0 && spawnedEntityCount < maxEntityCount) {"""
        ),
        (
            """            int spawnedEntityCount = spawnedEntities.size();
            int maxEntityCount = Server.getInstance().getSettings().chunkSettings().spawnLimit();

            DimensionData data = getDimensionData();""",
            """            DimensionData data = getDimensionData();"""
        ),
        (
            """                    int herd = Utils.rand(spawnRule.getHerdMin(), spawnRule.getHerdMax());

                    for (int i = 0; i < herd; i++) {""",
            """                    int herd = Utils.rand(spawnRule.getHerdMin(), spawnRule.getHerdMax());
                    boolean spawnedHerd = false;

                    for (int i = 0; i < herd; i++) {"""
        ),
        (
            """                        if (spawnedEntityCount >= maxEntityCount) {
                            break;
                        }

                        Entity entity = Registries.ENTITY.provideEntity(spawnRule.getEntityId(), this, Entity.getDefaultNBT(spawnPos));
                        if (entity != null) {
                            spawnedEntityCount++;
                            entity.getNbt().putString("SpawnReason", "NATURAL");
                            entity.despawnable = true;
                            entity.spawnToAll();
                        }
                    }
                }
            }
        }
    }""",
            """                        if (spawnedEntityCount >= maxEntityCount
                                || (globalSpawnBudget != null && globalSpawnBudget[0] <= 0)) {
                            break;
                        }

                        Entity entity = Registries.ENTITY.provideEntity(spawnRule.getEntityId(), this, Entity.getDefaultNBT(spawnPos));
                        if (entity != null) {
                            spawnedEntityCount++;
                            if (globalSpawnBudget != null) globalSpawnBudget[0]--;
                            entity.getNbt().putString("SpawnReason", "NATURAL");
                            entity.despawnable = true;
                            entity.spawnToAll();
                            spawnedHerd = true;
                        }
                    }
                    // One successful herd per chunk attempt; do not spawn another group
                    // at every matching Y coordinate in the same vertical column.
                    if (spawnedHerd) {
                        break;
                    }
                    if (globalSpawnBudget != null && globalSpawnBudget[0] <= 0) {
                        return;
                    }
                }
            }
        }
    }"""
        )
    ])

    # Post-conditions make the patch self-auditing before the Gradle build starts.
    checks = {
        villager: [
            "this.setDataProperty(ActorDataTypes.TRADE_EXPERIENCE, tradeExp);",
            "this.setDataProperty(ActorDataTypes.MAX_TRADE_TIER, maxTradeTier);",
            'this.nbt.putInt("maxTradeTier", maxTradeTier);',
            '.putBoolean("canTrade", this.canTrade())',
            "TradeRecipeBuildUtils.RECIPE_MAP.get(netId)",
            "applyProfession();",
            "this.getTradeNetIds().clear();",
        ],
        trade_builder: ['.putInt("buyCountB", buyB.getCount())'],
        level: [
            "AI_PREPARE_FAILURE_TYPES.add(entityType)",
            "log.warn(",
            "doMobSpawning(globalSpawnBudget)",
        ],
        chunk: [
            "globalSpawnBudget[0]--",
            "if (spawnedHerd) {",
            "int spawnedEntityCount = 0;",
        ],
        behavior_group: [
            "protected volatile boolean routeResultReady;",
            "protected volatile long routeRetryAfterTick;",
            "routeRetryAfterTick = Server.getInstance().getNextTick() + 20;",
            "Server.getInstance().getNextTick() >= routeRetryAfterTick",
            "routeFinder, task -> routeResultReady = true",
            "if (routeFindingTask != null && routeFindingTask.getFinished() && routeResultReady)",
            "cacheSectionBlockChange(entity.level,",
        ],
        route_task: [
            "private volatile RuntimeException failure;",
            "public RuntimeException getFailure()",
            "Entity pathfinding task failed",
            "finally {",
            "onFinish.onFinish(this);",
        ],
        move_target: [
            "if (oldTarget == null || !oldTarget.equals(floor))",
            "Recalculate only when the target block changes",
        ],
    }
    for relative, expected in checks.items():
        text = (root / relative).read_text(encoding="utf-8")
        for needle in expected:
            if needle not in text:
                raise SystemExit(f"Postcondition failed in {relative}: missing {needle!r}")

    print("PNX_MOB_OPTIMIZATION_PATCH=PASS")
    print("Villager trade lifecycle, recipe restoration, trade XP, two-input recipes,")
    print("per-attempt herd limit, shared spawn cap, spawn counting and deferred AI route application updated.")


if __name__ == "__main__":
    main()
