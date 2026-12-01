package org.powernukkitx.terra.crosschunk;

import org.powernukkitx.terra.crosschunk.journal.*;

import java.util.List;
import java.util.Map;

/** Deterministic cross-anchor conflict resolution and digest replay contract. */
public final class Stage33ProjectionDeterminismTest {
    private static int assertions;

    public static void main(String[] args) {
        String world = "projection-world";
        ChunkPos target = new ChunkPos(-1, 2);
        verifyPlacementIdentityEncoding(world, target);
        int x = -1, y = 64, z = 33;
        PlacementRecord first = record(world, new ChunkPos(-1, 2), "feature-a", x, y, z,
                List.of(new BlockWrite(x, y, z, 0, new byte[]{1}),
                        new BlockWrite(x, y, z, 0, new byte[]{2}),
                        new BlockWrite(x, y, z, 1, new byte[]{3})));
        PlacementRecord second = record(world, new ChunkPos(-2, 2), "feature-b", x, y, z,
                List.of(new BlockWrite(x, y, z, 0, new byte[]{4}),
                        new BlockWrite(x, y, z, 1, new byte[]{5})));

        var forward = PlacementProjection.resolve(List.of(first, second), target);
        var reverse = PlacementProjection.resolve(List.of(second, first), target);
        check(forward.equals(reverse), "anchor append order cannot change target projection");
        check(forward.size() == 2, "independent Bedrock layers resolve as separate cells");

        PlacementRecord stableWinner = first.key().stableId().compareTo(second.key().stableId()) < 0 ? first : second;
        byte expectedBase = stableWinner == first ? (byte) 2 : (byte) 4;
        byte expectedFluid = stableWinner == first ? (byte) 3 : (byte) 5;
        check(forward.get(new PlacementProjection.Position(x, y, z, 0)).write().canonicalState()[0] == expectedBase,
                "lowest stable placement wins conflicts after preserving its own final write");
        check(forward.get(new PlacementProjection.Position(x, y, z, 1)).write().canonicalState()[0] == expectedFluid,
                "layer-one conflict uses the same deterministic winner rule");

        String forwardDigest = PlacementDigest.compute(List.of(first, second), target);
        String reverseDigest = PlacementDigest.compute(List.of(second, first), target);
        check(forwardDigest.equals(reverseDigest), "target digest is independent of WAL record iteration order");
        check(forwardDigest.matches("[0-9a-f]{64}"), "projection digest is canonical SHA-256");

        check(PlacementProjection.resolve(List.of(first, first, second), target).equals(forward),
                "repeated identical WAL records are canonicalized instead of double-applied");
        check(PlacementDigest.compute(List.of(first, first, second), target).equals(forwardDigest),
                "repeated identical WAL records do not alter the target digest");
        PlacementRecord conflictingIdentity = new PlacementRecord(first.key(),
                List.of(new BlockWrite(x, y, z, 0, new byte[]{99})));
        boolean conflictingIdentityRejected = false;
        try {
            PlacementProjection.resolve(List.of(first, conflictingIdentity), target);
        } catch (IllegalStateException expected) {
            conflictingIdentityRejected = expected.getMessage().contains("Conflicting placement records");
        }
        check(conflictingIdentityRejected,
                "same stable placement identity with different content fails closed");

        boolean conflictingDigestRejected = false;
        try {
            PlacementDigest.compute(List.of(first, conflictingIdentity), target);
        } catch (IllegalStateException expected) {
            conflictingDigestRejected = expected.getMessage().contains("Conflicting placement records");
        }
        check(conflictingDigestRejected,
                "digest refuses ambiguous duplicate stable identities instead of hashing inconsistent history");

        var intentsA = intentRecord(world, new ChunkPos(-1, 2), "intent-a", x, y, z,
                new BlockEntityIntent(x, y, z, "Chest", new byte[]{1}),
                List.of(new PhysicsIntent(x, y, z, false), new PhysicsIntent(x, y, z, true)),
                new EntitySpawnIntent(java.util.UUID.fromString("00000000-0000-0000-0000-000000000002"),
                        "minecraft:pig", x + 0.25, y, z + 0.25, 0, 0, new byte[0]));
        var intentsB = intentRecord(world, new ChunkPos(-2, 2), "intent-b", x, y, z,
                new BlockEntityIntent(x, y, z, "Chest", new byte[]{2}),
                List.of(new PhysicsIntent(x, y, z, false)),
                new EntitySpawnIntent(java.util.UUID.fromString("00000000-0000-0000-0000-000000000001"),
                        "minecraft:cow", x + 0.5, y, z + 0.5, 90, 0, new byte[0]));
        var beForward = PlacementProjection.resolveBlockEntities(List.of(intentsA, intentsB), target);
        var beReverse = PlacementProjection.resolveBlockEntities(List.of(intentsB, intentsA), target);
        check(beForward.equals(beReverse), "BlockEntity winner is independent of anchor append order");
        var beWinner = intentsA.key().stableId().compareTo(intentsB.key().stableId()) < 0 ? intentsA : intentsB;
        check(java.util.Arrays.equals(beForward.firstEntry().getValue().intent().payload(),
                        beWinner.blockEntities().get(0).payload()),
                "BlockEntity conflict uses stable placement priority");
        var physicsForward = PlacementProjection.resolvePhysics(List.of(intentsA, intentsB), target);
        var physicsReverse = PlacementProjection.resolvePhysics(List.of(intentsB, intentsA), target);
        check(physicsForward.equals(physicsReverse) && physicsForward.size() == 1
                        && physicsForward.get(0).applyPhysics(),
                "physics duplicates merge deterministically with logical OR");
        var entitiesForward = PlacementProjection.resolveEntitySpawns(List.of(intentsA, intentsB), target);
        var entitiesReverse = PlacementProjection.resolveEntitySpawns(List.of(intentsB, intentsA), target);
        check(entitiesForward.equals(entitiesReverse) && entitiesForward.size() == 2,
                "entity spawn intents resolve in stable UUID order");
        check(entitiesForward.get(0).stableUuid().toString()
                        .compareTo(entitiesForward.get(1).stableUuid().toString()) < 0,
                "entity spawn order is canonical");
        System.out.println("Stage33ProjectionDeterminismTest: PASS (" + assertions + " assertions)");
    }

