package org.powernukkitx.terra.delegate;

import org.powernukkitx.block.BlockAir;
import org.powernukkitx.block.BlockProperties;
import org.powernukkitx.block.property.type.BlockPropertyType;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.state.BlockStatePropertyBridge;
import com.dfsek.terra.api.block.BlockType;
import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.block.state.properties.Property;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

/** Terra state view over a canonical PNX state, including explicit property aliases. */
public record PNXBlockStateDelegate(org.powernukkitx.block.BlockState innerBlockState) implements BlockState {
    private static final BlockStatePropertyBridge BLOCK_ALIASES = BlockStatePropertyBridge.vanillaDefaults();
    private static final Map<String, Boolean> REGISTERED_SCHEMAS = new ConcurrentHashMap<>();

    public PNXBlockStateDelegate {
        Objects.requireNonNull(innerBlockState, "innerBlockState");
        String terraId = terraIdentifier(innerBlockState);
        REGISTERED_SCHEMAS.computeIfAbsent(terraId, ignored -> {
            registerSchemaAliases(terraId, Registries.BLOCK.getBlockProperties(innerBlockState.getIdentifier()));
            return Boolean.TRUE;
        });
    }

    private static String terraIdentifier(org.powernukkitx.block.BlockState state) {
        if (state.getIdentifier().equals("minecraft:big_dripleaf")) {
            BlockProperties properties = Registries.BLOCK.getBlockProperties(state.getIdentifier());
            BlockPropertyType<?> head = properties.getPropertyTypeSet().stream()
                    .filter(property -> property.getName().equals("big_dripleaf_head"))
                    .findFirst().orElse(null);
            if (head != null && "false".equalsIgnoreCase(String.valueOf(state.getPropertyValue(head)))) {
                return "minecraft:big_dripleaf_stem";
            }
            return "minecraft:big_dripleaf";
        }
        return BLOCK_ALIASES.toTerraIdentifier(state.getIdentifier());
    }

    /** Reconstructs Terra waterlogged state from PNX's base and fluid layers without loading chunks. */
    public static BlockState fromLayers(org.powernukkitx.block.BlockState base,
                                        org.powernukkitx.block.BlockState fluidLayer) {
        Objects.requireNonNull(base, "base");
        Objects.requireNonNull(fluidLayer, "fluidLayer");
        PNXBlockStateDelegate adapted = new PNXBlockStateDelegate(base);
        if (base.toBlock().getWaterloggingLevel() <= 0) return adapted;
        String fluidId = fluidLayer.getIdentifier();
        boolean waterlogged = fluidId.equals("minecraft:water") || fluidId.equals("minecraft:flowing_water");
        return new Waterlogged(adapted, waterlogged, waterlogged ? fluidLayer : null);
    }

