package org.powernukkitx.terra.crosschunk.state;

import java.util.*;

/**
 * Fail-closed Terra-to-PNX identifier/property compatibility table.
 * Every non-identity mapping is explicit; conflicting registrations are rejected.
 */
public final class BlockStatePropertyBridge {
    private final Map<String,String> identifiers = new HashMap<>();
    // Reverse entries exist only for registered aliases. An empty Optional means
    // multiple source names map to the same target. Reject only on reverse use.
    private final Map<String,Optional<String>> reverseIdentifiers = new HashMap<>();
    private final Map<PropertyKey,Optional<Map.Entry<String,String>>> reverseProperties = new HashMap<>();
    private final Map<PropertyKey,Map<String,String>> propertyAliases = new HashMap<>();
    private final Map<HiddenPropertyKey, String> hiddenProperties = new HashMap<>();

    /** Known Terra-facing names already used by the pinned PNX adapter. */
    private static final BlockStatePropertyBridge VANILLA_DEFAULTS = createVanillaDefaults();

    // PowerNukkitX BlockFace#getDUSWNEIndex and pinned mappings/blocks.json.
    public static final List<String> MULTIFACE_BITS = List.of("down", "up", "south", "west", "north", "east");
    public static final List<String> VINE_BITS = List.of("south", "west", "north", "east");

    public static boolean isMultiface(String id) {
        return switch (id) {
            case "minecraft:sculk_vein", "minecraft:glow_lichen", "minecraft:resin_clump" -> true;
            default -> false;
        };
    }

    public static BlockStatePropertyBridge vanillaDefaults() {
        return VANILLA_DEFAULTS;
    }

    private static BlockStatePropertyBridge createVanillaDefaults() {
        BlockStatePropertyBridge bridge = new BlockStatePropertyBridge();
        bridge.mapIdentifier("minecraft:snow", "minecraft:snow_layer");
        bridge.mapIdentifier("minecraft:snow_block", "minecraft:snow");
        bridge.mapIdentifier("minecraft:cobblestone_stairs", "minecraft:stone_stairs");
        bridge.mapIdentifier("minecraft:stone_stairs", "minecraft:normal_stone_stairs");
        bridge.mapIdentifier("minecraft:spawner", "minecraft:mob_spawner");
        bridge.mapIdentifier("minecraft:big_dripleaf_stem", "minecraft:big_dripleaf");
        bridge.mapIdentifier("minecraft:small_dripleaf", "minecraft:small_dripleaf_block");
        bridge.mapIdentifier("minecraft:flowering_azalea_leaves", "minecraft:azalea_leaves_flowered");
        bridge.mapIdentifier("minecraft:cobweb", "minecraft:web");
        bridge.mapIdentifier("minecraft:sugar_cane", "minecraft:reeds");
        bridge.mapIdentifier("minecraft:bricks", "minecraft:brick_block");
        for (int i = 0; i < 4; i++) {
            bridge.mapPropertyValue("minecraft:sea_pickle", "pickles", Integer.toString(i + 1),
                    "cluster_count", Integer.toString(i));
        }
        // BlockCoralWallFan.getBlockFace() returns the outward face, opposite the support.
        for (String coral : Set.of("brain", "bubble", "fire", "horn", "tube")) {
            String id = "minecraft:" + coral + "_coral_wall_fan";
            bridge.mapPropertyValue(id, "facing", "west", "coral_direction", "0");
            bridge.mapPropertyValue(id, "facing", "east", "coral_direction", "1");
            bridge.mapPropertyValue(id, "facing", "north", "coral_direction", "2");
            bridge.mapPropertyValue(id, "facing", "south", "coral_direction", "3");
        }
        bridge.mapIdentifier("minecraft:magma_block", "minecraft:magma");
        bridge.mapIdentifier("minecraft:tall_seagrass", "minecraft:seagrass");
        bridge.mapIdentifier("minecraft:kelp_plant", "minecraft:kelp");
        bridge.mapIdentifier("minecraft:beetroots", "minecraft:beetroot");
        bridge.mapIdentifier("minecraft:melon", "minecraft:melon_block");
        bridge.mapIdentifier("minecraft:terracotta", "minecraft:hardened_clay");
        bridge.mapIdentifier("minecraft:rooted_dirt", "minecraft:dirt_with_roots");
        bridge.mapIdentifier("minecraft:dead_bush", "minecraft:deadbush");
        bridge.mapIdentifier("minecraft:lily_pad", "minecraft:waterlily");
        bridge.mapIdentifier("minecraft:cave_vines_plant", "minecraft:cave_vines");
        bridge.mapIdentifier("minecraft:oak_sign", "minecraft:standing_sign");
        for (String wood : Set.of("spruce", "birch", "jungle", "acacia", "mangrove", "cherry", "pale_oak", "bamboo", "crimson", "warped", "poplar")) {
            bridge.mapIdentifier("minecraft:" + wood + "_sign", "minecraft:" + wood + "_standing_sign");
        }
        bridge.mapIdentifier("minecraft:dark_oak_sign", "minecraft:darkoak_standing_sign");
        bridge.hideProperty("minecraft:chest", "type", "single");
        bridge.hideProperty("minecraft:campfire", "signal_fire", "true");
        bridge.hideProperty("minecraft:pale_moss_carpet", "bottom", "false");
        bridge.hideProperty("minecraft:grass_block", "snowy", "true");
        bridge.hideProperty("minecraft:bamboo", "age", "1");
        for (String mushroom : Set.of("minecraft:brown_mushroom_block", "minecraft:red_mushroom_block", "minecraft:mushroom_stem")) {
            for (String face : Set.of("up", "down", "north", "east", "south", "west")) {
                bridge.hideProperty(mushroom, face, "false");
            }
        }
        bridge.hideProperty("minecraft:snow", "covered_bit", "false");
        return bridge;
    }

