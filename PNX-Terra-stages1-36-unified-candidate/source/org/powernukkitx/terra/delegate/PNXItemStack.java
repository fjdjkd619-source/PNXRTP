package org.powernukkitx.terra.delegate;

import com.dfsek.terra.api.inventory.Item;
import com.dfsek.terra.api.inventory.ItemStack;
import com.dfsek.terra.api.inventory.item.ItemMeta;

import java.util.Objects;

/** Terra item stack facade. Damageability is exposed only for PNX items with durability. */
public final class PNXItemStack implements ItemStack {
    private org.powernukkitx.item.Item innerItem;

    public PNXItemStack(org.powernukkitx.item.Item innerItem) {
        this.innerItem = Objects.requireNonNull(innerItem, "innerItem").clone();
    }

    @Override public int getAmount() { return innerItem.getCount(); }
    @Override public void setAmount(int amount) {
        if (amount < 0) throw new IllegalArgumentException("Item amount cannot be negative");
        innerItem.setCount(amount);
    }

    @Override
    public Item getType() {
        return new PNXItemDelegate(innerItem.clone());
    }

    @Override
    public ItemMeta getItemMeta() {
        org.powernukkitx.item.Item snapshot = innerItem.clone();
        return snapshot.getMaxDurability() > 0
                ? new PNXDamageableItemMeta(snapshot)
                : new PNXItemMeta(snapshot);
    }

    @Override
    public void setItemMeta(ItemMeta meta) {
        if (!(meta instanceof PNXItemMeta pnxMeta)) {
            throw new IllegalArgumentException("Terra item metadata is not backed by PNX");
        }
        org.powernukkitx.item.Item candidate = innerItem.clone();
        for (org.powernukkitx.item.enchantment.Enchantment existing : candidate.getEnchantments()) {
            candidate.removeEnchantment(existing);
        }
        for (var entry : pnxMeta.getEnchantments().entrySet()) {
            if (!(entry.getKey() instanceof PNXEnchantmentDelegate enchantment)) {
                throw new IllegalArgumentException("PNX metadata contains a foreign enchantment delegate");
            }
            enchantment.innerEnchantment().setLevel(entry.getValue(), false);
            if (!candidate.canAddEnchantment(enchantment.innerEnchantment())) {
                throw new IllegalArgumentException("PNX item rejects enchantment " + enchantment.getID());
            }
            candidate.addEnchantment(enchantment.innerEnchantment());
        }
        if (meta instanceof PNXDamageableItemMeta damageable) {
            if (candidate.getMaxDurability() <= 0) {
                throw new IllegalArgumentException("Cannot apply damageable metadata to a non-damageable PNX item");
            }
            candidate.setDamage(damageable.getDamage());
        }
        innerItem = candidate;
    }

    @Override public org.powernukkitx.item.Item getHandle() { return innerItem; }
}
