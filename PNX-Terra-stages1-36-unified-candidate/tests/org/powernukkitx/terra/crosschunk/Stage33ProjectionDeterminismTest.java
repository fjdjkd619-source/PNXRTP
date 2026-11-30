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
        System.out.println("Stage33ProjectionDeterminismTest: PASS (" + assertions + " assertions)");
    }

    private static PlacementRecord record(String world, ChunkPos anchor, String feature,
                                          int x, int y, int z, List<BlockWrite> writes) {
        PlacementKey key = new PlacementKey(world, 112233L, anchor, feature, "test:overlap",
                x, y, z, 0, 0);
        return new PlacementRecord(key, writes);
    }

    private static void check(boolean condition, String message) {
        assertions++;
        if (!condition) throw new AssertionError(message);
    }
}
