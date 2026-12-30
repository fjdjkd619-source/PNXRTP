package org.powernukkitx.terra.crosschunk.journal;

import java.io.BufferedInputStream;
import java.io.BufferedOutputStream;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.EOFException;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.channels.Channels;
import java.nio.charset.CharacterCodingException;
import java.nio.charset.CodingErrorAction;
import java.nio.charset.StandardCharsets;
import java.nio.file.AtomicMoveNotSupportedException;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.nio.file.StandardOpenOption;
import java.security.DigestInputStream;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;
import java.util.UUID;

/**
 * Versioned, integrity-checked snapshot representation for PlacementJournal.
 *
 * Stage 43 deliberately does not rotate or truncate the WAL. Stage 44 owns that
 * operation after this snapshot format has been independently validated.
 */
public final class JournalCheckpoint {
    private static final int MAGIC = 0x50584350; // PXCP
    private static final int FORMAT_VERSION = 1;
    private static final int COMPRESSED_FORMAT_VERSION = 2;
    private static final long MAX_COMPRESSED_LOGICAL_BYTES = 2L * 1024 * 1024 * 1024;
    private static final int HEADER_BYTES = 12;
    private static final int HASH_BYTES = 32;
    private static final int MAX_CHECKPOINT_BYTES = 256 * 1024 * 1024;
    private static final int MAX_EVENTS = 5_000_000;
    private static final int MAX_WRITES = 2_000_000;
    private static final int MAX_BLOCK_ENTITIES = 65_536;
    private static final int MAX_PHYSICS = 2_000_000;
    private static final int MAX_ENTITY_SPAWNS = 65_536;
    private static final int MAX_STATE_BYTES = 65_536;
    private static final int MAX_INTENT_BYTES = 1_048_576;
    private static final int MAX_STRING_BYTES = 1_048_576;
    private static final int MAX_WORLD_KEY_BYTES = 256;

    private static final int PLACEMENT = 1;
    private static final int ANCHOR_COMPLETE = 2;
    private static final int ANCHOR_STARTED = 3;
    private static final int CHUNK_APPLIED = 4;

    private JournalCheckpoint() {}

    static long fileBytesForPayload(long payloadBytes) throws IOException {
        if (payloadBytes < Long.BYTES + Integer.BYTES || payloadBytes > MAX_CHECKPOINT_BYTES)
            throw new IOException("Checkpoint payload size is outside the accepted range");
        return HEADER_BYTES + payloadBytes + HASH_BYTES;
    }

    static long temporaryPeakBytes(long payloadBytes) throws IOException {
        long fileBytes = fileBytesForPayload(payloadBytes);
        // Payload spool remains present while the complete header+payload+digest temp is forced.
        return Math.addExact(payloadBytes, fileBytes);
    }

    /** Immutable logical journal snapshot. Event sequence numbers must be strictly increasing. */
    public record Snapshot(long lastSequence, List<JournalEvent> events) {
        public Snapshot {
            if (lastSequence < 0) throw new IllegalArgumentException("lastSequence must be non-negative");
            events = List.copyOf(Objects.requireNonNull(events, "events"));
            if (events.size() > MAX_EVENTS) throw new IllegalArgumentException("Checkpoint event count exceeds limit");
            long previous = 0;
            for (JournalEvent event : events) {
                validateEvent(Objects.requireNonNull(event, "event"));
                long sequence = sequenceOf(event);
                if (sequence <= previous || sequence > lastSequence)
                    throw new IllegalArgumentException("Checkpoint event sequences must increase and not exceed watermark");
                previous = sequence;
            }
        }
    }

    /**
     * Writes a checkpoint through a same-directory temporary file, forces its contents,
     * atomically replaces the destination, then forces the parent directory.
     * Unsupported atomic moves fail closed; no non-atomic fallback is attempted.
     */
    public static void writeAtomically(Path destination, Snapshot snapshot) throws IOException {
        Objects.requireNonNull(snapshot, "snapshot");
        writeAtomically(destination, snapshot.lastSequence(), snapshot.events());
    }

    /**
     * Package-private no-copy path for PlacementJournal. The caller must keep the event
     * list stable for the duration of this call; PlacementJournal does so by holding its lock.
     */
    static void writeAtomically(Path destination, long lastSequence,
                                List<JournalEvent> events) throws IOException {
        Objects.requireNonNull(events, "events");
        writeAtomically(destination, lastSequence, events.size(), consumer -> {
            for (JournalEvent event : events) consumer.accept(event);
        });
    }

