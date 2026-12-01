package org.powernukkitx.terra.acceptance;

import org.powernukkitx.block.BlockProperties;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.block.property.type.BlockPropertyType;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.scheduler.ServerScheduler;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Isolated storage acceptance fixture. Replays exact block() records from selected
 * ConfigPack .tesf files into a disposable world, then verifies chunk/biome data
 * after save, unload and reopen. It does not claim Terra feature-distributor execution.
 */
public final class TerraRuntimeAcceptancePlugin extends PluginBase {
    private static final Pattern BLOCK = Pattern.compile(
        "^\\s*block\\(\\s*(-?\\d+)\\s*,\\s*(-?\\d+)\\s*,\\s*(-?\\d+)\\s*,\\s*\"((?:\\\\.|[^\"])*)\"\\s*\\)\\s*;\\s*$");

    private record Write(int x, int y, int z, BlockState state) {}
    private record BiomeSample(int x, int y, int z, int expected) {}

    @Override
    public void onEnable() {
        ServerScheduler scheduler = getServer().getScheduler();
        scheduler.scheduleDelayedTask(this, this::runAcceptance, 40);
    }

    private void runAcceptance() {
        Path evidence = getDataFolder().toPath().resolve("evidence/runtime-acceptance.json");
        try {
            Level level = getServer().getDefaultLevel();
            if (level == null) throw new IllegalStateException("Default level is unavailable");
            String expectedSeed = System.getProperty("pnx.terra.acceptance.seed", "");
            long seed = level.getSeed();
            if (!expectedSeed.isBlank() && seed != Long.parseLong(expectedSeed)) {
                throw new IllegalStateException("World seed mismatch: expected " + expectedSeed + ", got " + seed);
            }

            Path fixtures = getDataFolder().toPath().resolve("fixtures");
            String[] names = {
                "fantasy_floating_island.tesf",
                "fantasy_castle_keep.tesf",
                "fantasy_ancient_city.tesf",
                "fantasy_underground_catacombs.tesf"
            };
            List<Write> allWrites = new ArrayList<>();
            Map<String, Map<String, Object>> structureResults = new LinkedHashMap<>();
            Set<Long> touchedChunks = new java.util.TreeSet<>();
            int structureIndex = 0;

            for (String name : names) {
                List<Write> local = readFixture(fixtures.resolve(name));
                if (local.isEmpty()) throw new IOException("No block() records in " + name);
                int minX = local.stream().mapToInt(Write::x).min().orElseThrow();
                int maxX = local.stream().mapToInt(Write::x).max().orElseThrow();
                int minZ = local.stream().mapToInt(Write::z).min().orElseThrow();
                int maxZ = local.stream().mapToInt(Write::z).max().orElseThrow();

                int slotChunkX = 128 + structureIndex * 16;
                int slotChunkZ = 128;
                int boundaryX = slotChunkX * 16 + 16;
                int boundaryZ = slotChunkZ * 16 + 16;
                int xLeft = findAdjacentBoundaryCoordinate(local, true);
                int zLow = findAdjacentBoundaryCoordinate(local, false);
                int originX = boundaryX - 1 - xLeft;
                int originZ = boundaryZ - 1 - zLow;
                int originY = name.contains("floating_island") ? 180
                    : name.contains("underground") ? 12
                    : name.contains("ancient_city") ? 36 : 80;

                int minChunkX = Integer.MAX_VALUE, maxChunkX = Integer.MIN_VALUE;
                int minChunkZ = Integer.MAX_VALUE, maxChunkZ = Integer.MIN_VALUE;
                for (Write write : local) {
                    int wx = originX + write.x();
                    int wy = originY + write.y();
                    int wz = originZ + write.z();
                    if (wy < level.getMinHeight() || wy > level.getMaxHeight()) {
                        throw new IOException(name + " writes outside world height at y=" + wy);
                    }
                    int cx = wx >> 4, cz = wz >> 4;
                    minChunkX = Math.min(minChunkX, cx);
                    maxChunkX = Math.max(maxChunkX, cx);
                    minChunkZ = Math.min(minChunkZ, cz);
                    maxChunkZ = Math.max(maxChunkZ, cz);
                    touchedChunks.add(chunkKey(cx, cz));
                    allWrites.add(new Write(wx, wy, wz, write.state()));
                }
                if (minChunkX == maxChunkX || minChunkZ == maxChunkZ) {
                    throw new IOException(name + " fixture does not cross both X and Z chunk boundaries");
                }
                Map<String, Object> row = new LinkedHashMap<>();
                row.put("writes", local.size());
                row.put("relative_bounds", List.of(minX, local.stream().mapToInt(Write::y).min().orElseThrow(),
                    minZ, maxX, local.stream().mapToInt(Write::y).max().orElseThrow(), maxZ));
                row.put("world_origin", List.of(originX, originY, originZ));
                row.put("x_15_16_boundary", boundaryX);
                row.put("z_15_16_boundary", boundaryZ);
                row.put("chunk_bounds", List.of(minChunkX, minChunkZ, maxChunkX, maxChunkZ));
                structureResults.put(name, row);
                structureIndex++;
            }

            Map<Long, IChunk> chunks = new HashMap<>();
            for (long key : touchedChunks) {
                int cx = (int) (key >> 32);
                int cz = (int) key;
                IChunk chunk = level.getChunk(cx, cz, true);
                if (chunk == null) throw new IOException("Could not create fixture chunk " + cx + "," + cz);
                chunks.put(key, chunk);
            }

            for (Write write : allWrites) {
                IChunk chunk = chunks.get(chunkKey(write.x() >> 4, write.z() >> 4));
                chunk.setBlockState(write.x() & 15, write.y(), write.z() & 15, write.state(), 0);
                chunk.setChanged();
            }

            List<BiomeSample> biomeSamples = new ArrayList<>();
            IChunk biomeChunk = level.getOrGenerateChunk(0, 0);
            if (biomeChunk == null) throw new IOException("Could not load generated biome fixture chunk 0,0");
            long biomeChunkKey = chunkKey(0, 0);
            touchedChunks.add(biomeChunkKey);
            chunks.put(biomeChunkKey, biomeChunk);
            int biomeChunkX = 0;
            int biomeChunkZ = 0;
            int[][] samplePoints = {{2, 32, 2}, {7, 80, 7}, {12, 128, 12}};
            for (int[] point : samplePoints) {
                int biomeId = biomeChunk.getBiomeId(point[0], point[1], point[2]);
                biomeChunk.setBiomeId(point[0], point[1], point[2], biomeId);
                biomeSamples.add(new BiomeSample(
                    biomeChunkX * 16 + point[0], point[1], biomeChunkZ * 16 + point[2], biomeId));
            }
            biomeChunk.setChanged();

            if (!level.save(true)) throw new IOException("PNX Level.save(true) returned false");
            for (long key : touchedChunks) {
                int cx = (int) (key >> 32);
                int cz = (int) key;
                if (!level.unloadChunk(cx, cz, false, true)) {
                    throw new IOException("Could not unload fixture chunk " + cx + "," + cz);
                }
            }

            Map<Long, IChunk> reopened = new HashMap<>();
            for (long key : touchedChunks) {
                int cx = (int) (key >> 32);
                int cz = (int) key;
                IChunk chunk = level.getChunk(cx, cz, true);
                if (chunk == null) throw new IOException("Could not reopen fixture chunk " + cx + "," + cz);
                if (chunk == chunks.get(key)) throw new IOException("Chunk was not actually unloaded before reopen: " + cx + "," + cz);
                reopened.put(key, chunk);
            }

            for (Write write : allWrites) {
                IChunk chunk = reopened.get(chunkKey(write.x() >> 4, write.z() >> 4));
                BlockState actual = chunk.getBlockState(write.x() & 15, write.y(), write.z() & 15, 0);
                if (!canonicalState(write.state()).equals(canonicalState(actual))) {
                    throw new IOException("Block-state mismatch after reopen at "
                        + write.x() + "," + write.y() + "," + write.z()
                        + ": expected " + write.state().getIdentifier()
                        + ", got " + actual.getIdentifier());
                }
            }
            List<Map<String, Object>> biomeEvidence = new ArrayList<>();
            for (BiomeSample sample : biomeSamples) {
                IChunk chunk = reopened.get(chunkKey(sample.x() >> 4, sample.z() >> 4));
                int actual = chunk.getBiomeId(sample.x() & 15, sample.y(), sample.z() & 15);
                if (actual != sample.expected()) {
                    throw new IOException("Biome ID mismatch after reopen at "
                        + sample.x() + "," + sample.y() + "," + sample.z()
                        + ": expected " + sample.expected() + ", got " + actual);
                }
                biomeEvidence.add(Map.of("x", sample.x(), "y", sample.y(), "z", sample.z(),
                    "expected_id", sample.expected(), "actual_id", actual));
            }

            Files.createDirectories(evidence.getParent());
            String json = toJson(seed, allWrites.size(), touchedChunks.size(),
                structureResults, biomeEvidence);
            Files.writeString(evidence, json + "\n", StandardCharsets.UTF_8);
            getLogger().info("TERRA_RUNTIME_ACCEPTANCE=PASS evidence=" + evidence);
        } catch (Throwable failure) {
            try {
                Files.createDirectories(evidence.getParent());
                Files.writeString(evidence, "{\"result\":\"FAIL\",\"error\":\""
                    + escape(String.valueOf(failure)) + "\"}\n", StandardCharsets.UTF_8);
            } catch (IOException ignored) { }
            getLogger().error("TERRA_RUNTIME_ACCEPTANCE=FAIL", failure);
        }
    }

