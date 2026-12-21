package org.powernukkitx.terra.crosschunk.journal;

import java.util.*;

/** Immutable root placement transaction. Block writes are last-write-wins; BlockEntity and entity identities are unique. */
public record PlacementRecord(PlacementKey key, List<BlockWrite> writes,
                              List<BlockEntityIntent> blockEntities, List<PhysicsIntent> physics,
                              List<EntitySpawnIntent> entitySpawns) {
    public PlacementRecord(PlacementKey key, List<BlockWrite> writes) { this(key, writes, List.of(), List.of(), List.of()); }
    public PlacementRecord(PlacementKey key, List<BlockWrite> writes, List<BlockEntityIntent> blockEntities, List<PhysicsIntent> physics) {
        this(key, writes, blockEntities, physics, List.of());
    }
    public PlacementRecord {
        Objects.requireNonNull(key, "key"); Objects.requireNonNull(writes, "writes");
        Objects.requireNonNull(blockEntities, "blockEntities"); Objects.requireNonNull(physics, "physics"); Objects.requireNonNull(entitySpawns, "entitySpawns");
        if (writes.isEmpty() && blockEntities.isEmpty() && physics.isEmpty() && entitySpawns.isEmpty()) throw new IllegalArgumentException("A committed placement must contain at least one intent");
        if (writes.size() > 2_000_000 || blockEntities.size() > 65_536 || physics.size() > 2_000_000 || entitySpawns.size() > 65_536)
            throw new IllegalArgumentException("Placement exceeds intent limit");
        writes=List.copyOf(writes); blockEntities=List.copyOf(blockEntities); physics=List.copyOf(physics); entitySpawns=List.copyOf(entitySpawns);
        Set<java.util.UUID> spawnIds = new HashSet<>();
        for (EntitySpawnIntent spawn : entitySpawns) {
            if (!spawnIds.add(spawn.stableUuid())) throw new IllegalArgumentException("Duplicate entity UUID inside one placement: " + spawn.stableUuid());
        }
        Set<BlockEntityPosition> blockEntityPositions = new HashSet<>();
        for (BlockEntityIntent entity : blockEntities) {
            if (!blockEntityPositions.add(new BlockEntityPosition(entity.x(), entity.y(), entity.z()))) {
                throw new IllegalArgumentException("Duplicate BlockEntity coordinate inside one placement: "
                        + entity.x() + "," + entity.y() + "," + entity.z());
            }
        }
    }
    private record BlockEntityPosition(int x, int y, int z) { }

    private static final int MAX_TARGET_CHUNKS_PER_PLACEMENT = 256;

    /** Final pre-WAL invariant, including child writes and non-block intents. */
    public void verifyDependencyReach(int reach) {
        if (reach < 0 || (key.originX() >> 4) != key.anchor().x() || (key.originZ() >> 4) != key.anchor().z()) {
            throw new IllegalArgumentException("Placement origin outside source anchor: " + key);
        }
        for (var w : writes) verifyPosition(w.x(), w.z(), reach);
        for (var b : blockEntities) verifyPosition(b.x(), b.z(), reach);
        for (var p : physics) verifyPosition(p.x(), p.z(), reach);
        for (var e : entitySpawns) verifyPosition((int) Math.floor(e.x()), (int) Math.floor(e.z()), reach);
    }

    private void verifyPosition(int x, int z, int reach) {
        if (Math.abs((long) x - key.originX()) > reach || Math.abs((long) z - key.originZ()) > reach) {
            throw new IllegalStateException("Placement exceeds dependency proof reach=" + reach
                    + " position=" + x + "," + z + " key=" + key);
        }
    }

    public Set<ChunkPos> targetChunks() {
        TreeSet<ChunkPos> result = new TreeSet<>();
        writes.forEach(w -> addTarget(result, w.chunk()));
        blockEntities.forEach(e -> addTarget(result, e.chunk()));
        physics.forEach(p -> addTarget(result, p.chunk()));
        entitySpawns.forEach(e -> addTarget(result, e.chunk()));
        return Collections.unmodifiableSet(result);
    }

    private static void addTarget(Set<ChunkPos> targets, ChunkPos target) {
        targets.add(target);
        if (targets.size() > MAX_TARGET_CHUNKS_PER_PLACEMENT)
            throw new IllegalArgumentException("Placement spans more than " + MAX_TARGET_CHUNKS_PER_PLACEMENT
                    + " target chunks; refusing unbounded target-index fan-out");
    }
}