    static void writeAtomically(Path destination, long lastSequence,
                                JournalEventSpool spool) throws IOException {
        Objects.requireNonNull(spool, "spool");
        writeAtomically(destination, lastSequence, spool.eventCount(), spool::forEach);
    }

    @FunctionalInterface
    interface EventSource {
        void forEach(EventConsumer consumer) throws IOException;
    }

    private static void writeAtomically(Path destination,long lastSequence,int eventCount,EventSource source)throws IOException{
        Path absolute=checkpointDestination(destination,lastSequence,eventCount,source);
        Path payload=absolute.resolveSibling(absolute.getFileName()+".payload-"+UUID.randomUUID());
        try{writePayload(payload,lastSequence,eventCount,source,false,MAX_CHECKPOINT_BYTES,-1L);publishPayload(absolute,payload,false,null);}
        finally{Files.deleteIfExists(payload);}
    }
    static void writeCompressedAtomically(Path destination,long lastSequence,int eventCount,EventSource source)throws IOException{
        Path absolute=checkpointDestination(destination,lastSequence,eventCount,source);
        Path payload=absolute.resolveSibling(absolute.getFileName()+".payload-"+UUID.randomUUID());
        try{writePayload(payload,lastSequence,eventCount,source,true,MAX_CHECKPOINT_BYTES,-1L);publishPayload(absolute,payload,true,null);}
        finally{Files.deleteIfExists(payload);}
    }
    static long compressedPayloadReservation(long logicalBytes)throws IOException{
        if(logicalBytes<Long.BYTES+Integer.BYTES||logicalBytes>MAX_COMPRESSED_LOGICAL_BYTES)throw new IOException("Compressed checkpoint logical size is outside accepted range");
        return Math.min(MAX_CHECKPOINT_BYTES,Math.addExact(Math.multiplyExact(logicalBytes,2L),64L*1024L));
    }
    /** Prepared payload is not a publication authority until exact stored-size admission. */
    static final class PreparedCompressedPayload implements AutoCloseable{
        private final Path destination,payload;private final long fileBytes;private final byte[] payloadDigest;
        private boolean attempted,closed;
        private PreparedCompressedPayload(Path destination,Path payload,long bytes,byte[] hash){this.destination=destination;this.payload=payload;fileBytes=bytes;payloadDigest=hash.clone();}
        long fileBytes(){return fileBytes;}
        void publish()throws IOException{
            if(closed||attempted)throw new IOException("Checkpoint prepared payload has no publication authority");attempted=true;
            if(!Files.isRegularFile(payload,LinkOption.NOFOLLOW_LINKS)||HEADER_BYTES+Files.size(payload)+HASH_BYTES!=fileBytes)throw new IOException("Prepared checkpoint payload size or identity changed");
            publishPayload(destination,payload,true,payloadDigest);
        }
        @Override public void close()throws IOException{if(!closed){Files.deleteIfExists(payload);closed=true;}}
    }
    static PreparedCompressedPayload prepareCompressedPayload(Path destination,long watermark,JournalEventSpool spool)throws IOException{
        Objects.requireNonNull(spool,"spool");return prepareCompressedPayload(destination,watermark,spool.eventCount(),spool::forEach,spool.checkpointPayloadBytes());
    }
    static PreparedCompressedPayload prepareCompressedPayload(Path destination,long watermark,int eventCount,EventSource source,long logicalBytes)throws IOException{
        Path absolute=checkpointDestination(destination,watermark,eventCount,source);long maxStored=compressedPayloadReservation(logicalBytes);
        Path payload=absolute.resolveSibling(absolute.getFileName()+".payload-"+UUID.randomUUID());boolean ready=false;
        try{writePayload(payload,watermark,eventCount,source,true,maxStored,logicalBytes);long bytes=Files.size(payload);
            if(bytes<=0||bytes>maxStored)throw new IOException("Prepared compressed checkpoint exceeds admission");
            var result=new PreparedCompressedPayload(absolute,payload,HEADER_BYTES+bytes+HASH_BYTES,physicalDigest(payload));ready=true;return result;
        }finally{if(!ready)Files.deleteIfExists(payload);}
    }
    private static Path checkpointDestination(Path destination,long lastSequence,int eventCount,EventSource source)throws IOException{
        Objects.requireNonNull(destination,"destination");Objects.requireNonNull(source,"source");
        if(lastSequence<0)throw new IOException("Checkpoint watermark must be non-negative");
        if(eventCount<0||eventCount>MAX_EVENTS)throw new IOException("Checkpoint event count exceeds limit");
        Path absolute=destination.toAbsolutePath().normalize();Path parent=absolute.getParent();
        if(parent==null)throw new IOException("Checkpoint destination has no parent directory");Files.createDirectories(parent);return absolute;
    }
    private static void writePayload(Path payload,long lastSequence,int eventCount,EventSource source,boolean compressed,long physicalLimit,long expectedLogical)throws IOException{
        java.util.zip.Deflater encoder=compressed?new java.util.zip.Deflater(3):null;
        long logicalLimit=compressed?MAX_COMPRESSED_LOGICAL_BYTES:MAX_CHECKPOINT_BYTES;if(expectedLogical>=0)logicalLimit=expectedLogical;
        try(OutputStream file=Files.newOutputStream(payload,StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE)){
            OutputStream physical=new BoundedOutputStream(file,physicalLimit);
            OutputStream encoded=compressed?new java.util.zip.DeflaterOutputStream(physical,encoder,64*1024):physical;
            // Count bytes before buffering so logical admission remains exact.
            BoundedOutputStream bounded=new BoundedOutputStream(new BufferedOutputStream(encoded,64*1024),logicalLimit);
            try(DataOutputStream output=new DataOutputStream(bounded)){
                output.writeLong(lastSequence);output.writeInt(eventCount);long[] previous={0};int[] written={0};
                source.forEach(event->{
                    try{validateEvent(Objects.requireNonNull(event,"event"));long sequence=sequenceOf(event);
                        if(sequence<=previous[0]||sequence>lastSequence)throw new IOException("Checkpoint event sequences must increase and not exceed watermark");previous[0]=sequence;
                    }catch(IllegalArgumentException|NullPointerException invalid){throw new IOException("Invalid checkpoint event",invalid);}
                    writeEvent(output,event);written[0]++;
                });
                if(written[0]!=eventCount)throw new IOException("Checkpoint event source count changed during serialization");
                if(expectedLogical>=0&&bounded.written!=expectedLogical)throw new IOException("Prepared checkpoint logical size differs from admitted source");
            }
        }finally{if(encoder!=null)encoder.end();}
    }
    private static byte[] physicalDigest(Path payload)throws IOException{
        MessageDigest md=newSha256();try(InputStream input=Files.newInputStream(payload);DigestInputStream digested=new DigestInputStream(input,md)){digested.transferTo(OutputStream.nullOutputStream());}return md.digest();
    }
    /** Same-directory atomic checkpoint publication: SHA binds exact physical payload. */
    private static void publishPayload(Path absolute,Path payloadTemporary,boolean compressed,byte[] expectedPayloadDigest)throws IOException{
        Path parent=absolute.getParent(),temporary=absolute.resolveSibling(absolute.getFileName()+".tmp-"+UUID.randomUUID());boolean published=false;
        try{
            long payloadLength=Files.size(payloadTemporary);if(payloadLength>MAX_CHECKPOINT_BYTES)throw new IOException("Checkpoint exceeds maximum encoded size");
            byte[] header=ByteBuffer.allocate(HEADER_BYTES).putInt(MAGIC).putInt(compressed?COMPRESSED_FORMAT_VERSION:FORMAT_VERSION).putInt((int)payloadLength).array();
            MessageDigest digest=newSha256();digest.update(header);MessageDigest payloadDigest=expectedPayloadDigest==null?null:newSha256();
            try(FileChannel output=FileChannel.open(temporary,StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE);FileChannel payload=FileChannel.open(payloadTemporary,StandardOpenOption.READ)){
                writeFully(output,ByteBuffer.wrap(header));ByteBuffer buffer=ByteBuffer.allocate(64*1024);long copied=0;
                while(copied<payloadLength){buffer.clear();buffer.limit((int)Math.min(buffer.capacity(),payloadLength-copied));int count=payload.read(buffer);if(count<0)throw new EOFException("Checkpoint payload shortened while publishing");if(count==0){Thread.onSpinWait();continue;}copied+=count;buffer.flip();digest.update(buffer.asReadOnlyBuffer());if(payloadDigest!=null)payloadDigest.update(buffer.asReadOnlyBuffer());writeFully(output,buffer);}
                if(payload.read(ByteBuffer.allocate(1))!=-1)throw new IOException("Checkpoint payload grew while publishing");
                if(payloadDigest!=null&&!MessageDigest.isEqual(expectedPayloadDigest,payloadDigest.digest()))throw new IOException("Prepared checkpoint payload hash changed before publication");
                writeFully(output,ByteBuffer.wrap(digest.digest()));output.force(true);
            }
            try{Files.move(temporary,absolute,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);}
            catch(AtomicMoveNotSupportedException unsupported){throw new IOException("Atomic checkpoint publication is not supported by this filesystem",unsupported);}
            published=true;forceDirectory(parent);
        }finally{if(!published)Files.deleteIfExists(temporary);}
    }

