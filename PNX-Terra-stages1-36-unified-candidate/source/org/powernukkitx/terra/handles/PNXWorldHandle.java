package org.powernukkitx.terra.handles;

import org.powernukkitx.block.BlockAir;
import org.powernukkitx.block.BlockProperties;
import org.powernukkitx.block.property.type.BlockPropertyType;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.PNXAdapter;
import org.powernukkitx.terra.delegate.PNXBlockStateDelegate;
import org.powernukkitx.terra.delegate.PNXEntityType;
import org.powernukkitx.terra.crosschunk.state.BlockStatePropertyBridge;
import org.powernukkitx.terra.crosschunk.state.CanonicalBlockState;
import org.powernukkitx.terra.crosschunk.state.SpongeBlockStateSanitizer;
import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.entity.EntityType;
import com.dfsek.terra.api.handle.WorldHandle;
import org.jetbrains.annotations.NotNull;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Locale;
import java.util.Map;
import java.util.Set;

public final class PNXWorldHandle implements WorldHandle {
    private static final BlockStatePropertyBridge BLOCK_ALIASES = BlockStatePropertyBridge.vanillaDefaults();
    public static final PNXBlockStateDelegate AIR = new PNXBlockStateDelegate(BlockAir.STATE);

    @Override
    @NotNull
    public BlockState createBlockState(@NotNull String input) {
        if (input == null || input.isBlank()) {
            throw new IllegalArgumentException("Terra block-state identifier is empty");
        }
        String normalized = input.trim();
        if (!normalized.contains(":")) normalized = "minecraft:" + normalized;
        normalized = SpongeBlockStateSanitizer.stripBlockEntityNbt(normalized);

        CanonicalBlockState terraState = CanonicalBlockState.parse(normalized);
        String mappedId = BLOCK_ALIASES.toPnxIdentifier(terraState.identifier());
        String registeredId = Registries.BLOCK.findRegisteredIdentifier(mappedId);
        if (registeredId == null) {
            throw new IllegalArgumentException("Terra block identifier has no registered PNX block: "
                    + terraState.identifier() + " (mapped to " + mappedId + ")");
        }

        BlockProperties properties = Registries.BLOCK.getBlockProperties(registeredId);
        Set<String> propertyNames = new HashSet<>();
        Map<String, Set<String>> allowedValues = new HashMap<>();
        for (BlockPropertyType<?> property : properties.getPropertyTypeSet()) {
            propertyNames.add(property.getName());
            Set<String> values = new HashSet<>();
            for (Object value : property.getValidValues()) values.add(canonicalValue(value));
            allowedValues.put(property.getName(), Set.copyOf(values));
        }

        registerSchemaAliases(terraState, propertyNames, allowedValues);

        // Terra states may omit properties that PNX requires. Validate every supplied
        // property against the exact PNX schema, then apply it to PNX's registered
        // default state so omitted values are filled by the authoritative registry.
        CanonicalBlockState translated = BLOCK_ALIASES.translate(terraState, propertyNames, allowedValues);
        org.powernukkitx.block.BlockState result = properties.getDefaultState();
        for (Map.Entry<String, String> entry : translated.properties().entrySet()) {
            BlockPropertyType<?> property = properties.getPropertyTypeSet().stream()
                    .filter(candidate -> candidate.getName().equals(entry.getKey()))
                    .findFirst()
                    .orElseThrow(() -> new IllegalArgumentException("PNX block " + registeredId
                            + " has no property " + entry.getKey()));
            Object value = parsePropertyValue(property, entry.getValue());
            BlockPropertyType.BlockPropertyValue<?, ?, ?> propertyValue = property.tryCreateValue(value);
            result = result.setPropertyValue(properties, propertyValue);
        }
        return PNXAdapter.adapt(result);
    }

    private static void registerSchemaAliases(CanonicalBlockState terraState, Set<String> propertyNames,
                                              Map<String, Set<String>> allowedValues) {
        String terraId = terraState.identifier();
        if (terraState.properties().containsKey("axis")
                && !propertyNames.contains("axis")
                && propertyNames.contains("pillar_axis")) {
            Set<String> values = allowedValues.getOrDefault("pillar_axis", Set.of());
            if (values.containsAll(Set.of("x", "y", "z"))) {
                for (String axis : Set.of("x", "y", "z")) {
                    BLOCK_ALIASES.mapPropertyValue(terraId, "axis", axis, "pillar_axis", axis);
                }
            }
        }

        if ((terraId.equals("minecraft:water") || terraId.equals("minecraft:lava"))
                && !propertyNames.contains("level")
                && propertyNames.contains("liquid_depth")) {
            Set<String> values = allowedValues.getOrDefault("liquid_depth", Set.of());
            for (int level = 0; level <= 15; level++) {
                String value = Integer.toString(level);
                if (values.contains(value)) {
                    BLOCK_ALIASES.mapPropertyValue(terraId, "level", value, "liquid_depth", value);
                }
            }
        }

        if (terraId.equals("minecraft:snow")
                && !propertyNames.contains("layers")
                && propertyNames.contains("height")) {
            Set<String> values = allowedValues.getOrDefault("height", Set.of());
            for (int layers = 1; layers <= 8; layers++) {
                String target = Integer.toString(layers - 1);
                if (values.contains(target)) {
                    BLOCK_ALIASES.mapPropertyValue(terraId, "layers", Integer.toString(layers), "height", target);
                }
            }
        }
    }

    private static String canonicalValue(Object value) {
        if (value instanceof Enum<?> enumValue) return enumValue.name().toLowerCase(Locale.ROOT);
        return String.valueOf(value).toLowerCase(Locale.ROOT);
    }

    private static Object parsePropertyValue(BlockPropertyType<?> property, String raw) {
        return switch (property.getType()) {
            case BOOLEAN -> {
                if (!raw.equals("true") && !raw.equals("false")) {
                    throw new IllegalArgumentException("Invalid boolean value for " + property.getName() + ": " + raw);
                }
                yield Boolean.valueOf(raw);
            }
            case INT -> {
                try {
                    yield Integer.valueOf(raw);
                } catch (NumberFormatException e) {
                    throw new IllegalArgumentException("Invalid integer value for " + property.getName() + ": " + raw, e);
                }
            }
            case ENUM -> raw;
        };
    }

    @Override
    @NotNull
    public BlockState air() {
        return AIR;
    }

    @Override
    @NotNull
    public EntityType getEntity(@NotNull String id) {
        if (id == null || id.isBlank()) throw new IllegalArgumentException("Terra entity identifier is empty");
        String normalized = id.trim().toLowerCase(Locale.ROOT);
        if (!normalized.contains(":")) normalized = "minecraft:" + normalized;
        if (Registries.ENTITY.getEntityClass(normalized) == null) {
            throw new IllegalArgumentException("Terra entity identifier has no registered PNX entity: " + normalized);
        }
        return new PNXEntityType(normalized);
    }
}