    public synchronized void mapIdentifier(String terraId, String pnxId) {
        requireId(terraId);
        requireId(pnxId);
        String previous = identifiers.putIfAbsent(terraId, pnxId);
        if (previous != null && !previous.equals(pnxId)) {
            throw new IllegalArgumentException("Conflicting block identifier alias for " + terraId
                    + ": " + previous + " versus " + pnxId);
        }
        if (previous == null) {
            reverseIdentifiers.merge(pnxId, Optional.of(terraId), (old, added) -> Optional.empty());
        }
    }

    /** Resolve the exact PNX-facing identifier for a Terra block name. */
    public synchronized String toPnxIdentifier(String terraId) {
        requireId(terraId);
        return identifiers.getOrDefault(terraId, terraId);
    }

    /** Return the Terra-facing identifier for a PNX block ID, rejecting ambiguous reverse aliases. */
    public synchronized String toTerraIdentifier(String pnxId) {
        requireId(pnxId);
        var alias = reverseIdentifiers.get(pnxId);
        if (alias == null) return pnxId;
        if (alias.isEmpty()) throw new IllegalStateException("Ambiguous reverse block identifier alias for " + pnxId);
        return alias.get();
    }

    public synchronized void mapPropertyValue(String terraBlock, String terraProperty, String terraValue,
                                               String pnxProperty, String pnxValue) {
        requireId(terraBlock);
        if (!CanonicalBlockState.validProperty(terraProperty) || !CanonicalBlockState.validProperty(pnxProperty)
                || terraValue == null || terraValue.isBlank()
                || pnxValue == null || pnxValue.isBlank()) {
            throw new IllegalArgumentException("Invalid property alias");
        }
        Map<String, String> aliases = propertyAliases.computeIfAbsent(
                new PropertyKey(terraBlock, terraProperty, terraValue), ignored -> new HashMap<>());
        String previous = aliases.putIfAbsent(pnxProperty, pnxValue);
        if (previous != null && !previous.equals(pnxValue)) {
            throw new IllegalArgumentException("Conflicting property value alias for "
                    + terraBlock + "[" + terraProperty + "=" + terraValue + "]");
        }
        if (previous == null) {
            reverseProperties.merge(new PropertyKey(terraBlock, pnxProperty, pnxValue),
                    Optional.of(Map.entry(terraProperty, terraValue)), (old, added) -> Optional.empty());
        }
    }

