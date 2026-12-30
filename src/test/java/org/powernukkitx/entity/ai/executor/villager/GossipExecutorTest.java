package org.powernukkitx.entity.ai.executor.villager;

import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.powernukkitx.ServerMockFixture;
import org.powernukkitx.block.Block;
import org.powernukkitx.item.Item;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class GossipExecutorTest {

    @BeforeAll
    static void boot() {
        ServerMockFixture.boot();
    }

    @Test
    void wheatIsConvertedToBreadWhenShared() {
        Item wheat = Item.get(Block.WHEAT, 0, 18);

        Item shared = GossipExecutor.createSharedStack(wheat, 9);

        assertEquals(Item.BREAD, shared.getId());
        assertEquals(3, shared.getCount());
    }

    @Test
    void incompleteWheatConversionLeavesUnusedWheatWithDonor() {
        Item wheat = Item.get(Block.WHEAT, 0, 20);

        assertEquals(9, GossipExecutor.getShareCount(wheat, 10));
    }

    @Test
    void nonFoodItemsAreNotShareable() {
        assertFalse(GossipExecutor.isShareableFood(Item.get(Block.STONE, 0, 8)));
        assertTrue(GossipExecutor.isShareableFood(Item.get(Item.POTATO, 0, 24)));
    }
}
