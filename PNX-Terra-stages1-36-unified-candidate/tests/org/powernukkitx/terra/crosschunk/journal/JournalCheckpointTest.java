package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.UUID;

public final class JournalCheckpointTest {
    public static void main(String[] args) throws Exception {
        roundTripsAllEventKindsAndIntentPayloads();
        rejectsPayloadTamperingWithoutModifyingCheckpoint();
        rejectsTruncatedCheckpoint();
        atomicallyReplacesExistingCheckpoint();
        streamsLargeCheckpointPayloadAndCleansTemporaryFiles();
        rejectsCheckpointPayloadTrailingBytes();
        journalExportsConsistentCheckpointSnapshot();
        rejectsInvalidNoCopyCheckpointInput();
        streamsCheckpointEventsDirectlyIntoConsumer();
        spoolsEventsOnDiskAndDetectsCorruption();
        spoolRemainsAppendableAfterReplay();
        externallyCompactsDuplicateEventsWithStableSequenceOrder();
        System.out.println("JournalCheckpointTest: PASS");
    }

    private static void roundTripsAllEventKindsAndIntentPayloads() throws Exception {
        Path directory = Files.createTempDirectory("journal-checkpoint-roundtrip");
        Path file = directory.resolve("world.pnxterra.checkpoint");
        PlacementKey key = new PlacementKey("world|seed=77|dimension=0", 77L,
                new ChunkPos(-2, 3), "terra:oak", "terra:ancient_oak",
                -31, 68, 49, 2, 9L);
        EntitySpawnIntent spawn = new EntitySpawnIntent(UUID.fromString("3c7b7e3a-60db-5f6e-8f3e-2b8d9f75b901"),
                "minecraft:villager", -30.5, 69.0, 50.25, 90.0f, 0.0f, new byte[]{4, 5, 6});
        PlacementRecord record = new PlacementRecord(key,
                List.of(new BlockWrite(-31, 68, 49, 0, new byte[]{1, 2}),
                        new BlockWrite(-31, 68, 49, 1, new byte[]{3})),
                List.of(new BlockEntityIntent(-31, 68, 49, "minecraft:chest", new byte[]{7, 8})),
                List.of(new PhysicsIntent(-31, 68, 49, true)),
                List.of(spawn));
        String digest = "a".repeat(64);
        JournalCheckpoint.Snapshot snapshot = new JournalCheckpoint.Snapshot(4L, List.of(
                new JournalEvent.PlacementCommitted(1L, record),
                new JournalEvent.AnchorStarted(2L, "world|seed=77|dimension=0", new ChunkPos(-2, 3)),
                new JournalEvent.AnchorCompleted(3L, "world|seed=77|dimension=0", new ChunkPos(-2, 3)),
                new JournalEvent.ChunkApplied(4L, "world|seed=77|dimension=0", new ChunkPos(-1, 3), digest)));

        JournalCheckpoint.writeAtomically(file, snapshot);
        require(Files.size(file) == JournalCheckpoint.fileBytesForPayload(
                        checkpointPayloadBytes(snapshot.events())),
                "checkpoint admission size calculation differs from PXCP encoding");
        JournalCheckpoint.Snapshot restored = JournalCheckpoint.read(file);
        require(snapshot.equals(restored), "checkpoint round-trip changed logical state");
        try (var files = Files.list(directory)) {
            require(files.count() == 1L, "temporary checkpoint file was left behind");
        }
    }

    private static long checkpointPayloadBytes(List<JournalEvent> events) throws Exception {
        Path directory = Files.createTempDirectory("journal-checkpoint-size");
        Path spoolPath = directory.resolve("events.spool");
        try (JournalEventSpool spool = new JournalEventSpool(spoolPath)) {
            for (JournalEvent event : events) spool.append(event);
            return spool.checkpointPayloadBytes();
        }
    }

    private static void rejectsPayloadTamperingWithoutModifyingCheckpoint() throws Exception {
        Path directory = Files.createTempDirectory("journal-checkpoint-tamper");
        Path file = directory.resolve("checkpoint.bin");
        JournalCheckpoint.writeAtomically(file, new JournalCheckpoint.Snapshot(0L, List.of()));
        byte[] original = Files.readAllBytes(file);
        byte[] changed = original.clone();
        changed[changed.length - 1] ^= 0x01;
        Files.write(file, changed);
        byte[] corrupted = Files.readAllBytes(file);
        expectIOException(() -> JournalCheckpoint.read(file));
        require(java.util.Arrays.equals(corrupted, Files.readAllBytes(file)),
                "failed checkpoint read modified source file");
    }

    private static void rejectsTruncatedCheckpoint() throws Exception {
        Path directory = Files.createTempDirectory("journal-checkpoint-truncated");
        Path file = directory.resolve("checkpoint.bin");
        Files.write(file, new byte[]{0x50, 0x58, 0x43, 0x50, 0, 0, 0, 1});
        expectIOException(() -> JournalCheckpoint.read(file));
    }

