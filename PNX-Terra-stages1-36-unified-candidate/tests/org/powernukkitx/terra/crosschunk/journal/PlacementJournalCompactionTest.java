package org.powernukkitx.terra.crosschunk.journal;

import java.nio.file.Files;
import java.nio.file.Path;

public final class PlacementJournalCompactionTest {
    public static void main(String[] args) throws Exception {
        compactsWalAndReplaysNewerEvents();
        compactsPlacementRecordsAndRebuildsTargetIndexesAfterReopen();
        removesAbandonedCompactionScratchOnOpen();
        externalCompactorBoundsMergeFanInAndCleansIntermediateRuns();
        rebuildsDiskBackedPlacementRecordsFromWal();
        rejectsMalformedPlacementIndexBeforeWalAndRecoversAfterRepair();
        rebuildsDiskBackedAnchorIndexesFromWal();
        rebuildsDiskBackedAppliedChunkIndexesFromWal();
        compactionCheckpointsCompactedHistoryBeforePostCheckpointAppend();
        finishesCompactionInterruptedAfterMarkerPublication();
        poisonsAfterCompactionRotationError();
        replaysEventsAppendedAfterStandaloneCheckpoint();
        rejectsCorruptCompactionMarkerWithoutTruncatingWal();
        System.out.println("PlacementJournalCompactionTest: PASS");
    }

