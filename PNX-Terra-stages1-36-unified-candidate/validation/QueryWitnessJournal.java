package org.powernukkitx.terra.crosschunk.journal;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.EOFException;
import java.io.IOException;
import java.lang.reflect.Method;
import java.nio.ByteBuffer;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Base64;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.zip.CRC32C;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;

/**
 * Read-only closed-primary postmortem. Never opens PlacementJournal, indexes or a
 * world. Cropping retains the complete ordered write subsequence for queried
 * cells, so the official per-cell arbitration has identical input at each cell.
 */
public final class QueryWitnessJournal {
    private record Cell(int x, int y, int z) {}
    private record Witness(String expected, String actual) {}
    private static final Map<Cell, Witness> points = new LinkedHashMap<>();
    private static final List<PlacementRecord> hits = new ArrayList<>();
    private static final Map<String, PlacementKey> keys = new HashMap<>();
    private static long events;
    private static long placements;
    private static long matchingWrites;
    private static long matchingActors;

    private static boolean matches(int x, int y, int z) {
        return points.containsKey(new Cell(x, y, z));
    }

    private static void inspect(JournalEvent event) {
        events++;
        if (!(event instanceof JournalEvent.PlacementCommitted committed)) return;
        placements++;
        PlacementRecord record = committed.record();
        List<BlockWrite> writes = new ArrayList<>();
        for (BlockWrite write : record.writes()) {
            if (matches(write.x(), write.y(), write.z())) writes.add(write);
        }
        List<BlockEntityIntent> actors = new ArrayList<>();
        for (BlockEntityIntent intent : record.blockEntities()) {
            if (matches(intent.x(), intent.y(), intent.z())) actors.add(intent);
        }
        if (writes.isEmpty() && actors.isEmpty()) return;
        PlacementKey key = record.key();
        String id = key.stableId();
        keys.put(id, key);
        hits.add(new PlacementRecord(key, writes, actors, List.of()));
        matchingWrites += writes.size();
        matchingActors += actors.size();
        for (BlockWrite write : writes) {
            System.out.println("WRITE\t" + committed.sequence() + "\t" + id + "\t" + key
                    + "\t" + write.x() + "," + write.y() + "," + write.z() + "," + write.layer()
                    + "\tstateBase64=" + Base64.getEncoder().encodeToString(write.canonicalState()));
        }
        for (BlockEntityIntent intent : actors) {
            System.out.println("ACTOR_INTENT\t" + committed.sequence() + "\t" + id + "\t" + key
                    + "\t" + intent.x() + "," + intent.y() + "," + intent.z()
                    + "\ttype=" + intent.type() + "\tpayloadBase64="
                    + Base64.getEncoder().encodeToString(intent.payload()));
        }
    }

    private static String identifier(BlockWrite write) throws IOException {
        return write == null ? "none" : PnxBlockStateCodec.decode(write.canonicalState()).getIdentifier();
    }

