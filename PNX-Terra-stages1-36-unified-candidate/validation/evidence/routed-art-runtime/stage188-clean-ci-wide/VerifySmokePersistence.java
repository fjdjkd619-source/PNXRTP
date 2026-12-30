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

import io.netty.buffer.Unpooled;
import org.powernukkitx.block.BlockAir;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.level.format.ChunkSection;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;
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
    private long allPhysicalDifferences;

    private VerifySmokePersistence(String world, int x, int z, int reach) {
        this.world = world;
        this.reach = reach;
        // A named fixed profile, not a way to silently reduce or choose an easier target set.
        boolean ordinary80=Boolean.getBoolean("pnx.verify.twoOrdinaryVd2Views");
        boolean ordinary256=Boolean.getBoolean("pnx.verify.twoOrdinaryFullReachVd2Views");
        if (ordinary80 && ordinary256)throw new IllegalArgumentException("select exactly one ordinary fixture profile");
        if (Boolean.getBoolean("pnx.verify.spawnWarmupRadius2")) {
            if(ordinary80||ordinary256||reach!=256||x!=0||z!=0)throw new IllegalArgumentException("exact warmup fixture mismatch");
            for(int xx=-2;xx<=2;xx++)for(int zz=-2;zz<=2;zz++)targets.put(new ChunkPos(xx,zz),new ArrayList<>());
        } else if (ordinary80 || ordinary256) {
            if (x != 0 || z != 0 || reach != (ordinary256?256:80)) throw new IllegalArgumentException("ordinary fixture mismatch");
            // Native vd=2 accepts the entire 5x5 inner square; x centers 0,1 give a 6x5 union.
            for (int xx = -2; xx <= 3; xx++) for (int zz = -2; zz <= 2; zz++)
                targets.put(new ChunkPos(xx, zz), new ArrayList<>());
        } else for (var pos : List.of(new ChunkPos(x, z), new ChunkPos(x - 1, z), new ChunkPos(x + 1, z),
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
        if (Boolean.getBoolean("pnx.verify.physicalBlocks")) Registries.BLOCK.init();
        var original = check.verifyDB(Path.of(args[5]));
        if (args.length == 7) {
            var resumed = check.verifyDB(Path.of(args[6]));
            for (var entry : original.entrySet()) {
                var pos = entry.getKey();
                check.require(entry.getValue().equals(resumed.get(pos)), "terrain changed after restart " + pos
                        + ": " + entry.getValue() + " -> " + resumed.get(pos));
            }
            System.out.printf("PASS %d/%d matching before/after LevelDB terrain fingerprints%n", check.targets.size(), check.targets.size());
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
        if(Boolean.getBoolean("pnx.verify.spawnWarmupRadius2"))require(applied.keySet().equals(targets.keySet()),"unexpected ACK set");
        allPhysicalDifferences=0;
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
        require(allPhysicalDifferences==0,"all-target strict physical WAL winner mismatch: "+allPhysicalDifferences);
        System.out.printf("PASS %d/%d complete LevelDB targets and matching WAL projection acknowledgements%n", targets.size(), targets.size());
        return hashes;
    }

    /** Diagnostic only: a previously published raw COMPLETE may predate its missing ACK.
     * This never changes the WAL or counts a missing acknowledgement as acceptance. */
    static void inspectUnacknowledgedTarget(Path wal,String world,int x,int z,int reach,
                                            ChunkPos missing,Path db)throws IOException {
        var check=new VerifySmokePersistence(world,x,z,reach);
        check.scan(wal);
        check.require(check.targets.containsKey(missing)&&!check.applied.containsKey(missing),"not an unacknowledged target");
        for(var pos:check.targets.keySet())if(!pos.equals(missing))check.require(check.applied.containsKey(pos),"other missing target "+pos);
        check.require(check.done.containsAll(CrossChunkDependencyScheduler.expectedAnchors(missing,reach,reach)),"incomplete dependencies");
        check.require(Boolean.getBoolean("pnx.verify.physicalBlocks"),"physical diagnostic required");
        Registries.BLOCK.init();
        Path temp=Files.createTempDirectory("pnx-unacknowledged-diagnostic-");
        try {
            try(var entries=Files.list(db)){for(Path file:entries.toList()){
                check.require(Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS),"unexpected DB entry "+file);
                Files.copy(file,temp.resolve(file.getFileName()));
            }}
            try(DB copy=new Iq80DBFactory().open(temp.toFile(),new Options().createIfMissing(false).compressionType(CompressionType.ZLIB_RAW).paranoidChecks(true))){
                String digest=PlacementDigest.compute(check.targets.get(missing),missing);
                System.out.printf("UNACKNOWLEDGED_TARGET_DIAGNOSTIC %s expectedProjection=%s; no durability acceptance%n",missing,digest);
                check.verifyTarget(copy,missing,digest);
                System.out.println("UNACKNOWLEDGED_PHYSICAL_MATCH_ONLY; ACK IS STILL REQUIRED");
            }
        }finally{
            try(var files=Files.walk(temp)){for(Path f:files.sorted(Comparator.reverseOrder()).toList())Files.delete(f);}
        }
    }

    private String verifyTarget(DB copy, ChunkPos pos) throws IOException {
        return verifyTarget(copy,pos,applied.get(pos));
    }

    private String verifyTarget(DB copy, ChunkPos pos,String expectedProjection) throws IOException {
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
                        require(expectedProjection.equals(extra.getString(key)), "LevelDB/WAL projection mismatch " + pos);
                    }
                }
            } else {
                updateField(hash, value);
            }
        }
        int sections = 0;
        var physical = Boolean.getBoolean("pnx.verify.physicalBlocks") ? new HashMap<Integer,ChunkSection>() : null;
        for (int y = -4; y <= 19; y++) {
            byte[] value = copy.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(x, z, y), reads);
            if (value == null) continue;
            require(value.length > 0, "empty subchunk " + pos);
            if (physical != null) physical.put(y, decodePhysicalSection(value, y));
            hash.update((byte)y);
            updateField(hash, value);
            sections++;
        }
        require(sections > 0, "no subchunks " + pos);
        if (physical != null) comparePhysicalCells(pos, physical);
        String fingerprint = hex(hash);
        System.out.printf("LevelDB %s sections=%d terrain=%s%n", pos, sections, fingerprint);
        return fingerprint;
    }

    static void validateStoredPalettes(io.netty.buffer.ByteBuf raw,int layers) throws IOException {
        // The native runtime is deliberately tolerant: it catches an IOException during palette load
        // and substitutes index zero for an out-of-range slot. Neither is acceptable as a test oracle.
        for(int layer=0;layer<layers;layer++){
            int header=raw.readUnsignedByte(), bits=header>>>1;
            if((header&1)!=0 || !Set.of(0,1,2,3,4,5,6,8,16).contains(bits))throw new IOException("invalid persistent palette header "+header);
            var format=org.powernukkitx.level.format.bitarray.BitArrayVersion.get(bits,true);
            int count=1;
            if(bits!=0){
                int[] words=new int[format.getWordsForSize(4096)];
                for(int i=0;i<words.length;i++)words[i]=raw.readIntLE();
                count=raw.readIntLE();
                if(count<1||count>format.maxEntryValue+1||count>65_536)throw new IOException("invalid palette cardinality "+count);
                var indexes=format.createArray(4096,words);
                for(int i=0;i<4096;i++)if(indexes.get(i)>=count)throw new IOException("out-of-range palette slot at local index "+i);
            }
            try(var nbt=NbtUtils.createReaderLE(new io.netty.buffer.ByteBufInputStream(raw))){
                for(int i=0;i<count;i++){
                    Object x=nbt.readTag();if(!(x instanceof NbtMap m)||m.getString("name").isEmpty()||!m.containsKey("states"))
                        throw new IOException("missing canonical block palette NBT "+i);
                }
            }
        }
        if(raw.isReadable())throw new IOException("trailing bytes in persistent palettes");
    }

    /** Strictly limited to the actual emitted Bedrock v9 section layout of this pinned fresh-world fixture. */
    static ChunkSection decodePhysicalSection(byte[] value, int y) throws IOException {
        var buffer = Unpooled.wrappedBuffer(value);
        try {
            int version=buffer.readUnsignedByte(), layers=buffer.readUnsignedByte(), storedY=buffer.readByte();
            if(version!=9 || storedY!=y || layers<1 || layers>2) throw new IOException("unexpected subchunk header at "+y);
            validateStoredPalettes(buffer.duplicate(),layers);
            var section=new ChunkSection((byte)y);
            for (int layer=0;layer<layers;layer++) {
                section.blockLayer()[layer].readFromStoragePersistent(buffer, hash -> {
                    BlockState result=Registries.BLOCKSTATE.get(hash);
                    if (result==null || result.getIdentifier().equals("minecraft:unknown"))
                        throw new IllegalStateException("unknown persisted palette block state "+hash);
                    return result;
                });
            }
            if(buffer.isReadable()) throw new IOException("trailing bytes in subchunk "+y);
            return section;
        } catch (RuntimeException e) { throw new IOException("cannot decode subchunk "+y,e); }
        finally { buffer.release(); }
    }

    private void comparePhysicalCells(ChunkPos pos, Map<Integer,ChunkSection> physical) throws IOException {
        var winners=PlacementProjection.resolve(targets.get(pos),pos);
        require(!winners.isEmpty(),"no projected cells for physical comparison "+pos);
        int[] counts=new int[2]; var failures=new ArrayList<String>();int differences=0;
        var codes=new IdentityHashMap<BlockState,byte[]>();
        boolean verbose=Boolean.getBoolean("pnx.verify.verbosePhysicalFailures");
        Map<String,PlacementRecord> byId=new HashMap<>();
        List<PhysicsIntent> physics=verbose?PlacementProjection.resolvePhysics(targets.get(pos),pos):List.of();
        if(verbose)for(var record:targets.get(pos))byId.put(record.key().stableId(),record);
        for(var e:winners.entrySet()) {
            var c=e.getKey();
            require(c.y()>=-64 && c.y()<=319, "write out of checked native height "+c);
            ChunkSection section=physical.get(Math.floorDiv(c.y(),16));
            BlockState actual=section==null?BlockAir.STATE:section.getBlockState(c.x()&15,c.y()&15,c.z()&15,c.layer());
            byte[] canonical=codes.get(actual);
            if(canonical==null){canonical=PnxBlockStateCodec.encode(actual);codes.put(actual,canonical);}
            byte[] expected=e.getValue().write().canonicalState();counts[c.layer()]++;
            if(!Arrays.equals(canonical,expected)){
                differences++;
                if(failures.size()<5)failures.add(c+" expected="+PnxBlockStateCodec.decode(expected)+" stored="+actual);
                if(verbose && differences<=2048){
                    var record=byId.get(e.getValue().placementId());
                    long adjacent=physics.stream().filter(PhysicsIntent::applyPhysics).filter(i->Math.abs(i.x()-c.x())+Math.abs(i.y()-c.y())+Math.abs(i.z()-c.z())<=1).count();
                    long column=physics.stream().filter(PhysicsIntent::applyPhysics).filter(i->i.x()==c.x()&&i.z()==c.z()).count();
                    System.out.printf("PHYSICAL_MISMATCH x=%d y=%d z=%d layer=%d expected=%s actual=%s root=%s feature=%s key=%s adjacentPhysics=%d columnPhysics=%d%n",
                        c.x(),c.y(),c.z(),c.layer(),PnxBlockStateCodec.decode(expected).getIdentifier(),actual.getIdentifier(),
                        record.key().structureId(),record.key().featureId(),e.getValue().placementId(),adjacent,column);
                }
            }
        }
        System.out.printf("Physical WAL/LevelDB %s cells=%d layer0=%d layer1=%d differences=%d%n",pos,winners.size(),counts[0],counts[1],differences);
        if(Boolean.getBoolean("pnx.verify.collectAllPhysicalDifferences"))allPhysicalDifferences+=differences;else require(differences==0,"physical WAL winner mismatch "+pos+" differences="+differences+" examples="+failures);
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
