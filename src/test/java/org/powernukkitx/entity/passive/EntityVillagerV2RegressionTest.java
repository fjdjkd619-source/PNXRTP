package org.powernukkitx.entity.passive;

import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.powernukkitx.ServerMockFixture;
import org.powernukkitx.entity.Entity;
import org.powernukkitx.level.Position;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.entity.data.profession.Profession;

import static org.junit.jupiter.api.Assertions.*;

class EntityVillagerV2RegressionTest {

    @BeforeAll
    static void boot() {
        ServerMockFixture.boot();
        Profession.init();
    }

    private EntityVillagerV2 createVillager() {
        String identifier = Registries.ENTITY.getKnownEntities().entrySet().stream()
                .filter(entry -> entry.getValue() == EntityVillagerV2.class)
                .map(java.util.Map.Entry::getKey)
                .findFirst()
                .orElseThrow(() -> new AssertionError("villager_v2 is not registered"));
        Entity entity = Entity.createEntity(identifier,
                new Position(0.5, 80, 0.5, ServerMockFixture.level));
        assertInstanceOf(EntityVillagerV2.class, entity);
        return (EntityVillagerV2) entity;
    }

    @Test
    void restoredProfessionRebuildsTradeOffers() {
        EntityVillagerV2 original = createVillager();
        EntityVillagerV2 restored = null;
        try {
            original.setProfession(5, true);
            assertTrue(original.canTrade());
            assertFalse(original.getRecipes().isEmpty());

            original.saveNBT();
            CompoundTag saved = original.copyNBTForNewActor();
            restored = (EntityVillagerV2) Entity.createEntity(
                    original.getIdentifier(), original.getChunk(), saved);
            assertNotNull(restored);
            assertEquals(5, restored.getProfession());
            assertTrue(restored.canTrade());
            assertFalse(restored.getRecipes().isEmpty(),
                    "a loaded employed villager must rebuild its network trade recipes");
        } finally {
            if (restored != null) restored.close();
            original.close();
        }
    }

    @Test
    void tradeExperienceAndMaximumTierPersistTheirOwnValues() {
        EntityVillagerV2 villager = createVillager();
        try {
            villager.setTradeExp(37);
            villager.setMaxTradeTier(4);

            assertEquals(37, villager.getNbt().getInt("tradeExp"));
            assertEquals(37, villager.getTradeExp());
            assertEquals(4, villager.getNbt().getInt("maxTradeTier"));
            assertEquals(4, villager.getMaxTradeTier());
        } finally {
            villager.close();
        }
    }

    @Test
    void legacyIsTradeFlagRestoresDisabledTrading() {
        EntityVillagerV2 original = createVillager();
        EntityVillagerV2 restored = null;
        try {
            original.setProfession(5, true);
            original.setCanTrade(false);
            original.saveNBT();
            CompoundTag legacySave = original.copyNBTForNewActor();
            legacySave.remove("canTrade");
            legacySave.putBoolean("isTrade", false);

            restored = (EntityVillagerV2) Entity.createEntity(
                    original.getIdentifier(), original.getChunk(), legacySave);

            assertNotNull(restored);
            assertFalse(restored.canTrade(),
                    "legacy isTrade=false must not be overwritten by the employed-profession default");
        } finally {
            if (restored != null) restored.close();
            original.close();
        }
    }

    @Test
    void nitwitCannotAcquireTradeOffers() {
        EntityVillagerV2 villager = createVillager();
        try {
            villager.setProfession(14, true);
            assertFalse(villager.canTrade());
            assertTrue(villager.getRecipes().isEmpty());
        } finally {
            villager.close();
        }
    }
}
