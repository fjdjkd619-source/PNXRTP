package org.powernukkitx.terra.crosschunk.journal;

import java.io.BufferedInputStream;
import java.io.BufferedOutputStream;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.OutputStream;
import java.io.EOFException;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.Objects;
import java.util.zip.CRC32C;

/**
 * Temporary disk-backed sequential event spool for bounded-memory journal transforms.
 *
 * The spool is scratch state, never an authoritative recovery source. Each event is encoded
 * independently and protected by CRC32C. At most one bounded event payload is resident while
 * appending or replaying; callers remain responsible for durable publication of final outputs.
 */
final class JournalEventSpool implements AutoCloseable {
    private static final int MAX_EVENT_BYTES = 64 * 1024 * 1024;
    private static final int MAX_EVENTS = 5_000_000;
    private static final long MAX_SPOOL_BYTES = 16L * 1024 * 1024 * 1024;

    private final Path path;
    private DataOutputStream output;
    private long bytesWritten;
    private int eventCount;
    private boolean closed;
    private boolean poisoned;
    private JournalDiskBudget.Lease retainedDiskReservation;

    JournalEventSpool(Path path) throws IOException {
        this.path = Objects.requireNonNull(path, "path").toAbsolutePath().normalize();
        Path parent = this.path.getParent();
        if (parent == null) throw new IOException("Event spool has no parent directory");
        Files.createDirectories(parent);
        output = new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(this.path,
                StandardOpenOption.CREATE_NEW, StandardOpenOption.WRITE)));
    }

    void append(JournalEvent event) throws IOException {
        ensureEventCapacity();
        JournalEvent checkedEvent = Objects.requireNonNull(event, "event");
        long estimatedBytes;
        JournalHeapBudget.Lease estimateGuard = JournalHeapBudget.reserve(2L * 1024L * 1024L);
        try {
            estimatedBytes = encodedEventBytes(checkedEvent);
        } finally {
            estimateGuard.close();
        }
        long heapWeight = JournalHeapBudget.estimateWeight(
                estimatedBytes, 3L, 64L * 1024L);
        JournalHeapBudget.Lease heapReservation = JournalHeapBudget.reserve(heapWeight);
        try {
            ByteArrayOutputStream bytes = new ByteArrayOutputStream();
            try (DataOutputStream encoded = new DataOutputStream(bytes)) {
                JournalCheckpoint.writeEvent(encoded, checkedEvent);
            }
            byte[] payload = bytes.toByteArray();
            appendEncoded(payload, 0, payload.length);
        } finally {
            heapReservation.close();
        }
    }

    /** Only the already-validated v4 placement subset: checkpoint/spool placement fields
     * are exactly v4 WAL placement bytes after the version octet. Caller owns the independent
     * frame reservation; no event materialization or re-encoding. */
    void appendValidatedBlockOnlyV4(byte[] frame) throws IOException {
        ensureWritable();
        ensureEventCapacity();
        if (frame.length < 11 || frame[0] != 4 || frame[1] != 1)
            throw new IOException("Invalid validated v4 placement history");
        appendEncoded(frame, 1, frame.length - 1);
    }

    /** Current-format bytes produced by PlacementJournal.encodeCurrentEvent only.
     * The caller has already encoded and bounded the whole immutable event and durably
     * appended the exact buffer. This is not a decoder for arbitrary WAL input; older
     * and recovered events retain the checked decoding and normal spool writer. */
    void appendEncodedCurrentV4(byte[] frame) throws IOException {
        ensureEventCapacity();
        if (frame == null || frame.length < 11 || frame[0] != 4
                || frame[1] < 1 || frame[1] > 4)
            throw new IOException("Invalid current v4 event history");
        appendEncoded(frame, 1, frame.length - 1);
    }

    private void appendEncoded(byte[] payload, int from, int length) throws IOException {
        ensureEncodedCapacity(length);
        long recordBytes = Integer.BYTES + (long) length + Integer.BYTES;
        CRC32C crc = new CRC32C();
        crc.update(payload, from, length);
        // The maintenance envelope is headroom for other scratch artifacts, not a substitute
        // for admitting each spool record against the FileStore's current usable space.
        JournalDiskBudget.Lease diskReservation = JournalDiskBudget.reserve(path, recordBytes);
        try {
            output.writeInt(length);
            output.write(payload, from, length);
            output.writeInt((int) crc.getValue());
            output.flush();
            bytesWritten += recordBytes;
            eventCount++;
        } catch (IOException | RuntimeException | Error failure) {
            poisoned = true;
            diskReservation.retain();
            retainedDiskReservation = diskReservation;
            throw failure;
        } finally {
            diskReservation.close();
        }
    }

    private static long encodedEventBytes(JournalEvent event) throws IOException {
        CountingOutputStream counter = new CountingOutputStream();
        try (DataOutputStream encoded = new DataOutputStream(counter)) {
            JournalCheckpoint.writeEvent(encoded, event);
        }
        return counter.count();
    }

    private static final class CountingOutputStream extends OutputStream {
        private long count;

        @Override
        public void write(int value) throws IOException {
            add(1L);
        }

        @Override
        public void write(byte[] bytes, int offset, int length) throws IOException {
            Objects.checkFromIndexSize(offset, length, bytes.length);
            add(length);
        }

        private void add(long amount) throws IOException {
            try {
                count = Math.addExact(count, amount);
            } catch (ArithmeticException overflow) {
                throw new IOException("Encoded event length overflow", overflow);
            }
        }

        long count() {
            return count;
        }
    }

    int eventCount() {
        return eventCount;
    }

    /** Shared hard format bound, also checked by PlacementJournal before durable append. */
    void ensureEventCapacity() throws IOException {
        ensureWritable();
        if (eventCount >= MAX_EVENTS) throw new JournalCapacityException("Event spool event-count limit exceeded");
    }

    /** Exact encoded-record admission, shared with the WAL preflight. */
    void ensureEncodedCapacity(int length) throws IOException {
        ensureEventCapacity();
        if (length <= 0 || length > MAX_EVENT_BYTES)
            throw new JournalCapacityException("Event spool record length is outside the accepted range");
        long recordBytes = Integer.BYTES + (long) length + Integer.BYTES;
        if (recordBytes > MAX_SPOOL_BYTES - bytesWritten)
            throw new JournalCapacityException("Event spool disk quota exceeded");
    }

    /** Preflight every frame in a bounded group before any authoritative append. */
    void ensureEncodedBatchCapacity(java.util.List<byte[]> frames) throws IOException {
        ensureEventCapacity();
        if (frames.size() > MAX_EVENTS - eventCount)
            throw new JournalCapacityException("Event spool event-count limit exceeded for group");
        long remaining = MAX_SPOOL_BYTES - bytesWritten;
        for (byte[] frame : frames) {
            int length = frame.length - 1;
            if (length <= 0 || length > MAX_EVENT_BYTES)
                throw new JournalCapacityException("Event spool record length is outside the accepted range");
            long recordBytes = Integer.BYTES + (long) length + Integer.BYTES;
            if (recordBytes > remaining) throw new JournalCapacityException("Event spool disk quota exceeded for group");
            remaining -= recordBytes;
        }
    }

    long bytesWritten() {
        return bytesWritten;
    }

    long checkpointPayloadBytes() throws IOException {
        long recordOverhead;
        try {
            recordOverhead = Math.multiplyExact((long) eventCount, 2L * Integer.BYTES);
            return Math.addExact(Long.BYTES + Integer.BYTES, bytesWritten - recordOverhead);
        } catch (ArithmeticException overflow) {
            throw new IOException("Checkpoint payload size overflow", overflow);
        }
    }

    void forEach(JournalCheckpoint.EventConsumer consumer) throws IOException {
        Objects.requireNonNull(consumer, "consumer");
        if (closed) throw new IOException("Event spool is closed");
        output.flush();
        if (Files.size(path) != bytesWritten)
            throw new IOException("Event spool size does not match its written record count");
        try (DataInputStream input = new DataInputStream(
                new BufferedInputStream(Files.newInputStream(path)))) {
            for (int index = 0; index < eventCount; index++) {
                int length;
                try {
                    length = input.readInt();
                } catch (EOFException truncated) {
                    throw new IOException("Event spool ended before its declared record count", truncated);
                }
                if (length <= 0 || length > MAX_EVENT_BYTES)
                    throw new IOException("Invalid event spool record length");
                byte[] payload = input.readNBytes(length);
                if (payload.length != length) throw new IOException("Truncated event spool record");
                int expectedCrc = input.readInt();
                CRC32C crc = new CRC32C();
                crc.update(payload, 0, payload.length);
                if ((int) crc.getValue() != expectedCrc)
                    throw new IOException("Event spool CRC32C integrity check failed");
                try (DataInputStream decoded = new DataInputStream(new ByteArrayInputStream(payload))) {
                    JournalEvent event = JournalCheckpoint.readEvent(decoded);
                    if (decoded.read() != -1)
                        throw new IOException("Trailing bytes in event spool record");
                    consumer.accept(event);
                } catch (EOFException truncated) {
                    throw new IOException("Truncated encoded event in spool", truncated);
                }
            }
            if (input.read() != -1) throw new IOException("Trailing bytes after event spool records");
        }
    }

    private void ensureWritable() throws IOException {
        if (closed || output == null)
            throw new IOException("Event spool is not writable");
        if (poisoned)
            throw new IOException("Event spool is poisoned after an incomplete append");
    }

    @Override
    public void close() throws IOException {
        if (closed) return;
        closed = true;
        boolean[] deleted = {false};
        closeActions(
                () -> {
                    if (output != null) {
                        try {
                            output.close();
                        } finally {
                            output = null;
                        }
                    }
                },
                () -> deleted[0] = deleteScratchFile(path),
                () -> {
                    if (deleted[0] && retainedDiskReservation != null)
                        retainedDiskReservation.releaseRetained();
                });
    }

    /** Returns true only after deleteIfExists completed normally (deleted or already absent). */
    static boolean deleteScratchFile(Path path) throws IOException {
        Files.deleteIfExists(path);
        return true;
    }

    @FunctionalInterface
    interface CloseAction {
        void run() throws IOException;
    }

    /** Attempts every scratch cleanup action and preserves the first failure category. */
    static void closeActions(CloseAction... actions) throws IOException {
        Throwable failure = null;
        for (CloseAction action : actions) {
            try {
                action.run();
            } catch (IOException | RuntimeException | Error next) {
                if (failure == null) failure = next;
                else if (failure != next) failure.addSuppressed(next);
            }
        }
        if (failure instanceof IOException ioFailure) throw ioFailure;
        if (failure instanceof RuntimeException runtimeFailure) throw runtimeFailure;
        if (failure instanceof Error errorFailure) throw errorFailure;
    }
}