    private static MessageDigest newSha256() throws IOException {
        try {
            return MessageDigest.getInstance("SHA-256");
        } catch (NoSuchAlgorithmException impossible) {
            throw new IOException("SHA-256 is unavailable", impossible);
        }
    }

    /** Bounded logical snapshot; large v2 checkpoints use streaming readEach. */
    public static Snapshot read(Path checkpoint)throws IOException{
        List<JournalEvent> events=new ArrayList<>();long watermark=readEach(checkpoint,events::add,MAX_CHECKPOINT_BYTES);return new Snapshot(watermark,events);
    }

    @FunctionalInterface
    interface EventConsumer {
        void accept(JournalEvent event) throws IOException;
    }

    /**
     * Replays a checkpoint without retaining a second event list. The file is decoded once
     * for full structural and checksum validation, then decoded again into the consumer.
     * Both passes use the same open file descriptor and independently verify the digest.
     * A consumer failure aborts replay; PlacementJournal construction then fails closed.
     */
    static long readEach(Path checkpoint, EventConsumer consumer) throws IOException {
        return readEach(checkpoint,consumer,MAX_COMPRESSED_LOGICAL_BYTES);
    }
    private static long readEach(Path checkpoint,EventConsumer consumer,long compressedLogicalLimit)throws IOException{
        Objects.requireNonNull(checkpoint, "checkpoint");
        Objects.requireNonNull(consumer, "consumer");
        try (FileChannel channel = FileChannel.open(checkpoint, StandardOpenOption.READ)) {
            long initialSize = channel.size();
            long maximumFileSize = HEADER_BYTES + (long) MAX_CHECKPOINT_BYTES + HASH_BYTES;
            if (initialSize < HEADER_BYTES + HASH_BYTES || initialSize > maximumFileSize)
                throw new IOException("Checkpoint file size is outside the accepted range: " + initialSize);
            long watermark = scanCheckpoint(channel, initialSize, null, compressedLogicalLimit);
            if (channel.size() != initialSize)
                throw new IOException("Checkpoint changed between validation and replay");
            long replayedWatermark = scanCheckpoint(channel, initialSize, consumer, compressedLogicalLimit);
            if (replayedWatermark != watermark)
                throw new IOException("Checkpoint watermark changed between validation and replay");
            return watermark;
        }
    }

