package org.powernukkitx.terra.crosschunk.journal;

import org.cloudburstmc.nbt.NbtMap;
import org.cloudburstmc.nbt.NbtUtils;
import org.iq80.leveldb.CompressionType;
import org.iq80.leveldb.DB;
import org.iq80.leveldb.ReadOptions;
import org.iq80.leveldb.Options;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.level.format.ChunkFinalizationState;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;

import java.io.*;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.file.*;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.*;
import java.util.zip.CRC32C;

/**
 * Offline check for the stopped, uncompacted v4 smoke world. Never opens
 * the original DB (even read access through iq80 performs recovery writes).
 * The WAL is read without opening PlacementJournal or consulting its indices.
 */
public final class VerifySmokePersistence {
    private final Set<ChunkPos> started = new HashSet<>(), done = new HashSet<>();
    private final Map<ChunkPos, String> applied = new HashMap<>();
    private final Set<String> ids = new HashSet<>();
    private final Map<ChunkPos, List<PlacementRecord>> targets = new TreeMap<>();
    private final Map<ChunkPos, MessageDigest> anchors = new TreeMap<>();
    private final String world;
    private final int reach;
    private long sequence;

    private VerifySmokePersistence(String world, int x, int z, int reach) {
        this.world = world;
        this.reach = reach;
        for (var pos : List.of(new ChunkPos(x, z), new ChunkPos(x - 1, z), new ChunkPos(x + 1, z),
                new ChunkPos(x, z - 1), new ChunkPos(x, z + 1))) targets.put(pos, new ArrayList<>());
    }

    public static void main(String[] args) throws IOException {
        if (args.length != 6 && args.length != 7)
            throw new IllegalArgumentException("wal worldKey centerX centerZ reachBlocks dbDir-or-- [otherStoppedDbDir]");
        var check = new VerifySmokePersistence(args[1], Integer.parseInt(args[2]), Integer.parseInt(args[3]),
                Integer.parseInt(args[4]));
        check.scan(Path.of(args[0]));
        if (args[5].equals("-")) {
            if (args.length == 7) throw new IllegalArgumentException("comparison requires two databases");
            return;
        }
        var original = check.verifyDB(Path.of(args[5]));
        if (args.length == 7) {
            var resumed = check.verifyDB(Path.of(args[6]));
            for (var entry : original.entrySet()) {
                var pos = entry.getKey();
                check.require(entry.getValue().equals(resumed.get(pos)), "terrain changed after restart " + pos
                        + ": " + entry.getValue() + " -> " + resumed.get(pos));
            }
            System.out.println("PASS 5/5 matching before/after LevelDB terrain fingerprints");
        }
    }

