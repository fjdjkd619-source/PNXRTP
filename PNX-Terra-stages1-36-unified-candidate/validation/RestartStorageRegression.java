package org.powernukkitx.terra.crosschunk.journal;

import org.cloudburstmc.nbt.NbtMap;
import org.cloudburstmc.nbt.NbtUtils;
import org.iq80.leveldb.CompressionType;
import org.iq80.leveldb.Options;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.level.format.ChunkFinalizationState;
import org.powernukkitx.level.util.LevelDBKeyUtil;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Comparator;
import java.util.List;

/** Synthetic values in real LevelDB files; tests the offline gate, not server generation. */
public final class RestartStorageRegression {
    private static final String WORLD = "restart-test|-1|dimension=0";
    private static final List<ChunkPos> TARGETS = List.of(new ChunkPos(-3, 5), new ChunkPos(-4, 5),
            new ChunkPos(-2, 5), new ChunkPos(-3, 4), new ChunkPos(-3, 6));

    public static void main(String[] args) throws Exception {
        Path dir = Files.createTempDirectory("pnx-restart-regression-");
        try {
            Path wal = dir.resolve("fixture.wal"), first = dir.resolve("before"), second = dir.resolve("after");
            try (var journal = new PlacementJournal(wal)) {
                for (var pos : TARGETS) {
                    journal.appendAnchorStarted(WORLD, pos);
                    journal.appendAnchorCompleted(WORLD, pos);
                    journal.appendChunkApplied(WORLD, pos, PlacementDigest.compute(List.of(), pos));
                }
            }
            writeFixture(first);
            writeFixture(second);
            String[] verify = {wal.toString(), WORLD, "-3", "5", "0", first.toString(), second.toString()};
            VerifySmokePersistence.main(verify);
            try (var db = new Iq80DBFactory().open(second.toFile(), options(false))) {
                db.put(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(-3, 6, 0), new byte[]{1, 3});
            }
            // A single-snapshot validator still sees five internally valid chunks here.
            VerifySmokePersistence.main(new String[]{verify[0], verify[1],
                    verify[2], verify[3], verify[4], second.toString()});
            try {
                VerifySmokePersistence.main(verify);
                throw new AssertionError("changed subchunk with an intact acknowledgement passed");
            } catch (IOException expected) {
                if (!expected.getMessage().contains("terrain changed after restart ChunkPos[x=-3, z=6]")) throw expected;
            }
            try (var db = new Iq80DBFactory().open(second.toFile(), options(false))) {
                db.delete(LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(-3, 6));
            }
            try {
                VerifySmokePersistence.main(verify);
                throw new AssertionError("missing finalization marker passed");
            } catch (IOException expected) {
                if (!expected.getMessage().contains("non-finalized DB ChunkPos[x=-3, z=6]")) throw expected;
            }
            System.out.println("PASS restart gate: matching disk data; changed terrain and missing marker rejected");
        } finally {
            try (var files = Files.walk(dir)) {
                for (var path : files.sorted(Comparator.reverseOrder()).toList()) Files.delete(path);
            }
        }
    }

    private static Options options(boolean create) {
        return new Options().createIfMissing(create).compressionType(CompressionType.ZLIB_RAW);
    }

    private static void writeFixture(Path path) throws IOException {
        try (var db = new Iq80DBFactory().open(path.toFile(), options(true))) {
            for (var pos : TARGETS) {
                int x = pos.x(), z = pos.z();
                db.put(LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(x, z), ByteBuffer.allocate(4)
                        .order(ByteOrder.LITTLE_ENDIAN).putInt(ChunkFinalizationState.DONE.getStorageValue()).array());
                db.put(LevelDBKeyUtil.VERSION.getKey(x, z), new byte[]{1});
                db.put(LevelDBKeyUtil.DATA_3D.getKey(x, z), new byte[]{2});
                db.put(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(x, z, 0), new byte[]{1, 2});
                var out = new ByteArrayOutputStream();
                try (var writer = NbtUtils.createWriter(out)) {
                    writer.writeTag(NbtMap.builder().putString("pnxterra:projection-v1",
                            PlacementDigest.compute(List.of(), pos)).build());
                }
                db.put(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(x, z), out.toByteArray());
            }
        }
    }
}
