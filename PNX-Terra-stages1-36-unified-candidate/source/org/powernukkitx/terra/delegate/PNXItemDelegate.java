package org.powernukkitx.terra.delegate;

import com.dfsek.terra.api.inventory.Item;
import com.dfsek.terra.api.inventory.ItemStack;

import java.util.Objects;

/** Registry-resolved Terra item type backed by a PNX item prototype. */
public record PNXItemDelegate(org.powernukkitx.item.Item innerItem) implements Item {
    public PNXItemDelegate {
        Objects.requireNonNull(innerItem, "innerItem");
    }

    @Override
    public ItemStack newItemStack(int amount) {
        if (amount < 0) throw new IllegalArgumentException("Item amount cannot be negative");
        return new PNXItemStack(innerItem.clone().setCount(amount));
    }

    @Override
    public double getMaxDurability() {
        return Math.max(0, innerItem.getMaxDurability());
    }

    @Override
    public org.powernukkitx.item.Item getHandle() {
        return innerItem;
    }
}