    public synchronized CanonicalBlockState translate(CanonicalBlockState terra,
                                                        Set<String> pnxPropertyNames,
                                                        Map<String, Set<String>> pnxAllowedValues) {
        return translateInternal(terra, null, pnxPropertyNames, pnxAllowedValues);
    }

    /** Strict overload: the target block identifier must exist in the pinned PNX registry. */
    public synchronized CanonicalBlockState translate(CanonicalBlockState terra,
                                                        Set<String> pnxBlockIdentifiers,
                                                        Set<String> pnxPropertyNames,
                                                        Map<String, Set<String>> pnxAllowedValues) {
        Objects.requireNonNull(pnxBlockIdentifiers, "pnxBlockIdentifiers");
        return translateInternal(terra, pnxBlockIdentifiers, pnxPropertyNames, pnxAllowedValues);
    }

    private CanonicalBlockState translateInternal(CanonicalBlockState terra,
                                                   Set<String> pnxBlockIdentifiers,
                                                   Set<String> pnxPropertyNames,
                                                   Map<String, Set<String>> pnxAllowedValues) {
        Objects.requireNonNull(terra, "terra");
        Objects.requireNonNull(pnxPropertyNames, "pnxPropertyNames");
        Objects.requireNonNull(pnxAllowedValues, "pnxAllowedValues");
        String pnxId = identifiers.getOrDefault(terra.identifier(), terra.identifier());
        if (terra.identifier().equals("minecraft:cave_vines") || terra.identifier().equals("minecraft:cave_vines_plant")) {
            boolean berries = "true".equals(terra.properties().get("berries"));
            if (terra.properties().containsKey("berries") && !berries && !"false".equals(terra.properties().get("berries"))) {
                throw new IllegalArgumentException("Invalid cave vines berries property: " + terra.properties().get("berries"));
            }
            if (berries) {
                pnxId = terra.identifier().endsWith("_plant")
                        ? "minecraft:cave_vines_body_with_berries" : "minecraft:cave_vines_head_with_berries";
            }
        }
        if (pnxBlockIdentifiers != null && !pnxBlockIdentifiers.contains(pnxId)) {
            throw new IllegalArgumentException("PNX block identifier is not registered: " + pnxId);
        }
        TreeMap<String, String> translated = new TreeMap<>();
        if (terra.identifier().equals("minecraft:big_dripleaf")
                || terra.identifier().equals("minecraft:big_dripleaf_stem")) {
            Set<String> headValues = pnxAllowedValues.get("big_dripleaf_head");
            String headValue = terra.identifier().endsWith("_stem") ? "false" : "true";
            if (!pnxPropertyNames.contains("big_dripleaf_head")
                    || headValues == null || !headValues.equals(Set.of("false", "true"))) {
                throw new IllegalArgumentException("PNX big dripleaf schema cannot represent head/stem variants");
            }
            translated.put("big_dripleaf_head", headValue);
        }
        boolean multiface = isMultiface(terra.identifier());
        if (multiface && !terra.properties().isEmpty()
                && !terra.properties().keySet().equals(Set.of("multi_face_direction_bits"))) {
            int bits = 0;
            for (var entry : terra.properties().entrySet()) {
                int bit = MULTIFACE_BITS.indexOf(entry.getKey());
                if (bit < 0 || (!entry.getValue().equals("true") && !entry.getValue().equals("false"))) {
                    throw new IllegalArgumentException("Invalid multi-face property for " + terra.identifier() + ": " + entry);
                }
                if (entry.getValue().equals("true")) bits |= 1 << bit;
            }
            String mask = Integer.toString(bits);
            if (!pnxPropertyNames.contains("multi_face_direction_bits")
                    || !pnxAllowedValues.getOrDefault("multi_face_direction_bits", Set.of()).contains(mask)) {
                throw new IllegalArgumentException("PNX schema cannot represent multi-face mask " + mask);
            }
            translated.put("multi_face_direction_bits", mask);
        }
        if (terra.identifier().equals("minecraft:vine")
                && !terra.properties().keySet().equals(Set.of("vine_direction_bits"))) {
            int faceBits = 0;
            for (var entry : terra.properties().entrySet()) {
                int bit = VINE_BITS.indexOf(entry.getKey());
                if (bit < 0 || (!entry.getValue().equals("true") && !entry.getValue().equals("false"))) {
                    throw new IllegalArgumentException("Invalid vine face property: " + entry);
                }
                if (entry.getValue().equals("true")) faceBits |= 1 << bit;
            }
            String mask = Integer.toString(faceBits);
            if (!pnxPropertyNames.contains("vine_direction_bits")
                    || !pnxAllowedValues.getOrDefault("vine_direction_bits", Set.of()).contains(mask)) {
                throw new IllegalArgumentException("PNX schema cannot represent vine mask " + mask);
            }
            translated.put("vine_direction_bits", mask);
        }
        for (var entry : terra.properties().entrySet()) {
            if ((terra.identifier().equals("minecraft:cave_vines") || terra.identifier().equals("minecraft:cave_vines_plant"))
                    && entry.getKey().equals("berries")) continue;
            if (terra.identifier().endsWith("_leaves") && entry.getKey().equals("distance")) {
                try {
                    int distance = Integer.parseInt(entry.getValue());
                    if (distance < 1 || distance > 7) throw new NumberFormatException();
                } catch (NumberFormatException invalidDistance) {
                    throw new IllegalArgumentException("Invalid Java leaves distance: " + entry.getValue(), invalidDistance);
                }
                continue;
            }
            if (multiface && MULTIFACE_BITS.contains(entry.getKey())) continue;
            if (terra.identifier().equals("minecraft:vine")
                    && VINE_BITS.contains(entry.getKey())) continue;
            String hiddenDefault = hiddenProperties.get(new HiddenPropertyKey(terra.identifier(), entry.getKey()));
            if (hiddenDefault != null) {
                if (!hiddenDefault.equals(entry.getValue())) {
                    throw new IllegalArgumentException("Cannot represent non-default Terra-only property "
                            + terra.identifier() + "[" + entry.getKey() + "=" + entry.getValue() + "]");
                }
                continue;
            }
            String targetName = entry.getKey();
            String targetValue = entry.getValue();
            Map<String, String> aliases = propertyAliases.get(
                    new PropertyKey(terra.identifier(), entry.getKey(), entry.getValue()));
            if (aliases != null && !aliases.isEmpty()) {
                if (aliases.size() != 1) {
                    throw new IllegalArgumentException("Ambiguous property mapping for " + entry.getKey());
                }
                var alias = aliases.entrySet().iterator().next();
                targetName = alias.getKey();
                targetValue = alias.getValue();
            }
            if (!pnxPropertyNames.contains(targetName)) {
                throw new IllegalArgumentException("PNX block " + pnxId + " has no property " + targetName);
            }
            Set<String> allowed = pnxAllowedValues.get(targetName);
            if (allowed == null || !allowed.contains(targetValue)) {
                throw new IllegalArgumentException("PNX property value is not registered: "
                        + targetName + "=" + targetValue);
            }
            if (translated.put(targetName, targetValue) != null) {
                throw new IllegalArgumentException("Property mapping collision: " + targetName);
            }
        }
        return new CanonicalBlockState(pnxId, translated);
    }



