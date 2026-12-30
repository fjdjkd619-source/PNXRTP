package org.powernukkitx.entity.passive;

import org.junit.jupiter.api.Test;
import org.powernukkitx.item.Item;
import org.powernukkitx.item.ItemBook;
import org.powernukkitx.item.ItemBread;
import org.powernukkitx.item.ItemEmerald;
import org.powernukkitx.item.ItemEnchantedBook;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.utils.TradeRecipeBuildUtils;

import static org.junit.jupiter.api.Assertions.*;

class VillagerTradeRegressionTest {

    @Test
    void twoInputRecipeStoresSecondInputCountSeparately() {
        CompoundTag recipe = TradeRecipeBuildUtils.of(
                item("minecraft:emerald", 7),
                item("minecraft:book", 3),
                item("minecraft:enchanted_book", 1)
        ).build();

        assertEquals(7, recipe.getInt("buyCountA"));
        assertEquals(3, recipe.getInt("buyCountB"));
        assertTrue(recipe.contains("buyB"));
        assertEquals(3, recipe.getCompound("buyB").getByte("Count"));
    }

    @Test
    void oneInputRecipeKeepsSecondInputEmpty() {
        CompoundTag recipe = TradeRecipeBuildUtils.of(
                item("minecraft:emerald", 4),
                item("minecraft:bread", 2)
        ).build();

        assertEquals(4, recipe.getInt("buyCountA"));
        assertEquals(0, recipe.getInt("buyCountB"));
        assertFalse(recipe.contains("buyB"));
    }

    private static Item item(String id, int count) {
        return switch (id) {
            case "minecraft:emerald" -> new ItemEmerald(0, count);
            case "minecraft:book" -> {
                Item value = new ItemBook();
                value.setCount(count);
                yield value;
            }
            case "minecraft:bread" -> new ItemBread(count);
            case "minecraft:enchanted_book" -> {
                Item value = new ItemEnchantedBook();
                value.setCount(count);
                yield value;
            }
            default -> throw new IllegalArgumentException("Unsupported test item: " + id);
        };
    }

    @Test
    void recipesAreRegisteredByTheirUniqueNetIds() {
        CompoundTag first = TradeRecipeBuildUtils.of(
                item("minecraft:emerald", 1),
                item("minecraft:bread", 1)
        ).build();
        CompoundTag second = TradeRecipeBuildUtils.of(
                item("minecraft:emerald", 2),
                item("minecraft:bread", 1)
        ).build();

        assertNotEquals(first.getInt("netId"), second.getInt("netId"));
        assertSame(first, TradeRecipeBuildUtils.RECIPE_MAP.get(first.getInt("netId")));
        assertSame(second, TradeRecipeBuildUtils.RECIPE_MAP.get(second.getInt("netId")));
    }
}
