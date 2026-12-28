package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HexFormat;
import java.util.List;
import java.util.Set;

/**
 * Exact, rebuildable target-to-placement projection. A target has a small directory
 * and sixteen sorted ID pages. World history never becomes a resident ID set.
 * Callers serialize access with their journal lock; WAL/checkpoint is authoritative.
 */
final class JournalTargetIndex {
    private static final String DIRECTORY = "target-directory";
    private static final String PAGES = "target-pages";
    private static final int MAGIC = 0x50585450; // PXTP
    private static final int PAGE_COUNT = 16;
    private static final int ID_BYTES = 32;
    private static final int DIRECTORY_BYTES = Integer.BYTES * (PAGE_COUNT + 1);
    static final int MAX_TARGET_ENTRIES = 250_000;
    // The former aggregate RAM quota now bounds live mutation payload, not disk history.
    static final long MAX_MUTATION_BYTES = 250_000L * (Short.BYTES + 64);

    @FunctionalInterface
    interface IndexReader { byte[] get(String family, String key) throws IOException; }

    private final IndexReader store;

    JournalTargetIndex(JournalShardedIndex store) {
        this(store::get);
    }

    /** Test-only backend witnesses reuse the exact existing target-page planner. */
    JournalTargetIndex(IndexReader store) {
        this.store = java.util.Objects.requireNonNull(store, "store");
    }

    List<JournalShardedIndex.Mutation> plan(String id, Set<ChunkPos> targets) throws IOException {
        if (!PlacementJournal.isLowerHexSha256(id))
            throw new IOException("Invalid target placement identity");
        int page = Character.digit(id.charAt(0), 16);
        List<JournalShardedIndex.Mutation> changes = new ArrayList<>();
        long liveBytes = 0;
        for (ChunkPos target : targets) {
            int[] counts = directory(target);
            byte[] old = readPage(target, page, counts[page]);
            byte[] updated = PlacementJournal.insertTargetId(old, id);
            if (updated == null) continue;
            if (total(counts) == MAX_TARGET_ENTRIES)
                throw new JournalCapacityException("Target index full");
            // Check before Mutation clones the page. At most this batch and one
            // bounded old/new page coexist; shard materialization has its own gate.
            long bytes = updated.length + (long) DIRECTORY_BYTES;
            if (bytes > MAX_MUTATION_BYTES - liveBytes)
                throw new JournalCapacityException("Target-index live mutation byte quota exceeded");
            liveBytes += bytes;
            counts[page]++;
            changes.add(new JournalShardedIndex.Mutation(PAGES, pageKey(target, page), updated, false));
            changes.add(new JournalShardedIndex.Mutation(DIRECTORY, key(target), encodeDirectory(counts), false));
        }
        return List.copyOf(changes);
    }

    static boolean isMutation(JournalShardedIndex.Mutation mutation) {
        return PAGES.equals(mutation.family()) || DIRECTORY.equals(mutation.family());
    }

    static boolean isLinkMutation(JournalShardedIndex.Mutation mutation) {
        return DIRECTORY.equals(mutation.family());
    }

    int count(ChunkPos target) throws IOException {
        return total(directory(target));
    }

    void forEach(ChunkPos target, IdConsumer consumer) throws IOException {
        int[] counts = directory(target);
        for (int page = 0; page < PAGE_COUNT; page++) {
            byte[] encoded = readPage(target, page, counts[page]);
            if (encoded == null) continue;
            // Keep this page accounted while a consumer loads a placement shard.
            JournalHeapBudget.Lease reservation = JournalHeapBudget.reserve(
                    JournalHeapBudget.estimateWeight(encoded.length, 2L, 16L * 1024L));
            try {
                for (int offset = Integer.BYTES; offset < encoded.length; offset += ID_BYTES)
                    consumer.accept(HexFormat.of().formatHex(encoded, offset, offset + ID_BYTES));
            } finally {
                reservation.close();
            }
        }
    }

    private int[] directory(ChunkPos target) throws IOException {
        byte[] bytes = store.get(DIRECTORY, key(target));
        int[] counts = new int[PAGE_COUNT];
        if (bytes == null) return counts;
        if (bytes.length != DIRECTORY_BYTES)
            throw new IOException("Invalid target directory length");
        ByteBuffer input = ByteBuffer.wrap(bytes);
        if (input.getInt() != MAGIC) throw new IOException("Invalid target directory magic");
        for (int page = 0; page < PAGE_COUNT; page++) counts[page] = input.getInt();
        total(counts);
        return counts;
    }

    private static int total(int[] counts) throws IOException {
        int sum = 0;
        for (int count : counts) {
            if (count < 0 || count > MAX_TARGET_ENTRIES - sum)
                throw new IOException("Invalid target directory count");
            sum += count;
        }
        return sum;
    }

    private byte[] readPage(ChunkPos target, int page, int count) throws IOException {
        if (count == 0) return null;
        byte[] bytes = store.get(PAGES, pageKey(target, page));
        if (bytes == null || bytes.length != Integer.BYTES + count * ID_BYTES
                || ByteBuffer.wrap(bytes).getInt() != ~count)
            throw new IOException("Target page disagrees with directory");
        for (int offset = Integer.BYTES; offset < bytes.length; offset += ID_BYTES) {
            if ((Byte.toUnsignedInt(bytes[offset]) >>> 4) != page)
                throw new IOException("Placement identity is in the wrong target page");
            if (offset > Integer.BYTES && Arrays.compareUnsigned(bytes, offset - ID_BYTES, offset,
                    bytes, offset, offset + ID_BYTES) >= 0)
                throw new IOException("Target page identities are not unique stable-id order");
        }
        return bytes;
    }

    private static byte[] encodeDirectory(int[] counts) {
        ByteBuffer bytes = ByteBuffer.allocate(DIRECTORY_BYTES).putInt(MAGIC);
        for (int count : counts) bytes.putInt(count);
        return bytes.array();
    }

    private static String key(ChunkPos target) {
        return target.x() + ":" + target.z();
    }

    private static String pageKey(ChunkPos target, int page) {
        return key(target) + "/" + Character.forDigit(page, 16);
    }

    @FunctionalInterface
    interface IdConsumer {
        void accept(String placementId) throws IOException;
    }
}
