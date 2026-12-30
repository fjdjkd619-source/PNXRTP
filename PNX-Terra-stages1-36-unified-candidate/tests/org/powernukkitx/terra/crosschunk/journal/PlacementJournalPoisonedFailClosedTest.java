package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.lang.reflect.Field;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

public final class PlacementJournalPoisonedFailClosedTest {
    public static void main(String[] args) throws Exception {
        Path directory = Files.createTempDirectory("journal-poisoned-");
        Path wal = directory.resolve("journal.wal");
        ChunkPos target = new ChunkPos(2, -3);
        PlacementRecord record = new PlacementRecord(
                new PlacementKey("poison-test", 42L, target, "feature", "structure",
                        32, 8, -48, 0, 1),
                List.of(new BlockWrite(32, 8, -48, 0, new byte[]{1})));

        PlacementJournal journal = new PlacementJournal(wal);
        try {
            journal.appendAnchorStarted("poison-test", target);
            journal.appendPlacement(record);
            journal.appendAnchorCompleted("poison-test", target);
            String digest = PlacementDigest.compute(List.of(record), target);
            journal.appendChunkApplied("poison-test", target, digest);

            Field poisoned = PlacementJournal.class.getDeclaredField("poisoned");
            poisoned.setAccessible(true);
            poisoned.setBoolean(journal, true);

            expectIOException(() -> journal.appendPlacement(record), "placement idempotent return");
            expectIOException(() -> journal.appendAnchorStarted("poison-test", target), "anchor-start idempotent return");
            expectIOException(() -> journal.appendAnchorCompleted("poison-test", target), "anchor-complete idempotent return");
            expectIOException(() -> journal.appendChunkApplied("poison-test", target, digest), "chunk-ack idempotent return");

            expectIllegalState(() -> journal.isAnchorStarted("poison-test", target), "started-anchor read");
            expectIllegalState(() -> journal.isAnchorCompleted("poison-test", target), "completed-anchor read");
            expectIllegalState(() -> journal.isChunkApplied("poison-test", target, digest), "applied-chunk read");
            expectIllegalState(() -> journal.incompleteAnchors("poison-test"), "incomplete-anchor read");
            expectIllegalState(journal::events, "event history read");
            expectIllegalState(() -> journal.placementsFor(target), "placement projection read");
            expectIllegalState(journal::lastSequence, "last-sequence read");

            expectIOException(journal::checkpointSnapshot, "checkpoint snapshot");
            expectIOException(() -> journal.writeCheckpoint(directory.resolve("checkpoint")), "checkpoint write");
            expectIOException(journal::compact, "compaction");
            expectIOException(journal::stats, "journal stats");

            if (!journal.path().equals(wal)) throw new AssertionError("immutable path accessor should remain available");
        } finally {
            journal.close();
        }
        System.out.println("PlacementJournalPoisonedFailClosedTest: PASS");
    }

    private static void expectIOException(ThrowingRunnable action, String label) throws Exception {
        try {
            action.run();
            throw new AssertionError(label + " bypassed poisoned journal guard");
        } catch (IOException expected) {
            // Expected fail-closed result.
        }
    }

    private static void expectIllegalState(ThrowingRunnable action, String label) throws Exception {
        try {
            action.run();
            throw new AssertionError(label + " returned data from poisoned journal");
        } catch (IllegalStateException expected) {
            // Expected fail-closed result.
        }
    }

    @FunctionalInterface
    private interface ThrowingRunnable {
        void run() throws Exception;
    }
}