    /** Register only semantic aliases whose target PNX schema proves the expected value domain. */
    public static void registerSchemaAliases(String terraId, BlockProperties properties) {
        Set<String> names = new HashSet<>();
        Map<String, Set<String>> allowed = new HashMap<>();
        for (BlockPropertyType<?> property : properties.getPropertyTypeSet()) {
            names.add(property.getName());
            Set<String> values = new HashSet<>();
            for (Object value : property.getValidValues()) values.add(canonicalValue(value));
            allowed.put(property.getName(), Set.copyOf(values));
        }

        if ((terraId.equals("minecraft:suspicious_sand") || terraId.equals("minecraft:suspicious_gravel"))
                && !names.contains("dusted") && allowed.getOrDefault("brushed_progress", Set.of())
                .equals(Set.of("0", "1", "2", "3"))) {
            for (int stage = 0; stage <= 3; stage++) {
                String value = Integer.toString(stage);
                BLOCK_ALIASES.mapPropertyValue(terraId, "dusted", value, "brushed_progress", value);
            }
        }
        if (!names.contains("axis") && names.contains("pillar_axis")
                && allowed.getOrDefault("pillar_axis", Set.of()).containsAll(Set.of("x", "y", "z"))) {
            for (String axis : Set.of("x", "y", "z")) {
                BLOCK_ALIASES.mapPropertyValue(terraId, "axis", axis, "pillar_axis", axis);
            }
        }
        if (terraId.startsWith("minecraft:") && terraId.endsWith("_stairs")
                && !names.contains("facing") && !names.contains("half")
                && allowed.getOrDefault("weirdo_direction", Set.of()).equals(Set.of("0", "1", "2", "3"))
                && allowed.getOrDefault("upside_down_bit", Set.of()).equals(Set.of("false", "true"))) {
            BLOCK_ALIASES.mapPropertyValue(terraId, "facing", "east", "weirdo_direction", "0");
            BLOCK_ALIASES.mapPropertyValue(terraId, "facing", "west", "weirdo_direction", "1");
            BLOCK_ALIASES.mapPropertyValue(terraId, "facing", "south", "weirdo_direction", "2");
            BLOCK_ALIASES.mapPropertyValue(terraId, "facing", "north", "weirdo_direction", "3");
            BLOCK_ALIASES.mapPropertyValue(terraId, "half", "bottom", "upside_down_bit", "false");
            BLOCK_ALIASES.mapPropertyValue(terraId, "half", "top", "upside_down_bit", "true");
            if (!names.contains("shape") && allowed.getOrDefault("minecraft:corner", Set.of())
                    .equals(Set.of("none", "inner_left", "inner_right", "outer_left", "outer_right"))) {
                BLOCK_ALIASES.mapPropertyValue(terraId, "shape", "straight", "minecraft:corner", "none");
                for (String corner : Set.of("inner_left", "inner_right", "outer_left", "outer_right")) {
                    BLOCK_ALIASES.mapPropertyValue(terraId, "shape", corner, "minecraft:corner", corner);
                }
            }
        }
        if (terraId.startsWith("minecraft:") && terraId.endsWith("_wall")
                && !names.contains("up") && allowed.getOrDefault("wall_post_bit", Set.of()).equals(Set.of("false", "true"))) {
            for (String direction : Set.of("east", "west", "north", "south")) {
                String target = "wall_connection_type_" + direction;
                if (!names.contains(direction) && allowed.getOrDefault(target, Set.of()).equals(Set.of("none", "short", "tall"))) {
                    BLOCK_ALIASES.mapPropertyValue(terraId, direction, "none", target, "none");
                    BLOCK_ALIASES.mapPropertyValue(terraId, direction, "low", target, "short");
                    BLOCK_ALIASES.mapPropertyValue(terraId, direction, "tall", target, "tall");
                }
            }
            BLOCK_ALIASES.mapPropertyValue(terraId, "up", "false", "wall_post_bit", "false");
            BLOCK_ALIASES.mapPropertyValue(terraId, "up", "true", "wall_post_bit", "true");
        }
        if (terraId.equals("minecraft:iron_bars")) {
            for (String direction : Set.of("east", "west", "north", "south")) {
                String target = "minecraft:connection_" + direction;
                if (!names.contains(direction) && allowed.getOrDefault(target, Set.of()).equals(Set.of("false", "true"))) {
                    BLOCK_ALIASES.mapPropertyValue(terraId, direction, "false", target, "false");
                    BLOCK_ALIASES.mapPropertyValue(terraId, direction, "true", target, "true");
                }
            }
        }
        if (terraId.startsWith("minecraft:") && terraId.endsWith("_slab")
                && !names.contains("type") && allowed.getOrDefault("minecraft:vertical_half", Set.of()).equals(Set.of("bottom", "top"))) {
            BLOCK_ALIASES.mapPropertyValue(terraId, "type", "bottom", "minecraft:vertical_half", "bottom");
            BLOCK_ALIASES.mapPropertyValue(terraId, "type", "top", "minecraft:vertical_half", "top");
        }
        if (!names.contains("half") && allowed.getOrDefault("upper_block_bit", Set.of()).equals(Set.of("false", "true"))) {
            BLOCK_ALIASES.mapPropertyValue(terraId, "half", "lower", "upper_block_bit", "false");
            BLOCK_ALIASES.mapPropertyValue(terraId, "half", "upper", "upper_block_bit", "true");
        }
        if (!names.contains("facing") && allowed.getOrDefault("minecraft:cardinal_direction", Set.of())
                .equals(Set.of("east", "west", "north", "south"))) {
            for (String direction : Set.of("east", "west", "north", "south")) {
                BLOCK_ALIASES.mapPropertyValue(terraId, "facing", direction, "minecraft:cardinal_direction", direction);
            }
        }
        if ((terraId.equals("minecraft:bee_nest") || terraId.equals("minecraft:bee_hive"))
                && !names.contains("facing")
                && allowed.getOrDefault("direction", Set.of()).equals(Set.of("0", "1", "2", "3"))) {
            BLOCK_ALIASES.mapPropertyValue(terraId, "facing", "south", "direction", "0");
            BLOCK_ALIASES.mapPropertyValue(terraId, "facing", "west", "direction", "1");
            BLOCK_ALIASES.mapPropertyValue(terraId, "facing", "north", "direction", "2");
            BLOCK_ALIASES.mapPropertyValue(terraId, "facing", "east", "direction", "3");
        }
        if (terraId.equals("minecraft:cocoa") && !names.contains("facing")
                && allowed.getOrDefault("direction", Set.of()).equals(Set.of("0", "1", "2", "3"))) {
            // Bedrock's cocoa direction uses the same cardinal mapping as PNX's BlockCocoa.
            BLOCK_ALIASES.mapPropertyValue(terraId, "facing", "south", "direction", "0");
            BLOCK_ALIASES.mapPropertyValue(terraId, "facing", "west", "direction", "1");
            BLOCK_ALIASES.mapPropertyValue(terraId, "facing", "north", "direction", "2");
            BLOCK_ALIASES.mapPropertyValue(terraId, "facing", "east", "direction", "3");
        }
        if (terraId.equals("minecraft:pink_petals") || terraId.equals("minecraft:wildflowers")) {
            if (!names.contains("facing") && allowed.getOrDefault("minecraft:cardinal_direction", Set.of())
                    .equals(Set.of("east", "west", "north", "south"))) {
                for (String direction : Set.of("east", "west", "north", "south")) {
                    BLOCK_ALIASES.mapPropertyValue(terraId, "facing", direction, "minecraft:cardinal_direction", direction);
                }
            }
            if (!names.contains("flower_amount") && allowed.getOrDefault("growth", Set.of())
                    .containsAll(Set.of("0", "1", "2", "3"))) {
                for (int amount = 1; amount <= 4; amount++) {
                    BLOCK_ALIASES.mapPropertyValue(terraId, "flower_amount", Integer.toString(amount),
                            "growth", Integer.toString(amount - 1));
                }
            }
        }
        if (terraId.equals("minecraft:leaf_litter") && !names.contains("segment_amount")
                && allowed.getOrDefault("growth", Set.of()).containsAll(Set.of("0", "1", "2", "3"))) {
            for (int amount = 1; amount <= 4; amount++) {
                BLOCK_ALIASES.mapPropertyValue(terraId, "segment_amount", Integer.toString(amount),
                        "growth", Integer.toString(amount - 1));
            }
        }
        if (terraId.equals("minecraft:big_dripleaf")
                && allowed.getOrDefault("big_dripleaf_tilt", Set.of())
                .equals(Set.of("none", "unstable", "partial_tilt", "full_tilt"))) {
            BLOCK_ALIASES.mapPropertyValue(terraId, "tilt", "none", "big_dripleaf_tilt", "none");
            BLOCK_ALIASES.mapPropertyValue(terraId, "tilt", "unstable", "big_dripleaf_tilt", "unstable");
            BLOCK_ALIASES.mapPropertyValue(terraId, "tilt", "partial", "big_dripleaf_tilt", "partial_tilt");
            BLOCK_ALIASES.mapPropertyValue(terraId, "tilt", "full", "big_dripleaf_tilt", "full_tilt");
        }
        if ((terraId.equals("minecraft:amethyst_cluster")
                || terraId.equals("minecraft:small_amethyst_bud")
                || terraId.equals("minecraft:medium_amethyst_bud")
                || terraId.equals("minecraft:large_amethyst_bud"))
                && !names.contains("facing")
                && allowed.getOrDefault("minecraft:block_face", Set.of())
                .equals(Set.of("down", "up", "north", "south", "west", "east"))) {
            for (String face : Set.of("down", "up", "north", "south", "west", "east")) {
                BLOCK_ALIASES.mapPropertyValue(terraId, "facing", face, "minecraft:block_face", face);
            }
        }
        if (terraId.equals("minecraft:ladder") && !names.contains("facing")
                && allowed.getOrDefault("facing_direction", Set.of()).equals(Set.of("0", "1", "2", "3", "4", "5"))) {
            BLOCK_ALIASES.mapPropertyValue(terraId, "facing", "north", "facing_direction", "3");
            BLOCK_ALIASES.mapPropertyValue(terraId, "facing", "south", "facing_direction", "2");
            BLOCK_ALIASES.mapPropertyValue(terraId, "facing", "west", "facing_direction", "5");
            BLOCK_ALIASES.mapPropertyValue(terraId, "facing", "east", "facing_direction", "4");
        }
        if (terraId.equals("minecraft:bubble_column") && !names.contains("drag")
                && allowed.getOrDefault("drag_down", Set.of()).equals(Set.of("false", "true"))) {
            BLOCK_ALIASES.mapPropertyValue(terraId, "drag", "false", "drag_down", "false");
            BLOCK_ALIASES.mapPropertyValue(terraId, "drag", "true", "drag_down", "true");
        }
        if (terraId.equals("minecraft:bamboo")) {
            if (!names.contains("stage") && allowed.getOrDefault("age_bit", Set.of()).equals(Set.of("false", "true"))) {
                BLOCK_ALIASES.mapPropertyValue(terraId, "stage", "0", "age_bit", "false");
                BLOCK_ALIASES.mapPropertyValue(terraId, "stage", "1", "age_bit", "true");
            }
            if (!names.contains("leaves") && allowed.getOrDefault("bamboo_leaf_size", Set.of())
                    .equals(Set.of("no_leaves", "small_leaves", "large_leaves"))) {
                BLOCK_ALIASES.mapPropertyValue(terraId, "leaves", "none", "bamboo_leaf_size", "no_leaves");
                BLOCK_ALIASES.mapPropertyValue(terraId, "leaves", "small", "bamboo_leaf_size", "small_leaves");
                BLOCK_ALIASES.mapPropertyValue(terraId, "leaves", "large", "bamboo_leaf_size", "large_leaves");
            }
        }
        if (terraId.equals("minecraft:pointed_dripstone")) {
            if (!names.contains("vertical_direction") && allowed.getOrDefault("hanging", Set.of()).equals(Set.of("false", "true"))) {
                BLOCK_ALIASES.mapPropertyValue(terraId, "vertical_direction", "up", "hanging", "false");
                BLOCK_ALIASES.mapPropertyValue(terraId, "vertical_direction", "down", "hanging", "true");
            }
            if (!names.contains("thickness") && allowed.getOrDefault("dripstone_thickness", Set.of())
                    .equals(Set.of("base", "frustum", "merge", "middle", "tip"))) {
                for (String thickness : Set.of("base", "frustum", "middle", "tip")) {
                    BLOCK_ALIASES.mapPropertyValue(terraId, "thickness", thickness, "dripstone_thickness", thickness);
                }
                BLOCK_ALIASES.mapPropertyValue(terraId, "thickness", "tip_merge", "dripstone_thickness", "merge");
            }
        }
        if (terraId.equals("minecraft:campfire") && !names.contains("lit")
                && allowed.getOrDefault("extinguished", Set.of()).equals(Set.of("false", "true"))) {
            BLOCK_ALIASES.mapPropertyValue(terraId, "lit", "true", "extinguished", "false");
            BLOCK_ALIASES.mapPropertyValue(terraId, "lit", "false", "extinguished", "true");
        }
        if (terraId.equals("minecraft:tall_seagrass") && !names.contains("half")
                && allowed.getOrDefault("sea_grass_type", Set.of()).equals(Set.of("default", "double_top", "double_bot"))) {
            BLOCK_ALIASES.mapPropertyValue(terraId, "half", "lower", "sea_grass_type", "double_bot");
            BLOCK_ALIASES.mapPropertyValue(terraId, "half", "upper", "sea_grass_type", "double_top");
        }
        if (terraId.endsWith("_sign") && !terraId.endsWith("_wall_sign") && !names.contains("rotation")
                && allowed.getOrDefault("ground_sign_direction", Set.of()).size() == 16) {
            for (int rotation = 0; rotation <= 15; rotation++) {
                String value = Integer.toString(rotation);
                if (allowed.get("ground_sign_direction").contains(value)) {
                    BLOCK_ALIASES.mapPropertyValue(terraId, "rotation", value, "ground_sign_direction", value);
                }
            }
        }
        if (terraId.equals("minecraft:pale_moss_carpet")) {
            for (String direction : Set.of("north", "east", "south", "west")) {
                String pnxProperty = "pale_moss_carpet_side_" + direction;
                if (!names.contains(direction) && allowed.getOrDefault(pnxProperty, Set.of())
                        .equals(Set.of("none", "short", "tall"))) {
                    BLOCK_ALIASES.mapPropertyValue(terraId, direction, "none", pnxProperty, "none");
                    BLOCK_ALIASES.mapPropertyValue(terraId, direction, "low", pnxProperty, "short");
                    BLOCK_ALIASES.mapPropertyValue(terraId, direction, "tall", pnxProperty, "tall");
                }
            }
        }
        // Exact Java-to-Bedrock growth values from pinned PNX mappings/blocks.json.
        // A shared 0..7 native property is not evidence that Java age is 0..7 or
        // that the age-to-growth conversion is an identity mapping.
        int[] cropGrowth = switch (terraId) {
            case "minecraft:beetroots" -> new int[]{0, 3, 4, 7};
            case "minecraft:pitcher_crop" -> new int[]{0, 1, 3, 5, 7};
            case "minecraft:torchflower_crop" -> new int[]{0, 4};
            case "minecraft:sweet_berry_bush" -> new int[]{0, 1, 2, 3};
            case "minecraft:shelf_mushroom" -> new int[]{0, 1};
            default -> null;
        };
        if (cropGrowth != null && !names.contains("age")) {
            for (int age = 0; age < cropGrowth.length; age++) {
                String value = Integer.toString(cropGrowth[age]);
                if (!allowed.getOrDefault("growth", Set.of()).contains(value)) {
                    throw new IllegalStateException("PNX growth schema does not represent " + terraId + " age=" + age);
                }
                BLOCK_ALIASES.mapPropertyValue(terraId, "age", Integer.toString(age), "growth", value);
            }
        }
        // Flower/leaf piles use a 1..4 amount instead of crop age.
        if (cropGrowth == null && terraId.startsWith("minecraft:")
                && !Set.of("minecraft:pink_petals", "minecraft:wildflowers", "minecraft:leaf_litter").contains(terraId)
                && !names.contains("age")
                && allowed.getOrDefault("growth", Set.of()).equals(Set.of("0", "1", "2", "3", "4", "5", "6", "7"))) {
            for (int age = 0; age <= 7; age++) {
                String value = Integer.toString(age);
                BLOCK_ALIASES.mapPropertyValue(terraId, "age", value, "growth", value);
            }
        }
        if (terraId.equals("minecraft:sugar_cane") && !names.contains("age")
                && allowed.getOrDefault("age_16", Set.of()).size() == 16) {
            for (int age = 0; age <= 15; age++) {
                String value = Integer.toString(age);
                if (allowed.get("age_16").contains(value)) {
                    BLOCK_ALIASES.mapPropertyValue(terraId, "age", value, "age_16", value);
                }
            }
        }
        if (terraId.equals("minecraft:kelp") && !names.contains("age")
                && allowed.getOrDefault("kelp_age", Set.of()).size() == 26) {
            for (int age = 0; age <= 25; age++) {
                String value = Integer.toString(age);
                if (allowed.get("kelp_age").contains(value)) {
                    BLOCK_ALIASES.mapPropertyValue(terraId, "age", value, "kelp_age", value);
                }
            }
        }
        if (terraId.endsWith("_leaves") && !names.contains("persistent")
                && allowed.getOrDefault("persistent_bit", Set.of()).equals(Set.of("false", "true"))) {
            BLOCK_ALIASES.mapPropertyValue(terraId, "persistent", "false", "persistent_bit", "false");
            BLOCK_ALIASES.mapPropertyValue(terraId, "persistent", "true", "persistent_bit", "true");
        }
        if ((terraId.equals("minecraft:water") || terraId.equals("minecraft:lava"))
                && !names.contains("level") && names.contains("liquid_depth")) {
            Set<String> values = allowed.getOrDefault("liquid_depth", Set.of());
            for (int level = 0; level <= 15; level++) {
                String value = Integer.toString(level);
                if (values.contains(value)) {
                    BLOCK_ALIASES.mapPropertyValue(terraId, "level", value, "liquid_depth", value);
                }
            }
        }
        if (terraId.equals("minecraft:snow") && !names.contains("layers") && names.contains("height")) {
            Set<String> values = allowed.getOrDefault("height", Set.of());
            for (int layers = 1; layers <= 8; layers++) {
                String target = Integer.toString(layers - 1);
                if (values.contains(target)) {
                    BLOCK_ALIASES.mapPropertyValue(terraId, "layers", Integer.toString(layers), "height", target);
                }
            }
        }
    }

