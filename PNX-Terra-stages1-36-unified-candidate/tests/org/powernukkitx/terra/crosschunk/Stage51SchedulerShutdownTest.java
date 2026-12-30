package org.powernukkitx.terra.crosschunk;

import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;

public final class Stage51SchedulerShutdownTest {
    public static void main(String[] args) throws Exception {
        Path wal = Files.createTempDirectory("stage51-scheduler-").resolve("journal.wal");
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            ChunkPos anchor = new ChunkPos(-4, 7);
            CrossChunkDependencyScheduler scheduler =
                    new CrossChunkDependencyScheduler("stage51-world", journal, ignored -> true);
            var session = scheduler.openAnchor(anchor);
            var ticket = session.beginPlacement();
            scheduler.beginClose();

            boolean rejected = false;
            try { session.beginPlacement(); }
            catch (IllegalStateException expected) { rejected = true; }
            check(rejected, "CLOSING rejects new placement tickets");

            PlacementRecord record = new PlacementRecord(
                    new PlacementKey("stage51-world", 7L, anchor, "feature", "structure",
                            -64, 10, 112, 0, ticket.ordinal()),
                    List.of(new BlockWrite(-64, 10, 112, 0, new byte[]{9})));
            ticket.commit(record);
            session.finishPopulation();
            scheduler.close();
            check(journal.isAnchorCompleted("stage51-world", anchor),
                    "existing ticket and anchor session drain before scheduler close");

            AtomicInteger requests = new AtomicInteger();
            CrossChunkDependencyScheduler retrying =
                    new CrossChunkDependencyScheduler("retry-world", journal, ignored -> {
                        requests.incrementAndGet();
                        return false;
                    });
            retrying.registerTarget(new ChunkPos(0, 0), 0, 0, true);
            int beforeClose = requests.get();
            retrying.beginClose();
            Thread.sleep(350);
            check(requests.get() == beforeClose, "delayed retry is cancelled during CLOSING");
            retrying.close();
        }
        System.out.println("Stage51SchedulerShutdownTest: PASS");
    }

    private static void check(boolean value, String message) {
        if (!value) throw new AssertionError(message);
    }
}
