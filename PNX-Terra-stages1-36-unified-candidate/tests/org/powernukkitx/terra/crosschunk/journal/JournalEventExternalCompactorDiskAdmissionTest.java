package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.FileStore;
import java.nio.file.Files;
import java.nio.file.Path;

public final class JournalEventExternalCompactorDiskAdmissionTest {
    private static final long GIB = 1024L * 1024L * 1024L;

    private JournalEventExternalCompactorDiskAdmissionTest() { }

    public static void main(String[] args) throws Exception {
        rejectsRunBeforeCreatingScratchOutputWhenFileStoreAdmissionFails();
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
            long available = store.getUsableSpace() - safetyReserve;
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