    /** Mark a PNX-only property as omitted from Terra serialization when it is at its default. */
    public synchronized void hideProperty(String terraBlock, String pnxProperty, String defaultValue) {
        requireId(terraBlock);
        if (!CanonicalBlockState.validProperty(pnxProperty)
                || defaultValue == null || defaultValue.isBlank()) {
            throw new IllegalArgumentException("Invalid hidden property declaration");
        }
        HiddenPropertyKey key = new HiddenPropertyKey(terraBlock, pnxProperty);
        String previous = hiddenProperties.putIfAbsent(key, defaultValue);
        if (previous != null && !previous.equals(defaultValue)) {
            throw new IllegalArgumentException("Conflicting hidden property default for " + terraBlock
                    + "[" + pnxProperty + "]");
        }
    }


    /** Translate one Terra property value to its PNX property name/value pair. */
    public synchronized Map.Entry<String, String> toPnxProperty(String terraBlock, String terraProperty,
                                                                  String terraValue) {
        requireId(terraBlock);
        if (!CanonicalBlockState.validProperty(terraProperty)
                || terraValue == null || terraValue.isBlank()) {
            throw new IllegalArgumentException("Invalid Terra property");
        }
        Map<String, String> aliases = propertyAliases.get(
                new PropertyKey(terraBlock, terraProperty, terraValue));
        if (aliases == null || aliases.isEmpty()) return Map.entry(terraProperty, terraValue);
        if (aliases.size() != 1) {
            throw new IllegalArgumentException("Ambiguous property mapping for " + terraBlock
                    + "[" + terraProperty + "=" + terraValue + "]");
        }
        return Map.Entry.copyOf(aliases.entrySet().iterator().next());
    }

