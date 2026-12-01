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
    ])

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
            '''    private int countDespawnableEntities() {
        int count = 0;
        for (Entity entity : this.entities.values()) {
            if (entity.despawnable) count++;
        }
        return count;
    }
''',
            '''    private int countDespawnableEntities() {
        int count = 0;
        for (Entity entity : this.entities.values()) {
            if (entity.despawnable) count++;
        }
        return count;
    }

    /**
     * Re-check the world population cap for each natural spawn, not only once
     * before the level iterates all nearby chunks.
     */
    public boolean canSpawnNaturalEntity() {
        return countDespawnableEntities()
                < Server.getInstance().getSettings().levelSettings().entitySpawnCap();
    }
'''
        )
    ])

    chunk = "src/main/java/org/powernukkitx/level/format/Chunk.java"
    edit(root, chunk, [
        (
            '''        var chunkEntities = level.getChunkEntities(getX(), getZ());
        Collection<Entity> spawnedEntities = chunkEntities.values().stream().filter(
                e -> e.despawnable && e.isAlive() && !e.closed
        ).toList();

        // Spawning
        if (Utils.rand(0, 4) == 0 && spawnedEntities.size() < Server.getInstance().getSettings().chunkSettings().spawnLimit()) {
''',
            '''        var chunkEntities = level.getChunkEntities(getX(), getZ());
        int spawnedEntityCount = 0;
        for (Entity entity : chunkEntities.values()) {
            if (entity.despawnable && entity.isAlive() && !entity.closed) {
                spawnedEntityCount++;
            }
        }

        // Spawning
        int maxEntityCount = Server.getInstance().getSettings().chunkSettings().spawnLimit();
        if (Utils.rand(0, 4) == 0 && spawnedEntityCount < maxEntityCount) {
'''
        ),
        (
            '''            int spawnedEntityCount = spawnedEntities.size();
            int maxEntityCount = Server.getInstance().getSettings().chunkSettings().spawnLimit();

            DimensionData data = getDimensionData();
''',
            '''            DimensionData data = getDimensionData();
'''
        ),
        (
            '''                    int herd = Utils.rand(spawnRule.getHerdMin(), spawnRule.getHerdMax());

                    for (int i = 0; i < herd; i++) {
''',
            '''                    int herd = Utils.rand(spawnRule.getHerdMin(), spawnRule.getHerdMax());
                    boolean spawnedHerd = false;

                    for (int i = 0; i < herd; i++) {
'''
        ),
        (
            '''                        if (spawnedEntityCount >= maxEntityCount) {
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
''',
            '''                        if (spawnedEntityCount >= maxEntityCount || !level.canSpawnNaturalEntity()) {
                            break;
                        }

                        Entity entity = Registries.ENTITY.provideEntity(spawnRule.getEntityId(), this, Entity.getDefaultNBT(spawnPos));
                        if (entity != null) {
                            spawnedEntityCount++;
                            entity.getNbt().putString("SpawnReason", "NATURAL");
                            entity.despawnable = true;
                            entity.spawnToAll();
                            spawnedHerd = true;
                        }
                    }
                    // One successful herd per chunk attempt. Continuing the vertical
                    // scan used to create another herd at every matching height.
                    if (spawnedHerd) {
                        break;
                    }
'''
        ),
    ])

    # Post-conditions make the patch self-auditing before the Gradle build starts.
    checks = {
        villager: [
            "this.setDataProperty(ActorDataTypes.TRADE_EXPERIENCE, tradeExp);",
            "this.setDataProperty(ActorDataTypes.MAX_TRADE_TIER, maxTradeTier);",
            'this.nbt.putInt("maxTradeTier", maxTradeTier);',
            "TradeRecipeBuildUtils.RECIPE_MAP.get(netId)",
            "applyProfession();",
            "this.getTradeNetIds().clear();",
        ],
        trade_builder: ['.putInt("buyCountB", buyB.getCount())'],
        level: ["public boolean canSpawnNaturalEntity()"],
        chunk: [
            "!level.canSpawnNaturalEntity()",
            "if (spawnedHerd) {",
            "int spawnedEntityCount = 0;",
        ],
    }
    for relative, expected in checks.items():
        text = (root / relative).read_text(encoding="utf-8")
        for needle in expected:
            if needle not in text:
                raise SystemExit(f"Postcondition failed in {relative}: missing {needle!r}")

    print("PNX_MOB_OPTIMIZATION_PATCH=PASS")
    print("Villager trade lifecycle, recipe restoration, trade XP, two-input recipes,")
    print("per-attempt herd limit, per-entity global cap check and spawn counting updated.")


if __name__ == "__main__":
    main()
