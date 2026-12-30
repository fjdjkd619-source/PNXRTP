package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.FileStore;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

public final class JournalEventExternalCompactorDiskAdmissionTest {
    private static final long GIB = 1024L * 1024L * 1024L;

    private JournalEventExternalCompactorDiskAdmissionTest() { }

    public static void main(String[] args) throws Exception {
        rejectsRunBeforeCreatingScratchOutputWhenFileStoreAdmissionFails();
        rejectsMergeBeforeCreatingScratchOutputWhenFileStoreAdmissionFails();
        System.out.println("JournalEventExternalCompactorDiskAdmissionTest: PASS");
    }

    private static void rejectsRunBeforeCreatingScratchOutputWhenFileStoreAdmissionFails()
            throws Exception {
        Path directory = Files.createTempDirectory("journal-external-compactor-admission");
        Path scratch = Files.createDirectory(directory.resolve("scratch"));
        Path sourcePath = directory.resolve("source.spool");
        Path outputPath = scratch.resolve("compacted.spool");

        try (JournalEventSpool source = new JournalEventSpool(sourcePath)) {
            source.append(new JournalEvent.AnchorStarted(1, "world", new ChunkPos(2, 3)));

            FileStore store = Files.getFileStore(directory);
            long safetyReserve = Math.max(2L * GIB, store.getTotalSpace() / 5L);
            long available = store.getUsableSpace() - safetyReserve - 1536L * 1024L * 1024L
                    - JournalDiskBudget.reservedBytesForTest(directory);
            if (available <= 2) {
                expectIOException(() -> JournalDiskBudget.reserve(directory, 1));
                return;
            }

            JournalDiskBudget.Lease saturating = JournalDiskBudget.reserve(directory, available - 1);
            try {
                expectIOException(() -> {
                    JournalEventSpool compacted = JournalEventExternalCompactor.compact(
                            source, scratch, outputPath);
                    compacted.close();
                });
                try (var files = Files.list(scratch)) {
                    require(files.findAny().isEmpty(),
                            "external compactor created scratch output before disk admission succeeded");
                }
                require(!Files.exists(outputPath),
                        "external compactor published an output spool after run admission failed");
            } finally {
                saturating.close();
            }
        }
    }

    private static void rejectsMergeBeforeCreatingScratchOutputWhenFileStoreAdmissionFails()
            throws Exception {
        Path directory = Files.createTempDirectory("journal-external-compactor-merge-admission");
        Path scratch = Files.createDirectory(directory.resolve("scratch"));
        Comparator<JournalEvent> order = Comparator.comparingLong(
                event -> ((JournalEvent.AnchorStarted) event).sequence());
        Path first = createRun(scratch,
                new JournalEvent.AnchorStarted(1, "world", new ChunkPos(2, 3)), order);
        Path second = createRun(scratch,
                new JournalEvent.AnchorStarted(2, "world", new ChunkPos(4, 5)), order);
        try {
            FileStore store = Files.getFileStore(directory);
            long safetyReserve = Math.max(2L * GIB, store.getTotalSpace() / 5L);
            long available = store.getUsableSpace() - safetyReserve - 1536L * 1024L * 1024L
                    - JournalDiskBudget.reservedBytesForTest(directory);
            if (available <= 2) {
                expectIOException(() -> JournalEventExternalCompactor.mergeSortedRunGroup(
                        List.of(first, second), scratch, order));
                assertOnlySourceRunsRemain(scratch, first, second);
                return;
            }

            try (JournalDiskBudget.Lease saturating =
                         JournalDiskBudget.reserve(directory, available - 1)) {
                require(saturating != null
                                && JournalDiskBudget.reservedBytesForTest(directory) >= available - 1,
                        "merge admission reservation was not charged to the FileStore");
                expectIOException(() -> JournalEventExternalCompactor.mergeSortedRunGroup(
                        List.of(first, second), scratch, order));
                assertOnlySourceRunsRemain(scratch, first, second);
            }
        } finally {
            Files.deleteIfExists(first);
            Files.deleteIfExists(second);
        }
    }

    private static void assertOnlySourceRunsRemain(Path scratch, Path first, Path second)
            throws IOException {
        try (var files = Files.list(scratch)) {
            List<Path> remaining = files.toList();
            require(remaining.size() == 2,
                    "merge output was created before FileStore admission succeeded");
            require(remaining.contains(first) && remaining.contains(second),
                    "merge admission failure removed one or more source runs");
        }
        require(Files.exists(first) && Files.exists(second),
                "merge admission failure did not preserve source run files");
    }

    private static Path createRun(Path directory, JournalEvent event,
                                  Comparator<JournalEvent> order) throws IOException {
        List<JournalEvent> buffer = new ArrayList<>();
        buffer.add(event);
        List<Path> runs = new ArrayList<>();
        JournalEventExternalCompactor.flushRun(buffer, directory, runs, order,
                JournalEventExternalCompactor.encodedLength(event));
        require(runs.size() == 1, "test run writer did not publish exactly one run");
        return runs.get(0);
    }

    private static void expectIOException(IoAction action) throws Exception {
        try {
            action.run();
            throw new AssertionError("expected IOException");
        } catch (IOException expected) {
            // Expected fail-closed disk admission.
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