    @Override
    public boolean matches(BlockState blockState) {
        return blockState instanceof PNXBlockStateDelegate other
                && other.innerBlockState.equals(this.innerBlockState);
    }

    /** A Terra state with water explicitly present or absent in PNX's second layer. */
    public static final class Waterlogged implements BlockState {
        private final PNXBlockStateDelegate base;
        private final boolean waterlogged;
        private final org.powernukkitx.block.BlockState waterState;

        /** Wrap a native state, preserving an explicit second-layer water decision. */
        public Waterlogged(PNXBlockStateDelegate base, boolean waterlogged) {
            this(base, waterlogged, null);
        }

        /** Wrap a native state and retain the exact PNX fluid state when read from a world layer. */
        public Waterlogged(PNXBlockStateDelegate base, boolean waterlogged,
                           org.powernukkitx.block.BlockState waterState) {
            this.base = Objects.requireNonNull(base, "base");
            this.waterlogged = waterlogged;
            if (waterState != null && (!waterlogged || !Set.of("minecraft:water", "minecraft:flowing_water")
                    .contains(waterState.getIdentifier()))) {
                throw new IllegalArgumentException("Water state must be a water layer for a waterlogged block");
            }
            this.waterState = waterState;
        }

        /** The native base state, without its separately represented fluid layer. */
        public PNXBlockStateDelegate base() { return base; }
        /** Whether the water layer must be present. */
        public boolean waterlogged() { return waterlogged; }
        /** Exact PNX water state read from layer one, or null when the water state came from Terra intent. */
        public org.powernukkitx.block.BlockState waterState() { return waterState; }