    private static long scanCheckpoint(FileChannel channel, long expectedSize,
                                        EventConsumer consumer,long compressedLogicalLimit) throws IOException {
        channel.position(0);
        InputStream file = Channels.newInputStream(channel);
        DataInputStream headerInput = new DataInputStream(file);
        int magic;
        int version;
        int payloadLength;
        try {
            magic = headerInput.readInt();
            version = headerInput.readInt();
            payloadLength = headerInput.readInt();
        } catch (EOFException truncated) {
            throw new IOException("Truncated checkpoint header", truncated);
        }
        if (magic != MAGIC) throw new IOException("Invalid checkpoint magic");
        if (version != FORMAT_VERSION && version != COMPRESSED_FORMAT_VERSION)
            throw new IOException("Unsupported checkpoint format version: " + version);
        if (payloadLength < 0 || payloadLength > MAX_CHECKPOINT_BYTES
                || expectedSize != HEADER_BYTES + (long) payloadLength + HASH_BYTES)
            throw new IOException("Invalid checkpoint payload length");

        byte[] header = ByteBuffer.allocate(HEADER_BYTES)
                .putInt(magic).putInt(version).putInt(payloadLength).array();
        MessageDigest digest = newSha256();
        digest.update(header);
        LimitedInputStream limited = new LimitedInputStream(file, payloadLength);
        DigestInputStream digested=new DigestInputStream(limited,digest);
        StrictInflater decoded=version==COMPRESSED_FORMAT_VERSION?new StrictInflater(digested,compressedLogicalLimit):null;
        // The payload limiter still sits below the buffer; read-ahead cannot consume
        // the trailing checksum. Avoid one inflater/native file call per primitive.
        DataInputStream payloadInput=new DataInputStream(new BufferedInputStream(decoded==null?digested:decoded,64*1024));
        long watermark;
        try {
            watermark = payloadInput.readLong();
            int count = payloadInput.readInt();
            if (watermark < 0 || count < 0 || count > MAX_EVENTS)
                throw new IOException("Invalid checkpoint watermark or event count");
            long previous = 0;
            for (int index = 0; index < count; index++) {
                JournalEvent event = readEvent(payloadInput);
                long sequence = sequenceOf(event);
                if (sequence <= previous || sequence > watermark)
                    throw new IOException("Checkpoint contains invalid event sequence ordering");
                previous = sequence;
                if (consumer != null) consumer.accept(event);
            }
            if(payloadInput.read()!=-1)throw new IOException("Trailing bytes in checkpoint logical payload");
            if(decoded!=null&&(!decoded.finishedExactly()||limited.remaining()!=0))throw new IOException("Truncated or trailing compressed checkpoint payload");
            if(limited.remaining()!=0)throw new IOException("Trailing bytes in checkpoint payload");
        } catch (EOFException truncated) {
            throw new IOException("Truncated checkpoint payload", truncated);
        } catch (IllegalArgumentException invalid) {
            throw new IOException("Invalid checkpoint logical state", invalid);
        } finally { if(decoded!=null)decoded.close(); }

        byte[] expectedHash = file.readNBytes(HASH_BYTES);
        if (expectedHash.length != HASH_BYTES)
            throw new EOFException("Checkpoint checksum is truncated");
        if (file.read() != -1 || channel.size() != expectedSize)
            throw new IOException("Checkpoint changed or has trailing bytes while reading");
        if (!MessageDigest.isEqual(expectedHash, digest.digest()))
            throw new IOException("Checkpoint SHA-256 integrity check failed");
        return watermark;
    }

