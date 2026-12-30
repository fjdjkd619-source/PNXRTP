package org.powernukkitx.utils;

import org.junit.jupiter.api.Test;
import org.powernukkitx.item.Item;
import org.powernukkitx.nbt.tag.CompoundTag;

import static org.junit.jupiter.api.Assertions.assertEquals;

class TradeRecipeBuildUtilsTest {

    @Test
    void twoIngredientTradeStoresBothIngredientCounts() {
        CompoundTag recipe = TradeRecipeBuildUtils.of(
                Item.get("minecraft:emerald", 0, 7),
                Item.get("minecraft:wheat", 0, 5),
                Item.get("minecraft:bread", 0, 1)
        ).build();

        try {
            assertEquals(7, recipe.getInt("buyCountA"));
            assertEquals(5, recipe.getInt("buyCountB"));
        } finally {
            TradeRecipeBuildUtils.RECIPE_MAP.remove(recipe.getInt("netId"));
        }
    }
}