    private void scan(Path wal) throws IOException {
        CRC32C crc = new CRC32C();
        try (var in = new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))) {
            for (int first; (first = in.read()) != -1;) {
                require(first == 0x50 && in.readUnsignedByte() == 0x58 && in.readUnsignedShort() == 0x4a31, "magic");
                int length = in.readInt();
                require(length >= 10 && length <= 64 * 1024 * 1024, "length");
                byte[] bytes = new byte[length];
                in.readFully(bytes);
                crc.reset();
                crc.update(bytes);
                require((int) crc.getValue() == in.readInt(), "CRC");
                require(bytes[0] == 4 && ByteBuffer.wrap(bytes, 2, 8).getLong() == ++sequence, "version/sequence");
                accept(PlacementJournal.decode(bytes), bytes);
            }
        }
        System.out.printf("frames=%d ids=%d started=%d completed=%d applied=%d%n",
                sequence, ids.size(), started.size(), done.size(), applied.size());
        for (var anchor : done.stream().sorted().toList()) {
            System.out.println("anchor " + anchor + " " + hex(anchors.get(anchor)));
        }
        for (var item : targets.entrySet()) {
            ChunkPos pos = item.getKey();
            String digest = PlacementDigest.compute(item.getValue(), pos);
            System.out.printf("target %s placements=%d digest=%s acknowledged=%b%n",
                    pos, item.getValue().size(), digest, applied.containsKey(pos));
            if (applied.containsKey(pos)) require(digest.equals(applied.get(pos)), "stale digest " + pos);
        }
    }

    private void accept(JournalEvent event, byte[] bytes) throws IOException {
        switch (event) {
            case JournalEvent.AnchorStarted a -> {
                require(a.worldKey().equals(world) && started.add(a.anchor()), "duplicate/foreign start " + a.anchor());
                anchors.put(a.anchor(), sha());
            }
            case JournalEvent.AnchorCompleted a -> require(a.worldKey().equals(world)
                    && started.contains(a.anchor()) && done.add(a.anchor()), "completion " + a.anchor());
            case JournalEvent.PlacementCommitted p -> {
                var record = p.record();
                var key = record.key();
                require(key.worldKey().equals(world) && ids.add(key.stableId()), "duplicate/foreign placement");
                require(started.contains(key.anchor()) && !done.contains(key.anchor()), "out of session");
                record.verifyDependencyReach(reach);
                // Strip only WAL version/type/sequence. Identical placements must yield the
                // same per-source fingerprint regardless of ordering among source chunks.
                anchors.get(key.anchor()).update(bytes, 10, bytes.length - 10);
                for (var pos : record.targetChunks()) {
                    require(!applied.containsKey(pos), "late write " + pos);
                    var bucket = targets.get(pos);
                    if (bucket != null) bucket.add(record);
                }
            }
            case JournalEvent.ChunkApplied a -> {
                require(a.worldKey().equals(world) && applied.putIfAbsent(a.target(), a.digest()) == null,
                        "duplicate/foreign acknowledgement " + a.target());
                require(done.containsAll(CrossChunkDependencyScheduler.expectedAnchors(a.target(), reach, reach)),
                        "premature acknowledgement " + a.target());
            }
        }
    }

    private Map<ChunkPos, String> verifyDB(Path db) throws IOException {
        Map<ChunkPos, String> hashes = new TreeMap<>();
        require(applied.keySet().containsAll(targets.keySet()), "missing acknowledgements");
        Path temp = Files.createTempDirectory("pnx-verify-db-");
        try {
            try (var entries = Files.list(db)) {
                for (Path file : entries.toList()) {
                    require(Files.isRegularFile(file, LinkOption.NOFOLLOW_LINKS), "unexpected DB entry " + file);
                    Files.copy(file, temp.resolve(file.getFileName()));
                }
            }
            Options opts = new Options().createIfMissing(false).compressionType(CompressionType.ZLIB_RAW)
                    .paranoidChecks(true);
            try (DB copy = new Iq80DBFactory().open(temp.toFile(), opts)) {
                for (var pos : targets.keySet()) hashes.put(pos, verifyTarget(copy, pos));
            }
        } finally {
            try (var files = Files.walk(temp)) {
                for (Path file : files.sorted(Comparator.reverseOrder()).toList()) Files.delete(file);
            }
        }
        System.out.println("PASS 5/5 complete LevelDB targets and matching WAL projection acknowledgements");
        return hashes;
    }

    private String verifyTarget(DB copy, ChunkPos pos) throws IOException {
        int x = pos.x(), z = pos.z();
        var reads = new ReadOptions().verifyChecksums(true);
        byte[] state = copy.get(LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(x, z), reads);
        require(state != null && state.length == 4
                && ByteBuffer.wrap(state).order(ByteOrder.LITTLE_ENDIAN).getInt()
                == ChunkFinalizationState.DONE.getStorageValue(), "non-finalized DB " + pos);
        MessageDigest hash = sha();
        for (var type : List.of(LevelDBKeyUtil.VERSION, LevelDBKeyUtil.DATA_3D, LevelDBKeyUtil.PNX_EXTRA_DATA)) {
            byte[] value = copy.get(type.getKey(x, z), reads);
            require(value != null && value.length > 0, "missing " + type + " for " + pos);
            if (type == LevelDBKeyUtil.PNX_EXTRA_DATA) {
                try (var reader = NbtUtils.createReader(new ByteArrayInputStream(value))) {
                    Object tag = reader.readTag();
                    require(tag instanceof NbtMap, "invalid extra data " + pos);
                    NbtMap extra = (NbtMap) tag;
                    String key = "pnxterra:projection-v1";
                    if (extra.containsKey(key) || !Boolean.getBoolean("pnx.verify.legacyWithoutProjection")) {
                        require(applied.get(pos).equals(extra.getString(key)), "LevelDB/WAL projection mismatch " + pos);
                    }
                }
            } else {
                updateField(hash, value);
            }
        }
        int sections = 0;
        for (int y = -4; y <= 19; y++) {
            byte[] value = copy.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(x, z, y), reads);
            if (value == null) continue;
            require(value.length > 0, "empty subchunk " + pos);
            hash.update((byte)y);
            updateField(hash, value);
            sections++;
        }
        require(sections > 0, "no subchunks " + pos);
        String fingerprint = hex(hash);
        System.out.printf("LevelDB %s sections=%d terrain=%s%n", pos, sections, fingerprint);
        return fingerprint;
    }

    private static void updateField(MessageDigest hash, byte[] value) {
        hash.update(ByteBuffer.allocate(Integer.BYTES).putInt(value.length).array());
        hash.update(value);
    }

    private void require(boolean ok, String reason) throws IOException {
        if (!ok) throw new IOException(reason + " at sequence " + sequence);
    }

    private static MessageDigest sha() {
        try { return MessageDigest.getInstance("SHA-256"); }
        catch (NoSuchAlgorithmException e) { throw new AssertionError(e); }
    }

    private static String hex(MessageDigest hash) { return HexFormat.of().formatHex(hash.digest()); }
}
