package org.powernukkitx.terra.delegate;

import com.dfsek.terra.api.inventory.ItemStack;
import com.dfsek.terra.api.inventory.item.Enchantment;

import java.util.Objects;

/** Terra enchantment facade over a detached PNX enchantment instance. */
public record PNXEnchantmentDelegate(org.powernukkitx.item.enchantment.Enchantment innerEnchantment)
        implements Enchantment {
    public PNXEnchantmentDelegate {
        Objects.requireNonNull(innerEnchantment, "innerEnchantment");
        int level = innerEnchantment.getLevel();
        innerEnchantment = innerEnchantment.getIdentifier() == null
                ? org.powernukkitx.item.enchantment.Enchantment.getEnchantment(innerEnchantment.getId())
                : org.powernukkitx.item.enchantment.Enchantment.getEnchantment(innerEnchantment.getIdentifier());
        innerEnchantment.setLevel(level, false);
    }

    @Override
    public boolean canEnchantItem(ItemStack itemStack) {
        if (itemStack == null || itemStack.getHandle() == null) return false;
        Object handle = itemStack.getHandle();
        return handle instanceof org.powernukkitx.item.Item item && innerEnchantment.canEnchant(item);
    }

    @Override
    public boolean conflictsWith(Enchantment enchantment) {
        if (!(enchantment instanceof PNXEnchantmentDelegate other)) {
            throw new IllegalArgumentException("Cannot compare PNX enchantment with a foreign Terra enchantment");
        }
        return !innerEnchantment.isCompatibleWith(other.innerEnchantment);
    }

    @Override
    public String getID() {
        return innerEnchantment.getIdentifier() == null
                ? innerEnchantment.getOriginalName()
                : innerEnchantment.getIdentifier().toString();
    }

    @Override
    public int getMaxLevel() {
        return innerEnchantment.getMaxLevel();
    }

    @Override
    public org.powernukkitx.item.enchantment.Enchantment getHandle() {
        return innerEnchantment;
    }
}
