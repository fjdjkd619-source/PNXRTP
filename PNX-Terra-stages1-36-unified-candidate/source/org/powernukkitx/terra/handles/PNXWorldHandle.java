package org.powernukkitx.terra.handles;

import org.powernukkitx.block.BlockAir;
import org.powernukkitx.block.BlockProperties;
import org.powernukkitx.block.property.type.BlockPropertyType;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.PNXAdapter;
import org.powernukkitx.terra.delegate.PNXBlockStateDelegate;
import org.powernukkitx.terra.delegate.PNXBlockEntityState;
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
import java.util.TreeMap;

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
        String[] parts = SpongeBlockStateSanitizer.splitBlockEntityNbt(normalized);
        normalized = parts[0];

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

        PNXBlockStateDelegate.registerSchemaAliases(terraState.identifier(), properties);

        // Terra states may omit properties that PNX requires. Validate every supplied
        // property against the exact PNX schema, then apply it to PNX's registered
        // default state so omitted values are filled by the authoritative registry.
        Boolean waterlogged = null;
        if (!propertyNames.contains("waterlogged") && terraState.properties().containsKey("waterlogged")) {
            String value = terraState.properties().get("waterlogged");
            if (!value.equals("true") && !value.equals("false")) {
                throw new IllegalArgumentException("Invalid waterlogged value: " + value);
            }
            waterlogged = Boolean.valueOf(value);
            var remaining = new TreeMap<>(terraState.properties());
            remaining.remove("waterlogged");
            terraState = new CanonicalBlockState(terraState.identifier(), remaining);
        }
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
        PNXBlockStateDelegate adapted = PNXAdapter.adapt(result);
        BlockState finalState = adapted;
        if (waterlogged != null) {
            if (result.toBlock().getWaterloggingLevel() <= 0) {
            throw new IllegalArgumentException("PNX block does not support waterlogging: " + registeredId);
            }
            finalState = new PNXBlockStateDelegate.Waterlogged(adapted, waterlogged);
        }
        if (parts[1] != null) finalState = new PNXBlockEntityState(finalState, parts[1]);
        return finalState;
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