    private static void verifyPlacementIdentityEncoding(String world, ChunkPos anchor) {
        PlacementKey stable = new PlacementKey(world, 112233L, anchor, "feature", "test:structure",
                -1, 64, 33, 2, 0);
        PlacementKey same = new PlacementKey(world, 112233L, anchor, "feature", "test:structure",
                -1, 64, 33, 2, 0);
        check(stable.stableId().equals(same.stableId()),
                "identical root placement tuples must retain identical stable identity");

        expectInvalidKey(new PlacementKeyValues("world" + (char) 0x1f + "seed", "feature", "test:structure", 0L),
                "world-key separator is rejected before hashing");
        expectInvalidKey(new PlacementKeyValues(world, "feature" + (char) 0x1f + "child", "test:structure", 0L),
                "feature separator is rejected before hashing");
        expectInvalidKey(new PlacementKeyValues(world, "feature", "test:structure" + (char) 0x1f + "nested", 0L),
                "structure separator is rejected before hashing");
        expectInvalidKey(new PlacementKeyValues(world, "feature", "test:structure", -1L),
                "negative placement ordinals are rejected");
    }

    private static void expectInvalidKey(PlacementKeyValues values, String message) {
        boolean rejected = false;
        try {
            new PlacementKey(values.world(), 112233L, new ChunkPos(-1, 2), values.feature(),
                    values.structure(), -1, 64, 33, 2, values.ordinal());
        } catch (IllegalArgumentException expected) {
            rejected = true;
        }
        check(rejected, message);
    }

    private record PlacementKeyValues(String world, String feature, String structure, long ordinal) {}

    private static PlacementRecord record(String world, ChunkPos anchor, String feature,
                                          int x, int y, int z, List<BlockWrite> writes) {
        PlacementKey key = new PlacementKey(world, 112233L, anchor, feature, "test:overlap",
                x, y, z, 0, 0);
        return new PlacementRecord(key, writes);
    }

    private static PlacementRecord intentRecord(String world, ChunkPos anchor, String feature,
                                                int x, int y, int z, BlockEntityIntent blockEntity,
                                                List<PhysicsIntent> physics, EntitySpawnIntent spawn) {
        PlacementKey key = new PlacementKey(world, 112233L, anchor, feature, "test:intent-overlap",
                x, y, z, 0, 0);
        return new PlacementRecord(key, List.of(), List.of(blockEntity), physics, List.of(spawn));
    }

    private static void check(boolean condition, String message) {
        assertions++;
        if (!condition) throw new AssertionError(message);
    }
}