    private static List<Write> readFixture(Path file) throws IOException {
        if (!Files.isRegularFile(file)) throw new IOException("Missing structure fixture: " + file);
        Map<String, Write> finalWrites = new LinkedHashMap<>();
        int lineNo = 0;
        for (String line : Files.readAllLines(file, StandardCharsets.UTF_8)) {
            lineNo++;
            Matcher matcher = BLOCK.matcher(line);
            if (!matcher.matches()) {
                if (line.stripLeading().startsWith("block(")) {
                    throw new IOException("Unsupported block() syntax at " + file + ":" + lineNo);
                }
                continue;
            }
            int x = Integer.parseInt(matcher.group(1));
            int y = Integer.parseInt(matcher.group(2));
            int z = Integer.parseInt(matcher.group(3));
            String stateText = matcher.group(4).replace("\\\"", "\"").replace("\\\\", "\\");
            finalWrites.put(x + "," + y + "," + z, new Write(x, y, z, decodeState(stateText)));
        }
        return new ArrayList<>(finalWrites.values());
    }

    private static int findAdjacentBoundaryCoordinate(List<Write> writes, boolean xAxis) throws IOException {
        Map<Integer, Set<Integer>> valuesByRow = new HashMap<>();
        for (Write write : writes) {
            int row = xAxis ? write.z() : write.x();
            int coordinate = xAxis ? write.x() : write.z();
            valuesByRow.computeIfAbsent(row, ignored -> new java.util.HashSet<>()).add(coordinate);
        }
        for (Set<Integer> coordinates : valuesByRow.values()) {
            for (int coordinate : coordinates) {
                if (coordinates.contains(coordinate + 1)) return coordinate;
            }
        }
        throw new IOException("Fixture has no adjacent block pair across " + (xAxis ? "X" : "Z") + " boundary");
    }

