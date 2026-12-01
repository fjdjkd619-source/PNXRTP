package org.powernukkitx.terra.crosschunk.journal;

import java.io.BufferedInputStream;
import java.io.BufferedOutputStream;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.EOFException;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Objects;
import java.util.PriorityQueue;
import java.util.zip.CRC32C;

/**
 * Bounded-memory external compactor for journal event histories.
 *
 * It first sorts bounded runs by logical event identity and sequence, retains only the latest
 * event for each identity, then externally sorts those retained records by sequence. The
 * returned spool is scratch output and must be closed by its caller. No authoritative journal
 * state is changed by this class.
 */
final class JournalEventExternalCompactor {
    private static final int RUN_RECORDS = 16_384;
    private static final int MAX_EVENT_BYTES = 64 * 1024 * 1024;
    private static final int MAX_EVENTS = 5_000_000;

    private JournalEventExternalCompactor() { }

    static JournalEventSpool compact(Iterable<JournalEvent> source, Path scratchDirectory,
                                     Path outputSpool) throws IOException {
        Objects.requireNonNull(source, "source");
        return compact(consumer -> {
            for (JournalEvent event : source) consumer.accept(event);
        }, scratchDirectory, outputSpool);
    }

    static JournalEventSpool compact(JournalEventSpool source, Path scratchDirectory,
                                     Path outputSpool) throws IOException {
        Objects.requireNonNull(source, "source");
        return compact(source::forEach, scratchDirectory, outputSpool);
    }

    @FunctionalInterface
    private interface EventSource {
        void forEach(JournalCheckpoint.EventConsumer consumer) throws IOException;
    }

    private static JournalEventSpool compact(EventSource source, Path scratchDirectory,
                                             Path outputSpool) throws IOException {
        Objects.requireNonNull(source, "source");
        Objects.requireNonNull(scratchDirectory, "scratchDirectory");
        Objects.requireNonNull(outputSpool, "outputSpool");
        Files.createDirectories(scratchDirectory);
        List<Path> identityRuns = new ArrayList<>();
        List<Path> sequenceRuns = new ArrayList<>();
        Path deduplicatedSpoolPath = Files.createTempFile(scratchDirectory, "pnx-dedup-", ".spool");
        Files.delete(deduplicatedSpoolPath);
        Path outputAbsolute = outputSpool.toAbsolutePath().normalize();
        if (Files.exists(outputAbsolute)) throw new IOException("Compactor output spool already exists");

        JournalEventSpool result = null;
        try (JournalEventSpool deduplicated = new JournalEventSpool(deduplicatedSpoolPath)) {
            buildRuns(source, scratchDirectory, identityRuns, IDENTITY_ORDER);
            mergeDeduplicated(identityRuns, deduplicated);
            buildSequenceRuns(deduplicated, scratchDirectory, sequenceRuns);
            result = new JournalEventSpool(outputAbsolute);
            mergeRuns(sequenceRuns, SEQUENCE_ORDER, result::append);
            return result;
        } catch (IOException | RuntimeException failure) {
            if (result != null) {
                try { result.close(); } catch (IOException cleanup) { failure.addSuppressed(cleanup); }
            }
            throw failure;
        } finally {
            deleteRuns(identityRuns);
            deleteRuns(sequenceRuns);
            Files.deleteIfExists(deduplicatedSpoolPath);
        }
    }

    private static final Comparator<JournalEvent> IDENTITY_ORDER =
            Comparator.comparing(JournalEventExternalCompactor::identityKey)
                    .thenComparingLong(JournalEventExternalCompactor::sequence);
    private static final Comparator<JournalEvent> SEQUENCE_ORDER =
            Comparator.comparingLong(JournalEventExternalCompactor::sequence);

    private static void buildRuns(EventSource source, Path directory,
                                  List<Path> runs, Comparator<JournalEvent> order) throws IOException {
        List<JournalEvent> buffer = new ArrayList<>(RUN_RECORDS);
        int[] total = {0};
        source.forEach(event -> {
            if (++total[0] > MAX_EVENTS)
                throw new IOException("External compactor event-count limit exceeded");
            buffer.add(Objects.requireNonNull(event, "event"));
            if (buffer.size() == RUN_RECORDS) flushRun(buffer, directory, runs, order);
        });
        if (!buffer.isEmpty()) flushRun(buffer, directory, runs, order);
    }