        @Override public boolean matches(BlockState other) {
            return other instanceof Waterlogged state && waterlogged == state.waterlogged
                    && base.matches(state.base) && Objects.equals(waterState, state.waterState);
        }
        private static <T extends Comparable<T>> boolean isWaterProperty(Property<T> property) {
            return property.getID().equals("waterlogged") && property.getType().equals(Boolean.class)
                    && new HashSet<>(property.values()).equals(Set.of(Boolean.FALSE, Boolean.TRUE));
        }
        @Override public <T extends Comparable<T>> boolean has(Property<T> property) {
            return isWaterProperty(property) || base.has(property);
        }
        @Override public <T extends Comparable<T>> T get(Property<T> property) {
            return isWaterProperty(property) ? property.getType().cast(waterlogged) : base.get(property);
        }
        @Override public <T extends Comparable<T>> BlockState set(Property<T> property, T value) {
            if (isWaterProperty(property)) {
                if (!property.values().contains(value)) throw new IllegalArgumentException("Invalid waterlogged value");
                return new Waterlogged(base, (Boolean) value, (Boolean) value ? waterState : null);
            }
            return new Waterlogged((PNXBlockStateDelegate) base.set(property, value), waterlogged, waterState);
        }
        @Override public BlockType getBlockType() { return base.getBlockType(); }
        @Override public String getAsString(boolean properties) {
            String state = base.getAsString(properties);
            if (!properties) return state;
            return state.endsWith("]") ? state.substring(0, state.length() - 1) + ",waterlogged=" + waterlogged + "]"
                    : state + "[waterlogged=" + waterlogged + "]";
        }
        @Override public boolean isAir() { return base.isAir(); }
        @Override public org.powernukkitx.block.BlockState getHandle() { return base.getHandle(); }
    }