    static void writeEvent(DataOutputStream output, JournalEvent event) throws IOException {
        if (event instanceof JournalEvent.PlacementCommitted placement) {
            output.writeByte(PLACEMENT);
            output.writeLong(placement.sequence());
            writePlacement(output, placement.record());
        } else if (event instanceof JournalEvent.AnchorCompleted anchor) {
            output.writeByte(ANCHOR_COMPLETE);
            output.writeLong(anchor.sequence());
            writeWorldKey(output, anchor.worldKey());
            output.writeInt(anchor.anchor().x());
            output.writeInt(anchor.anchor().z());
        } else if (event instanceof JournalEvent.AnchorStarted anchor) {
            output.writeByte(ANCHOR_STARTED);
            output.writeLong(anchor.sequence());
            writeWorldKey(output, anchor.worldKey());
            output.writeInt(anchor.anchor().x());
            output.writeInt(anchor.anchor().z());
        } else if (event instanceof JournalEvent.ChunkApplied applied) {
            output.writeByte(CHUNK_APPLIED);
            output.writeLong(applied.sequence());
            writeWorldKey(output, applied.worldKey());
            output.writeInt(applied.target().x());
            output.writeInt(applied.target().z());
            writeString(output, applied.digest());
        } else {
            throw new IOException("Unsupported journal event implementation: " + event.getClass().getName());
        }
    }