    private static void removesAbandonedCompactionScratchOnOpen() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-compaction-scratch-recovery");
        Path wal = directory.resolve("world.wal");
        Path scratch = directory.resolve("world.wal.scratch");
        Files.createDirectories(scratch);
        Path abandonedRun = scratch.resolve("pnx-run-crash-residue.bin");
        Path abandonedSpool = scratch.resolve("pnx-dedup-crash-residue.spool");
        Files.writeString(abandonedRun, "incomplete run");
        Files.writeString(abandonedSpool, "incomplete spool");
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            require(journal.lastSequence() == 0L,
                    "new journal unexpectedly recovered events from abandoned scratch files");
            require(!Files.exists(abandonedRun),
                    "reopen did not remove abandoned external-sort run files");
            require(!Files.exists(abandonedSpool),
                    "reopen did not remove abandoned compaction spool files");
            require(Files.isDirectory(scratch),
                    "journal scratch directory was not recreated after cleanup");
        }
    }

    private static void externalCompactorBoundsMergeFanInAndCleansIntermediateRuns() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-external-compactor-bounded-merge");
        Path scratch = directory.resolve("scratch");
        Path output = directory.resolve("compacted.spool");
        java.util.List<JournalEvent> events = new java.util.ArrayList<>(65_537);
        for (int sequence = 65_537; sequence >= 1; sequence--) {
            events.add(new JournalEvent.AnchorStarted(sequence,
                    "world-" + sequence, new ChunkPos(sequence, -sequence)));
        }
        try (JournalEventSpool compacted = JournalEventExternalCompactor.compact(
                events, scratch, output)) {
            long[] previous = {0L};
            int[] count = {0};
            compacted.forEach(event -> {
                long sequence = ((JournalEvent.AnchorStarted) event).sequence();
                require(sequence > previous[0],
                        "external compactor output sequence order is not strictly increasing");
                previous[0] = sequence;
                count[0]++;
            });
            require(count[0] == 65_537,
                    "external compactor lost events across multi-pass run merging");
        }
        try (var files = Files.list(scratch)) {
            require(files.findAny().isEmpty(),
                    "external compactor left intermediate run files after successful completion");
        }
    }

    private static void compactsWalAndReplaysNewerEvents() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-compaction");
        Path wal = directory.resolve("world.wal");
        Path checkpoint = directory.resolve("world.wal.checkpoint");
        ChunkPos first = new ChunkPos(4, -7);
        ChunkPos second = new ChunkPos(-9, 12);
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            journal.appendAnchorStarted("world", first);
            journal.appendAnchorCompleted("world", first);
            journal.compact();
            require(Files.exists(checkpoint), "checkpoint was not published");
            require(Files.size(wal) == 0L, "WAL was not truncated after checkpoint publication");
            require(journal.isAnchorCompleted("world", first), "compaction lost completed anchor state");
            journal.appendAnchorStarted("world", second);
        }
        try (PlacementJournal restored = new PlacementJournal(wal)) {
            require(restored.isAnchorCompleted("world", first), "checkpoint state was not recovered");
            require(restored.isAnchorStarted("world", second), "post-checkpoint WAL event was not replayed");
            require(restored.lastSequence() == 3L, "recovered sequence watermark is incorrect");
        }
    }

    private static void compactsPlacementRecordsAndRebuildsTargetIndexesAfterReopen() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-compaction-placement-recovery");
        Path wal = directory.resolve("world.wal");
        ChunkPos anchor = new ChunkPos(-2, 3);
        ChunkPos target = new ChunkPos(-1, 3);
        PlacementRecord expected = new PlacementRecord(
                new PlacementKey("world", 88L, anchor, "compaction", "cross-chunk", -1, 70, 48, 0, 7L),
                java.util.List.of(new BlockWrite(-1, 70, 48, 0,
                        "minecraft:waterlogged_stairs".getBytes(java.nio.charset.StandardCharsets.UTF_8))),
                java.util.List.of(), java.util.List.of(), java.util.List.of());
        long sequence;
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            sequence = journal.appendPlacement(expected);
            journal.appendAnchorStarted("world", anchor);
            journal.appendAnchorCompleted("world", anchor);
            journal.compact();
            require(Files.exists(directory.resolve("world.wal.checkpoint")),
                    "compaction did not publish the placement checkpoint");
            require(journal.placementsFor(target).equals(java.util.List.of(expected)),
                    "compaction lost cross-chunk placement target membership");
        }

        try (PlacementJournal restored = new PlacementJournal(wal)) {
            require(restored.placementsFor(target).equals(java.util.List.of(expected)),
                    "checkpoint recovery lost placement payload or target index membership");
            require(restored.isAnchorStarted("world", anchor)
                            && restored.isAnchorCompleted("world", anchor),
                    "checkpoint recovery lost anchor lifecycle indexes");
            require(restored.stats().placementCount() == 1,
                    "checkpoint recovery rebuilt an incorrect placement count");
            require(restored.appendPlacement(expected) == sequence,
                    "checkpoint recovery changed the placement sequence or idempotency key");
            require(restored.placementsFor(target).equals(java.util.List.of(expected)),
                    "idempotent post-reopen append duplicated or corrupted placement data");
        }
    }


    private static void rebuildsDiskBackedPlacementRecordsFromWal() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-placement-shard-rebuild");
        Path wal = directory.resolve("world.wal");
        Path indexRoot = directory.resolve("world.wal.indexes");
        ChunkPos target = new ChunkPos(3, -2);
        PlacementKey expectedKey = new PlacementKey("world", 77L, new ChunkPos(1, 1),
                "test-feature", "test-structure", 48, 70, -32, 1, 9L);
        java.util.UUID stableEntityUuid = EntitySpawnIntent.deterministicUuid(expectedKey.stableId(), 0);
        EntitySpawnIntent spawn = new EntitySpawnIntent(stableEntityUuid, "minecraft:pig",
                48.5, 70.0, -31.5, 0.0f, 0.0f, new byte[0]);
        PlacementRecord expected = new PlacementRecord(expectedKey,
                java.util.List.of(new BlockWrite(48, 70, -32, 0,
                        "minecraft:stone".getBytes(java.nio.charset.StandardCharsets.UTF_8))),
                java.util.List.of(), java.util.List.of(), java.util.List.of(spawn));
        long expectedSequence;
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            expectedSequence = journal.appendPlacement(expected);
            require(journal.placementsFor(new ChunkPos(3, -2)).size() == 1,
                    "disk-backed placement was not indexed for its target chunk");
        }
        corruptFirstShard(indexRoot.resolve("placements"), "placement record");
        corruptFirstShard(indexRoot.resolve("target-directory"), "target directory");
        corruptFirstShard(indexRoot.resolve("target-pages"), "target membership pages");
        corruptFirstShard(indexRoot.resolve("entity-owners"), "entity-owner");
        try (PlacementJournal restored = new PlacementJournal(wal)) {
            java.util.List<PlacementRecord> records = restored.placementsFor(new ChunkPos(3, -2));
            require(records.size() == 1, "WAL recovery did not rebuild the disk-backed placement record");
            require(records.get(0).key().equals(expected.key()),
                    "rebuilt disk-backed placement key differs from the WAL record");
            require(records.get(0).writes().equals(expected.writes()),
                    "rebuilt disk-backed placement payload differs from the WAL record");
            require(restored.stats().placementCount() == 1,
                    "placement stats do not reflect the disk-backed index");
            require(restored.appendPlacement(expected) == expectedSequence,
                    "idempotent placement append did not recover its original disk-backed sequence");
            PlacementKey conflictingKey = new PlacementKey("world", 77L, new ChunkPos(1, 1),
                    "test-feature", "test-structure", 48, 70, -32, 1, 10L);
            PlacementRecord conflicting = new PlacementRecord(conflictingKey,
                    java.util.List.of(new BlockWrite(49, 70, -32, 0,
                            "minecraft:dirt".getBytes(java.nio.charset.StandardCharsets.UTF_8))),
                    java.util.List.of(), java.util.List.of(), java.util.List.of(spawn));
            expectIOException(() -> restored.appendPlacement(conflicting));
        }
    }

    private static void rejectsMalformedPlacementIndexBeforeWalAndRecoversAfterRepair() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-durable-wal-index-publish-failure");
        Path wal = directory.resolve("world.wal");
        Path indexRoot = directory.resolve("world.wal.indexes");
        ChunkPos target = new ChunkPos(2, -3);
        PlacementKey key = new PlacementKey("world", 91L, new ChunkPos(0, 0),
                "fault-injection", "index-publish-failure", 32, 64, -48, 0, 1L);
        PlacementRecord expected = new PlacementRecord(key,
                java.util.List.of(new BlockWrite(32, 64, -48, 0,
                        "minecraft:stone".getBytes(java.nio.charset.StandardCharsets.UTF_8))),
                java.util.List.of(), java.util.List.of(), java.util.List.of());
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            // A malformed index root must fail during preflight, before the authoritative
            // WAL is changed. Repairing the derived root must leave the journal reusable.
            Files.writeString(indexRoot.resolve("placements"), "not-a-directory");
            expectIOException(() -> journal.appendPlacement(expected));
            require(Files.size(wal) == 0L,
                    "malformed index preflight changed the authoritative WAL");
            Files.delete(indexRoot.resolve("placements"));
            require(journal.appendPlacement(expected) == 1L,
                    "journal did not remain reusable after a pre-WAL index preflight failure");
        }
        try (PlacementJournal restored = new PlacementJournal(wal)) {
            require(restored.placementsFor(target).size() == 1,
                    "reopen did not rebuild the failed derived placement index from durable WAL");
            require(restored.appendPlacement(expected) == 1L,
                    "recovered placement did not preserve its original sequence");
        }
    }

    private static void corruptFirstShard(Path familyRoot, String description) throws Exception {
        try (var paths = Files.walk(familyRoot)) {
            Path shard = paths.filter(Files::isRegularFile).findFirst()
                    .orElseThrow(() -> new AssertionError(description + " shard was not published"));
            byte[] corrupt = Files.readAllBytes(shard);
            corrupt[corrupt.length - 1] ^= 0x01;
            Files.write(shard, corrupt);
        }
    }

    @SuppressWarnings("unchecked")
    private static void rebuildsDiskBackedAnchorIndexesFromWal() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-anchor-shard-rebuild");
        Path wal = directory.resolve("world.wal");
        Path indexRoot = directory.resolve("world.wal.indexes");
        ChunkPos incomplete = new ChunkPos(7, -8);
        ChunkPos completed = new ChunkPos(-3, 5);
        long startedSequence;
        long completedSequence;
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            startedSequence = journal.appendAnchorStarted("world", incomplete);
            journal.appendAnchorStarted("world", completed);
            completedSequence = journal.appendAnchorCompleted("world", completed);
            require(journal.incompleteAnchors("world").equals(java.util.Set.of(incomplete)),
                    "incomplete-anchor query returned incorrect pre-close state");
        }
        corruptFirstShard(indexRoot.resolve("started-anchors"), "started-anchor");
        corruptFirstShard(indexRoot.resolve("completed-anchors"), "completed-anchor");
        try (PlacementJournal restored = new PlacementJournal(wal)) {
            require(restored.isAnchorStarted("world", incomplete),
                    "WAL recovery did not rebuild the started-anchor index");
            require(restored.isAnchorStarted("world", completed),
                    "WAL recovery did not rebuild the started-anchor index for completed anchors");
            require(restored.isAnchorCompleted("world", completed),
                    "WAL recovery did not rebuild the completed-anchor index");
            require(!restored.isAnchorCompleted("world", incomplete),
                    "recovery incorrectly marked an incomplete anchor completed");
            require(restored.incompleteAnchors("world").equals(java.util.Set.of(incomplete)),
                    "disk-backed incomplete-anchor query returned incorrect results");
            require(restored.appendAnchorStarted("world", incomplete) == startedSequence,
                    "recovered started-anchor sequence changed");
            require(restored.appendAnchorCompleted("world", completed) == completedSequence,
                    "recovered completed-anchor sequence changed");
            require(restored.stats().startedAnchorCount() == 2
                            && restored.stats().completedAnchorCount() == 1,
                    "anchor stats do not reflect disk-backed indexes");
        }
    }

    private static void rebuildsDiskBackedAppliedChunkIndexesFromWal() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-applied-chunk-shard-rebuild");
        Path wal = directory.resolve("world.wal");
        Path indexRoot = directory.resolve("world.wal.indexes");
        ChunkPos target = new ChunkPos(-12, 19);
        String digest = PlacementDigest.compute(java.util.List.of(), target);
        long sequence;
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            sequence = journal.appendChunkApplied("world", target, digest);
            require(journal.isChunkApplied("world", target, digest),
                    "applied-chunk digest was not visible after durable append");
            require(journal.stats().appliedChunkCount() == 1,
                    "applied-chunk stats do not reflect the disk-backed index");
        }
        corruptFirstShard(indexRoot.resolve("applied-chunks"), "applied-chunk");
        try (PlacementJournal restored = new PlacementJournal(wal)) {
            require(restored.isChunkApplied("world", target, digest),
                    "WAL recovery did not rebuild the applied-chunk digest index");
            require(restored.appendChunkApplied("world", target, digest) == sequence,
                    "recovered applied-chunk sequence changed on idempotent append");
            require(restored.stats().appliedChunkCount() == 1,
                    "recovered applied-chunk count is incorrect");
            String differentDigest = "f".repeat(64);
            require(!restored.isChunkApplied("world", target, differentDigest),
                    "applied-chunk lookup accepted a different digest");
        }
    }

    private static void compactionCheckpointsCompactedHistoryBeforePostCheckpointAppend() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-compaction-event-cap");
        Path wal = directory.resolve("world.wal");
        int maximumEvents;
        ChunkPos appliedTarget = new ChunkPos(0, 0);
        String finalDigest = null;
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            var limitField = PlacementJournal.class.getDeclaredField("COMPACTION_EVENT_INTERVAL");
            limitField.setAccessible(true);
            maximumEvents = limitField.getInt(null);
            var historyField = PlacementJournal.class.getDeclaredField("history");
            historyField.setAccessible(true);
            JournalEventSpool retained = (JournalEventSpool) historyField.get(journal);
            var sequenceField = PlacementJournal.class.getDeclaredField("nextSequence");
            sequenceField.setAccessible(true);
            for (int sequence = 1; sequence <= maximumEvents; sequence++) {
                String hex = Integer.toHexString(sequence);
                finalDigest = "0".repeat(64 - hex.length()) + hex;
                retained.append(new JournalEvent.ChunkApplied(sequence, "world", appliedTarget, finalDigest));
            }
            sequenceField.setLong(journal, maximumEvents + 1L);
            journal.appendAnchorStarted("world", new ChunkPos(9, -4));
            require(journal.events().size() == 2,
                    "compaction should retain one latest applied digest before the next append");
        }
        try (PlacementJournal restored = new PlacementJournal(wal)) {
            require(restored.events().size() == 2,
                    "restart after compaction and a newer WAL event must not hit the old event ceiling");
            require(restored.isChunkApplied("world", appliedTarget, finalDigest),
                    "compacted checkpoint must preserve the latest applied-chunk digest");
            require(restored.isAnchorStarted("world", new ChunkPos(9, -4)),
                    "post-compaction WAL event must recover");
            require(restored.lastSequence() == maximumEvents + 1L,
                    "compaction must preserve the sequence watermark across gaps");
        }
    }

    private static void finishesCompactionInterruptedAfterMarkerPublication() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-compaction-crash");
        Path wal = directory.resolve("world.wal");
        Path checkpoint = directory.resolve("world.wal.checkpoint");
        Path marker = directory.resolve("world.wal.compact");
        ChunkPos anchor = new ChunkPos(2, 5);
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            journal.appendAnchorStarted("world", anchor);
            journal.appendAnchorCompleted("world", anchor);
            JournalCheckpoint.Snapshot snapshot = journal.checkpointSnapshot();
            JournalCheckpoint.writeAtomically(checkpoint, snapshot);
            JournalCompactionMarker.writeAtomically(marker, snapshot.lastSequence());
            require(Files.size(wal) > 0L, "crash fixture must leave the original WAL intact");
        }
        try (PlacementJournal restored = new PlacementJournal(wal)) {
            require(restored.isAnchorCompleted("world", anchor), "interrupted compaction lost checkpoint state");
            require(Files.size(wal) == 0L, "recovery did not finish the marked WAL truncate");
            require(!Files.exists(marker), "recovery did not remove the compaction marker");
        }
    }

    private static void poisonsAfterCompactionRotationError() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-compaction-rotation-error");
        Path wal = directory.resolve("world.wal");
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            boolean injected = false;
            try {
                journal.runCompactionRotation(() -> {
                    throw new AssertionError("injected failure during marker/WAL rotation");
                });
            } catch (AssertionError expected) {
                injected = true;
            }
            require(injected, "compaction rotation did not propagate the injected Error");
            expectIOException(() -> journal.appendAnchorStarted("world", new ChunkPos(3, 7)));
        }
        try (PlacementJournal restored = new PlacementJournal(wal)) {
            require(restored.lastSequence() == 0L,
                    "reopen after pre-mutation rotation Error changed the WAL sequence");
            restored.appendAnchorStarted("world", new ChunkPos(3, 7));
            require(restored.lastSequence() == 1L,
                    "reopened journal did not become writable after recovery");
        }
    }

    private static void replaysEventsAppendedAfterStandaloneCheckpoint() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-checkpoint-tail");
        Path wal = directory.resolve("world.wal");
        Path checkpoint = directory.resolve("world.wal.checkpoint");
        ChunkPos first = new ChunkPos(1, 1);
        ChunkPos second = new ChunkPos(2, 2);
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            journal.appendAnchorStarted("world", first);
            journal.writeCheckpoint(checkpoint);
            journal.appendAnchorStarted("world", second);
        }
        try (PlacementJournal restored = new PlacementJournal(wal)) {
            require(restored.isAnchorStarted("world", first), "checkpoint-covered event was lost");
            require(restored.isAnchorStarted("world", second), "newer WAL event was not replayed after checkpoint");
            require(restored.lastSequence() == 2L, "checkpoint plus WAL sequence was not preserved");
        }
    }

    private static void rejectsCorruptCompactionMarkerWithoutTruncatingWal() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-compaction-corrupt-marker");
        Path wal = directory.resolve("world.wal");
        Path checkpoint = directory.resolve("world.wal.checkpoint");
        Path marker = directory.resolve("world.wal.compact");
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            journal.appendAnchorStarted("world", new ChunkPos(0, 0));
            JournalCheckpoint.Snapshot snapshot = journal.checkpointSnapshot();
            JournalCheckpoint.writeAtomically(checkpoint, snapshot);
            JournalCompactionMarker.writeAtomically(marker, snapshot.lastSequence());
        }
        byte[] markerBytes = Files.readAllBytes(marker);
        markerBytes[markerBytes.length - 1] ^= 0x01;
        Files.write(marker, markerBytes);
        byte[] walBefore = Files.readAllBytes(wal);
        expectIOException(() -> new PlacementJournal(wal));
        require(java.util.Arrays.equals(walBefore, Files.readAllBytes(wal)),
                "failed marker validation modified the WAL");
    }

    private static void expectIOException(IoAction action) throws Exception {
        try {
            action.run();
            throw new AssertionError("expected IOException");
        } catch (java.io.IOException expected) {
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
