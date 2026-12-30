package org.powernukkitx.terra.crosschunk.journal;

import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

public final class PlacementJournalRetentionLimitTest {
    public static void main(String[] args) throws Exception {
        Path directory = Files.createTempDirectory("journal-world-key-limit");
        Path wal = directory.resolve("world.wal");
        String maximum = "é".repeat(128);
        String oversized = "é".repeat(129);
        ChunkPos anchor = new ChunkPos(3, -8);
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            journal.appendAnchorStarted(maximum, anchor);
            require(journal.isAnchorStarted(maximum, anchor),
                    "world keys at the 256-byte UTF-8 limit must be accepted");
            expectIOException(() -> journal.appendAnchorStarted(oversized, new ChunkPos(4, -8)));
            expectIOException(() -> journal.appendPlacement(record(oversized, "oversized-placement")));
            ChunkPos target = new ChunkPos(12, -9);
            String emptyDigest = PlacementDigest.compute(List.of(), target);
            expectIOException(() -> journal.appendChunkApplied(oversized, target, emptyDigest));

            Field identityBytes = PlacementJournal.class.getDeclaredField("retainedIdentityBytes");
            identityBytes.setAccessible(true);
            Field identityLimit = PlacementJournal.class.getDeclaredField("MAX_RETAINED_IDENTITY_BYTES");
            identityLimit.setAccessible(true);
            identityBytes.setLong(journal, identityLimit.getLong(null));
            long before = Files.size(wal);
            expectIOException(() -> journal.appendAnchorStarted("another-world", new ChunkPos(7, 7)));
            require(Files.size(wal) == before,
                    "identity-byte quota rejection must happen before durable WAL append");

            List<BlockWrite> withinLimitWrites = new ArrayList<>();
            for (int index = 0; index < 256; index++)
                withinLimitWrites.add(new BlockWrite(index * 16, 64, 0, 0, "stone".getBytes(StandardCharsets.UTF_8)));
            PlacementRecord withinLimit = new PlacementRecord(
                    new PlacementKey("world", 8L, new ChunkPos(0, 0),
                            "wide-ok", "wide-structure", 0, 64, 0, 0, 0), withinLimitWrites);
            require(withinLimit.targetChunks().size() == 256,
                    "the documented 256-target-chunk boundary must be accepted");

            List<BlockWrite> writes = new ArrayList<>();
            for (int index = 0; index <= 256; index++)
                writes.add(new BlockWrite(index * 16, 64, 0, 0, "stone".getBytes(StandardCharsets.UTF_8)));
            PlacementRecord tooManyTargets = new PlacementRecord(
                    new PlacementKey("world", 9L, new ChunkPos(0, 0),
                            "wide", "wide-structure", 0, 64, 0, 0, 0), writes);
            expectIllegalArgument(tooManyTargets::targetChunks);
        }
        expectIllegalArgument(() -> new JournalCheckpoint.Snapshot(1L,
                List.of(new JournalEvent.AnchorStarted(1L, oversized, anchor))));
        expectIllegalArgument(() -> new JournalCheckpoint.Snapshot(1L,
                List.of(new JournalEvent.PlacementCommitted(1L, record(oversized, "oversized-checkpoint")))));
        String appliedDigest = PlacementDigest.compute(List.of(), anchor);
        expectIllegalArgument(() -> new JournalCheckpoint.Snapshot(1L,
                List.of(new JournalEvent.ChunkApplied(1L, oversized, anchor, appliedDigest))));
        System.out.println("PlacementJournalRetentionLimitTest: PASS");
    }

    private static PlacementRecord record(String worldKey, String feature) {
        return new PlacementRecord(
                new PlacementKey(worldKey, 1L, new ChunkPos(0, 0), feature,
                        "structure", 0, 64, 0, 0, 0),
                List.of(new BlockWrite(0, 64, 0, 0,
                        "minecraft:stone".getBytes(StandardCharsets.UTF_8))));
    }

    private static void expectIOException(IoAction action) throws Exception {
        try {
            action.run();
            throw new AssertionError("expected IOException");
        } catch (java.io.IOException expected) {
            // Expected fail-closed behavior.
        }
    }

    private static void expectIllegalArgument(Runnable action) {
        try {
            action.run();
            throw new AssertionError("expected IllegalArgumentException");
        } catch (IllegalArgumentException expected) {
            // Expected fail-closed behavior.
        }
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }

    @FunctionalInterface
    private interface IoAction { void run() throws Exception; }
}
