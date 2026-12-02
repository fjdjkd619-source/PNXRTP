package org.powernukkitx.terra.delegate;

import com.dfsek.terra.api.inventory.item.Enchantment;
import com.dfsek.terra.api.inventory.item.ItemMeta;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Objects;

/** Detached Terra item metadata snapshot. Only PNX-supported enchantments are exposed. */
public class PNXItemMeta implements ItemMeta {
    protected final org.powernukkitx.item.Item innerItem;

    public PNXItemMeta(org.powernukkitx.item.Item innerItem) {
        this.innerItem = Objects.requireNonNull(innerItem, "innerItem").clone();
    }

    @Override
    public void addEnchantment(Enchantment enchantment, int level) {
        if (!(enchantment instanceof PNXEnchantmentDelegate delegate)) {
            throw new IllegalArgumentException("Terra enchantment is not backed by PNX");
        }
        if (level < 1) {
            throw new IllegalArgumentException("Enchantment level must be positive");
        }
        delegate.innerEnchantment().setLevel(level, false);
        if (!innerItem.canAddEnchantment(delegate.innerEnchantment())) {
            throw new IllegalArgumentException("PNX item rejects enchantment " + delegate.getID()
                    + " at level " + level);
        }
        innerItem.addEnchantment(delegate.innerEnchantment());
    }

    @Override
    public Map<Enchantment, Integer> getEnchantments() {
        Map<Enchantment, Integer> result = new LinkedHashMap<>();
        for (org.powernukkitx.item.enchantment.Enchantment enchantment : innerItem.getEnchantments()) {
            result.put(new PNXEnchantmentDelegate(enchantment), enchantment.getLevel());
        }
        return result;
    }

    @Override
    public org.powernukkitx.item.Item getHandle() {
        return innerItem;
    }
}