    private static void buildSequenceRuns(JournalEventSpool spool, Path directory,
                                          List<Path> runs) throws IOException {
        List<JournalEvent> buffer = new ArrayList<>(RUN_RECORDS);
        spool.forEach(event -> {
            buffer.add(event);
            if (buffer.size() == RUN_RECORDS)
                flushRun(buffer, directory, runs, SEQUENCE_ORDER);
        });
        if (!buffer.isEmpty()) flushRun(buffer, directory, runs, SEQUENCE_ORDER);
    }

    private static void flushRun(List<JournalEvent> buffer, Path directory,
                                 List<Path> runs, Comparator<JournalEvent> order) throws IOException {
        buffer.sort(order);
        Path run = Files.createTempFile(directory, "pnx-run-", ".bin");
        boolean published = false;
        try {
            try (DataOutputStream output = new DataOutputStream(new BufferedOutputStream(
                    Files.newOutputStream(run, StandardOpenOption.TRUNCATE_EXISTING, StandardOpenOption.WRITE)))) {
                for (JournalEvent event : buffer) writeRecord(output, event);
            }
            // Mark the run as published only after close/flush has also succeeded.
            published = true;
        } finally {
            if (!published) Files.deleteIfExists(run);
        }
        runs.add(run);
        buffer.clear();
    }

    private static void mergeDeduplicated(List<Path> runs, JournalEventSpool output) throws IOException {
        List<RunReader> readers = new ArrayList<>();
        PriorityQueue<Holder> queue = new PriorityQueue<>((left, right) ->
                IDENTITY_ORDER.compare(left.current, right.current));
        try {
            for (Path path : runs) {
                RunReader reader = new RunReader(path);
                readers.add(reader);
                JournalEvent first = reader.next();
                if (first != null) queue.add(new Holder(reader, first));
            }
            String currentKey = null;
            JournalEvent latest = null;
            while (!queue.isEmpty()) {
                Holder holder = queue.remove();
                JournalEvent event = holder.current;
                String key = identityKey(event);
                if (currentKey != null && !currentKey.equals(key)) {
                    output.append(latest);
                    latest = null;
                }
                currentKey = key;
                latest = event;
                holder.current = holder.reader.next();
                if (holder.current != null) queue.add(holder);
            }
            if (latest != null) output.append(latest);
        } finally {
            IOException failure = null;
            for (RunReader reader : readers) {
                try { reader.close(); } catch (IOException closeFailure) {
                    if (failure == null) failure = closeFailure;
                    else failure.addSuppressed(closeFailure);
                }
            }
            if (failure != null) throw failure;
        }
    }

    private static final class Holder {
        private JournalEvent current;
        private final RunReader reader;
        private Holder(RunReader reader, JournalEvent current) {
            this.reader = reader;
            this.current = current;
        }
    }

    private static void mergeRuns(List<Path> runs, Comparator<JournalEvent> order,
                                  JournalCheckpoint.EventConsumer consumer) throws IOException {
        List<RunReader> readers = new ArrayList<>();
        PriorityQueue<Holder> queue = new PriorityQueue<>((left, right) ->
                order.compare(left.current, right.current));
        try {
            for (Path path : runs) {
                RunReader reader = new RunReader(path);
                readers.add(reader);
                JournalEvent first = reader.next();
                if (first != null) queue.add(new Holder(reader, first));
            }
            long previousSequence = 0;
            while (!queue.isEmpty()) {
                Holder holder = queue.remove();
                long currentSequence = sequence(holder.current);
                if (currentSequence <= previousSequence)
                    throw new IOException("External compactor output has duplicate or unordered sequence values");
                previousSequence = currentSequence;
                consumer.accept(holder.current);
                holder.current = holder.reader.next();
                if (holder.current != null) queue.add(holder);
            }
        } finally {
            IOException failure = null;
            for (RunReader reader : readers) {
                try { reader.close(); } catch (IOException closeFailure) {
                    if (failure == null) failure = closeFailure;
                    else failure.addSuppressed(closeFailure);
                }
            }
            if (failure != null) throw failure;
        }
    }