    public static void main(String[] args) throws Exception {
        if (args.length != 2) throw new IllegalArgumentException("closed WAL and witness TSV required");
        for (String line : Files.readAllLines(Path.of(args[1]))) {
            String[] values = line.split("\t");
            if (values.length != 6 || !values[5].equals("false")) continue;
            Cell cell = new Cell(Integer.parseInt(values[0]), Integer.parseInt(values[1]),
                    Integer.parseInt(values[2]));
            if (points.put(cell, new Witness(values[3], values[4])) != null)
                throw new IllegalArgumentException("Duplicate witness coordinate " + cell);
        }
        if (points.isEmpty()) throw new IllegalArgumentException("No failing witnesses");
        Path wal = Path.of(args[0]), checkpoint = Path.of(args[0] + ".checkpoint");
        long watermark = Files.exists(checkpoint)
                ? JournalCheckpoint.readEach(checkpoint, QueryWitnessJournal::inspect) : 0;
        Method decode = PlacementJournal.class.getDeclaredMethod("decode", byte[].class);
        decode.setAccessible(true);
        long frames = 0, previous = 0, next = watermark + 1;
        try (var input = new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))) {
            long consumed = 0, size = Files.size(wal);
            while (consumed < size) {
                if (input.readInt() != 0x50584a31) throw new IOException("WAL magic");
                int length = input.readInt();
                if (length < 10 || length > 64 * 1024 * 1024) throw new IOException("Frame length");
                byte[] payload = input.readNBytes(length);
                if (payload.length != length) throw new EOFException("Payload");
                CRC32C crc = new CRC32C();
                crc.update(payload);
                if ((int) crc.getValue() != input.readInt()) throw new IOException("CRC32C");
                long sequence = ByteBuffer.wrap(payload, 2, 8).getLong();
                if (sequence <= previous) throw new IOException("Unordered sequence");
                if (sequence > watermark) {
                    if (sequence != next++) throw new IOException("Noncontiguous sequence");
                    inspect((JournalEvent) decode.invoke(null, (Object) payload));
                }
                previous = sequence;
                consumed += length + 12L;
                frames++;
            }
            if (consumed != size) throw new IOException("Trailing bytes");
        }
        Registries.BLOCK.init();
        var projections = new HashMap<ChunkPos, Map<PlacementProjection.Position, PlacementProjection.Winner>>();
        for (Cell point : points.keySet()) {
            ChunkPos target = ChunkPos.fromBlock(point.x(), point.z());
            projections.computeIfAbsent(target, chunk -> PlacementProjection.resolve(hits, chunk));
        }
        int actualWins = 0, expectedWins = 0, neither = 0, spawnMissing = 0;
        for (var entry : points.entrySet()) {
            Cell point = entry.getKey();
            Witness witness = entry.getValue();
            ChunkPos target = ChunkPos.fromBlock(point.x(), point.z());
            var position = new PlacementProjection.Position(point.x(), point.y(), point.z(), 0);
            var winner = projections.get(target).get(position);
            BlockWrite spawnWrite = null;
            String spawnId = "none";
            for (PlacementRecord record : hits) {
                if (!record.key().structureId().equals("fantasy_spawn_village")) continue;
                for (BlockWrite write : record.writes()) {
                    if (write.layer() == 0 && write.x() == point.x() && write.y() == point.y()
                            && write.z() == point.z()) {
                        spawnWrite = write;
                        spawnId = record.key().stableId();
                    }
                }
            }
            String official = identifier(winner == null ? null : winner.write());
            String relation;
            if (official.equals(witness.actual())) { relation = "ACTUAL_IS_OFFICIAL"; actualWins++; }
            else if (official.equals(witness.expected())) { relation = "EXPECTED_IS_OFFICIAL"; expectedWins++; }
            else { relation = "NEITHER"; neither++; }
            if (spawnWrite == null) spawnMissing++;
            String winnerId = winner == null ? "none" : winner.placementId();
            System.out.println("RESULT\t" + point.x() + "\t" + point.y() + "\t" + point.z()
                    + "\t" + witness.expected() + "\t" + witness.actual() + "\t" + official
                    + "\t" + relation + "\t" + winnerId + "\t" + keys.get(winnerId)
                    + "\tspawnState=" + identifier(spawnWrite) + "\tspawnId=" + spawnId);
        }
        System.out.println("VALIDATED\tcheckpointWatermark=" + watermark + "\twalFrames=" + frames
                + "\tevents=" + events + "\tplacements=" + placements
                + "\tmatchingRecords=" + hits.size() + "\tmatchingWrites=" + matchingWrites
                + "\tmatchingActors=" + matchingActors + "\tfailingWitnesses=" + points.size()
                + "\tactualIsOfficial=" + actualWins + "\texpectedIsOfficial=" + expectedWins
                + "\tneither=" + neither + "\tspawnMissing=" + spawnMissing
                + "\tworldOrIndexesOpened=false");
    }
}
