package org.powernukkitx.terra.crosschunk.journal;

import java.io.ByteArrayOutputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.io.OutputStream;
import java.security.DigestOutputStream;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Comparator;
import java.util.HexFormat;
import java.util.List;
import java.util.Objects;

/** Stable digest of every durable placement affecting one target, independent of append/completion order. */
public final class PlacementDigest {
    private PlacementDigest() {}

    /**
     * Computes the identical canonical digest from an already stable-id-sorted stream.
     * The encoded digest input is streamed directly into SHA-256; it is never materialized
     * as one target-sized byte array or a target-sized PlacementRecord list.
     */
    static String computeStreaming(ChunkPos target, int expectedRecords, RecordSource source)
            throws IOException {
        Objects.requireNonNull(target, "target");
        Objects.requireNonNull(source, "source");
        if (expectedRecords < 0)
            throw new IOException("Streaming placement digest count is negative");
        final MessageDigest digest;
        try {
            digest = MessageDigest.getInstance("SHA-256");
        } catch (NoSuchAlgorithmException impossible) {
            throw new IOException("SHA-256 unavailable", impossible);
        }
        try (DataOutputStream out = new DataOutputStream(
                new DigestOutputStream(OutputStream.nullOutputStream(), digest))) {
            out.writeInt(3);
            out.writeInt(target.x());
            out.writeInt(target.z());
            out.writeInt(expectedRecords);
            String[] previousId = {null};
            int[] written = {0};
            source.forEach(record -> {
                Objects.requireNonNull(record, "record");
                String id = record.key().stableId();
                if (previousId[0] != null && previousId[0].compareTo(id) >= 0)
                    throw new IOException("Streaming placement digest records are not unique stable-id order");
                if (!affectsTarget(record, target))
                    throw new IOException("Target placement index returned a record that does not affect " + target);
                writeRecord(out, record, target);
                previousId[0] = id;
                written[0]++;
            });
            if (written[0] != expectedRecords)
                throw new IOException("Target placement index count changed during streaming digest");
        }
        return HexFormat.of().formatHex(digest.digest());
    }

    private static boolean affectsTarget(PlacementRecord record, ChunkPos target) {
        for (BlockWrite write : record.writes()) if (write.chunk().equals(target)) return true;
        for (BlockEntityIntent entity : record.blockEntities()) if (entity.chunk().equals(target)) return true;
        for (PhysicsIntent intent : record.physics()) if (intent.chunk().equals(target)) return true;
        for (EntitySpawnIntent spawn : record.entitySpawns()) if (spawn.chunk().equals(target)) return true;
        return false;
    }

    private static void writeRecord(DataOutputStream out, PlacementRecord record, ChunkPos target)
            throws IOException {
        out.writeUTF(record.key().stableId());
        int writeCount = 0;
        for (BlockWrite write : record.writes()) if (write.chunk().equals(target)) writeCount++;
        out.writeInt(writeCount);
        for (BlockWrite write : record.writes()) {
            if (!write.chunk().equals(target)) continue;
            out.writeInt(write.x()); out.writeInt(write.y()); out.writeInt(write.z());
            out.writeByte(write.layer());
            byte[] payload = write.canonicalState();
            out.writeInt(payload.length); out.write(payload);
        }

        List<BlockEntityIntent> entities = new ArrayList<>();
        for (BlockEntityIntent entity : record.blockEntities())
            if (entity.chunk().equals(target)) entities.add(entity);
        entities.sort(Comparator.comparingInt(BlockEntityIntent::x)
                .thenComparingInt(BlockEntityIntent::y).thenComparingInt(BlockEntityIntent::z));
        out.writeInt(entities.size());
        for (BlockEntityIntent entity : entities) {
            out.writeInt(entity.x()); out.writeInt(entity.y()); out.writeInt(entity.z());
            out.writeUTF(entity.type());
            byte[] payload = entity.payload();
            out.writeInt(payload.length); out.write(payload);
        }

        List<PhysicsIntent> physics = new ArrayList<>();
        for (PhysicsIntent intent : record.physics())
            if (intent.chunk().equals(target)) physics.add(intent);
        physics.sort(Comparator.comparingInt(PhysicsIntent::x)
                .thenComparingInt(PhysicsIntent::y).thenComparingInt(PhysicsIntent::z));
        out.writeInt(physics.size());
        for (PhysicsIntent intent : physics) {
            out.writeInt(intent.x()); out.writeInt(intent.y()); out.writeInt(intent.z());
            out.writeBoolean(intent.applyPhysics());
        }

        List<EntitySpawnIntent> spawns = new ArrayList<>();
        for (EntitySpawnIntent spawn : record.entitySpawns())
            if (spawn.chunk().equals(target)) spawns.add(spawn);
        spawns.sort(Comparator.comparing(spawn -> spawn.stableUuid().toString()));
        out.writeInt(spawns.size());
        for (EntitySpawnIntent spawn : spawns) {
            out.writeLong(spawn.stableUuid().getMostSignificantBits());
            out.writeLong(spawn.stableUuid().getLeastSignificantBits());
            out.writeUTF(spawn.type());
            out.writeDouble(spawn.x()); out.writeDouble(spawn.y()); out.writeDouble(spawn.z());
            out.writeFloat(spawn.yaw()); out.writeFloat(spawn.pitch());
            byte[] payload = spawn.payload();
            out.writeInt(payload.length); out.write(payload);
        }
    }

