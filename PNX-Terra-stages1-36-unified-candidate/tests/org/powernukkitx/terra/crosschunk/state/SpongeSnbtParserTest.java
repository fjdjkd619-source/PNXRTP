package org.powernukkitx.terra.crosschunk.state;

import org.powernukkitx.nbt.tag.ByteArrayTag;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.nbt.tag.DoubleTag;
import org.powernukkitx.nbt.tag.IntArrayTag;
import org.powernukkitx.nbt.tag.ListTag;
import org.powernukkitx.nbt.tag.LongArrayTag;
import org.powernukkitx.nbt.tag.StringTag;
import org.powernukkitx.nbt.tag.Tag;

public final class SpongeSnbtParserTest {
    public static void main(String[] args) {
        parsesChestLootAndNestedItems();
        preservesQuotedEscapes();
        parsesNumericArraysAndExponentValues();
        rejectsMalformedAndMixedLists();
        System.out.println("SpongeSnbtParserTest: PASS");
    }

    private static void parsesChestLootAndNestedItems() {
        CompoundTag tag = SpongeSnbtParser.parseCompound("{LootTable:'chests/simple_dungeon',LootTableSeed:42L,"
                + "Items:[{id:'minecraft:diamond',Count:3b,Slot:4b,tag:{display:{Name:'Deep Chest'}}}]}");
        check("chests/simple_dungeon".equals(tag.getString("LootTable")), "loot table preserved");
        check(tag.getLong("LootTableSeed") == 42L, "loot seed preserved");
        ListTag<? extends Tag> items = tag.getList("Items");
        check(items.size() == 1, "one chest item parsed");
        CompoundTag item = (CompoundTag) items.get(0);
        check("minecraft:diamond".equals(item.getString("id")), "item identifier preserved");
        check(item.getByte("Count") == 3 && item.getByte("Slot") == 4, "item count and slot preserved");
        CompoundTag itemTag = item.getCompound("tag");
        check("Deep Chest".equals(itemTag.getCompound("display").getString("Name")), "nested item name preserved");
    }

    private static void preservesQuotedEscapes() {
        CompoundTag tag = SpongeSnbtParser.parseCompound("{single:'owner\\'s chest',double:\"say \\\"hello\\\"\","
                + "path:'a\\\\b',unknown:'x\\q'}");
        check("owner's chest".equals(tag.getString("single")), "escaped quote decoded");
        check("say \"hello\"".equals(tag.getString("double")), "escaped double quote decoded");
        check("a\\b".equals(tag.getString("path")), "escaped backslash decoded");
        check("x\\q".equals(tag.getString("unknown")), "unknown escape is preserved losslessly");
    }

    private static void parsesNumericArraysAndExponentValues() {
        CompoundTag tag = SpongeSnbtParser.parseCompound("{bytes:[B;1b,-2b],ints:[I;3,-4],longs:[L;5L,-6L],value:1e3}");
        check(((ByteArrayTag) tag.get("bytes")).getData().length == 2, "byte array parsed");
        check(((IntArrayTag) tag.get("ints")).getData()[1] == -4, "int array parsed");
        check(((LongArrayTag) tag.get("longs")).getData()[0] == 5L, "long array parsed");
        check(tag.get("value") instanceof DoubleTag value && value.getData() == 1000d, "exponent scalar parsed");
    }

    private static void rejectsMalformedAndMixedLists() {
        reject("{Items:[{id:'minecraft:diamond'}]");
        reject("{Items:[1,2b]}");
        reject("{Items:[]} trailing");
    }

    private static void reject(String input) {
        boolean rejected = false;
        try {
            SpongeSnbtParser.parseCompound(input);
        } catch (IllegalArgumentException expected) {
            rejected = true;
        }
        check(rejected, "malformed SNBT rejected: " + input);
    }

    private static void check(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
