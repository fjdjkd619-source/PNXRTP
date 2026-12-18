package org.powernukkitx.terra.crosschunk.journal;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.UUID;

/** Verifies the production streaming digest is byte-for-byte compatible with the list API. */
public final class PlacementDigestStreamingTest {
    private PlacementDigestStreamingTest() { }

    public static void main(String[] args) throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("placement-digest-streaming");
        Path wal = directory.resolve("world.wal");
        ChunkPos target = new ChunkPos(3, -2);
        PlacementKey firstKey = new PlacementKey("world", 77L, new ChunkPos(1, 1),
                "feature-a", "structure-a", 48, 70, -32, 1, 9L);
        PlacementKey secondKey = new PlacementKey("world", 78L, new ChunkPos(2, 1),
                "feature-b", "structure-b", 49, 71, -31, 2, 10L);
        UUID firstUuid = EntitySpawnIntent.deterministicUuid(firstKey.stableId(), 0);
        UUID secondUuid = EntitySpawnIntent.deterministicUuid(secondKey.stableId(), 0);
        PlacementRecord first = new PlacementRecord(firstKey,
                List.of(new BlockWrite(48, 70, -32, 0,
                        "minecraft:stone".getBytes(StandardCharsets.UTF_8))),
                List.of(), List.of(),
                List.of(new EntitySpawnIntent(firstUuid, "minecraft:pig",
                        48.5, 70.0, -31.5, 0.0f, 0.0f, new byte[0])));
        PlacementRecord second = new PlacementRecord(secondKey,
                List.of(new BlockWrite(49, 71, -31, 0,
                        "minecraft:granite".getBytes(StandardCharsets.UTF_8))),
                List.of(), List.of(),
                List.of(new EntitySpawnIntent(secondUuid, "minecraft:cow",
                        49.5, 71.0, -30.5, 90.0f, 0.0f, new byte[]{1, 2, 3})));

        try (PlacementJournal journal = new PlacementJournal(wal)) {
            journal.appendPlacement(second);
            journal.appendPlacement(first);
            String materialized = PlacementDigest.compute(journal.placementsFor(target), target);
            String streaming = journal.placementDigestFor(target);
            require(materialized.equals(streaming),
                    "streaming target digest differs from the canonical list digest");
            journal.appendChunkApplied("world", target, streaming);
            require(journal.isChunkApplied("world", target, streaming),
                    "applied-chunk verification did not accept the streaming digest");

            ChunkPos emptyTarget = new ChunkPos(100, 100);
            String emptyMaterialized = PlacementDigest.compute(List.of(), emptyTarget);
            String emptyStreaming = journal.placementDigestFor(emptyTarget);
            require(emptyMaterialized.equals(emptyStreaming),
                    "streaming empty-target digest differs from the canonical empty digest");

            JournalHeapBudget.Lease pressure = JournalHeapBudget.reserve(
                    JournalHeapBudget.availableBytesForTest() / 3L);
            try {
                String pressured = journal.placementDigestFor(target);
                require(streaming.equals(pressured),
                        "streaming digest changed while the process heap budget was occupied");
                journal.appendChunkApplied("world", target, pressured);
                require(journal.isChunkApplied("world", target, pressured),
                        "ChunkApplied acknowledgement failed under bounded heap pressure");
            } finally {
                pressure.close();
            }
        }
        System.out.println("PlacementDigestStreamingTest: PASS");
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