    @FunctionalInterface
    interface RecordSource {
        void forEach(RecordConsumer consumer) throws IOException;
    }

    @FunctionalInterface
    interface RecordConsumer {
        void accept(PlacementRecord record) throws IOException;
    }

    public static String compute(Collection<PlacementRecord> records, ChunkPos target) {
        try {
            ByteArrayOutputStream bytes = new ByteArrayOutputStream();
            try (DataOutputStream out = new DataOutputStream(bytes)) {
                out.writeInt(3);
                out.writeInt(target.x());
                out.writeInt(target.z());
                List<PlacementRecord> ordered = PlacementProjection.orderedRecords(records).stream()
                        .filter(record -> record.targetChunks().contains(target)).toList();
                out.writeInt(ordered.size());
                for (PlacementRecord record : ordered) {
                    out.writeUTF(record.key().stableId());
                    List<BlockWrite> writes = record.writes().stream()
                            .filter(write -> write.chunk().equals(target)).toList();
                    out.writeInt(writes.size());
                    for (BlockWrite write : writes) {
                        out.writeInt(write.x()); out.writeInt(write.y()); out.writeInt(write.z());
                        out.writeByte(write.layer());
                        byte[] payload = write.canonicalState();
                        out.writeInt(payload.length); out.write(payload);
                    }
                    List<BlockEntityIntent> entities = record.blockEntities().stream().filter(e -> e.chunk().equals(target))
                            .sorted(Comparator.comparingInt(BlockEntityIntent::x).thenComparingInt(BlockEntityIntent::y).thenComparingInt(BlockEntityIntent::z)).toList();
                    out.writeInt(entities.size());
                    for (BlockEntityIntent entity : entities) {
                        out.writeInt(entity.x()); out.writeInt(entity.y()); out.writeInt(entity.z()); out.writeUTF(entity.type());
                        byte[] payload=entity.payload(); out.writeInt(payload.length); out.write(payload);
                    }
                    List<PhysicsIntent> physics = record.physics().stream().filter(p -> p.chunk().equals(target))
                            .sorted(Comparator.comparingInt(PhysicsIntent::x).thenComparingInt(PhysicsIntent::y).thenComparingInt(PhysicsIntent::z)).toList();
                    out.writeInt(physics.size());
                    for (PhysicsIntent intent : physics) { out.writeInt(intent.x()); out.writeInt(intent.y()); out.writeInt(intent.z()); out.writeBoolean(intent.applyPhysics()); }
                    List<EntitySpawnIntent> spawns = record.entitySpawns().stream().filter(e -> e.chunk().equals(target))
                            .sorted(Comparator.comparing(e -> e.stableUuid().toString())).toList();
                    out.writeInt(spawns.size());
                    for (EntitySpawnIntent spawn : spawns) {
                        out.writeLong(spawn.stableUuid().getMostSignificantBits()); out.writeLong(spawn.stableUuid().getLeastSignificantBits());
                        out.writeUTF(spawn.type()); out.writeDouble(spawn.x()); out.writeDouble(spawn.y()); out.writeDouble(spawn.z());
                        out.writeFloat(spawn.yaw()); out.writeFloat(spawn.pitch()); byte[] payload=spawn.payload(); out.writeInt(payload.length); out.write(payload);
                    }
                }
            }
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes.toByteArray()));
        } catch (IOException impossible) {
            throw new IllegalStateException("In-memory digest encoding failed", impossible);
        } catch (NoSuchAlgorithmException impossible) {
            throw new IllegalStateException("SHA-256 unavailable", impossible);
        }
    }
}
