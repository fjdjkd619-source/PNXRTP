package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.lang.reflect.Field;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Comparator;
import java.util.List;

/** The historical link counter is diagnostic, not a resident-memory measurement. */
public final class PlacementJournalTargetCapacityTest {
    private static final long OLD_LINK_CEILING = 515_625L;

    public static void main(String[] args) throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path wal = Files.createTempDirectory("target-capacity").resolve("world.wal");
        PlacementRecord first = record(0);
        PlacementRecord second = record(1);
        List<PlacementRecord> expected = List.of(first, second).stream()
                .sorted(Comparator.comparing(p -> p.key().stableId())).toList();
        String digest;
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            // An exact, inexpensive reproduction of the r100 admission failure.
            // A separate paged-index fixture exercises >515625 real disk links.
            Field links = PlacementJournal.class.getDeclaredField("retainedTargetIndexEntries");
            links.setAccessible(true);
            links.setLong(journal, OLD_LINK_CEILING);
            long sequence = journal.appendPlacement(first);
            require(links.getLong(journal) == OLD_LINK_CEILING + 2, "link statistics changed");
            long before = Files.size(wal);
            require(journal.appendPlacement(first) == sequence, "duplicate sequence changed");
            require(Files.size(wal) == before, "idempotent append wrote another WAL frame");
            require(links.getLong(journal) == OLD_LINK_CEILING + 2, "duplicate counted twice");
            journal.appendPlacement(second);
            digest = journal.placementDigestFor(new ChunkPos(0, 0));
            require(digest.equals(PlacementDigest.compute(expected, new ChunkPos(0, 0))),
                    "paged digest differs from canonical digest");
        }
        // Production grouped-derived, legacy and specialized block-only recovery must
        // rebuild the exact same projection. Existing derived files are never trusted.
        try (PlacementJournal journal = PlacementJournal.openBlockOnlyCopyForTest(wal)) {
            check(journal, first, expected, digest);
        }
        try (PlacementJournal journal = new PlacementJournal(wal, false)) {
            check(journal, first, expected, digest);
            journal.compact();
        }
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            check(journal, first, expected, digest);
        }
        System.out.println("PlacementJournalTargetCapacityTest: PASS");
    }

    private static void check(PlacementJournal journal, PlacementRecord first,
                              List<PlacementRecord> expected, String digest) throws IOException {
        for (ChunkPos target : List.of(new ChunkPos(0, 0), new ChunkPos(-1, 1))) {
            require(journal.placementsFor(target).equals(expected), "recovery changed payload/order");
            require(journal.placementDigestFor(target).equals(PlacementDigest.compute(expected, target)),
                    "recovery changed canonical digest");
        }
        require(journal.placementDigestFor(new ChunkPos(0, 0)).equals(digest), "digest changed");
        require(journal.appendPlacement(first) == 1L, "placement identity evicted on recovery");
        require(journal.placementsFor(new ChunkPos(Integer.MAX_VALUE, Integer.MIN_VALUE)).isEmpty(),
                "unrelated target returned false positives");
    }

    private static PlacementRecord record(int ordinal) {
        return new PlacementRecord(new PlacementKey("world", 7L, new ChunkPos(0, 0),
                "capacity", "structure", 0, 70, 0, 0, ordinal),
                List.of(new BlockWrite(0, 70, 0, 0, new byte[]{1}),
                        new BlockWrite(-1, 70, 16, 0, new byte[]{(byte) (ordinal + 2)})));
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