    private static void atomicallyReplacesExistingCheckpoint() throws Exception {
        Path directory = Files.createTempDirectory("journal-checkpoint-replace");
        Path file = directory.resolve("checkpoint.bin");
        JournalCheckpoint.writeAtomically(file, new JournalCheckpoint.Snapshot(0L, List.of()));
        JournalCheckpoint.Snapshot next = new JournalCheckpoint.Snapshot(2L, List.of(
                new JournalEvent.AnchorStarted(2L, "world", new ChunkPos(1, 1))));
        JournalCheckpoint.writeAtomically(file, next);
        require(next.equals(JournalCheckpoint.read(file)), "atomic replacement did not publish new snapshot");
    }


    private static void streamsLargeCheckpointPayloadAndCleansTemporaryFiles() throws Exception {
        Path directory = Files.createTempDirectory("journal-checkpoint-streaming");
        Path file = directory.resolve("large.checkpoint");
        java.util.ArrayList<JournalEvent> events = new java.util.ArrayList<>();
        for (int index = 1; index <= 20_000; index++) {
            events.add(new JournalEvent.AnchorStarted(index, "world", new ChunkPos(index, -index)));
        }
        JournalCheckpoint.Snapshot snapshot = new JournalCheckpoint.Snapshot(20_000L, events);
        JournalCheckpoint.writeAtomically(file, snapshot);
        require(snapshot.equals(JournalCheckpoint.read(file)),
                "streamed checkpoint changed logical state");
        try (var files = Files.list(directory)) {
            require(files.count() == 1L, "streaming checkpoint left temporary payload files behind");
        }
    }

    private static void rejectsCheckpointPayloadTrailingBytes() throws Exception {
        Path directory = Files.createTempDirectory("journal-checkpoint-trailing");
        Path file = directory.resolve("trailing.checkpoint");
        JournalCheckpoint.writeAtomically(file, new JournalCheckpoint.Snapshot(0L, List.of()));
        byte[] original = Files.readAllBytes(file);
        // Insert an extra byte into the declared payload and update its length and hash,
        // so rejection proves the decoder checks logical payload exhaustion, not just SHA.
        byte[] payload = java.util.Arrays.copyOfRange(original, 12, original.length - 32);
        byte[] expanded = java.util.Arrays.copyOf(payload, payload.length + 1);
        expanded[expanded.length - 1] = 0x55;
        java.nio.ByteBuffer header = java.nio.ByteBuffer.allocate(12)
                .putInt(0x50584350).putInt(1).putInt(expanded.length);
        byte[] digest;
        try {
            java.security.MessageDigest sha = java.security.MessageDigest.getInstance("SHA-256");
            sha.update(header.array());
            digest = sha.digest(expanded);
        } catch (java.security.NoSuchAlgorithmException impossible) {
            throw new AssertionError(impossible);
        }
        try (java.io.OutputStream output = Files.newOutputStream(file)) {
            output.write(header.array());
            output.write(expanded);
            output.write(digest);
        }
        expectIOException(() -> JournalCheckpoint.read(file));
    }

