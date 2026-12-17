package org.powernukkitx.terra.crosschunk.journal;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

public final class PlacementJournalTargetIndexPublicationTest {
    public static void main(String[] args) throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-target-index-publication");
        Path wal = directory.resolve("world.wal");
        ChunkPos target = new ChunkPos(1, -1);
        PlacementRecord expected = new PlacementRecord(
                new PlacementKey("world", 98L, new ChunkPos(0, -1), "target-index", "cross-chunk",
                        16, 70, -1, 0, 1L),
                List.of(new BlockWrite(16, 70, -1, 0,
                        "minecraft:stone".getBytes(StandardCharsets.UTF_8))),
                List.of(), List.of(), List.of());

        try (PlacementJournal journal = new PlacementJournal(wal)) {
            journal.appendPlacement(expected);
            require(journal.placementsFor(target).equals(List.of(expected)),
                    "durable target-index publication omitted the cross-chunk placement");
        }

        try (PlacementJournal recovered = new PlacementJournal(wal)) {
            require(recovered.placementsFor(target).equals(List.of(expected)),
                    "WAL recovery did not rebuild the target index from the committed placement");
            require(recovered.stats().placementCount() == 1,
                    "WAL recovery rebuilt an incorrect placement count");
        }
        System.out.println("PlacementJournalTargetIndexPublicationTest: PASS");
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
