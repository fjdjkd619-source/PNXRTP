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
        String requested = id == null ? "" : id.trim();
        if (requested.isEmpty()) throw new IllegalArgumentException("Enchantment identifier is empty");
        String unqualified = requested.startsWith("minecraft:")
                ? requested.substring("minecraft:".length()) : requested;
        for (Enchantment enchantment : Enchantment.getRegisteredEnchantments(true)) {
            var identifier = enchantment.getIdentifier();
            if ((identifier != null && identifier.toString().equalsIgnoreCase(requested))
                    || enchantment.getOriginalName().equalsIgnoreCase(unqualified)) {
                return new PNXEnchantmentDelegate(enchantment);
            }
        }
        throw new IllegalArgumentException("Unknown Terra enchantment identifier in PNX registry: " + requested);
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
