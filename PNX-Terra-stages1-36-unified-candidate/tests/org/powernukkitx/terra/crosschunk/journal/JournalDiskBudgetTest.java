package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.file.AccessDeniedException;
import java.nio.file.FileStore;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;

public final class JournalDiskBudgetTest {
    private static final long GIB = 1024L * 1024L * 1024L;

    private JournalDiskBudgetTest() { }

    public static void main(String[] args) throws Exception {
        rejectsInvalidAndImpossibleReservations();
        stableTotalQuotaDoesNotShrinkAsBytesCommit();
        exhaustedDurableQuotaRequiresMaintenance();
        committedAdmissionIncludesUnopenedSiblingWorlds();
        committedAdmissionSerializesSnapshotWithDurableDeltas();
        concurrentWritersShareTheCommittedQuota();
        ordinaryTransientWritesPreserveMaintenanceHeadroom();
        doesNotWalkPastAnUnverifiablePath();
        reservationsAreSharedAcrossPathsToOneFileStore();
        retainedReservationsSurviveCloseUntilVerifiedRelease();
        tornTailEvidenceReservationIsReleasedAfterRecovery();
        System.out.println("JournalDiskBudgetTest: PASS");
    }

    private static void rejectsInvalidAndImpossibleReservations() throws Exception {
        Path directory = Files.createTempDirectory("journal-disk-budget-invalid");
        expectIOException(() -> JournalDiskBudget.reserve(directory, -1));
        expectIOException(() -> JournalDiskBudget.reserve(directory, Long.MAX_VALUE));
        JournalDiskBudget.Lease nearestExisting = JournalDiskBudget.reserve(
                directory.resolve("missing-parent/file"), 1);
        nearestExisting.close();
    }


    private static void exhaustedDurableQuotaRequiresMaintenance() throws Exception {
        // Actual smoke failure: existing authoritative bytes exceed a zero ceiling.
        for (long[] values : new long[][] {{1000, 100, 1, 101, 0}, {1000, 0, 1, 1, 0},
                {1000, 199, 2, 201, 200}, {1000, 100, 1, 101, 100}}) {
            try {
                JournalDiskBudget.ensureCommittedCapacity(values[0], values[1], values[2], values[3], values[4]);
                throw new AssertionError("exhausted durable quota was admitted");
            } catch (JournalCapacityException expected) { }
        }
        // Active reservations can release; transient pressure must not poison generation.
        try {
            JournalDiskBudget.ensureCommittedCapacity(1000, 100, 1, 201, 200);
            throw new AssertionError("competing quota was admitted");
        } catch (JournalCapacityException wrong) {
            throw new AssertionError("competing reservation was latched permanently", wrong);
        } catch (IOException expected) { }
        JournalDiskBudget.ensureCommittedCapacity(1000, 100, 1, 101, 200);
    }

    private static void stableTotalQuotaDoesNotShrinkAsBytesCommit() throws Exception {
        long first = JournalDiskBudget.calculateMaximumCommittedBytes(1_000L, 700L, 100L, 200L, 100L);
        long afterCommit = JournalDiskBudget.calculateMaximumCommittedBytes(1_000L, 650L, 150L, 200L, 100L);
        require(first == 200L && afterCommit == 200L,
                "total J ceiling changed when committed bytes moved from free to allocated space");
        require(JournalDiskBudget.calculateMaximumCommittedBytes(1_000L, 1_000L, 0L, 100L, 100L) == 200L,
                "20-percent total journal ceiling was not applied");
        require(JournalDiskBudget.calculateMaximumCommittedBytes(1_000L, 100L, 100L, 200L, 100L) == 0L,
                "quota did not fail closed when protected physical headroom was exhausted");
        expectIOException(() -> JournalDiskBudget.calculateMaximumCommittedBytes(
                Long.MAX_VALUE, Long.MAX_VALUE, Long.MAX_VALUE, 0L, 0L));
    }

