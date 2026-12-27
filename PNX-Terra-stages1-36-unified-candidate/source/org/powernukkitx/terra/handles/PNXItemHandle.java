package org.powernukkitx.terra.handles;

import org.powernukkitx.block.BlockID;
import org.powernukkitx.item.Item;
import org.powernukkitx.item.enchantment.Enchantment;
import org.powernukkitx.terra.PNXAdapter;
import org.powernukkitx.terra.delegate.PNXEnchantmentDelegate;
import com.dfsek.terra.api.handle.ItemHandle;

import java.util.LinkedHashSet;
import java.util.Locale;
import java.util.Set;

public final class PNXItemHandle implements ItemHandle {
    @Override
    public com.dfsek.terra.api.inventory.Item createItem(String id) {
        String normalized = normalize(id);
        if (BlockID.AIR.equals(normalized)) return PNXAdapter.adapt(Item.AIR.clone());
        Item item = Item.get(normalized, 0, 1);
        if (item == null || item.isNull() || BlockID.AIR.equals(item.getId())) {
            throw new IllegalArgumentException("Unknown Terra item identifier in PNX registry: " + normalized);
        }
        return PNXAdapter.adapt(item);
    }

    @Override
    public com.dfsek.terra.api.inventory.item.Enchantment getEnchantment(String id) {
        String requested = normalize(id);
        // Built-in PNX enchantments have numeric IDs and display/localization keys
        // ("damage.all" etc). Look up the actual registered names, not a display label.
        if (!Enchantment.getEnchantmentName2IDMap().containsKey(requested))
            throw new IllegalArgumentException("Unknown Terra enchantment identifier in PNX registry: " + requested);
        return new PNXEnchantmentDelegate(Enchantment.getEnchantment(requested));
    }

    @Override
    public Set<com.dfsek.terra.api.inventory.item.Enchantment> getEnchantments() {
        Set<com.dfsek.terra.api.inventory.item.Enchantment> result = new LinkedHashSet<>();
        for (Enchantment enchantment : Enchantment.getRegisteredEnchantments(true)) {
            result.add(new PNXEnchantmentDelegate(enchantment));
        }
        return Set.copyOf(result);
    }

    private static String normalize(String id) {
        if (id == null || id.isBlank()) throw new IllegalArgumentException("Item identifier is empty");
        String value = id.trim().toLowerCase(Locale.ROOT);
        return value.contains(":") ? value : "minecraft:" + value;
    }
}
