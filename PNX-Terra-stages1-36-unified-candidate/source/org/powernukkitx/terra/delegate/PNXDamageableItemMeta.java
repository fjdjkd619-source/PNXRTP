package org.powernukkitx.terra.delegate;

import com.dfsek.terra.api.inventory.item.Damageable;

/** Item metadata view for PNX items with a positive registered durability value. */
public final class PNXDamageableItemMeta extends PNXItemMeta implements Damageable {
    public PNXDamageableItemMeta(org.powernukkitx.item.Item innerItem) {
        super(innerItem);
        if (this.innerItem.getMaxDurability() <= 0) {
            throw new IllegalArgumentException("Item is not damageable according to its PNX definition");
        }
    }

    @Override public int getDamage() { return innerItem.getDamage(); }
    @Override public void setDamage(int damage) {
        if (damage < 0 || damage > innerItem.getMaxDurability()) {
            throw new IllegalArgumentException("Item damage is outside its registered durability range");
        }
        innerItem.setDamage(damage);
    }
    @Override public boolean hasDamage() { return innerItem.getDamage() != 0; }
}