    @Override
    public <T extends Comparable<T>> boolean has(Property<T> property) {
        return resolveProperty(property) != null;
    }

    @Override
    public <T extends Comparable<T>> T get(Property<T> property) {
        BlockPropertyType<T> pnxProperty = requireProperty(property);
        String terraBlock = terraIdentifier(innerBlockState);
        if (terraBlock.equals("minecraft:chest") && property.getID().equals("type")) {
            @SuppressWarnings("unchecked") T single = (T) "single";
            return single;
        }
        @SuppressWarnings({"rawtypes", "unchecked"})
        Object pnxValue = innerBlockState.getPropertyValue((BlockPropertyType) pnxProperty);
        String pnxValueName = canonicalValue(pnxValue);
        for (T terraValue : property.values()) {
            Map.Entry<String, String> translated = BLOCK_ALIASES.toPnxProperty(
                    terraBlock, property.getID(), canonicalValue(terraValue));
            if (translated.getKey().equals(pnxProperty.getName())
                    && translated.getValue().equals(pnxValueName)) {
                return terraValue;
            }
        }
        throw new IllegalStateException("PNX value " + pnxValueName + " cannot be represented by Terra property "
                + property.getID() + " for " + terraBlock);
    }

    @Override
    public <T extends Comparable<T>> BlockState set(Property<T> property, T value) {
        BlockPropertyType<T> pnxProperty = requireProperty(property);
        String terraBlock = terraIdentifier(innerBlockState);
        if (terraBlock.equals("minecraft:chest") && property.getID().equals("type")) {
            if (!property.values().contains(value)) throw new IllegalArgumentException("Invalid Java chest type");
            return this;
        }
        Map.Entry<String, String> translated = BLOCK_ALIASES.toPnxProperty(
                terraBlock, property.getID(), canonicalValue(value));
        if (!translated.getKey().equals(pnxProperty.getName())) {
            throw new IllegalArgumentException("Terra property alias resolves to a different PNX property");
        }
        Object pnxValue = null;
        for (Object candidate : pnxProperty.getValidValues()) {
            if (canonicalValue(candidate).equals(translated.getValue())) {
                pnxValue = candidate;
                break;
            }
        }
        if (pnxValue == null) {
            throw new IllegalArgumentException("Unsupported PNX property value " + translated.getValue());
        }
        @SuppressWarnings({"rawtypes", "unchecked"})
        BlockPropertyType.BlockPropertyValue<?, ?, ?> propertyValue =
                ((BlockPropertyType) pnxProperty).tryCreateValue(pnxValue);
        BlockProperties properties = Registries.BLOCK.getBlockProperties(innerBlockState.getIdentifier());
        return new PNXBlockStateDelegate(innerBlockState.setPropertyValue(properties, propertyValue));
    }

