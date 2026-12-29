package org.powernukkitx.terra.crosschunk.journal.pnx;

import org.powernukkitx.blockentity.BlockEntity;
import org.powernukkitx.block.BlockEntityHolder;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.ChunkFinalizationState;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.journal.BlockEntityIntent;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.PlacementProjection;

import java.io.IOException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Set;
import java.util.NavigableMap;
import java.util.Objects;
import java.util.Map;

/** Applies a fully prevalidated, deterministic batch of BlockEntity intents to one loaded PNX chunk. */
public final class PnxBlockEntityIntentApplier {
    private PnxBlockEntityIntentApplier() { }

    /** First marked immutable exterior actor witness. Revalidate actual native
     * storage NBT against the latest exact typed WAL projection before pinning. */
    public static CompoundTag requireFrozenExteriorBeehive(IChunk chunk,BlockEntityIntent intent)throws IOException{
        if(!Boolean.getBoolean("pnxterra.testOnly.realEnvelopeExteriorBeehive")||!intent.type().equals("Beehive")
                ||!intent.chunk().equals(new ChunkPos(chunk.getX(),chunk.getZ()))||chunk.getBlockEntities().size()!=1||!chunk.getEntities().isEmpty())
            throw new IOException("Exact marked exterior Beehive projection required");
        var nativeTile=chunk.getTile(intent.x()&15,intent.y(),intent.z()&15);
        if(!(nativeTile instanceof org.powernukkitx.blockentity.BlockEntityBeehive)||nativeTile.closed||nativeTile.chunk!=chunk
                ||nativeTile.getFloorX()!=intent.x()||nativeTile.getFloorY()!=intent.y()||nativeTile.getFloorZ()!=intent.z()
                ||nativeTile.getLevel()!=chunk.getLevel()||!nativeTile.getSaveId().equals(intent.type()))throw new IOException("Exterior native Beehive identity differs from exact WAL intent");
        var holder=chunk.getBlockState(intent.x()&15,intent.y(),intent.z()&15,0).toBlock();
        if(!(holder instanceof org.powernukkitx.block.BlockBeehive))throw new IOException("Exterior Beehive native holder changed");
        var intended=PnxBlockEntityNbtCodec.fromIntent(intent);var actual=nativeTile.getStorageNBT().copy();
        if(!sameCanonicalIntent(intended,actual,intent.type())||!intended.getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG).equals(actual.getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG)))
            throw new IOException("Exterior native Beehive canonical NBT differs from exact WAL intent");
        return actual;
    }

    /** Reversible in-memory mutations staged before the chunk's durable save. */
    public static final class Batch {
        private final List<BlockEntity> created;
        private final Map<BlockEntity, CompoundTag> previousNbt;

        private Batch(List<BlockEntity> created, Map<BlockEntity, CompoundTag> previousNbt) {
            this.created = List.copyOf(created);
            this.previousNbt = new IdentityHashMap<>(previousNbt);
        }

        public static Batch empty() { return new Batch(List.of(), Map.of()); }
    }

    public static Batch apply(IChunk chunk,
                             NavigableMap<PlacementProjection.Position, PlacementProjection.EntityWinner> intents)
            throws IOException {
        Objects.requireNonNull(chunk, "chunk");
        Objects.requireNonNull(intents, "intents");
        if (intents.isEmpty()) return Batch.empty();
        if (!chunk.isLoaded() || chunk.getFinalizationState() == ChunkFinalizationState.NEEDS_INSTATICKING || !chunk.isInitiated()) {
            throw new IOException("BlockEntity intents require a loaded, generated, initiated target chunk");
        }
        if (chunk.getProvider() == null || chunk.getProvider().getLevel() == null) {
            throw new IOException("BlockEntity target chunk has no live PNX level");
        }
        Level level = chunk.getProvider().getLevel();
        List<PreparedEntity> prepared = preflight(chunk, level, intents);
        Set<BlockEntity> preexisting = Collections.newSetFromMap(new IdentityHashMap<>());
        preexisting.addAll(chunk.getBlockEntities().values());
        List<BlockEntity> created = new ArrayList<>();
        Map<BlockEntity, CompoundTag> previousNbt = new IdentityHashMap<>();
        try {
            for (PreparedEntity entity : prepared) {
                if (entity.alreadyPresent && !entity.mergeDurableBeeData) continue;
                if (entity.mergeDurableBeeData) {
                    BlockEntity existing = entity.existing;
                    previousNbt.put(existing, existing.getNbt().copy());
                    existing.getNbt().putAll(entity.tag);
                    existing.saveNBT();
                    if (!sameCanonicalIntent(entity.tag, existing.getNbt(), entity.canonicalType)) {
                        throw new IOException("PNX could not retain durable beehive payload at "
                                + entity.x + "," + entity.y + "," + entity.z);
                    }
                    continue;
                }
                BlockEntity blockEntity = BlockEntity.createBlockEntity(entity.canonicalType, chunk, entity.tag.copy());
                if (blockEntity == null) {
                    throw new IOException("PNX factory returned null for BlockEntity type " + entity.canonicalType);
                }
                created.add(blockEntity);
                if (!entity.type.isInstance(blockEntity)
                        || blockEntity.chunk != chunk
                        || blockEntity.getLevel() != level
                        || (int) blockEntity.getX() != entity.x
                        || (int) blockEntity.getY() != entity.y
                        || (int) blockEntity.getZ() != entity.z) {
                    throw new IOException("PNX BlockEntity factory returned an object with mismatched type, world, or coordinates");
                }
                blockEntity.saveNBT();
                if ("Bed".equals(entity.canonicalType) && !sameCanonicalIntent(entity.tag, blockEntity.getNbt(), entity.canonicalType))
                    throw new IOException("PNX Bed did not retain the authoritative tile payload at " + entity.x + "," + entity.y + "," + entity.z);
                if (!entity.intentHash.equals(blockEntity.getNbt().getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG))) {
                    throw new IOException("PNX BlockEntity constructor discarded its durable intent hash at "
                            + entity.x + "," + entity.y + "," + entity.z);
                }
            }
            return new Batch(created, previousNbt);
        } catch (Throwable failure) {
            // The PNX factory can fail after the base constructor has already registered the
            // object. Snapshot the chunk registry so even an object whose constructor never
            // returned is found and closed. Also clean up on Error: a partially registered
            // BlockEntity must not survive merely because its constructor failed catastrophically.
            List<BlockEntity> afterFailure = new ArrayList<>(chunk.getBlockEntities().values());
            for (int i = afterFailure.size() - 1; i >= 0; i--) {
                BlockEntity candidate = afterFailure.get(i);
                if (preexisting.contains(candidate)) continue;
                try {
                    candidate.close();
                } catch (Throwable rollbackFailure) {
                    failure.addSuppressed(rollbackFailure);
                }
            }
            try {
                restorePreviousNbt(previousNbt);
            } catch (Throwable rollbackFailure) {
                failure.addSuppressed(rollbackFailure);
            }
            if (failure instanceof IOException ioFailure) throw ioFailure;
            if (failure instanceof Error error) throw error;
            throw new IOException("Could not apply BlockEntity intent batch; created entities were rolled back", failure);
        }
    }

    public static void rollback(Batch batch) {
        Objects.requireNonNull(batch, "batch");
        Throwable firstFailure = null;
        for (int i = batch.created.size() - 1; i >= 0; i--) {
            try {
                batch.created.get(i).close();
            } catch (Throwable failure) {
                if (firstFailure == null) firstFailure = failure;
                else if (firstFailure != failure) firstFailure.addSuppressed(failure);
            }
        }
        try {
            restorePreviousNbt(batch.previousNbt);
        } catch (Throwable failure) {
            if (firstFailure == null) firstFailure = failure;
            else if (firstFailure != failure) firstFailure.addSuppressed(failure);
        }
        if (firstFailure instanceof Error error) throw error;
        if (firstFailure instanceof RuntimeException runtimeFailure) throw runtimeFailure;
        if (firstFailure != null) throw new IllegalStateException("BlockEntity intent rollback failed", firstFailure);
    }

    private static void restorePreviousNbt(Map<BlockEntity, CompoundTag> previousNbt) {
        for (var entry : previousNbt.entrySet()) {
            CompoundTag current = entry.getKey().getNbt();
            for (String key : List.copyOf(current.getTags().keySet())) current.remove(key);
            current.putAll(entry.getValue());
        }
    }

    private static List<PreparedEntity> preflight(
            IChunk chunk, Level level,
            NavigableMap<PlacementProjection.Position, PlacementProjection.EntityWinner> intents) throws IOException {
        List<PreparedEntity> prepared = new ArrayList<>(intents.size());
        ChunkPos target = new ChunkPos(chunk.getX(), chunk.getZ());
        for (var entry : intents.entrySet()) {
            PlacementProjection.Position position = entry.getKey();
            BlockEntityIntent intent = entry.getValue().intent();
            if (position.layer() != 0 || position.x() != intent.x() || position.y() != intent.y()
                    || position.z() != intent.z() || !target.equals(intent.chunk())) {
                throw new IOException("BlockEntity projection key does not match its target intent: " + position);
            }
            if (position.y() < chunk.getDimensionData().getMinHeight()
                    || position.y() > chunk.getDimensionData().getMaxHeight()) {
                throw new IOException("BlockEntity intent is outside world height: " + position);
            }
            Class<? extends BlockEntity> type = Registries.BLOCKENTITY.get(intent.type());
            if (type == null) throw new IOException("Unknown PNX BlockEntity type: " + intent.type());
            String canonicalType = Registries.BLOCKENTITY.getSaveId(type);
            if (canonicalType == null || canonicalType.isBlank() || !canonicalType.equals(intent.type())) {
                throw new IOException("BlockEntity intent must use the canonical PNX save ID: " + intent.type());
            }
            // Look up only the already-owned target chunk, not Level (which could load a neighbour).
            // Validate every member before the factory can register even the first actor.
            var block = chunk.getBlockState(position.x() & 15, position.y(), position.z() & 15, 0).toBlock();
            if (!(block instanceof BlockEntityHolder<?> holder) || holder.getBlockEntityClass() == null
                    || !holder.getBlockEntityClass().isAssignableFrom(type)) {
                throw new IOException("Final base block cannot host " + canonicalType + " at " + position);
            }
            CompoundTag tag = PnxBlockEntityNbtCodec.fromIntent(intent);
            if ("Bed".equals(canonicalType) && tag.contains("color")
                    && (!tag.containsByte("color") || tag.getByte("color") < 0 || tag.getByte("color") > 15))
                throw new IOException("Bed color must be a native dye byte 0..15 at " + position);
            String intentHash = tag.getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG);
            BlockEntity existing = chunk.getTile(position.x() & 15, position.y(), position.z() & 15);
            boolean alreadyPresent = false;
            boolean mergeDurableBeeData = false;
            if (existing != null) {
                if (!type.isInstance(existing) || existing.chunk != chunk || existing.getLevel() != level) {
                    throw new IOException("Conflicting BlockEntity already occupies " + position);
                }
                existing.saveNBT();
                if (!sameCanonicalIntent(tag, existing.getNbt(), canonicalType)) {
                    mergeDurableBeeData = isUninitializedBeehive(existing.getNbt(), tag, canonicalType);
                }
                if (!sameCanonicalIntent(tag, existing.getNbt(), canonicalType) && !mergeDurableBeeData) {
                    throw new IOException("Existing BlockEntity differs from the durable intent at " + position
                            + " type=" + canonicalType + " expected=" + tag + " actual=" + existing.getNbt());
                }
                alreadyPresent = true;
            }
            prepared.add(new PreparedEntity(position.x(), position.y(), position.z(), type, canonicalType,
                    tag, intentHash, alreadyPresent, existing, mergeDurableBeeData));
        }
        return List.copyOf(prepared);
    }

    private static boolean isUninitializedBeehive(CompoundTag current, CompoundTag intended, String type) {
        if (!type.toLowerCase(java.util.Locale.ROOT).contains("beehive")
                || !intended.containsList("bees") || intended.getList("bees").size() == 0) return false;
        CompoundTag defaults = current.copy();
        defaults.remove(PnxBlockEntityNbtCodec.INTENT_HASH_TAG);
        defaults.remove("BlockEntityVersion");
        defaults.remove("id");
        defaults.remove("x");
        defaults.remove("y");
        defaults.remove("z");
        if (defaults.containsByte("ShouldSpawnBees") && defaults.getByte("ShouldSpawnBees") == 0) {
            defaults.remove("ShouldSpawnBees");
        }
        if (defaults.containsList("Occupants") && defaults.getList("Occupants").size() == 0) {
            defaults.remove("Occupants");
        }
        return defaults.getTags().isEmpty();
    }

    private static boolean sameCanonicalIntent(CompoundTag intended, CompoundTag current, String type) {
        CompoundTag expected = intended.copy();
        CompoundTag actual = current.copy();
        expected.remove(PnxBlockEntityNbtCodec.INTENT_HASH_TAG);
        actual.remove(PnxBlockEntityNbtCodec.INTENT_HASH_TAG);
        expected.remove("BlockEntityVersion");
        actual.remove("BlockEntityVersion");
        String normalized = type.toLowerCase(java.util.Locale.ROOT);
        if (normalized.equals("bed")) {
            if (!expected.contains("color")) expected.putByte("color", (byte) 0);
            if (!actual.contains("color")) actual.putByte("color", (byte) 0);
        }
        if (normalized.contains("sign")) {
            actual.remove("LockedForEditingBy");
            normalizeSignText(expected, "FrontText", true);
            normalizeSignText(expected, "BackText", true);
            normalizeSignText(actual, "FrontText", true);
            normalizeSignText(actual, "BackText", true);
        }
        if (normalized.contains("spawner")) {
            normalizeSpawnerDefaults(expected);
            normalizeSpawnerDefaults(actual);
        }
        if (normalized.contains("beehive")) {
            normalizeBeehiveDefaults(expected);
            normalizeBeehiveDefaults(actual);
        }
        if (isContainer(normalized)) {
            normalizeEmptyItems(expected);
            normalizeEmptyItems(actual);
            normalizeEmptyLoot(expected);
            normalizeEmptyLoot(actual);
            normalizeContainerDefaults(expected, normalized);
            normalizeContainerDefaults(actual, normalized);
        }
        return expected.equals(actual);
    }

    private static boolean isContainer(String type) {
        return type.contains("chest") || type.contains("barrel") || type.contains("shulker")
                || type.contains("dispenser") || type.contains("dropper") || type.contains("crafter")
                || type.contains("hopper") || type.contains("furnace") || type.contains("smoker")
                || type.contains("brewingstand");
    }

    private static void normalizeEmptyItems(CompoundTag tag) {
        if (tag.containsList("Items") && tag.getList("Items").size() == 0) tag.remove("Items");
    }

    private static void normalizeEmptyLoot(CompoundTag tag) {
        if (tag.containsString("LootTable") && tag.getString("LootTable").isEmpty()) {
            tag.remove("LootTable");
            tag.remove("LootTableSeed");
        }
    }

    private static void normalizeContainerDefaults(CompoundTag tag, String type) {
        if ((type.contains("chest") || type.contains("barrel") || type.contains("shulker"))
                && !tag.containsByte("Findable")) {
            tag.putByte("Findable", (byte) 0);
        }
        if (type.contains("shulker") && !tag.containsByte("facing")) {
            tag.putByte("facing", (byte) 0);
        }
    }

    private static void normalizeBeehiveDefaults(CompoundTag tag) {
        if (!tag.containsByte("ShouldSpawnBees")) tag.putByte("ShouldSpawnBees", (byte) 0);
        if (tag.containsList("Occupants") && tag.getList("Occupants").size() == 0) {
            tag.remove("Occupants");
        }
    }

    private static void normalizeSpawnerDefaults(CompoundTag tag) {
        if (tag.containsString("EntityIdentifier") && tag.getString("EntityIdentifier").isEmpty()) {
            tag.remove("EntityIdentifier");
        }
        if (!tag.containsShort("SpawnRange")) tag.putShort("SpawnRange", (short) 4);
        if (!tag.containsShort("MinSpawnDelay")) tag.putShort("MinSpawnDelay", (short) 200);
        if (!tag.containsShort("MaxSpawnDelay")) tag.putShort("MaxSpawnDelay", (short) 800);
        if (!tag.containsShort("MaxNearbyEntities")) tag.putShort("MaxNearbyEntities", (short) 6);
        if (!tag.containsShort("RequiredPlayerRange")) tag.putShort("RequiredPlayerRange", (short) 16);
        if (!tag.containsShort("Delay")) tag.putShort("Delay", (short) 20);
        if (!tag.containsShort("SpawnCount")) tag.putShort("SpawnCount", (short) 4);
        if (!tag.containsFloat("DisplayEntityWidth")) tag.putFloat("DisplayEntityWidth", 0.8f);
        if (!tag.containsFloat("DisplayEntityHeight")) tag.putFloat("DisplayEntityHeight", 1.8f);
        if (!tag.containsFloat("DisplayEntityScale")) tag.putFloat("DisplayEntityScale", 1.0f);
    }

    private static void normalizeSignText(CompoundTag tag, String key, boolean defaultsAllowed) {
        if (!tag.containsCompound(key)) {
            if (defaultsAllowed) {
                tag.putCompound(key, new CompoundTag().putString("FilteredText", "")
                        .putByte("HideGlowOutline", (byte) 0).putByte("IgnoreLighting", (byte) 0)
                        .putByte("PersistFormatting", (byte) 1).putInt("SignTextColor", 0xFF000000)
                        .putString("Text", "").putString("TextOwner", ""));
            }
            return;
        }
        tag.getCompound(key).remove("PersistFormatting");
    }

    private record PreparedEntity(int x, int y, int z, Class<? extends BlockEntity> type,
                                  String canonicalType, CompoundTag tag, String intentHash,
                                  boolean alreadyPresent, BlockEntity existing, boolean mergeDurableBeeData) { }
}