    private static void journalExportsConsistentCheckpointSnapshot() throws Exception {
        Path directory = Files.createTempDirectory("journal-checkpoint-integration");
        Path wal = directory.resolve("world.wal");
        Path checkpoint = directory.resolve("world.checkpoint");
        JournalCheckpoint.Snapshot expected;
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            journal.appendAnchorStarted("world", new ChunkPos(4, -7));
            journal.appendAnchorCompleted("world", new ChunkPos(4, -7));
            expected = journal.checkpointSnapshot();
            journal.writeCheckpoint(checkpoint);
            require(expected.equals(JournalCheckpoint.read(checkpoint)),
                    "journal checkpoint API did not publish a consistent snapshot");
            require(Files.size(wal) > 0L, "Stage 43 unexpectedly modified or truncated the WAL");
        }
        require(expected.lastSequence() == 2L, "checkpoint watermark does not match committed WAL prefix");
    }

    private static void rejectsInvalidNoCopyCheckpointInput() throws Exception {
        Path directory = Files.createTempDirectory("journal-checkpoint-no-copy-validation");
        Path file = directory.resolve("invalid.checkpoint");
        List<JournalEvent> invalid = List.of(
                new JournalEvent.AnchorStarted(2L, "world", new ChunkPos(1, 1)),
                new JournalEvent.AnchorStarted(1L, "world", new ChunkPos(2, 2)));
        expectIOException(() -> JournalCheckpoint.writeAtomically(file, 2L, invalid));
        require(!Files.exists(file), "invalid no-copy checkpoint input was published");
        try (var files = Files.list(directory)) {
            require(files.count() == 0L, "invalid no-copy checkpoint left temporary files");
        }
    }

    private static void streamsCheckpointEventsDirectlyIntoConsumer() throws Exception {
        Path directory = Files.createTempDirectory("journal-checkpoint-read-each");
        Path file = directory.resolve("events.checkpoint");
        List<JournalEvent> expected = List.of(
                new JournalEvent.AnchorStarted(1L, "world", new ChunkPos(3, 4)),
                new JournalEvent.AnchorCompleted(2L, "world", new ChunkPos(3, 4)),
                new JournalEvent.ChunkApplied(3L, "world", new ChunkPos(5, 6), "b".repeat(64)));
        JournalCheckpoint.writeAtomically(file, new JournalCheckpoint.Snapshot(3L, expected));
        java.util.ArrayList<JournalEvent> replayed = new java.util.ArrayList<>();
        long watermark = JournalCheckpoint.readEach(file, replayed::add);
        require(watermark == 3L, "streamed checkpoint returned incorrect watermark");
        require(expected.equals(replayed), "streamed checkpoint replay changed event order/content");
    }

    private static void spoolsEventsOnDiskAndDetectsCorruption() throws Exception {
        Path directory = Files.createTempDirectory("journal-event-spool");
        Path spoolPath = directory.resolve("events.spool");
        java.util.ArrayList<JournalEvent> expected = new java.util.ArrayList<>();
        try (JournalEventSpool spool = new JournalEventSpool(spoolPath)) {
            for (int index = 1; index <= 20_000; index++) {
                JournalEvent event = new JournalEvent.AnchorStarted(index, "world",
                        new ChunkPos(index, -index));
                expected.add(event);
                spool.append(event);
            }
            require(spool.eventCount() == expected.size(), "event spool count mismatch");
            require(spool.bytesWritten() > expected.size() * 16L,
                    "event spool did not persist framed records");
            java.util.ArrayList<JournalEvent> replayed = new java.util.ArrayList<>();
            spool.forEach(replayed::add);
            require(expected.equals(replayed), "event spool replay changed event sequence/content");
            byte[] damaged = Files.readAllBytes(spoolPath);
            damaged[4] ^= 0x01;
            Files.write(spoolPath, damaged);
            expectIOException(() -> spool.forEach(ignored -> { }));
        }
        require(!Files.exists(spoolPath), "event spool temporary file was not deleted");
    }

    private static void spoolRemainsAppendableAfterReplay() throws Exception {
        Path directory = Files.createTempDirectory("journal-spool-append-after-read");
        Path file = directory.resolve("history.spool");
        try (JournalEventSpool spool = new JournalEventSpool(file)) {
            spool.append(new JournalEvent.AnchorStarted(1L, "world", new ChunkPos(1, 2)));
            java.util.ArrayList<JournalEvent> firstRead = new java.util.ArrayList<>();
            spool.forEach(firstRead::add);
            require(firstRead.size() == 1, "first spool replay lost its event");
            spool.append(new JournalEvent.AnchorCompleted(2L, "world", new ChunkPos(1, 2)));
            java.util.ArrayList<JournalEvent> secondRead = new java.util.ArrayList<>();
            spool.forEach(secondRead::add);
            require(secondRead.size() == 2, "spool was not appendable after replay");
            require(((JournalEvent.AnchorCompleted) secondRead.get(1)).sequence() == 2L,
                    "append-after-replay changed event ordering");
        }
        require(!Files.exists(file), "appendable spool file was not deleted on close");
    }

    private static void externallyCompactsDuplicateEventsWithStableSequenceOrder() throws Exception {
        Path directory = Files.createTempDirectory("journal-external-compactor");
        Path output = directory.resolve("compacted.spool");
        java.util.Map<Integer, Long> latestByChunk = new java.util.HashMap<>();
        java.util.ArrayList<JournalEvent> input = new java.util.ArrayList<>();
        long sequence = 0;
        for (int pass = 0; pass < 3; pass++) {
            for (int chunk = 0; chunk < 10_000; chunk++) {
                sequence++;
                input.add(new JournalEvent.AnchorStarted(sequence, "world",
                        new ChunkPos(chunk, -chunk)));
                latestByChunk.put(chunk, sequence);
            }
        }
        try (JournalEventSpool compacted = JournalEventExternalCompactor.compact(
                input, directory, output)) {
            require(compacted.eventCount() == latestByChunk.size(),
                    "external compactor retained duplicate logical events");
            java.util.ArrayList<Long> replayedSequences = new java.util.ArrayList<>();
            java.util.Map<Integer, Long> replayed = new java.util.HashMap<>();
            compacted.forEach(event -> {
                JournalEvent.AnchorStarted anchor = (JournalEvent.AnchorStarted) event;
                replayed.put(anchor.anchor().x(), anchor.sequence());
                replayedSequences.add(anchor.sequence());
            });
            require(replayed.equals(latestByChunk), "external compactor did not keep latest event per key");
            for (int index = 1; index < replayedSequences.size(); index++) {
                require(replayedSequences.get(index - 1) < replayedSequences.get(index),
                        "external compactor output is not sequence ordered");
            }
        }
        require(!Files.exists(output), "external compactor output spool was not cleaned up");
    }

    private static void expectIOException(IoAction action) throws Exception {
        try {
            action.run();
            throw new AssertionError("expected IOException");
        } catch (IOException expected) {
            // Expected fail-closed behavior.
        }
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }

    @FunctionalInterface
    private interface IoAction {
        void run() throws Exception;
    }
}
