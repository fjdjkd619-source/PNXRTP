package org.powernukkitx.terra.crosschunk.journal;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.concurrent.atomic.AtomicInteger;

public final class JournalEventSpoolDiskAdmissionTest {
    private JournalEventSpoolDiskAdmissionTest() { }

    public static void main(String[] args) throws Exception {
        ordinaryAppendFlushesBeforeReleasingReservation();
        maintenanceAppendStillReservesAndFlushesEachRecord();
        System.out.println("JournalEventSpoolDiskAdmissionTest: PASS");
    }

    private static void ordinaryAppendFlushesBeforeReleasingReservation() throws Exception {
        Path directory = Files.createTempDirectory("journal-spool-disk-admission");
        Path spoolPath = directory.resolve("history.spool");
        JournalEventSpool spool = new JournalEventSpool(spoolPath);
        try {
            spool.append(new JournalEvent.AnchorStarted(1, "world", new ChunkPos(2, 3)));
            require(Files.size(spoolPath) == spool.bytesWritten(),
                    "ordinary spool append returned before its reserved bytes were flushed");
            AtomicInteger visited = new AtomicInteger();
            spool.forEach(event -> visited.incrementAndGet());
            require(visited.get() == 1, "ordinary spool append could not be replayed");
        } finally {
            spool.close();
        }
        require(!Files.exists(spoolPath), "spool close did not delete the temporary history file");
    }

    private static void maintenanceAppendStillReservesAndFlushesEachRecord() throws Exception {
        Path directory = Files.createTempDirectory("journal-spool-maintenance-admission");
        Path spoolPath = directory.resolve("history.spool");
        JournalEventSpool spool = new JournalEventSpool(spoolPath);
        try {
            JournalMaintenanceGate.Lease maintenance = JournalMaintenanceGate.acquire();
            try {
                spool.append(new JournalEvent.AnchorStarted(1, "world", new ChunkPos(4, 5)));
                require(Files.size(spoolPath) == spool.bytesWritten(),
                        "maintenance spool append returned before its per-record reservation was flushed");
            } finally {
                maintenance.close();
            }
            AtomicInteger visited = new AtomicInteger();
            spool.forEach(event -> visited.incrementAndGet());
            require(visited.get() == 1, "maintenance spool append could not be replayed after flush");
        } finally {
            spool.close();
        }
        require(!Files.exists(spoolPath), "maintenance spool close did not delete its temporary file");
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
