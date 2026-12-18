package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.file.Files;
import java.nio.file.Path;

/** Checks that a corrupt read-only open releases transient maintenance admission. */
public final class PlacementJournalFailedOpenReservationTest {
    private PlacementJournalFailedOpenReservationTest() { }

    public static void main(String[] args) throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-failed-open-reservation");
        Path corrupt = directory.resolve("corrupt.wal");
        byte[] invalidHeader = ByteBuffer.allocate(8).putInt(0x01020304).putInt(4).array();
        Files.write(corrupt, invalidHeader);

        for (int attempt = 0; attempt < 2; attempt++) {
            try {
                PlacementJournal unexpected = new PlacementJournal(corrupt);
                unexpected.close();
                throw new AssertionError("corrupt WAL unexpectedly opened");
            } catch (IOException expected) {
                require(expected.getMessage().contains("Placement WAL corruption"),
                        "corrupt WAL failed for an unexpected reason: " + expected);
            }
            require(java.util.Arrays.equals(invalidHeader, Files.readAllBytes(corrupt)),
                    "failed corrupt-WAL open modified authoritative bytes");
            require(JournalDiskBudget.reservedBytesForTest(corrupt) == 0L,
                    "failed open retained a transient maintenance or cleanup reservation");
        }

        try (PlacementJournal reopened = new PlacementJournal(directory.resolve("next.wal"))) {
            require(reopened.stats().lastSequence() == 0L,
                    "another journal could not open after failed corrupt-WAL attempts");
        }
        require(JournalDiskBudget.reservedBytesForTest(corrupt) == 0L,
                "closing a successfully reopened journal leaked the maintenance reservation");
        System.out.println("PlacementJournalFailedOpenReservationTest: PASS");
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
