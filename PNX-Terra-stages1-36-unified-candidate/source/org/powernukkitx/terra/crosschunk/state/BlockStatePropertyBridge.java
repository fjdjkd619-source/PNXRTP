package org.powernukkitx.terra.crosschunk.state;

import java.util.*;

/**
 * Fail-closed Terra-to-PNX identifier/property compatibility table.
 * Every non-identity mapping is explicit; conflicting registrations are rejected.
 */
public final class BlockStatePropertyBridge {
    private final Map<String,String> identifiers = new HashMap<>();
    private final Map<PropertyKey,Map<String,String>> propertyAliases = new HashMap<>();
    private final Map<HiddenPropertyKey, String> hiddenProperties = new HashMap<>();

    /** Known Terra-facing names already used by the pinned PNX adapter. */
    private static final BlockStatePropertyBridge VANILLA_DEFAULTS = createVanillaDefaults();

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
        bridge.mapIdentifier("minecraft:flowering_azalea_leaves", "minecraft:azalea_leaves_flowered");
        bridge.mapIdentifier("minecraft:cobweb", "minecraft:web");
        bridge.mapIdentifier("minecraft:sugar_cane", "minecraft:reeds");
        bridge.hideProperty("minecraft:chest", "type", "single");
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
    }


    /** Resolve the exact PNX-facing identifier for a Terra block name. */
    public synchronized String toPnxIdentifier(String terraId) {
        requireId(terraId);
        return identifiers.getOrDefault(terraId, terraId);
    }

    /** Return the Terra-facing identifier for a PNX block ID, rejecting ambiguous reverse aliases. */
    public synchronized String toTerraIdentifier(String pnxId) {
        requireId(pnxId);
        String result = null;
        for (Map.Entry<String, String> entry : identifiers.entrySet()) {
            if (!entry.getValue().equals(pnxId)) continue;
            if (result != null && !result.equals(entry.getKey())) {
                throw new IllegalStateException("Ambiguous reverse block identifier alias for " + pnxId);
            }
            result = entry.getKey();
        }
        return result == null ? pnxId : result;
    }

    public synchronized void mapPropertyValue(String terraBlock, String terraProperty, String terraValue,
                                               String pnxProperty, String pnxValue) {
        requireId(terraBlock);
        if (!terraProperty.matches("(?:[a-z0-9_.-]+:)?[a-z0-9_]+") || !pnxProperty.matches("(?:[a-z0-9_.-]+:)?[a-z0-9_]+")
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
        if (pnxBlockIdentifiers != null && !pnxBlockIdentifiers.contains(pnxId)) {
            throw new IllegalArgumentException("PNX block identifier is not registered: " + pnxId);
        }
        TreeMap<String, String> translated = new TreeMap<>();
        if (terra.identifier().equals("minecraft:sculk_vein")) {
            int faceBits = 0;
            Map<String, Integer> faces = Map.of("down", 0, "up", 1, "south", 2, "west", 3, "north", 4, "east", 5);
            for (var entry : terra.properties().entrySet()) {
                Integer bit = faces.get(entry.getKey());
                if (bit == null || (!entry.getValue().equals("true") && !entry.getValue().equals("false"))) {
                    throw new IllegalArgumentException("Invalid sculk vein face property: " + entry);
                }
                if (entry.getValue().equals("true")) faceBits |= 1 << bit;
            }
            translated.put("multi_face_direction_bits", Integer.toString(faceBits));
        }
        for (var entry : terra.properties().entrySet()) {
            if (terra.identifier().endsWith("_leaves") && entry.getKey().equals("distance")) {
                try {
                    int distance = Integer.parseInt(entry.getValue());
                    if (distance < 1 || distance > 7) throw new NumberFormatException();
                } catch (NumberFormatException invalidDistance) {
                    throw new IllegalArgumentException("Invalid Java leaves distance: " + entry.getValue(), invalidDistance);
                }
                continue;
            }
            if (terra.identifier().equals("minecraft:sculk_vein")
                    && Set.of("down", "up", "south", "west", "north", "east").contains(entry.getKey())) continue;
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
        if (pnxProperty == null || !pnxProperty.matches("(?:[a-z0-9_.-]+:)?[a-z0-9_]+")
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
        if (terraProperty == null || !terraProperty.matches("(?:[a-z0-9_.-]+:)?[a-z0-9_]+")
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
        return aliases.entrySet().iterator().next();
    }

    /** Reverse a PNX property name/value to the Terra-facing alias, if one was registered. */
    public synchronized Map.Entry<String, String> toTerraProperty(String pnxBlockId, String pnxPropertyName,
                                                                    String pnxValue) {
        requireId(pnxBlockId);
        if (pnxPropertyName == null || !pnxPropertyName.matches("(?:[a-z0-9_.-]+:)?[a-z0-9_]+")
                || pnxValue == null || pnxValue.isBlank()) {
            throw new IllegalArgumentException("Invalid PNX property");
        }
        String terraBlock = toTerraIdentifier(pnxBlockId);
        String hiddenDefault = hiddenProperties.get(new HiddenPropertyKey(terraBlock, pnxPropertyName));
        if (hiddenDefault != null) {
            if (hiddenDefault.equals(pnxValue)) return null;
            throw new IllegalStateException("Cannot serialize non-default PNX-only property "
                    + terraBlock + "[" + pnxPropertyName + "=" + pnxValue + "]");
        }
        String terraName = null;
        String terraValue = null;
        for (Map.Entry<PropertyKey, Map<String, String>> entry : propertyAliases.entrySet()) {
            PropertyKey key = entry.getKey();
            if (!key.block().equals(terraBlock)) continue;
            String mappedValue = entry.getValue().get(pnxPropertyName);
            if (!Objects.equals(mappedValue, pnxValue)) continue;
            if (terraName != null && (!terraName.equals(key.property()) || !terraValue.equals(key.value()))) {
                throw new IllegalStateException("Ambiguous reverse property alias for "
                        + pnxBlockId + "[" + pnxPropertyName + "=" + pnxValue + "]");
            }
            terraName = key.property();
            terraValue = key.value();
        }
        return terraName == null ? Map.entry(pnxPropertyName, pnxValue) : Map.entry(terraName, terraValue);
    }

    private static void requireId(String id) {
        if (id == null || !id.matches("[a-z0-9_.-]+:[a-z0-9_./-]+")) {
            throw new IllegalArgumentException("Invalid namespaced identifier: " + id);
        }
    }

    private record PropertyKey(String block, String property, String value) { }
    private record HiddenPropertyKey(String block, String property) { }
}
