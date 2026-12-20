package org.powernukkitx.terra.crosschunk;

import org.powernukkitx.terra.crosschunk.state.*;
import java.util.Map;
import java.util.Set;

public final class Stage29PropertyAliasTest {
    public static void main(String[] args) {
        for (int i = 0; i < 4; i++) {
            checkMarine("minecraft:sea_pickle", "pickles", String.valueOf(i + 1), "cluster_count", i);
            for (String coral : Set.of("brain", "bubble", "fire", "horn", "tube")) {
                checkMarine("minecraft:" + coral + "_coral_wall_fan", "facing",
                        java.util.List.of("west", "east", "north", "south").get(i), "coral_direction", i);
            }
        }
        var bridge=new BlockStatePropertyBridge();
        var defaults=BlockStatePropertyBridge.vanillaDefaults();
        if (!defaults.toPnxIdentifier("minecraft:bricks").equals("minecraft:brick_block")
                || !defaults.toTerraIdentifier("minecraft:brick_block").equals("minecraft:bricks"))
            throw new AssertionError("brick identifier round trip");
        if(!defaults.toPnxIdentifier("minecraft:cobblestone_stairs").equals("minecraft:stone_stairs") || !defaults.toPnxIdentifier("minecraft:stone_stairs").equals("minecraft:normal_stone_stairs")) throw new AssertionError("stair identifiers");
        if(!defaults.toTerraIdentifier("minecraft:stone_stairs").equals("minecraft:cobblestone_stairs") || !defaults.toTerraIdentifier("minecraft:normal_stone_stairs").equals("minecraft:stone_stairs")) throw new AssertionError("stair identifier reverse");
        var singleChest = defaults.translate(new CanonicalBlockState("minecraft:chest", new java.util.TreeMap<>(Map.of("type", "single"))),
                Set.of("facing", "type"), Map.of("facing", Set.of("north", "east", "south", "west"), "type", Set.of("single", "left", "right")));
        if(!singleChest.properties().isEmpty()) throw new AssertionError("default chest type was not hidden");
        try {
            defaults.translate(new CanonicalBlockState("minecraft:chest", new java.util.TreeMap<>(Map.of("type", "left"))),
                    Set.of("facing", "type"), Map.of("facing", Set.of("north", "east", "south", "west"), "type", Set.of("single", "left", "right")));
            throw new AssertionError("non-default chest type was silently discarded");
        } catch(IllegalArgumentException expected) { }
        bridge.mapIdentifier("minecraft:old_log","minecraft:oak_log");
        bridge.mapPropertyValue("minecraft:old_log","axis","vertical","pillar_axis","y");
        var translated=bridge.translate(new CanonicalBlockState("minecraft:old_log",new java.util.TreeMap<>(Map.of("axis","vertical"))),
                Set.of("pillar_axis"),Map.of("pillar_axis",Set.of("x","y","z")));
        if(!translated.identifier().equals("minecraft:oak_log") || !translated.properties().equals(Map.of("pillar_axis","y"))) throw new AssertionError("alias translation incorrect");
        var forward=bridge.toPnxProperty("minecraft:old_log","axis","vertical");
        if(!forward.getKey().equals("pillar_axis") || !forward.getValue().equals("y")) throw new AssertionError("forward property alias lookup incorrect");
        var reverse=bridge.toTerraProperty("minecraft:oak_log","pillar_axis","y");
        if(!reverse.getKey().equals("axis") || !reverse.getValue().equals("vertical")) throw new AssertionError("reverse property alias incorrect");
        var hidden=new BlockStatePropertyBridge();
        hidden.mapIdentifier("minecraft:snow","minecraft:snow_layer");
        hidden.hideProperty("minecraft:snow","covered_bit","false");
        if(hidden.toTerraProperty("minecraft:snow_layer","covered_bit","false")!=null) throw new AssertionError("default-only PNX property was not hidden");
        boolean hiddenNonDefaultRejected=false;
        try { hidden.toTerraProperty("minecraft:snow_layer","covered_bit","true"); }
        catch(IllegalStateException expected) { hiddenNonDefaultRejected=true; }
        if(!hiddenNonDefaultRejected) throw new AssertionError("non-default hidden PNX property was silently discarded");
        try { bridge.translate(new CanonicalBlockState("minecraft:old_log",new java.util.TreeMap<>(Map.of("axis","sideways"))),Set.of("axis"),Map.of("axis",Set.of("x","y","z"))); throw new AssertionError("unknown value coerced"); }
        catch(IllegalArgumentException expected) { }
        System.out.println("Stage29PropertyAliasTest: PASS");
    }

    private static void checkMarine(String id, String key, String value, String property, int n) {
        var bridge = BlockStatePropertyBridge.vanillaDefaults();
        var result = bridge.translate(CanonicalBlockState.parse(id + "[" + key + "=" + value + "]"),
                Set.of(property), Map.of(property, Set.of("0", "1", "2", "3")));
        if (!result.properties().equals(Map.of(property, String.valueOf(n)))
                || !bridge.toTerraProperty(id, property, String.valueOf(n)).equals(Map.entry(key, value)))
            throw new AssertionError(id + " " + value);
    }
}