    private static BlockState decodeState(String text) throws IOException {
        int open = text.indexOf('[');
        String id = open < 0 ? text : text.substring(0, open);
        Map<String, String> values = new TreeMap<>();
        if (open >= 0) {
            if (!text.endsWith("]")) throw new IOException("Malformed block state: " + text);
            String body = text.substring(open + 1, text.length() - 1);
            if (!body.isBlank()) {
                for (String pair : body.split(",")) {
                    int equals = pair.indexOf('=');
                    if (equals <= 0 || equals == pair.length() - 1) {
                        throw new IOException("Malformed block property: " + pair);
                    }
                    if (values.put(pair.substring(0, equals).trim(),
                                   pair.substring(equals + 1).trim()) != null) {
                        throw new IOException("Duplicate block property: " + pair);
                    }
                }
            }
        }
        BlockProperties properties = Registries.BLOCK.getBlockProperties(id);
        if (properties == null) throw new IOException("Unknown PNX block identifier: " + id);
        List<BlockPropertyType<?>> types = properties.getPropertyTypeSet().stream()
            .sorted((left, right) -> left.getName().compareTo(right.getName())).toList();
        Set<String> knownProperties = new java.util.HashSet<>();
        for (BlockPropertyType<?> type : types) knownProperties.add(type.getName());
        for (String supplied : values.keySet()) {
            if (!knownProperties.contains(supplied)) {
                throw new IOException("Unknown property " + supplied + " in " + text);
            }
        }
        // TESF may omit properties; omitted values intentionally use the PNX default state.
        BlockState state = properties.getDefaultState();
        for (BlockPropertyType<?> type : types) {
            String value = values.get(type.getName());
            if (value != null) state = applyProperty(state, properties, type, value, text);
        }
        return state;
    }