    private static void committedAdmissionIncludesUnopenedSiblingWorlds() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path root = Files.createTempDirectory("journal-global-committed-admission");
        Path unopenedWorldWal = root.resolve("unopened-world-dimension-2.pnxterra.wal");
        Files.write(unopenedWorldWal, new byte[17]);
        JournalCommittedDiskUsage.registerRoot(root);
        JournalCommittedDiskUsage.Snapshot inventory = JournalCommittedDiskUsage.reconcileRoot();
        FileStore store = Files.getFileStore(root);
        long committed = inventory.bytesByStore().getOrDefault(JournalCommittedDiskUsage.storeKey(root), 0L);
        require(committed == 17L,
                "global root inventory omitted a WAL belonging to a world that is not open");

        long maximum = JournalDiskBudget.calculateMaximumCommittedBytes(
                store.getTotalSpace(), store.getUsableSpace(), committed,
                Math.max(2L * GIB, store.getTotalSpace() / 5L), 1536L * 1024L * 1024L);
        Path nextWorldWal = root.resolve("next-world.pnxterra.wal");
        if (maximum <= committed) {
            expectIOException(() -> JournalDiskBudget.reserveCommitted(nextWorldWal, 1L));
            return;
        }

        long firstReservationBytes = maximum - committed;
        JournalDiskBudget.Lease first = JournalDiskBudget.reserveCommitted(nextWorldWal, firstReservationBytes);
        try {
            require(JournalDiskBudget.committedReservedBytesForTest(root) == firstReservationBytes,
                    "active committed reservations were not tracked process-wide");
            expectIOException(() -> JournalDiskBudget.reserveCommitted(nextWorldWal, 1L));
        } finally {
            first.close();
        }
        require(JournalDiskBudget.committedReservedBytesForTest(root) == 0L,
                "committed quota reservation was not released after the lease closed");
    }

    private static void committedAdmissionSerializesSnapshotWithDurableDeltas() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path root = Files.createTempDirectory("journal-committed-admission-atomic");
        JournalCommittedDiskUsage.registerRoot(root);
        JournalCommittedDiskUsage.reconcileRoot();
        Path firstWriterFile = root.resolve("first-writer.wal");
        Path secondWriterFile = root.resolve("second-writer.wal");
        JournalDiskBudget.Lease firstReservation = JournalDiskBudget.reserveCommitted(firstWriterFile, 1L);
        CountDownLatch snapshotHeld = new CountDownLatch(1);
        CountDownLatch allowAdmission = new CountDownLatch(1);
        CountDownLatch deltaStarted = new CountDownLatch(1);
        CountDownLatch deltaFinished = new CountDownLatch(1);
        AtomicReference<JournalDiskBudget.Lease> secondReservation = new AtomicReference<>();
        AtomicReference<Throwable> failure = new AtomicReference<>();

        Thread admissionWriter = new Thread(() -> {
            try {
                JournalCommittedDiskUsage.withSnapshotForAdmission(secondWriterFile, snapshot -> {
                    snapshotHeld.countDown();
                    await(allowAdmission);
                    secondReservation.set(JournalDiskBudget.reserveCommitted(secondWriterFile, 1L));
                    return null;
                });
            } catch (Throwable problem) {
                failure.compareAndSet(null, problem);
            }
        }, "journal-admission-writer");
        Thread deltaWriter = new Thread(() -> {
            deltaStarted.countDown();
            try {
                JournalCommittedDiskUsage.adjustCommitted(firstWriterFile, 1L);
                firstReservation.close();
            } catch (Throwable problem) {
                failure.compareAndSet(null, problem);
            } finally {
                deltaFinished.countDown();
            }
        }, "journal-durable-delta-writer");

        try {
            admissionWriter.start();
            require(snapshotHeld.await(5, TimeUnit.SECONDS),
                    "admission writer did not enter the protected snapshot section");
            Files.write(firstWriterFile, new byte[]{1});
            deltaWriter.start();
            require(deltaStarted.await(5, TimeUnit.SECONDS), "delta writer did not start");
            awaitBlocked(deltaWriter);
            require(deltaFinished.getCount() == 1L,
                    "durable delta published while committed admission held its snapshot");
            allowAdmission.countDown();
            admissionWriter.join(TimeUnit.SECONDS.toMillis(5));
            deltaWriter.join(TimeUnit.SECONDS.toMillis(5));
            require(!admissionWriter.isAlive() && !deltaWriter.isAlive(),
                    "concurrent committed admission test threads did not finish");
            if (failure.get() != null) throw new AssertionError("concurrent admission failed", failure.get());
            require(secondReservation.get() != null, "second writer did not receive its reservation");
            JournalCommittedDiskUsage.Snapshot snapshot = JournalCommittedDiskUsage.reconcileRoot();
            require(snapshot.bytesByStore().getOrDefault(JournalCommittedDiskUsage.storeKey(root), 0L) == 1L,
                    "durable delta was not reflected in the committed snapshot");
            require(JournalDiskBudget.committedReservedBytesForTest(root) == 1L,
                    "second writer reservation was lost when the first writer committed and released");
        } finally {
            allowAdmission.countDown();
            admissionWriter.join(TimeUnit.SECONDS.toMillis(5));
            if (deltaWriter.isAlive()) deltaWriter.join(TimeUnit.SECONDS.toMillis(5));
            firstReservation.close();
            JournalDiskBudget.Lease second = secondReservation.get();
            if (second != null) second.close();
        }
    }

    private static void concurrentWritersShareTheCommittedQuota() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path root = Files.createTempDirectory("journal-committed-admission-writers");
        JournalCommittedDiskUsage.registerRoot(root);
        JournalCommittedDiskUsage.Snapshot inventory = JournalCommittedDiskUsage.reconcileRoot();
        FileStore store = Files.getFileStore(root);
        long capacity = store.getTotalSpace();
        long usable = store.getUsableSpace();
        long safetyReserve = Math.max(2L * GIB, capacity / 5L);
        long maximum = JournalDiskBudget.calculateMaximumCommittedBytes(
                capacity, usable, inventory.bytesByStore().getOrDefault(
                        JournalCommittedDiskUsage.storeKey(root), 0L),
                safetyReserve, 1536L * 1024L * 1024L);
        if (maximum < 2L) {
            expectIOException(() -> JournalDiskBudget.reserveCommitted(root.resolve("writer-0.wal"), 1L));
            return;
        }

        JournalDiskBudget.Lease ceilingReservation =
                JournalDiskBudget.reserveCommitted(root.resolve("ceiling.wal"), maximum - 1L);
        int writerCount = 12;
        CountDownLatch ready = new CountDownLatch(writerCount);
        CountDownLatch start = new CountDownLatch(1);
        CountDownLatch finished = new CountDownLatch(writerCount);
        AtomicInteger admitted = new AtomicInteger();
        AtomicReference<JournalDiskBudget.Lease> winningLease = new AtomicReference<>();
        AtomicReference<Throwable> unexpectedFailure = new AtomicReference<>();
        List<Thread> writers = new ArrayList<>();
        try {
            for (int i = 0; i < writerCount; i++) {
                Path writerPath = root.resolve("writer-" + i + ".wal");
                Thread writer = new Thread(() -> {
                    ready.countDown();
                    try {
                        await(start);
                        JournalDiskBudget.Lease lease = JournalDiskBudget.reserveCommitted(writerPath, 1L);
                        if (!winningLease.compareAndSet(null, lease)) {
                            lease.close();
                            unexpectedFailure.compareAndSet(null,
                                    new AssertionError("more than one writer passed the total committed ceiling"));
                        } else {
                            admitted.incrementAndGet();
                        }
                    } catch (IOException expectedDenial) {
                        // All writers after the first have reached the process-wide J ceiling.
                    } catch (Throwable problem) {
                        unexpectedFailure.compareAndSet(null, problem);
                    } finally {
                        finished.countDown();
                    }
                }, "journal-quota-writer-" + i);
                writers.add(writer);
                writer.start();
            }
            require(ready.await(5, TimeUnit.SECONDS), "concurrent quota writers did not become ready");
            start.countDown();
            require(finished.await(10, TimeUnit.SECONDS), "concurrent quota writers did not finish");
            if (unexpectedFailure.get() != null)
                throw new AssertionError("concurrent quota writer failed", unexpectedFailure.get());
            require(admitted.get() == 1,
                    "expected exactly one writer to consume the final committed byte, admitted=" + admitted.get());
            require(JournalDiskBudget.committedReservedBytesForTest(root) == maximum,
                    "concurrent reservations exceeded or undercounted the committed quota");
        } finally {
            start.countDown();
            for (Thread writer : writers) writer.join(TimeUnit.SECONDS.toMillis(5));
            JournalDiskBudget.Lease winner = winningLease.get();
            if (winner != null) winner.close();
            ceilingReservation.close();
        }
    }

    private static void await(CountDownLatch latch) throws IOException {
        try {
            if (!latch.await(5, TimeUnit.SECONDS)) throw new IOException("Timed out waiting for test latch");
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IOException("Interrupted while waiting for test latch", interrupted);
        }
    }

    private static void awaitBlocked(Thread thread) throws InterruptedException {
        long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(5);
        while (thread.getState() != Thread.State.BLOCKED && thread.isAlive()
                && System.nanoTime() < deadline) {
            Thread.onSpinWait();
        }
        require(thread.getState() == Thread.State.BLOCKED,
                "durable delta writer did not block behind the committed admission snapshot");
    }

    private static void ordinaryTransientWritesPreserveMaintenanceHeadroom() throws Exception {
        Path directory = Files.createTempDirectory("journal-disk-budget-maintenance-headroom");
        FileStore store = Files.getFileStore(directory);
        long safetyReserve = Math.max(2L * GIB, store.getTotalSpace() / 5L);
        long available = store.getUsableSpace() - safetyReserve - 1536L * 1024L * 1024L;
        if (available <= 1L) {
            expectIOException(() -> JournalDiskBudget.reserveTransient(directory, 1L));
            return;
        }
        JournalDiskBudget.Lease ordinary = JournalDiskBudget.reserveTransient(directory, available);
        try {
            expectIOException(() -> JournalDiskBudget.reserveTransient(directory, 1L));
        } finally {
            ordinary.close();
        }
        JournalDiskBudget.Lease maintenance =
                JournalDiskBudget.reserveMaintenance(directory, 1536L * 1024L * 1024L);
        try {
            long remaining = store.getUsableSpace() - safetyReserve - 1536L * 1024L * 1024L;
            if (remaining > 0L) {
                JournalDiskBudget.Lease small = JournalDiskBudget.reserveTransient(directory, 1L);
                small.close();
            }
        } finally {
            maintenance.close();
        }
    }

    private static void doesNotWalkPastAnUnverifiablePath() throws Exception {
        Path directory = Files.createTempDirectory("journal-disk-budget-unverifiable");
        Path requested = directory.resolve("restricted").resolve("journal.wal");
        List<Path> lookups = new ArrayList<>();
        try {
            JournalDiskBudget.findFileStore(requested, candidate -> {
                lookups.add(candidate);
                throw new AccessDeniedException(candidate.toString());
            });
            throw new AssertionError("unverifiable FileStore path unexpectedly resolved");
        } catch (AccessDeniedException expected) {
            require(lookups.equals(List.of(requested.toAbsolutePath().normalize())),
                    "FileStore lookup walked to a parent after an access-denied result: " + lookups);
        }
    }

    private static void reservationsAreSharedAcrossPathsToOneFileStore() throws Exception {
        Path directory = Files.createTempDirectory("journal-disk-budget-alias");
        Path alias = Files.createDirectories(directory.resolve("alias"));
        FileStore store = Files.getFileStore(directory);
        long safetyReserve = Math.max(2L * GIB, store.getTotalSpace() / 5L);
        long available = store.getUsableSpace() - safetyReserve - 1536L * 1024L * 1024L;
        if (available <= 2) {
            expectIOException(() -> JournalDiskBudget.reserve(directory, 1));
            return;
        }

        JournalDiskBudget.Lease first = JournalDiskBudget.reserve(directory, available - 1);
        try {
            expectIOException(() -> JournalDiskBudget.reserve(alias, 2));
        } finally {
            first.close();
        }

        JournalDiskBudget.Lease afterRelease = JournalDiskBudget.reserve(alias, 1);
        afterRelease.close();
    }


    private static void tornTailEvidenceReservationIsReleasedAfterRecovery() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-disk-budget-torn-tail");
        Path wal = directory.resolve("torn.wal");
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            journal.appendAnchorStarted("world", new ChunkPos(0, 0));
        }

        long validSize = Files.size(wal);
        byte[] partialFrame = ByteBuffer.allocate(10)
                .putInt(0x50584A31).putInt(128).put((byte) 0x01).put((byte) 0x04).array();
        Files.write(wal, partialFrame, StandardOpenOption.APPEND);

        try (PlacementJournal recovered = new PlacementJournal(wal)) {
            require(recovered.stats().recoveredTailBytes() == partialFrame.length,
                    "recovery did not report the reserved torn-tail evidence length");
        }

        Path evidence = directory.resolve("torn.wal.torn-" + validSize);
        require(Files.size(evidence) == partialFrame.length,
                "torn-tail evidence was not preserved at its exact length");
        require(JournalDiskBudget.reservedBytesForTest(wal) == 0L,
                "successful torn-tail preservation left its disk reservation charged");
    }

    private static void retainedReservationsSurviveCloseUntilVerifiedRelease() throws Exception {
        Path directory = Files.createTempDirectory("journal-disk-budget-retained");
        Path alias = Files.createDirectories(directory.resolve("alias"));
        Path sibling = Files.createTempDirectory(directory.getParent(), "journal-disk-budget-sibling");
        JournalDiskBudget.Lease retained = JournalDiskBudget.reserve(directory, 1);
        retained.retain();
        retained.close();
        require(JournalDiskBudget.reservedBytesForTest(alias) == 1,
                "close released a reservation that had been retained");
        require(JournalDiskBudget.retainedBytesForTest(directory, false) == 1L,
                "retained lease was not registered to its exact scope");

        JournalDiskBudget.Lease siblingRetained = JournalDiskBudget.reserve(sibling, 1);
        siblingRetained.retain();
        siblingRetained.close();
        JournalDiskBudget.releaseRetainedFor(directory);
        require(JournalDiskBudget.retainedBytesForTest(directory, false) == 0,
                "verified path reconciliation did not release its retained reservation");
        require(JournalDiskBudget.retainedBytesForTest(sibling, false) == 1,
                "path reconciliation released a retained reservation for a sibling journal");
        siblingRetained.releaseRetained();

        Path ownedTree = Files.createDirectories(directory.resolve("scratch/nested"));
        JournalDiskBudget.Lease childRetained = JournalDiskBudget.reserve(ownedTree, 1);
        childRetained.retain();
        childRetained.close();
        JournalDiskBudget.releaseRetainedUnder(directory.resolve("scratch"));
        require(JournalDiskBudget.retainedBytesForTest(directory.resolve("scratch"), true) == 0,
                "verified scratch cleanup did not release a nested retained reservation");

        require(JournalDiskBudget.reservedBytesForTest(directory) == 0,
                "verified cleanup did not release the retained reservation");
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }

    private static void expectIOException(IoAction action) throws Exception {
        try {
            action.run();
            throw new AssertionError("expected IOException");
        } catch (IOException expected) {
            // Expected fail-closed admission.
        }
    }

    @FunctionalInterface
    private interface IoAction {
        void run() throws Exception;
    }
}
