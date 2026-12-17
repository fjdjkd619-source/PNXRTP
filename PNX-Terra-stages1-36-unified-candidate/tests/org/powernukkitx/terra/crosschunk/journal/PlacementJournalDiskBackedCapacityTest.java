package org.powernukkitx.terra.crosschunk.journal;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

public final class PlacementJournalDiskBackedCapacityTest {
    private static final int PLACEMENTS_BEYOND_LEGACY_LIMIT = 25_001;

    public static void main(String[] args) throws Exception {
        Path directory = Files.createTempDirectory("journal-placement-disk-capacity");
        Path wal = directory.resolve("world.wal");
        byte[] stone = "minecraft:stone".getBytes(StandardCharsets.UTF_8);
        PlacementRecord first = placement(0, stone);
        PlacementRecord last = placement(PLACEMENTS_BEYOND_LEGACY_LIMIT - 1, stone);

        try (PlacementJournal journal = new PlacementJournal(wal)) {
            for (int i = 0; i < PLACEMENTS_BEYOND_LEGACY_LIMIT; i++)
                journal.appendPlacement(placement(i, stone));

            require(journal.stats().placementCount() == PLACEMENTS_BEYOND_LEGACY_LIMIT,
                    "journal did not retain placements beyond the previous global ceiling");
            require(journal.placementsFor(first.key().anchor()).equals(List.of(first)),
                    "first disk-backed placement is not queryable after exceeding the old ceiling");
            require(journal.placementsFor(last.key().anchor()).equals(List.of(last)),
                    "last disk-backed placement is not queryable after exceeding the old ceiling");
        }

        try (PlacementJournal recovered = new PlacementJournal(wal)) {
            require(recovered.stats().placementCount() == PLACEMENTS_BEYOND_LEGACY_LIMIT,
                    "journal recovery lost placements beyond the previous global ceiling");
            require(recovered.placementsFor(first.key().anchor()).equals(List.of(first)),
                    "first placement did not survive disk-backed index recovery");
            require(recovered.placementsFor(last.key().anchor()).equals(List.of(last)),
                    "last placement did not survive disk-backed index recovery");
        }
        System.out.println("PlacementJournalDiskBackedCapacityTest: PASS");
    }

    private static PlacementRecord placement(int index, byte[] stone) {
        ChunkPos anchor = new ChunkPos(index, -index);
        int x = index * 16;
        int z = -index * 16;
        return new PlacementRecord(
                new PlacementKey("world", 42L, anchor, "feature", "structure", x, 64, z, 0, index),
                List.of(new BlockWrite(x, 64, z, 0, stone)));
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