    @SuppressWarnings({"rawtypes", "unchecked"})
    private static BlockState applyProperty(BlockState state, BlockProperties properties,
            BlockPropertyType type, String value, String source) throws IOException {
        Object parsed;
        try {
            parsed = switch (type.getType()) {
                case BOOLEAN -> {
                    if (!value.equals("true") && !value.equals("false")) {
                        throw new IOException("Invalid boolean property in " + source);
                    }
                    yield Boolean.valueOf(value);
                }
                case INT -> Integer.valueOf(value);
                case ENUM -> value;
            };
            BlockPropertyType.BlockPropertyValue propertyValue = type.tryCreateValue(parsed);
            return state.setPropertyValue(properties, propertyValue);
        } catch (RuntimeException malformed) {
            throw new IOException("Invalid block property " + type.getName() + "=" + value
                + " in " + source, malformed);
        }
    }

    private static String canonicalState(BlockState state) {
        List<String> properties = state.getBlockPropertyValues().stream()
            .map(value -> value.getPropertyType().getName() + "=" + value.getValue())
            .sorted().toList();
        return properties.isEmpty() ? state.getIdentifier()
            : state.getIdentifier() + "[" + String.join(",", properties) + "]";
    }

    private static long chunkKey(int x, int z) {
        return ((long) x << 32) | (z & 0xffffffffL);
    }

    private static String toJson(long seed, int writes, int chunks,
            Map<String, Map<String, Object>> structures, List<Map<String, Object>> biomes) {
        StringBuilder out = new StringBuilder("{\n");
        out.append("  \"result\": \"PASS\",\n");
        out.append("  \"seed\": ").append(seed).append(",\n");
        out.append("  \"block_writes_verified_after_reopen\": ").append(writes).append(",\n");
        out.append("  \"chunks_saved_unloaded_reopened\": ").append(chunks).append(",\n");
        out.append("  \"biome_ids_verified_after_reopen\": ").append(toJsonArrayOfMaps(biomes)).append(",\n");
        out.append("  \"structures\": ").append(toJsonMap(structures)).append(",\n");
        out.append("  \"fixture_source\": \"exact ConfigPack .tesf block() records\",\n");
        out.append("  \"scope_note\": \"validates physical PNX block-state replay and persistence; does not prove Terra feature-distributor selection or production WAL recovery\"\n");
        return out.append("}").toString();
    }

    private static String toJsonArrayOfMaps(List<Map<String, Object>> rows) {
        List<String> values = new ArrayList<>();
        for (Map<String, Object> row : rows) values.add(toJsonMap(row));
        return "[" + String.join(",", values) + "]";
    }

    private static String toJsonMap(Map<String, ?> map) {
        List<String> values = new ArrayList<>();
        for (Map.Entry<String, ?> entry : map.entrySet()) {
            Object value = entry.getValue();
            String encoded;
            if (value instanceof Number || value instanceof Boolean) encoded = value.toString();
            else if (value instanceof Map<?, ?> nested) {
                Map<String, Object> converted = new LinkedHashMap<>();
                nested.forEach((key, nestedValue) -> converted.put(String.valueOf(key), nestedValue));
                encoded = toJsonMap(converted);
            } else if (value instanceof List<?> list) {
                List<String> parts = new ArrayList<>();
                for (Object item : list) parts.add(item.toString());
                encoded = "[" + String.join(",", parts) + "]";
            } else encoded = "\"" + escape(String.valueOf(value)) + "\"";
            values.add("\"" + escape(entry.getKey()) + "\":" + encoded);
        }
        return "{" + String.join(",", values) + "}";
    }

    private static String escape(String value) {
        return value.replace("\\", "\\\\").replace("\"", "\\\"")
            .replace("\n", "\\n").replace("\r", "\\r");
    }
}