    private <T extends Comparable<T>> BlockPropertyType<T> requireProperty(Property<T> property) {
        BlockPropertyType<T> result = resolveProperty(property);
        if (result == null) {
            throw new IllegalArgumentException("PNX block " + innerBlockState.getIdentifier()
                    + " does not expose a compatible Terra property " + property.getID());
        }
        return result;
    }

    @SuppressWarnings("unchecked")
    private <T extends Comparable<T>> BlockPropertyType<T> resolveProperty(Property<T> property) {
        Objects.requireNonNull(property, "property");
        BlockProperties properties = Registries.BLOCK.getBlockProperties(innerBlockState.getIdentifier());
        String terraBlock = terraIdentifier(innerBlockState);
        if (terraBlock.equals("minecraft:chest") && property.getID().equals("type")
                && new HashSet<>(property.values()).equals(Set.of("single", "left", "right"))) {
            @SuppressWarnings("unchecked")
            BlockPropertyType<T> cardinalDirection = (BlockPropertyType<T>) properties.getPropertyTypeSet().stream()
                    .filter(candidate -> candidate.getName().equals("minecraft:cardinal_direction"))
                    .findFirst().orElse(null);
            return cardinalDirection;
        }
        String pnxName = null;
        Set<String> mappedValues = new HashSet<>();
        for (T terraValue : property.values()) {
            Map.Entry<String, String> translated = BLOCK_ALIASES.toPnxProperty(
                    terraBlock, property.getID(), canonicalValue(terraValue));
            if (pnxName == null) pnxName = translated.getKey();
            else if (!pnxName.equals(translated.getKey())) return null;
            if (!mappedValues.add(translated.getValue())) return null;
        }
        if (pnxName == null) return null;

        for (BlockPropertyType<?> candidate : properties.getPropertyTypeSet()) {
            if (!candidate.getName().equals(pnxName)) continue;
            Set<String> pnxValues = new HashSet<>();
            for (Object value : candidate.getValidValues()) pnxValues.add(canonicalValue(value));
            if (pnxValues.equals(mappedValues)) return (BlockPropertyType<T>) candidate;
        }
        return null;
    }

