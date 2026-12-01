package org.powernukkitx.entity.passive;

import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.powernukkitx.ServerMockFixture;
import org.powernukkitx.entity.Entity;
import org.powernukkitx.entity.data.profession.Profession;
import org.powernukkitx.item.Item;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.Position;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.utils.TradeRecipeBuildUtils;

import static org.junit.jupiter.api.Assertions.*;

class VillagerTradeRegressionTest {
    private static Level level;

    @BeforeAll
    static void boot() {
        ServerMockFixture.boot();
        Profession.init();
        level = ServerMockFixture.level;
    }

    @Test
    void twoInputRecipeStoresSecondInputCountSeparately() {
        CompoundTag recipe = TradeRecipeBuildUtils.of(
                Item.get("minecraft:emerald", 0, 7),
                Item.get("minecraft:book", 0, 3),
                Item.get("minecraft:enchanted_book", 0, 1)
        ).build();

        assertEquals(7, recipe.getInt("buyCountA"));
        assertEquals(3, recipe.getInt("buyCountB"));
        assertTrue(recipe.contains("buyB"));
        assertEquals(3, recipe.getCompound("buyB").getByte("Count"));
    }

    @Test
    void professionRecipesAreRebuiltAfterVillagerNbtReload() {
        var chunk = level.getChunk(0, 0, true);
        Entity created = Entity.createEntity("minecraft:villager_v2", new Position(0.5, 80, 0.5, level));
        assertInstanceOf(EntityVillagerV2.class, created);
        EntityVillagerV2 villager = (EntityVillagerV2) created;

        try {
            int testedProfessions = 0;
            for (Profession profession : Profession.getProfessions().values()) {
                int index = profession.getIndex();
                if (index <= 0 || index >= 14) continue;
                villager.setProfession(index, true);
                assertTrue(villager.canTrade(), "profession " + index + " should be tradable");
                assertFalse(villager.getTradeNetIds().isEmpty(), "profession " + index + " has no trade IDs");
                assertEquals(villager.getTradeNetIds().size(), villager.getRecipes().size(),
                        "profession " + index + " has unresolved recipe IDs");
                testedProfessions++;
            }
            assertTrue(testedProfessions > 0, "no tradable professions registered");

            villager.setTradeExp(37);
            villager.setMaxTradeTier(4);
            villager.saveNBT();
            CompoundTag saved = villager.getNbt().copy();
            assertTrue(saved.contains("canTrade"), "saved villager must persist canTrade");
            assertEquals(37, saved.getInt("tradeExp"));
            assertEquals(4, saved.getInt("maxTradeTier"));

            Entity restoredEntity = Entity.createEntity(villager.getIdentifier(), chunk, saved);
            assertInstanceOf(EntityVillagerV2.class, restoredEntity);
            EntityVillagerV2 restored = (EntityVillagerV2) restoredEntity;
            try {
                assertTrue(restored.canTrade());
                assertEquals(villager.getProfession(), restored.getProfession());
                assertEquals(37, restored.getTradeExp());
                assertEquals(4, restored.getMaxTradeTier());
                assertFalse(restored.getTradeNetIds().isEmpty(), "trade IDs were not rebuilt after reload");
                assertEquals(restored.getTradeNetIds().size(), restored.getRecipes().size(),
                        "restored villager has unresolved recipe IDs");
            } finally {
                restored.close();
            }
        } finally {
            villager.close();
        }
    }
}