    static JournalEvent readEvent(DataInputStream input) throws IOException {
        int type = input.readUnsignedByte();
        long sequence = input.readLong();
        if (sequence <= 0) throw new IOException("Invalid checkpoint event sequence");
        return switch (type) {
            case PLACEMENT -> new JournalEvent.PlacementCommitted(sequence, readPlacement(input));
            case ANCHOR_COMPLETE -> new JournalEvent.AnchorCompleted(sequence, readWorldKey(input),
                    new ChunkPos(input.readInt(), input.readInt()));
            case ANCHOR_STARTED -> new JournalEvent.AnchorStarted(sequence, readWorldKey(input),
                    new ChunkPos(input.readInt(), input.readInt()));
            case CHUNK_APPLIED -> {
                String worldKey = readWorldKey(input);
                ChunkPos target = new ChunkPos(input.readInt(), input.readInt());
                String digest = readString(input);
                if (worldKey.isBlank() || !digest.matches("[0-9a-f]{64}"))
                    throw new IOException("Invalid applied-chunk identity in checkpoint");
                yield new JournalEvent.ChunkApplied(sequence, worldKey, target, digest);
            }
            default -> throw new IOException("Unknown checkpoint event type: " + type);
        };
    }

    private static void writePlacement(DataOutputStream output, PlacementRecord record) throws IOException {
        PlacementKey key = record.key();
        writeWorldKey(output, key.worldKey());
        output.writeLong(key.worldSeed());
        output.writeInt(key.anchor().x());
        output.writeInt(key.anchor().z());
        writeString(output, key.featureId());
        writeString(output, key.structureId());
        output.writeInt(key.originX());
        output.writeInt(key.originY());
        output.writeInt(key.originZ());
        output.writeInt(key.rotationQuarterTurns());
        output.writeLong(key.placementOrdinal());

        output.writeInt(record.writes().size());
        for (BlockWrite write : record.writes()) {
            output.writeInt(write.x());
            output.writeInt(write.y());
            output.writeInt(write.z());
            output.writeByte(write.layer());
            writeBytes(output, write.canonicalState(), MAX_STATE_BYTES);
        }
        output.writeInt(record.blockEntities().size());
        for (BlockEntityIntent entity : record.blockEntities()) {
            output.writeInt(entity.x());
            output.writeInt(entity.y());
            output.writeInt(entity.z());
            writeString(output, entity.type());
            writeBytes(output, entity.payload(), MAX_INTENT_BYTES);
        }
        output.writeInt(record.physics().size());
        for (PhysicsIntent physics : record.physics()) {
            output.writeInt(physics.x());
            output.writeInt(physics.y());
            output.writeInt(physics.z());
            output.writeBoolean(physics.applyPhysics());
        }
        output.writeInt(record.entitySpawns().size());
        for (EntitySpawnIntent entity : record.entitySpawns()) {
            output.writeLong(entity.stableUuid().getMostSignificantBits());
            output.writeLong(entity.stableUuid().getLeastSignificantBits());
            writeString(output, entity.type());
            output.writeDouble(entity.x());
            output.writeDouble(entity.y());
            output.writeDouble(entity.z());
            output.writeFloat(entity.yaw());
            output.writeFloat(entity.pitch());
            writeBytes(output, entity.payload(), MAX_INTENT_BYTES);
        }
    }

    private static PlacementRecord readPlacement(DataInputStream input) throws IOException {
        try {
        PlacementKey key = new PlacementKey(readWorldKey(input), input.readLong(),
                new ChunkPos(input.readInt(), input.readInt()), readString(input), readString(input),
                input.readInt(), input.readInt(), input.readInt(), input.readInt(), input.readLong());
        int writeCount = readCount(input, MAX_WRITES, "block writes");
        List<BlockWrite> writes = new ArrayList<>(writeCount);
        for (int index = 0; index < writeCount; index++) {
            int x = input.readInt();
            int y = input.readInt();
            int z = input.readInt();
            int layer = input.readUnsignedByte();
            writes.add(new BlockWrite(x, y, z, layer, readBytes(input, MAX_STATE_BYTES, false)));
        }
        int blockEntityCount = readCount(input, MAX_BLOCK_ENTITIES, "block entity intents");
        List<BlockEntityIntent> blockEntities = new ArrayList<>(blockEntityCount);
        for (int index = 0; index < blockEntityCount; index++) {
            int x = input.readInt();
            int y = input.readInt();
            int z = input.readInt();
            blockEntities.add(new BlockEntityIntent(x, y, z, readString(input),
                    readBytes(input, MAX_INTENT_BYTES, false)));
        }
        int physicsCount = readCount(input, MAX_PHYSICS, "physics intents");
        List<PhysicsIntent> physics = new ArrayList<>(physicsCount);
        for (int index = 0; index < physicsCount; index++)
            physics.add(new PhysicsIntent(input.readInt(), input.readInt(), input.readInt(), input.readBoolean()));
        int entityCount = readCount(input, MAX_ENTITY_SPAWNS, "entity spawn intents");
        List<EntitySpawnIntent> entities = new ArrayList<>(entityCount);
        for (int index = 0; index < entityCount; index++) {
            UUID uuid = new UUID(input.readLong(), input.readLong());
            String type = readString(input);
            double x = input.readDouble();
            double y = input.readDouble();
            double z = input.readDouble();
            float yaw = input.readFloat();
            float pitch = input.readFloat();
            entities.add(new EntitySpawnIntent(uuid, type, x, y, z, yaw, pitch,
                    readBytes(input, MAX_INTENT_BYTES, true)));
        }
        return new PlacementRecord(key, writes, blockEntities, physics, entities);
        } catch (IllegalArgumentException invalid) {
            throw new IOException("Invalid placement record in checkpoint", invalid);
        }
    }