    private static String identityKey(JournalEvent event) {
        if (event instanceof JournalEvent.PlacementCommitted placement)
            return "P|" + placement.record().key().stableId();
        if (event instanceof JournalEvent.AnchorStarted anchor)
            return "S|" + anchor.worldKey().length() + "|" + anchor.worldKey() + "|" + anchor.anchor().x() + "|" + anchor.anchor().z();
        if (event instanceof JournalEvent.AnchorCompleted anchor)
            return "C|" + anchor.worldKey().length() + "|" + anchor.worldKey() + "|" + anchor.anchor().x() + "|" + anchor.anchor().z();
        if (event instanceof JournalEvent.ChunkApplied applied)
            return "A|" + applied.worldKey().length() + "|" + applied.worldKey() + "|" + applied.target().x() + "|" + applied.target().z();
        throw new IllegalArgumentException("Unknown journal event type: " + event.getClass().getName());
    }

    private static long sequence(JournalEvent event) {
        if (event instanceof JournalEvent.PlacementCommitted value) return value.sequence();
        if (event instanceof JournalEvent.AnchorStarted value) return value.sequence();
        if (event instanceof JournalEvent.AnchorCompleted value) return value.sequence();
        if (event instanceof JournalEvent.ChunkApplied value) return value.sequence();
        throw new IllegalArgumentException("Unknown journal event type: " + event.getClass().getName());
    }

    private static void writeRecord(DataOutputStream output, JournalEvent event) throws IOException {
        ByteArrayOutputStream bytes = new ByteArrayOutputStream();
        try (DataOutputStream encoded = new DataOutputStream(bytes)) {
            JournalCheckpoint.writeEvent(encoded, event);
        }
        byte[] payload = bytes.toByteArray();
        if (payload.length <= 0 || payload.length > MAX_EVENT_BYTES)
            throw new IOException("External sort event record length outside accepted range");
        CRC32C crc = new CRC32C();
        crc.update(payload, 0, payload.length);
        output.writeInt(payload.length);
        output.write(payload);
        output.writeInt((int) crc.getValue());
    }

    private static void deleteRuns(List<Path> runs) throws IOException {
        IOException failure = null;
        for (Path run : runs) {
            try { Files.deleteIfExists(run); } catch (IOException deleteFailure) {
                if (failure == null) failure = deleteFailure;
                else failure.addSuppressed(deleteFailure);
            }
        }
        if (failure != null) throw failure;
    }

    private static final class RunReader implements AutoCloseable {
        private final DataInputStream input;
        private RunReader(Path path) throws IOException {
            input = new DataInputStream(new BufferedInputStream(Files.newInputStream(path)));
        }
        private JournalEvent next() throws IOException {
            int first = input.read();
            if (first == -1) return null;
            int length;
            try {
                length = (first << 24) | (input.readUnsignedByte() << 16)
                        | (input.readUnsignedByte() << 8) | input.readUnsignedByte();
            } catch (EOFException truncatedHeader) {
                throw new IOException("Truncated external sort record header", truncatedHeader);
            }
            if (length <= 0 || length > MAX_EVENT_BYTES) throw new IOException("Invalid external sort record length");
            byte[] payload = input.readNBytes(length);
            if (payload.length != length) throw new IOException("Truncated external sort record");
            int expected = input.readInt();
            CRC32C crc = new CRC32C();
            crc.update(payload, 0, payload.length);
            if ((int) crc.getValue() != expected) throw new IOException("External sort run CRC32C mismatch");
            try (DataInputStream decoded = new DataInputStream(new ByteArrayInputStream(payload))) {
                JournalEvent event = JournalCheckpoint.readEvent(decoded);
                if (decoded.read() != -1) throw new IOException("Trailing bytes in external sort record");
                return event;
            }
        }
        @Override public void close() throws IOException { input.close(); }
    }
}
