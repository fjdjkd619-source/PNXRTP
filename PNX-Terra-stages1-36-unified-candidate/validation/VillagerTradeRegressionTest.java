package org.powernukkitx.entity.passive;

import org.junit.jupiter.api.Test;
import org.powernukkitx.item.Item;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.utils.TradeRecipeBuildUtils;

import static org.junit.jupiter.api.Assertions.*;

class VillagerTradeRegressionTest {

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
    void oneInputRecipeKeepsSecondInputEmpty() {
        CompoundTag recipe = TradeRecipeBuildUtils.of(
                Item.get("minecraft:emerald", 0, 4),
                Item.get("minecraft:bread", 0, 2)
        ).build();

        assertEquals(4, recipe.getInt("buyCountA"));
        assertEquals(0, recipe.getInt("buyCountB"));
        assertFalse(recipe.contains("buyB"));
    }

    @Test
    void recipesAreRegisteredByTheirUniqueNetIds() {
        CompoundTag first = TradeRecipeBuildUtils.of(
                Item.get("minecraft:emerald", 0, 1),
                Item.get("minecraft:bread", 0, 1)
        ).build();
        CompoundTag second = TradeRecipeBuildUtils.of(
                Item.get("minecraft:emerald", 0, 2),
                Item.get("minecraft:bread", 0, 1)
        ).build();

        assertNotEquals(first.getInt("netId"), second.getInt("netId"));
        assertSame(first, TradeRecipeBuildUtils.RECIPE_MAP.get(first.getInt("netId")));
        assertSame(second, TradeRecipeBuildUtils.RECIPE_MAP.get(second.getInt("netId")));
    }
}