    /** Reverse a PNX property name/value to the Terra-facing alias, if one was registered. */
    public synchronized Map.Entry<String, String> toTerraProperty(String pnxBlockId, String pnxPropertyName,
                                                                    String pnxValue) {
        requireId(pnxBlockId);
        return toTerraProperty(pnxBlockId, toTerraIdentifier(pnxBlockId), pnxPropertyName, pnxValue);
    }

    /** Reverse a PNX property using the Terra identifier resolved from the full state. */
    public synchronized Map.Entry<String, String> toTerraProperty(String pnxBlockId, String terraBlock,
                                                                    String pnxPropertyName, String pnxValue) {
        requireId(pnxBlockId);
        requireId(terraBlock);
        if (!CanonicalBlockState.validProperty(pnxPropertyName)
                || pnxValue == null || pnxValue.isBlank()) {
            throw new IllegalArgumentException("Invalid PNX property");
        }
        String hiddenDefault = hiddenProperties.get(new HiddenPropertyKey(terraBlock, pnxPropertyName));
        if (hiddenDefault != null) {
            if (hiddenDefault.equals(pnxValue)) return null;
            throw new IllegalStateException("Cannot serialize non-default PNX-only property "
                    + terraBlock + "[" + pnxPropertyName + "=" + pnxValue + "]");
        }
        var alias = reverseProperties.get(new PropertyKey(terraBlock, pnxPropertyName, pnxValue));
        if (alias == null) return Map.entry(pnxPropertyName, pnxValue);
        if (alias.isEmpty()) {
            throw new IllegalStateException("Ambiguous reverse property alias for "
                    + pnxBlockId + "[" + pnxPropertyName + "=" + pnxValue + "]");
        }
        return alias.get();
    }

    private static void requireId(String id) {
        if (!CanonicalBlockState.validIdentifier(id)) {
            throw new IllegalArgumentException("Invalid namespaced identifier: " + id);
        }
    }

    private record PropertyKey(String block, String property, String value) { }
    private record HiddenPropertyKey(String block, String property) { }
}