    private static String canonicalValue(Object value) {
        if (value instanceof Enum<?> enumValue) return enumValue.name().toLowerCase(Locale.ROOT);
        return String.valueOf(value).toLowerCase(Locale.ROOT);
    }

    @Override
    public BlockType getBlockType() {
        BlockProperties properties = Registries.BLOCK.getBlockProperties(innerBlockState.getIdentifier());
        return new PNXBlockType(properties.getDefaultState());
    }

    @Override
    public String getAsString(boolean properties) {
        String name = terraIdentifier(innerBlockState);
        if (!properties || innerBlockState.getBlockPropertyValues().isEmpty()) return name;
        List<String> encoded = new ArrayList<>();
        innerBlockState.getBlockPropertyValues().stream()
                .sorted(Comparator.comparing(value -> value.getPropertyType().getName()))
                .forEach(value -> {
                    if (value.getPropertyType().getName().equals("big_dripleaf_head")) return;
                    if (BlockStatePropertyBridge.isMultiface(name)
                            && value.getPropertyType().getName().equals("multi_face_direction_bits")) {
                        int mask = ((Number) value.getValue()).intValue();
                        if (mask < 0 || mask > 63) throw new IllegalStateException("Invalid PNX multiface mask " + mask);
                        for (int bit = 0; bit < BlockStatePropertyBridge.MULTIFACE_BITS.size(); bit++) {
                            encoded.add(BlockStatePropertyBridge.MULTIFACE_BITS.get(bit) + "=" + ((mask & (1 << bit)) != 0));
                        }
                        return;
                    }
                    if (name.equals("minecraft:vine") && value.getPropertyType().getName().equals("vine_direction_bits")) {
                        int mask = ((Number) value.getValue()).intValue();
                        if (mask < 0 || mask > 15) throw new IllegalStateException("Invalid PNX vine mask " + mask);
                        for (int bit = 0; bit < BlockStatePropertyBridge.VINE_BITS.size(); bit++) {
                            encoded.add(BlockStatePropertyBridge.VINE_BITS.get(bit) + "=" + ((mask & (1 << bit)) != 0));
                        }
                        return;
                    }
                    String valueName = canonicalValue(value.getValue());
                    Map.Entry<String, String> terraProperty = BLOCK_ALIASES.toTerraProperty(
                            innerBlockState.getIdentifier(), name, value.getPropertyType().getName(), valueName);
                    if (terraProperty != null) {
                        encoded.add(terraProperty.getKey() + "=" + terraProperty.getValue());
                    }
                });
        return encoded.isEmpty() ? name : name + "[" + String.join(",", encoded) + "]";
    }

    @Override
    public boolean isAir() {
        return innerBlockState == BlockAir.STATE || innerBlockState.equals(BlockAir.STATE);
    }

    @Override
    public org.powernukkitx.block.BlockState getHandle() {
        return innerBlockState;
    }
}