    private static int readCount(DataInputStream input, int maximum, String label) throws IOException {
        int count = input.readInt();
        if (count < 0 || count > maximum) throw new IOException("Invalid " + label + " count: " + count);
        return count;
    }

    private static void writeWorldKey(DataOutputStream output, String value) throws IOException {
        validateWorldKey(value);
        writeString(output, value);
    }

    private static String readWorldKey(DataInputStream input) throws IOException {
        String value = readString(input);
        try {
            validateWorldKey(value);
        } catch (IllegalArgumentException invalid) {
            throw new IOException("Invalid checkpoint world key", invalid);
        }
        return value;
    }

    private static void validateWorldKey(String value) {
        if (value == null || value.isBlank()) throw new IllegalArgumentException("World key must be non-blank");
        if (value.getBytes(StandardCharsets.UTF_8).length > MAX_WORLD_KEY_BYTES)
            throw new IllegalArgumentException("World key exceeds " + MAX_WORLD_KEY_BYTES + " UTF-8 bytes");
    }

    private static void writeString(DataOutputStream output, String value) throws IOException {
        byte[] encoded = Objects.requireNonNull(value, "value").getBytes(StandardCharsets.UTF_8);
        if (encoded.length > MAX_STRING_BYTES) throw new IOException("Checkpoint string exceeds size limit");
        output.writeInt(encoded.length);
        output.write(encoded);
    }

    private static String readString(DataInputStream input) throws IOException {
        byte[] encoded = readBytes(input, MAX_STRING_BYTES, true);
        try {
            return StandardCharsets.UTF_8.newDecoder()
                    .onMalformedInput(CodingErrorAction.REPORT)
                    .onUnmappableCharacter(CodingErrorAction.REPORT)
                    .decode(ByteBuffer.wrap(encoded)).toString();
        } catch (CharacterCodingException malformed) {
            throw new IOException("Invalid UTF-8 string in checkpoint", malformed);
        }
    }

    private static void writeBytes(DataOutputStream output, byte[] value, int maximum) throws IOException {
        if (value.length > maximum) throw new IOException("Checkpoint byte array exceeds size limit");
        output.writeInt(value.length);
        output.write(value);
    }

    private static byte[] readBytes(DataInputStream input, int maximum, boolean allowEmpty) throws IOException {
        int length = input.readInt();
        if (length < (allowEmpty ? 0 : 1) || length > maximum)
            throw new IOException("Invalid checkpoint byte array length: " + length);
        byte[] result = input.readNBytes(length);
        if (result.length != length) throw new EOFException("Truncated checkpoint byte array");
        return result;
    }

