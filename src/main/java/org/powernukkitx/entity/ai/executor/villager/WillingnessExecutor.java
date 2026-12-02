package org.powernukkitx.entity.ai.executor.villager;

import org.powernukkitx.block.Block;
import org.powernukkitx.entity.EntityIntelligent;
import org.powernukkitx.entity.ai.executor.EntityControl;
import org.powernukkitx.entity.ai.executor.IBehaviorExecutor;
import org.powernukkitx.entity.ai.memory.CoreMemoryTypes;
import org.powernukkitx.entity.passive.EntityVillagerV2;
import org.powernukkitx.item.Item;


public class WillingnessExecutor implements EntityControl, IBehaviorExecutor {

    private static final int REQUIRED_FOOD_POINTS = 12;

    public WillingnessExecutor() {}

    @Override
    public boolean execute(EntityIntelligent entity) {
        return false;
    }

    @Override
    public void onStart(EntityIntelligent entity) {
        if (entity instanceof EntityVillagerV2 villager) {
            var inventory = villager.getInventory();
            int foodPointsNeeded = REQUIRED_FOOD_POINTS;
            for (int slot = 0; slot < inventory.getSize() && foodPointsNeeded > 0; slot++) {
                Item item = inventory.getItem(slot);
                int pointsPerItem = foodPointsPerItem(item);
                if (pointsPerItem == 0) continue;

                int consumed = Math.min(item.getCount(),
                        (foodPointsNeeded + pointsPerItem - 1) / pointsPerItem);
                item.setCount(item.getCount() - consumed);
                if (item.getCount() <= 0) {
                    inventory.clear(slot);
                } else {
                    inventory.setItem(slot, item);
                }
                foodPointsNeeded -= consumed * pointsPerItem;
            }
        }
        entity.getMemoryStorage().put(CoreMemoryTypes.WILLING, true);
    }

    private static int foodPointsPerItem(Item item) {
        return switch (item.getId()) {
            case Item.BREAD -> 4;
            case Item.CARROT, Item.POTATO, Block.BEETROOT -> 1;
            default -> 0;
        };
    }
}
