package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

public final class JournalEventExternalCompactorCleanupTest {
    private JournalEventExternalCompactorCleanupTest() { }

    public static void main(String[] args) throws Exception {
        cleanupContinuesAfterAnEarlierArtifactCannotBeDeleted();
        System.out.println("JournalEventExternalCompactorCleanupTest: PASS");
    }

    private static void cleanupContinuesAfterAnEarlierArtifactCannotBeDeleted() throws Exception {
        Path directory = Files.createTempDirectory("journal-compactor-cleanup-aggregation");
        Path undeletableRunDirectory = Files.createDirectory(directory.resolve("blocked-run"));
        Files.writeString(undeletableRunDirectory.resolve("child.bin"), "keep");
        Path sequenceRun = Files.writeString(directory.resolve("sequence-run.bin"), "delete");
        Path deduplicatedSpool = Files.writeString(directory.resolve("deduplicated.spool"), "delete");
        IOException primary = new IOException("primary compaction failure");

        JournalEventExternalCompactor.cleanupArtifacts(
                List.of(undeletableRunDirectory), List.of(sequenceRun), deduplicatedSpool, primary);

        require(Files.exists(undeletableRunDirectory),
                "cleanup unexpectedly removed a non-empty run directory");
        require(!Files.exists(sequenceRun),
                "sequence-run cleanup was skipped after identity-run cleanup failed");
        require(!Files.exists(deduplicatedSpool),
                "deduplicated spool cleanup was skipped after an earlier cleanup failure");
        require(primary.getSuppressed().length == 1,
                "cleanup failure was not attached to the primary compaction failure");
        require(primary.getSuppressed()[0] instanceof IOException,
                "cleanup failure was not preserved as an IOException");
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