    private static void validateEvent(JournalEvent event) {
        if (event instanceof JournalEvent.PlacementCommitted placement) {
            Objects.requireNonNull(placement.record(), "placement record");
            validateWorldKey(placement.record().key().worldKey());
        } else if (event instanceof JournalEvent.AnchorCompleted anchor) {
            validateWorldKey(anchor.worldKey());
            Objects.requireNonNull(anchor.anchor(), "completed anchor");
        } else if (event instanceof JournalEvent.AnchorStarted anchor) {
            validateWorldKey(anchor.worldKey());
            Objects.requireNonNull(anchor.anchor(), "started anchor");
        } else if (event instanceof JournalEvent.ChunkApplied applied) {
            validateWorldKey(applied.worldKey());
            if (applied.digest() == null || !applied.digest().matches("[0-9a-f]{64}"))
                throw new IllegalArgumentException("Invalid checkpoint applied-chunk identity");
            Objects.requireNonNull(applied.target(), "applied target");
        } else {
            throw new IllegalArgumentException("Unknown journal event implementation");
        }
    }

    private static long sequenceOf(JournalEvent event) {
        if (event instanceof JournalEvent.PlacementCommitted placement) return placement.sequence();
        if (event instanceof JournalEvent.AnchorCompleted anchor) return anchor.sequence();
        if (event instanceof JournalEvent.AnchorStarted anchor) return anchor.sequence();
        if (event instanceof JournalEvent.ChunkApplied applied) return applied.sequence();
        throw new IllegalArgumentException("Unknown journal event implementation");
    }

    private static byte[] sha256(byte[] header, byte[] payload) throws IOException {
        MessageDigest digest = newSha256();
        digest.update(header);
        return digest.digest(payload);
    }

    private static void writeFully(FileChannel channel, ByteBuffer buffer) throws IOException {
        while (buffer.hasRemaining()) channel.write(buffer);
    }

    private static void forceDirectory(Path directory) throws IOException {
        try (FileChannel channel = FileChannel.open(directory, StandardOpenOption.READ)) {
            channel.force(true);
        }
    }

    /** Bounded logical decompression, no dictionary or concatenation. */
    private static final class StrictInflater extends java.util.zip.InflaterInputStream {
        private final long maximum;private long produced;
        StrictInflater(InputStream source,long maximum){super(source,new java.util.zip.Inflater(),64*1024);this.maximum=maximum;}
        @Override public int read(byte[] b,int off,int len)throws IOException{int n=super.read(b,off,len);if(n>0){if(n>maximum-produced)throw new IOException("Checkpoint logical expansion exceeds limit");produced+=n;}return n;}
        boolean finishedExactly(){return inf.finished()&&inf.getRemaining()==0&&!inf.needsDictionary();}
        @Override public void close(){inf.end();}
    }

    private static final class LimitedInputStream extends InputStream {
        private final InputStream delegate;
        private long remaining;

        private LimitedInputStream(InputStream delegate, long length) {
            this.delegate = delegate;
            this.remaining = length;
        }

        @Override public int read() throws IOException {
            if (remaining == 0) return -1;
            int value = delegate.read();
            if (value < 0) throw new EOFException("Checkpoint payload ended before declared length");
            remaining--;
            return value;
        }

        @Override public int read(byte[] bytes, int offset, int length) throws IOException {
            Objects.checkFromIndexSize(offset, length, bytes.length);
            if (length == 0) return 0;
            if (remaining == 0) return -1;
            int requested = (int) Math.min(length, remaining);
            int count = delegate.read(bytes, offset, requested);
            if (count < 0) throw new EOFException("Checkpoint payload ended before declared length");
            if (count == 0) return 0;
            remaining -= count;
            return count;
        }

        @Override public void close() {
            // The enclosing checkpoint reader owns the underlying file stream.
        }

        private long remaining() {
            return remaining;
        }
    }

    private static final class BoundedOutputStream extends OutputStream {
        private final OutputStream delegate;
        private final long maximum;
        private long written;

        private BoundedOutputStream(OutputStream delegate, long maximum) {
            this.delegate = delegate;
            this.maximum = maximum;
        }

        @Override public void write(int value) throws IOException {
            reserve(1);
            delegate.write(value);
        }

        @Override public void write(byte[] bytes, int offset, int length) throws IOException {
            Objects.checkFromIndexSize(offset, length, bytes.length);
            reserve(length);
            delegate.write(bytes, offset, length);
        }

        @Override public void flush() throws IOException { delegate.flush(); }
        @Override public void close() throws IOException { delegate.close(); }

        private void reserve(int amount) throws IOException {
            if (amount > maximum - written) throw new IOException("Checkpoint exceeds maximum encoded size");
            written += amount;
        }
    }
}
