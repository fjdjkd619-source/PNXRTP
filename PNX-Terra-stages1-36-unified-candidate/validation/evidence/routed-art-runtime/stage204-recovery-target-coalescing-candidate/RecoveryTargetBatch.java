package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;

/** Candidate: replay-only coalescing of derived target page/directory mutations.
 * Never used for live writes, and never exposed before all pending rows are
 * published to the private rebuilt index. WAL/checkpoint remains authoritative.
 */
final class RecoveryTargetBatch implements AutoCloseable {
    private static final long MAX_BYTES = 4L * 1024 * 1024;
    private static final int MAX_ROWS = 256;
    private record Key(String family, String key) {}
    private record Row(byte[] value, long weight) {}
    private final JournalShardedIndex store;
    private final Map<Key, Row> rows = new LinkedHashMap<>();
    private final JournalTargetIndex planner;
    private final JournalHeapBudget.Lease lease;
    private long bytes;
    private long planned, written;
    private boolean closed;

    RecoveryTargetBatch(JournalShardedIndex store) throws IOException {
        this.store = store;
        store.requirePrivateRecoveryIndex();
        lease = JournalHeapBudget.reserve(JournalHeapBudget.estimateWeight(MAX_BYTES, 3L, 256L * 1024));
        planner = new JournalTargetIndex((family,key) -> {
            Row row = rows.get(new Key(family,key));
            return row == null ? store.get(family,key) : row.value.clone();
        });
    }

    int index(String id, Set<ChunkPos> targets) throws IOException {
        if (closed) throw new IOException("Closed recovery target batch");
        // Preserve the existing per-placement planner reservation and all size/entry checks.
        try (var held = JournalHeapBudget.reserve(JournalHeapBudget.estimateWeight(
                JournalTargetIndex.MAX_MUTATION_BYTES, 3L, 64L * 1024))) {
            var changes = planner.plan(id, targets);
            int links = 0;
            for (var change : changes) {
                if (!JournalTargetIndex.isMutation(change) || change.onlyIfAbsent())
                    throw new IOException("Unexpected recovery target mutation");
                if (JournalTargetIndex.isLinkMutation(change)) links++;
                byte[] value = change.value();
                Key key = new Key(change.family(),change.key());
                long weight = value.length + 256L + 2L * (key.key.length() + key.family.length());
                Row old = rows.get(key);
                if (weight > MAX_BYTES || bytes - (old == null ? 0 : old.weight) + weight > MAX_BYTES
                        || (old == null && rows.size() >= MAX_ROWS)) {
                    flush();
                    old = null;
                }
                planned++;
                // Single large row cannot be retained. Preserve ordinary write/quotas.
                if (weight > MAX_BYTES) {
                    store.put(key.family,key.key,value);
                    written++;
                } else {
                    if (old != null) bytes -= old.weight;
                    rows.put(key, new Row(value,weight));
                    bytes += weight;
                }
            }
            return links;
        }
    }

    void flush() throws IOException {
        if (closed) throw new IOException("Closed recovery target batch");
        // Private unpublished index: no reader outside this planner; all writes
        // still run the normal CRC/size/entry/physical/committed quota admission.
        for (var row : rows.entrySet()) {
            store.put(row.getKey().family,row.getKey().key,row.getValue().value);
            written++;
        }
        rows.clear();
        bytes = 0;
    }

    long planned() { return planned; }
    long written() { return written; }

    @Override public void close() {
        // On ANY replay/flush exception discard pending derived state; constructor
        // cleanup refuses publishing the incomplete index. No retry on this instance.
        closed = true;
        rows.clear();
        bytes = 0;
        lease.close();
    }
}
