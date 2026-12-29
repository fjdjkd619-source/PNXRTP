package org.powernukkitx.terra.crosschunk.journal.pnx;

import org.powernukkitx.blockentity.BlockEntity;
import org.powernukkitx.item.ItemUnknown;
import org.powernukkitx.item.Item;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.nbt.tag.ListTag;
import org.powernukkitx.nbt.tag.Tag;
import org.powernukkitx.terra.crosschunk.journal.DeterministicStructureLoot;
import org.powernukkitx.terra.crosschunk.journal.PlacementKey;
import org.powernukkitx.utils.ItemHelper;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Set;
import java.util.TreeMap;

/** Resolves opt-in authored chest tables to concrete Bedrock Items before WAL intent creation.
 * The authored marker never reaches native block entity storage or a replay.
 * Unmarked legacy NBT is deliberately unchanged. */
public final class PnxStructureLoot {
    public static final String MARKER = "PNXTerraLoot";
    private static final Set<String> TABLE_FIELDS = Set.of("Table", "Entries");
    private static final Set<String> ENTRY_FIELDS = Set.of("Id", "Slot", "Chance", "Min", "Max", "Item");
    private PnxStructureLoot() {}

    public static CompoundTag resolve(PlacementKey placement, int x, int y, int z, String type, CompoundTag source) {
        if (!source.contains(MARKER)) return source;
        if (placement == null || !BlockEntity.CHEST.equals(type)) {
            throw new IllegalArgumentException("Authored structure loot requires a journal-owned native chest");
        }
        if (source.contains("Items") || source.contains("LootTable") || source.contains("LootTableSeed")) {
            throw new IllegalArgumentException("Authored structure loot cannot coexist with another inventory source");
        }
        if (!source.containsCompound(MARKER)) throw malformed();
        CompoundTag table = source.getCompound(MARKER);
        if (!TABLE_FIELDS.equals(table.getTags().keySet()) || !table.containsString("Table")
                || !table.containsList("Entries", Tag.TAG_Compound)) throw malformed();
        var rows = table.getList("Entries", CompoundTag.class).getAll();
        if (rows.isEmpty() || rows.size() > 27) throw malformed();
        var entries = new ArrayList<DeterministicStructureLoot.Entry>();
        var payloads = new HashMap<String, CompoundTag>();
        // Validate every alternative before the roll, including disabled/rare entries.
        for (var row : rows) {
            if (!ENTRY_FIELDS.equals(row.getTags().keySet()) || !row.containsString("Id")
                    || !row.containsInt("Slot") || !row.containsInt("Chance")
                    || !row.containsInt("Min") || !row.containsInt("Max") || !row.containsCompound("Item")) throw malformed();
            var entry = new DeterministicStructureLoot.Entry(row.getString("Id"), row.getInt("Slot"),
                    row.getInt("Chance"), row.getInt("Min"), row.getInt("Max"));
            var template = row.getCompound("Item").copy();
            if (!template.containsString("Name") || template.contains("Slot") || template.contains("Count")
                    || template.contains("Damage") && !template.containsShort("Damage")
                    || template.contains("tag") && !template.containsCompound("tag")
                    || template.contains("version")) throw malformed();
            String name = template.getString("Name");
            if (!name.matches("[a-z0-9_.-]+:[a-z0-9_./-]+")) throw malformed();
            var item = ItemHelper.read(template.copy().putByte("Count", entry.maxCount()));
            if (item.isNull() || item instanceof ItemUnknown || !name.equals(item.getId())
                    || entry.maxCount() > item.getMaxStackSize() || item.getCount() != entry.maxCount()) {
                throw new IllegalArgumentException("Invalid item or stack size in authored loot entry " + entry.id());
            }
            validateEnchantments(template, item);
            if (payloads.putIfAbsent(entry.id(), ItemHelper.write(item, entry.slot(), template)) != null) throw malformed();
            entries.add(entry);
        }
        var rolls = DeterministicStructureLoot.select(placement, x, y, z, table.getString("Table"), entries);
        var items = new ListTag<CompoundTag>(Tag.TAG_Compound);
        for (var roll : rolls) {
            items.add(payloads.get(roll.id()).copy().putByte("Count", roll.count()));
        }
        return source.copy().remove(MARKER).putList("Items", items);
    }

    /** Native parsing can silently drop or clamp invalid enchantments. The
     * authored table must never advertise a rare item that cannot be created
     * as specified, even when that entry rolls zero percent. */
    private static void validateEnchantments(CompoundTag template,Item item){
        if(!template.containsCompound("tag"))return;
        var tag=template.getCompound("tag");
        if(!tag.contains("ench"))return;
        if(!tag.containsList("ench",Tag.TAG_Compound))throw malformed();
        var entries=tag.getList("ench",CompoundTag.class).getAll();
        if(entries.size()>64)throw malformed();
        var wanted=new TreeMap<Integer,Integer>();
        for(var e:entries){
            if(!e.containsShort("id")||!e.containsShort("lvl")||e.getShort("lvl")<1
                    ||wanted.put((int)e.getShort("id"),(int)e.getShort("lvl"))!=null)throw malformed();
        }
        var actual=new TreeMap<Integer,Integer>();
        for(var enchantment:item.getEnchantments()){
            if((!item.getId().equals("minecraft:enchanted_book")&&!enchantment.canEnchant(item))
                    ||enchantment.getLevel()<enchantment.getMinLevel()||enchantment.getLevel()>enchantment.getMaxLevel()
                    ||actual.put(enchantment.getId(),enchantment.getLevel())!=null)throw malformed();
        }
        if(!wanted.equals(actual))throw malformed();
    }

    private static IllegalArgumentException malformed() {
        return new IllegalArgumentException("Malformed authored structure loot table");
    }
}
