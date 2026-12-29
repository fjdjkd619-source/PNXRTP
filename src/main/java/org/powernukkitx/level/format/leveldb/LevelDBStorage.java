package org.powernukkitx.level.format.leveldb;

import org.powernukkitx.Player;
import org.powernukkitx.entity.Entity;
import org.powernukkitx.level.format.BiomeState;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.GenerationPublicationHold;
import org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.LevelChunkMetaData;
import org.powernukkitx.level.format.LevelProvider;
import org.powernukkitx.level.DimensionData;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.level.portal.PortalManager;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.level.village.Village;
import org.powernukkitx.level.village.VillageDwellers;
import org.powernukkitx.level.village.VillageInfo;
import org.powernukkitx.level.village.VillagePlayers;
import org.powernukkitx.level.village.VillagePois;
import org.powernukkitx.level.village.VillageRaid;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.utils.DynamicProperties;

import org.cloudburstmc.nbt.NbtMap;
import org.cloudburstmc.nbt.NbtUtils;
import org.iq80.leveldb.CompressionType;
import org.iq80.leveldb.DB;
import org.iq80.leveldb.DBIterator;
import org.iq80.leveldb.Options;
import org.iq80.leveldb.ReadOptions;
import org.iq80.leveldb.WriteBatch;
import org.iq80.leveldb.WriteOptions;

import com.google.common.base.Preconditions;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.lang.management.ManagementFactory;
import java.nio.file.Path;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.regex.Pattern;

public final class LevelDBStorage {
    private static final List<String> VILLAGE_COMPONENTS = List.of("DWELLERS", "INFO", "POI", "PLAYERS");
    private static final byte[] THE_END_KEY = "TheEnd".getBytes(StandardCharsets.UTF_8);
    private static final byte[] PORTALS_KEY = "portals".getBytes(StandardCharsets.UTF_8);
    private static final byte[] BIOME_DATA_KEY = LevelDBKeyUtil.getGlobalKey("BiomeData");
    private static final byte[] WORLD_CLOCKS_KEY = LevelDBKeyUtil.getGlobalKey("WorldClocks");
    private static final byte[] DYNAMIC_PROPERTIES_KEY = LevelDBKeyUtil.getGlobalKey("DynamicProperties");
    private static final byte[] PNX_EXTRA_DATA_KEY = LevelDBKeyUtil.PNX_EXTRA_DATA.getGlobalKey();
    private static final String TICKING_AREA_KEY_PREFIX = "tickingarea_";
    private static final byte[] TICKING_AREA_PREFIX = TICKING_AREA_KEY_PREFIX.getBytes(StandardCharsets.UTF_8);
    private static final String ACTOR_STORAGE_KEY_PLACEHOLDER = "PNXSKKEY";
    private static final byte[] ACTOR_STORAGE_KEY_TAG_MARKER = {
            8, 10, 0,
            'S', 't', 'o', 'r', 'a', 'g', 'e', 'K', 'e', 'y',
            8, 0,
            'P', 'N', 'X', 'S', 'K', 'K', 'E', 'Y'
    };
    private final DB db;
    private final String path;
    private final WorldMetadata worldMetadata;
    private final DynamicProperties dynamicProperties;
    private final LevelChunkMetaDataDictionary levelChunkMetaDataDictionary;
    private final LevelDBLimboEntities limboEntities;
    private final Set<Long> pendingActorDeletions = new HashSet<>();
    private List<LevelDBWorldClocksCodec.WorldClock> worldClocks;
    private CompoundTag worldDynamicProperties;
    private boolean worldDynamicPropertiesDirty;
    private PortalManager portalManager;
    private int refCount;

    public DB getDb() {
        return this.db;
    }

    WorldMetadata getWorldMetadata() {
        return this.worldMetadata;
    }

    /**
     * Returns the dynamic properties backed by this world storage.
     *
     * @return dynamic properties
     */
    public DynamicProperties getDynamicProperties() {
        return this.dynamicProperties;
    }

    /**
     * Returns the portal manager backed by this world storage.
     *
     * @return portal manager
     */
    public synchronized PortalManager getPortalManager() {
        if (portalManager == null) {
            portalManager = new PortalManager(this);
        }
        return portalManager;
    }

    public LevelDBStorage(int refCount, String path) throws IOException {
        this(refCount, path, createDefaultOptions());
    }

    private static Options createDefaultOptions() {
        long totalMemory = getTotalPhysicalMemory();

        long cacheSize;
        int writeBufferSize;

        if (totalMemory <= 230L * 1024L * 1024L) {
            cacheSize = 20L * 1024L * 1024L;
            writeBufferSize = 1 * 1024 * 1024;
        } else if (totalMemory <= 2L * 1024L * 1024L * 1024L) {
            cacheSize = 40L * 1024L * 1024L;
            writeBufferSize = 4 * 1024 * 1024;
        } else {
            cacheSize = 80L * 1024L * 1024L;
            writeBufferSize = 4 * 1024 * 1024;
        }

        return new Options()
                .createIfMissing(true)
                .writeBufferSize(writeBufferSize)
                .compressionType(CompressionType.ZLIB_RAW)
                .blockSize(160 * 1024)
                .cacheSize(cacheSize);
    }

    private static long getTotalPhysicalMemory() {
        var operatingSystem = ManagementFactory.getOperatingSystemMXBean();

        if (operatingSystem instanceof com.sun.management.OperatingSystemMXBean systemBean) {
            return systemBean.getTotalMemorySize();
        }

        return Runtime.getRuntime().maxMemory();
    }

    public LevelDBStorage(int refCount, String pathFolder, Options options) throws IOException {
        this.refCount = refCount;
        this.path = pathFolder;
        Path path = Path.of(pathFolder);
        File folder = path.toFile();
        if (!folder.exists()) {
            folder.mkdirs();
        }
        if (!folder.isDirectory()) throw new IllegalArgumentException("The path must be a folder");

        File dbFolder = path.resolve("db").toFile();
        if (!dbFolder.exists()) dbFolder.mkdirs();
        db = LevelDBBackendFactory.open(dbFolder, options);
        this.worldMetadata = new WorldMetadata(pathFolder, this);
        levelChunkMetaDataDictionary = new LevelChunkMetaDataDictionary(db);
        limboEntities = new LevelDBLimboEntities(this);
        dynamicProperties = new DynamicProperties(this::getWorldDynamicProperties, this::setWorldDynamicProperties);
    }

    public synchronized void incrementRefCount() {
        this.refCount++;
    }

    public IChunk readChunk(int x, int z, LevelProvider levelProvider) throws IOException {
        Chunk.Builder builder = Chunk.builder()
                .chunkX(x)
                .chunkZ(z)
                .levelProvider(levelProvider);
        if (!LevelDBChunkSerializer.INSTANCE.deserialize(this.db, builder)) {
            return null;
        }

        DimensionData dimensionData = levelProvider.getDimensionData();
        builder.levelChunkMetaData(readChunkMetaData(x, z, dimensionData));

        Chunk chunk = builder.build();
        LevelDBChunkSerializer.INSTANCE.deserializeBlockTicks(this.db, chunk);
        Preconditions.checkState(
                chunk.compareAndSetGenerationState(
                        ChunkGenerationState.NEEDS_GENERATION,
                        chunk.hasPersistentGenerationPublicationHold()
                                ? ChunkGenerationState.COMPLETE : ChunkGenerationState.NEEDS_CFRD),
                "Loaded chunk (%s, %s) has an unexpected runtime generation state",
                x,
                z
        );
        return chunk;
    }

    private LevelChunkMetaData readChunkMetaData(int x, int z, DimensionData dimensionData) {
        byte[] key = LevelDBKeyUtil.LEVEL_CHUNK_METADATA.getKey(x, z, dimensionData);
        byte[] value = this.db.get(key);

        if (value == null) {
            return LevelChunkMetaData.uninitialized();
        }

        if (value.length != Long.BYTES) {
            return LevelChunkMetaData.invalid();
        }

        long hash = LevelChunkMetaDataDictionary.hashFromLittleEndian(value);
        NbtMap metadata = levelChunkMetaDataDictionary.get(hash);

        if (metadata == null) {
            return LevelChunkMetaData.unresolved(hash);
        }

        return LevelChunkMetaData.resolved(hash, metadata);
    }

    void loadLimboEntities(DimensionData dimensionData) {
        this.limboEntities.loadDimension(dimensionData);
    }

    void saveLimboEntities(DimensionData dimensionData) {
        this.limboEntities.saveDimension(dimensionData);
    }

    void deferActorToLimbo(IChunk sourceChunk, CompoundTag actorTag, int targetChunkX, int targetChunkZ) {
        this.limboEntities.deferActor(sourceChunk, actorTag, targetChunkX, targetChunkZ);
    }

    /** Read-only inspection; never materializes or consumes limbo actors. */
    public boolean hasPendingLimboActors(DimensionData dimensionData,int x,int z){
        if(!LevelDBLimboEntities.supportsDimension(dimensionData))
            throw new IllegalArgumentException("Unsupported limbo dimension");
        return this.limboEntities.hasPendingChunk(dimensionData,x,z);
    }

    void consumeLimboEntities(IChunk chunk) {
        this.limboEntities.consumeChunk(chunk);
    }

    void initializeGeneratedLimboEntities(DimensionData dimensionData) {
        this.limboEntities.initializeGeneratedDimension(dimensionData);
    }

    /**
     * Creates a write batch for this LevelDB instance.
     *
     * @return write batch
     */
    public WriteBatch createBatch() {
        return this.db.createWriteBatch();
    }

    public void writeChunk(IChunk chunk) throws IOException {
        writeChunk(chunk, false);
    }

    /**
     * Persists a complete chunk and synchronously flushes the LevelDB write.
     *
     * <p>Generation journals must acknowledge a chunk only after this method returns.
     * The ordinary autosave path intentionally retains its asynchronous write policy.</p>
     *
     * @param chunk complete chunk to persist
     * @throws IOException if serialization or the durable LevelDB write fails
     */
    public void writeChunkDurable(IChunk chunk) throws IOException {
        writeChunk(chunk, true);
    }

    private synchronized void writeChunk(IChunk chunk, boolean synchronous) throws IOException {
        // A storage-COMPLETE but not yet published generation chunk belongs to
        // its explicit durability owner, not to ordinary autosave. Automatic
        // writes must not advance a private group through a partial checkpoint.
        if (chunk instanceof Chunk concrete) {
            if (!synchronous && concrete.isGenerationPublicationPending()) return;
            if (concrete.hasPersistentGenerationPublicationHold())
                throw new IOException("Persistently held generation owner requires an atomic group checkpoint");
        }
        if (chunk.getGenerationState() != ChunkGenerationState.COMPLETE) {
            if (synchronous) {
                throw new IOException("Cannot durably persist chunk " + chunk.getX() + "," + chunk.getZ()
                        + " before generation completes: " + chunk.getGenerationState());
            }
            return;
        }

        LevelChunkMetaData persistedMetaData = null;
        BiomeState biomeState = chunk.getBiomeState();
        long biomeStateVersion = biomeState.hasStorageChanges() ? biomeState.getStorageChangeVersion() : -1;

        var scheduled = chunk.getBlockUpdateScheduler();
        long scheduledTickVersion = scheduled.hasStorageChanges() ? scheduled.getStorageChangeVersion() : -1;

        var random = chunk.getRandomBlockUpdateScheduler();
        long randomTickVersion = random.hasStorageChanges() ? random.getStorageChangeVersion() : -1;

        try (WriteBatch writeBatch = createBatch()) {
            if (synchronous) LevelDBChunkSerializer.INSTANCE.serializeGenerationCheckpoint(writeBatch, chunk);
            else LevelDBChunkSerializer.INSTANCE.serialize(writeBatch, chunk);
            Set<Long> stagedActorDeletions = writePendingActorDeletions(writeBatch);
            writeChunkActorData(writeBatch, chunk, synchronous);
            persistedMetaData = prepareChunkMetaData(writeBatch, chunk);
            writeLevelChunkMetaDataDictionary(writeBatch);
            writeBatch(writeBatch, synchronous);
            confirmActorDeletions(stagedActorDeletions);
        } catch (IOException | RuntimeException | Error failure) {
            levelChunkMetaDataDictionary.markDirty();
            chunk.setChanged(true);
            throw failure;
        }

        if (biomeStateVersion >= 0) {
            biomeState.markStorageSaved(biomeStateVersion);
        }
        if (scheduledTickVersion >= 0) {
            scheduled.markStorageSaved(scheduledTickVersion);
        }
        if (randomTickVersion >= 0) {
            random.markStorageSaved(randomTickVersion);
        }
        if (persistedMetaData != null) {
            chunk.setLevelChunkMetaData(persistedMetaData);
        }
    }

    /** Maximum simultaneous private participants in the initial group
     * checkpoint prototype. More than this needs an explicit bounded planner. */
    private static final int GENERATION_GROUP_LIMIT = 8;

    /**
     * Synchronously commits the exact, already retained private generation
     * participants in one native LevelDB batch. This is a storage primitive,
     * not a scheduler, effect-settlement oracle or publication permission.
     * The owner must execute this on its stable Level context, with no
     * concurrent generation/player effects in participants. It deliberately
     * refuses pending global actor deletions: they need an independently
     * certified owner-scoped deletion contract before group recovery may run.
     */
    public synchronized void writePrivateGenerationGroupDurable(List<? extends IChunk> participants) throws IOException {
        writePrivateGenerationGroupDurable(participants,null,null,Map.of());
    }

    /**
     * Commit already verified native group effects and release the serialized
     * hold in the SAME sync batch. The runtime fence is deliberately not
     * released; the owning generation protocol must confirm publication
     * independently after the verified durable outcome.
     */
    public synchronized void writePrivateGenerationGroupDurableAndReleaseHold(
            List<? extends IChunk> participants, GenerationPublicationHold hold) throws IOException {
        writePrivateGenerationGroupDurable(participants,java.util.Objects.requireNonNull(hold,"hold"),null,Map.of());
    }

    /** First native envelope sync only: exact effect owners plus every exterior
     * member, all quarantined under one V2 hold. No legacy group dispatch or
     * release authority is granted. Each member must still own its actual warm pin. */
    public synchronized void writePrivateGenerationEnvelopeDurable(List<? extends IChunk> participants,
            GenerationPublicationHold envelope,Map<Chunk,Object> warmPins)throws IOException{
        if(!envelope.isNativeEnvelope())throw new IllegalArgumentException("Native envelope hold required");
        writePrivateGenerationGroupDurable(participants,null,envelope,Map.copyOf(warmPins));
    }

    private static void verifyEnvelopePins(List<? extends IChunk> group,GenerationPublicationHold envelope,Map<Chunk,Object> warmPins)throws IOException{
        if(envelope==null)return;
        if(!warmPins.keySet().equals(Set.copyOf(group)))throw new IOException("Incomplete native envelope pin set");
        for(var item:group)if(!(item instanceof Chunk c)||!c.matchesWarmGenerationCheckpoint(warmPins.get(c),envelope)
                ||!c.getLevel().getServer().isPrimaryThread()||c.getLevel().getServer().isLevelThreadMode())
            throw new IOException("Native envelope warm pin changed");
    }
    private void writePrivateGenerationGroupDurable(List<? extends IChunk> participants,
            GenerationPublicationHold release,GenerationPublicationHold envelope,Map<Chunk,Object> warmPins) throws IOException {
        List<? extends IChunk> group = List.copyOf(participants);
        if (group.size() < 2 || group.size() > (envelope==null?GENERATION_GROUP_LIMIT:GenerationPublicationHold.MAX_ENVELOPE)) {
            throw new IllegalArgumentException("Invalid bounded private generation group");
        }
        IChunk first = group.getFirst();
        if (!(first.getProvider() instanceof LevelDBProvider provider) || provider.getStorage() != this) {
            throw new IOException("Foreign generation group storage");
        }
        Level level = first.getLevel();
        Set<Long> chunkKeys = new HashSet<>();
        Set<Long> actorKeys = new HashSet<>();
        // Complete admission before any dirty flags or serialization.
        for (IChunk chunk : group) {
            validatePrivateGenerationParticipant(chunk, provider, level);
            if (!chunkKeys.add(Level.chunkHash(chunk.getX(), chunk.getZ()))) {
                throw new IOException("Duplicate generation group participant");
            }
            for (Entity entity : chunk.getEntities().values()) {
                if (entity instanceof Player) throw new IOException("Player in a private generation group");
                if (entity.closed || !entity.canBeSavedWithChunk()) continue;
                if (entity.chunk != chunk || !actorKeys.add(LevelDBActorStorage.getActorStorageKey(entity.uniqueIdLong()))) {
                    throw new IOException("Ambiguous native actor owner in generation group");
                }
            }
        }
        // If any participant has an on-disk hold, every exact member must agree
        // on the same canonical membership. Subset commits cannot advance or
        // release a hold-bound group even if every subset member is private.
        GenerationPublicationHold groupHold = null;
        int holdMembers=0;
        var ownerCoords=group.stream().map(c->new GenerationPublicationHold.Owner(c.getX(),c.getZ())).sorted().toList();
        for (IChunk chunk : group) {
            Chunk concrete=(Chunk)chunk;
            if (!concrete.hasPersistentGenerationPublicationHold()) continue;
            GenerationPublicationHold current=concrete.requireGenerationPublicationHold();
            if(groupHold!=null&&!groupHold.equals(current))throw new IOException("Divergent generation group holds");
            groupHold=current;holdMembers++;
        }
        if(groupHold!=null&&(holdMembers!=group.size()||!groupHold.owners().equals(ownerCoords)))
            throw new IOException("Incomplete persisted generation hold group");
        if(release!=null&&!release.equals(groupHold))throw new IOException("Generation hold release identity mismatch");
        if(envelope==null&&groupHold!=null&&groupHold.isNativeEnvelope())throw new IOException("Native envelope requires dedicated storage checkpoint");
        if(envelope!=null&&!envelope.equals(groupHold))throw new IOException("Native envelope common hold differs");
        verifyEnvelopePins(group,envelope,warmPins);
        if(envelope!=null){
            String expected=GenerationEnvelopePhaseReceipt.pending(envelope).encode();
            for(var c:group)if(!expected.equals(c.getExtraData().getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY)))
                throw new IOException("Native envelope warm initial phase not exact PENDING");
        }

        // The global queue is unrelated to the private group. The marked
        // actual envelope may prove queued keys are native storage no-ops,
        // never delete any real actor or reference as part of this batch.
        final Set<Long> certifiedAbsentDeletions;
        if(pendingActorDeletions.isEmpty())certifiedAbsentDeletions=Set.of();
        else{
            if(envelope==null||release!=null||!Boolean.getBoolean("pnxterra.testOnly.realEnvelopeMixedSeal")
                    ||!level.getPlayers().isEmpty()||!level.getServer().getOnlinePlayers().isEmpty())
                throw new IOException("Pending actor deletions are not owner-certified for a private generation group");
            certifiedAbsentDeletions=Set.copyOf(pendingActorDeletions);
            if(!java.util.Collections.disjoint(actorKeys,certifiedAbsentDeletions))
                throw new IOException("Pending actor deletion overlaps proposed native envelope actors");
            certifyAbsentPendingActorDeletions(level,certifiedAbsentDeletions);
        }

        List<GroupSaveState> snapshots = new ArrayList<>(group.size());
        List<Chunk> stagedRelease = new ArrayList<>(group.size());
        try (WriteBatch batch = createBatch()) {
            if(release!=null){
                for(IChunk item:group){
                    Chunk concrete=(Chunk)item;
                    concrete.stageGenerationPublicationHoldRelease(release);
                    stagedRelease.add(concrete);
                }
            }
            for (IChunk chunk : group) {
                validatePrivateGenerationParticipant(chunk, provider, level);
                BiomeState biome = chunk.getBiomeState();
                long bv = biome.hasStorageChanges() ? biome.getStorageChangeVersion() : -1;
                var scheduled = chunk.getBlockUpdateScheduler();
                long sv = scheduled.hasStorageChanges() ? scheduled.getStorageChangeVersion() : -1;
                var random = chunk.getRandomBlockUpdateScheduler();
                long rv = random.hasStorageChanges() ? random.getStorageChangeVersion() : -1;
                chunk.setChanged(false);
                LevelDBChunkSerializer.INSTANCE.serializeGenerationCheckpoint(batch, chunk);
                writeChunkActorData(batch, chunk, true);
                LevelChunkMetaData md = prepareChunkMetaData(batch, chunk);
                snapshots.add(new GroupSaveState(chunk, bv, sv, rv, md));
            }
            // Native group snapshot owns no global actor deletions.
            // Verify exact retained ownership again before exposing a DB write.
            for (IChunk chunk : group) validatePrivateGenerationParticipant(chunk, provider, level);
            verifyEnvelopePins(group,envelope,warmPins);
            if(!pendingActorDeletions.equals(certifiedAbsentDeletions))throw new IOException("Actor deletions changed during group serialization");
            if(!certifiedAbsentDeletions.isEmpty())certifyAbsentPendingActorDeletions(level,certifiedAbsentDeletions);
            writeLevelChunkMetaDataDictionary(batch);
            writeBatch(batch, true);
        } catch (IOException | RuntimeException | Error failure) {
            // The just-staged dictionary bytes may not have committed.
            // Preserve all participants as dirty and force a future dictionary write.
            levelChunkMetaDataDictionary.markDirty();
            for (Chunk chunk:stagedRelease)chunk.restoreGenerationPublicationHold(release);
            for (IChunk chunk : group) chunk.setChanged(true);
            throw failure;
        }

        confirmActorDeletions(certifiedAbsentDeletions);
        // All released markers and terrain committed atomically. Keep the
        // transient publication fence until the independent caller confirms.
        for(Chunk chunk:stagedRelease)chunk.completeGenerationPublicationHoldRelease(release);
        for (GroupSaveState state : snapshots) {
            IChunk chunk = state.chunk();
            if (state.biomeVersion() >= 0) chunk.getBiomeState().markStorageSaved(state.biomeVersion());
            if (state.scheduledVersion() >= 0) chunk.getBlockUpdateScheduler().markStorageSaved(state.scheduledVersion());
            if (state.randomVersion() >= 0) chunk.getRandomBlockUpdateScheduler().markStorageSaved(state.randomVersion());
            if (state.metadata() != null) chunk.setLevelChunkMetaData(state.metadata());
        }
    }

    private static void validatePrivateGenerationParticipant(IChunk chunk, LevelDBProvider provider, Level level) throws IOException {
        if (!(chunk instanceof Chunk concrete) || level == null || level.isClosing()
                || chunk.getProvider() != provider || chunk.getLevel() != level
                || level.getChunkIfLoaded(chunk.getX(), chunk.getZ()) != chunk
                || !concrete.isStorageResolved() || concrete.isDiscarded() || (!chunk.isInitiated()&&!level.isScopedColdGenerationOwner(chunk)) || !chunk.isLoaded()
                || !concrete.isGenerationPublicationPending() || chunk.getGenerationState() != ChunkGenerationState.COMPLETE
                || !level.isChunkInUse(Level.chunkHash(chunk.getX(), chunk.getZ()))) {
            throw new IOException("Generation group participant is not an exact retained private COMPLETE chunk");
        }
    }

    /** Cold V2 pre-effect marker only. Atomic synchronous metadata transaction
     * on every exact retained member; no activation, no block/entity write, no
     * hold release, and no effect dispatch capability. On failure RUNNING (if
     * sync succeeded) remains quarantined, never restored to PENDING. */
    public synchronized GenerationEnvelopePhaseReceipt markPrivateNativeEnvelopeRunningDurable(
            Level.ColdNativeEnvelopeReservation reservation)throws IOException{
        var group=reservation.exactStorageMembers();var hold=reservation.exactStorageHold();
        var pending=GenerationEnvelopePhaseReceipt.pending(hold);var running=pending.begin();
        var metadata=new HashMap<Chunk,CompoundTag>();
        try(var snapshot=db.getSnapshot()){
            var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            for(var c:group){
                if(!(c.getProvider() instanceof LevelDBProvider provider)||provider.getStorage()!=this
                        ||!c.requireGenerationPublicationHold().equals(hold)||!reservation.matchesPhaseTransitionMember(c))
                    throw new IOException("Foreign exact envelope member during phase transition");
                byte[] key=LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(c.getX(),c.getZ(),c.getDimensionData());
                byte[] raw=db.get(key,opt);
                if(raw==null||raw.length==0||raw.length>1024*1024)throw new IOException("Missing or oversized native phase metadata");
                try(var input=new ByteArrayInputStream(raw);var reader=NbtUtils.createReader(input)){
                    Object value=reader.readTag();
                    if(!(value instanceof NbtMap map)||input.available()!=0||!map.equals(c.getExtraData().toNetwork())
                            ||!pending.encode().equals(c.getExtraData().getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY)))
                        throw new IOException("Cold raw/live phase metadata not exact PENDING");
                    metadata.put(c,c.getExtraData().copy().putString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY,running.encode()));
                }
            }
        }
        try(var batch=createBatch()){
            for(var c:group){
                if(!pending.encode().equals(c.getExtraData().getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY)))
                    throw new IOException("Native envelope phase changed before sync");
                batch.put(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(c.getX(),c.getZ(),c.getDimensionData()),LevelDBChunkSerializer.INSTANCE.writeBigEndian(metadata.get(c)));
            }
            reservation.requireExact();writeBatch(batch,true);
        }
        // Never set PENDING after a potentially committed RUNNING marker.
        // On any later readback failure the hold remains quarantined.
        for(var c:group)c.getExtraData().putString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY,running.encode());
        reservation.requireExact();
        try(var snapshot=db.getSnapshot()){
            var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            for(var c:group){
                byte[] key=LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(c.getX(),c.getZ(),c.getDimensionData());
                byte[] raw=db.get(key,opt);
                if(raw==null||raw.length==0||raw.length>1024*1024)throw new IOException("Missing native RUNNING metadata");
                try(var input=new ByteArrayInputStream(raw);var reader=NbtUtils.createReader(input)){
                    Object value=reader.readTag();
                    if(!(value instanceof NbtMap map)||input.available()!=0||!map.equals(metadata.get(c).toNetwork())
                            ||!map.equals(c.getExtraData().toNetwork()))throw new IOException("Native RUNNING phase readback differs");
                }
            }
        }
        reservation.requireExact();
        return running;
    }

    /** Exact same-live V2 held settlement. Serialize only actual effect
     * owners; exterior receives the common phase metadata only, never
     * rewritten terrain/ticks/actors. Every change is one synchronous batch.
     * The caller still owes independent native proof, ACK and release. */
    public synchronized GenerationEnvelopePhaseReceipt writePrivateNativeEnvelopeSettledDurable(
            Level.ColdNativeEnvelopeReservation reservation)throws Exception{
        var group=reservation.settlementMembers();
        var owners=reservation.settlementEffectOwners();
        var hold=reservation.settlementHold();
        var running=reservation.settlementRunning();
        var settled=reservation.settlementRequested();
        if(group.size()!=hold.owners().size()||owners.size()!=hold.effectOwners().size()
                ||!hold.isNativeEnvelope()||!settled.equals(running.settle(settled.effectsSha256())))
            throw new IOException("Incomplete native envelope settlement roles");
        if(!(group.getFirst().getProvider() instanceof LevelDBProvider provider)||provider.getStorage()!=this)
            throw new IOException("Foreign native envelope storage");
        var level=group.getFirst().getLevel();
        final String memberProofKey="pnxterra:native-envelope-member-proof-v1";
        var metadata=new HashMap<Chunk,CompoundTag>();
        var newMemberProofs=new HashMap<Chunk,String>();
        try(var snapshot=db.getSnapshot()){
            var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            for(var c:group){
                if(c.getProvider()!=provider||c.getLevel()!=level||!c.requireGenerationPublicationHold().equals(hold))
                    throw new IOException("Foreign native envelope member during settlement");
                byte[] key=LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(c.getX(),c.getZ(),c.getDimensionData());
                byte[] raw=db.get(key,opt);
                if(raw==null||raw.length==0||raw.length>1024*1024)throw new IOException("Missing native RUNNING settlement metadata");
                try(var input=new ByteArrayInputStream(raw);var reader=NbtUtils.createReader(input)){
                    Object value=reader.readTag();
                    if(!(value instanceof NbtMap map)||input.available()!=0
                            ||!running.encode().equals(c.getExtraData().getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY)))
                        throw new IOException("Native raw/live phase metadata not exact RUNNING");
                    var protectedColumns=reservation.settlementProtectedColumns(c);
                    NbtMap expected=map;
                    if(protectedColumns!=null&&!protectedColumns.isEmpty()){
                        // The native Stage56 seasonal protection is a real
                        // effect of any complete-chunk block edit. Preserve
                        // only the independently predicted column writes.
                        final String seasonalKey="terra:seasonal_surface_v1";
                        if(!map.containsKey(seasonalKey)||!(map.get(seasonalKey) instanceof int[] surface)||surface.length!=256)
                            throw new IOException("Missing exact native seasonal metadata for actual mixed effect");
                        var updated=surface.clone();int changedColumns=0;
                        for(var index:protectedColumns){if(updated[index]!=-1)changedColumns++;updated[index]=-1;}
                        expected=map.toBuilder().putIntArray(seasonalKey,updated).build();
                        if(!expected.equals(c.getExtraData().toNetwork()))
                            throw new IOException("Actual mixed live metadata differs from independently predicted seasonal protection at "+c.getX()+","+c.getZ()+" indices="+new java.util.TreeSet<>(protectedColumns));
                        System.out.printf("ACTUAL_MIXED_NATIVE_METADATA_PROOF owner=(%d,%d) protected=%s changed=%d otherKeysExact=true%n",c.getX(),c.getZ(),new java.util.TreeSet<>(protectedColumns),changedColumns);
                    }
                    if(!expected.equals(c.getExtraData().toNetwork()))
                        throw new IOException("Native raw/live metadata differs outside certified seasonal columns at "+c.getX()+","+c.getZ());
                    var finalMeta=c.getExtraData().copy().putString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY,settled.encode());
                    String memberProof=reservation.settlementDurableMemberProof(c);
                    if(memberProof!=null){
                        if(map.containsKey(memberProofKey)||finalMeta.contains(memberProofKey))
                            throw new IOException("Unexpected preexisting native member receipt");
                        finalMeta.putString(memberProofKey,memberProof);newMemberProofs.put(c,memberProof);
                    }
                    metadata.put(c,finalMeta);
                }
            }
        }
        for(var c:owners){
            validatePrivateGenerationParticipant(c,provider,level);
            if(!c.getEntities().isEmpty()||!c.getBlockEntities().isEmpty())throw new IOException("Native envelope dry settlement has actor data");
        }
        final Set<Long> certifiedAbsentDeletions;
        if(pendingActorDeletions.isEmpty())certifiedAbsentDeletions=Set.of();
        else{
            if(!reservation.allowsActualAbsentActorDeletionProof())
                throw new IOException("Uncertified actor deletion before native envelope settlement");
            certifiedAbsentDeletions=Set.copyOf(pendingActorDeletions);
            certifyAbsentPendingActorDeletions(level,certifiedAbsentDeletions);
        }
        var snapshots=new ArrayList<GroupSaveState>();
        try(var batch=createBatch()){
            for(var c:owners){
                var biome=c.getBiomeState();long bv=biome.hasStorageChanges()?biome.getStorageChangeVersion():-1;
                var scheduled=c.getBlockUpdateScheduler();long sv=scheduled.hasStorageChanges()?scheduled.getStorageChangeVersion():-1;
                var random=c.getRandomBlockUpdateScheduler();long rv=random.hasStorageChanges()?random.getStorageChangeVersion():-1;
                c.setChanged(false);
                LevelDBChunkSerializer.INSTANCE.serializeGenerationCheckpoint(batch,c);
                writeChunkActorData(batch,c,true);
                var md=prepareChunkMetaData(batch,c);
                snapshots.add(new GroupSaveState(c,bv,sv,rv,md));
            }
            // Override the effect-owner serialized RUNNING metadata within
            // this same batch. The remaining members receive only this key.
            for(var c:group){
                var before=metadata.get(c).copy().putString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY,running.encode());
                if(newMemberProofs.containsKey(c))before.remove(memberProofKey);
                if(!before.toNetwork().equals(c.getExtraData().toNetwork()))
                    throw new IOException("Native envelope metadata changed during serialization");
                batch.put(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(c.getX(),c.getZ(),c.getDimensionData()),LevelDBChunkSerializer.INSTANCE.writeBigEndian(metadata.get(c)));
            }
            reservation.verifySettlementWitnessBeforeSync();
            if(!pendingActorDeletions.equals(certifiedAbsentDeletions))
                throw new IOException("Actor deletions changed during native envelope settlement");
            if(!certifiedAbsentDeletions.isEmpty())certifyAbsentPendingActorDeletions(level,certifiedAbsentDeletions);
            writeLevelChunkMetaDataDictionary(batch);
            writeBatch(batch,true);
        }catch(Exception|Error failure){
            levelChunkMetaDataDictionary.markDirty();
            for(var c:owners)c.setChanged(true);
            throw failure;
        }
        // The exact absent keys required no writes. Confirm only after the
        // successful synchronous batch, never on a failed or uncertain commit.
        confirmActorDeletions(certifiedAbsentDeletions);
        // Never restore RUNNING after a potentially committed SETTLED.
        for(var c:group){
            c.getExtraData().putString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY,settled.encode());
            if(newMemberProofs.containsKey(c))c.getExtraData().putString(memberProofKey,newMemberProofs.get(c));
        }
        for(var state:snapshots){
            IChunk c=state.chunk();
            if(state.biomeVersion()>=0)c.getBiomeState().markStorageSaved(state.biomeVersion());
            if(state.scheduledVersion()>=0)c.getBlockUpdateScheduler().markStorageSaved(state.scheduledVersion());
            if(state.randomVersion()>=0)c.getRandomBlockUpdateScheduler().markStorageSaved(state.randomVersion());
            if(state.metadata()!=null)c.setLevelChunkMetaData(state.metadata());
        }
        try(var snapshot=db.getSnapshot()){
            var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            for(var c:group){
                var raw=db.get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(c.getX(),c.getZ(),c.getDimensionData()),opt);
                if(raw==null||raw.length==0||raw.length>1024*1024)throw new IOException("Missing native SETTLED readback");
                try(var input=new ByteArrayInputStream(raw);var reader=NbtUtils.createReader(input)){
                    Object value=reader.readTag();
                    if(!(value instanceof NbtMap map)||input.available()!=0||!map.equals(metadata.get(c).toNetwork())||!map.equals(c.getExtraData().toNetwork()))
                        throw new IOException("Native SETTLED phase readback differs");
                }
            }
        }
        return settled;
    }

    /** Cold ACKed SETTLED V2 serialized hold removal. Exactly one
     * synchronous metadata-only batch for the entire envelope, never native
     * terrain serialization. The runtime fence/physical pins stay closed
     * during independent readback and subsequent ordinary initialization. */
    public synchronized void releasePrivateNativeEnvelopeHoldDurable(Level.ColdNativeEnvelopeReservation reservation)throws Exception{
        var group=reservation.releaseStorageMembers();var hold=reservation.releaseStorageHold();
        var phase=reservation.releaseStoragePhase();var fence=reservation.releaseStorageFence();
        if(group.size()!=hold.owners().size()||!phase.matches(hold)||phase.phase()!=GenerationEnvelopePhaseReceipt.Phase.SETTLED)
            throw new IOException("Incomplete native envelope release group");
        var metadata=new HashMap<Chunk,CompoundTag>();
        try(var snapshot=db.getSnapshot()){
            var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            for(var c:group){
                if(!(c.getProvider() instanceof LevelDBProvider provider)||provider.getStorage()!=this
                        ||!c.requireGenerationPublicationHold().equals(hold)||!reservation.matchesReleaseMember(c))
                    throw new IOException("Foreign held native envelope release member");
                byte[] key=LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(c.getX(),c.getZ(),c.getDimensionData());
                byte[] raw=db.get(key,opt);
                if(raw==null||raw.length==0||raw.length>1024*1024)throw new IOException("Missing held SETTLED release metadata");
                try(var input=new ByteArrayInputStream(raw);var reader=NbtUtils.createReader(input)){
                    Object value=reader.readTag();
                    if(!(value instanceof NbtMap map)||input.available()!=0||!map.equals(c.getExtraData().toNetwork())
                            ||!phase.encode().equals(c.getExtraData().getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY)))
                        throw new IOException("Native raw/live ACKed SETTLED metadata differs");
                    var next=c.getExtraData().copy();next.remove(GenerationPublicationHold.EXTRA_DATA_KEY);metadata.put(c,next);
                }
            }
        }
        try(var batch=createBatch()){
            for(var c:group){
                var old=metadata.get(c).copy().putString(GenerationPublicationHold.EXTRA_DATA_KEY,hold.encode());
                if(!old.toNetwork().equals(c.getExtraData().toNetwork()))throw new IOException("Native envelope release metadata changed");
                batch.put(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(c.getX(),c.getZ(),c.getDimensionData()),LevelDBChunkSerializer.INSTANCE.writeBigEndian(metadata.get(c)));
            }
            reservation.verifyReleaseWitnessBeforeSync();writeBatch(batch,true);
        }
        // Never re-arm a potentially already removed serialized hold.
        for(var c:group)reservation.completeReleasedMember(c,hold,fence);
        try(var snapshot=db.getSnapshot()){
            var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            for(var c:group){
                byte[] raw=db.get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(c.getX(),c.getZ(),c.getDimensionData()),opt);
                if(raw==null||raw.length==0||raw.length>1024*1024)throw new IOException("Missing native envelope release readback");
                try(var input=new ByteArrayInputStream(raw);var reader=NbtUtils.createReader(input)){
                    Object value=reader.readTag();
                    if(!(value instanceof NbtMap map)||input.available()!=0||!map.equals(metadata.get(c).toNetwork())||!map.equals(c.getExtraData().toNetwork()))
                        throw new IOException("Native envelope released metadata readback differs");
                }
            }
        }
    }

    private record GroupSaveState(IChunk chunk, long biomeVersion, long scheduledVersion,
                                  long randomVersion, LevelChunkMetaData metadata) {}

    /**
     * Queues deletion of persisted actor data.
     *
     * @param actorUniqueId actor unique ID
     */
    public synchronized void queueActorDeletion(long actorUniqueId) {
        if (actorUniqueId == 0) return;
        long storageKey=LevelDBActorStorage.getActorStorageKey(actorUniqueId);
        boolean added=pendingActorDeletions.add(storageKey);
        if(added&&Boolean.getBoolean("pnxterra.testOnly.realEnvelopeMixedSeal")){
            String origin=StackWalker.getInstance().walk(frames->frames.skip(1).limit(6)
                    .map(frame->frame.getClassName()+"."+frame.getMethodName()).collect(java.util.stream.Collectors.joining(" <- ")));
            System.out.printf("ACTUAL_MIXED_ACTOR_DELETION_QUEUED key=%d thread=%s origin=%s%n",storageKey,Thread.currentThread().getName(),origin);
        }
    }

    /** Exact proof that ordinary deletion would change no actorprefix or
     * digp key. All callers hold this storage monitor, and no new deletions
     * may be admitted between revalidation and the durable batch. */
    private void certifyAbsentPendingActorDeletions(Level level,Set<Long> expected)throws IOException{
        if(expected.isEmpty()||expected.size()>4096||!pendingActorDeletions.equals(expected)
                ||!level.getServer().isPrimaryThread())
            throw new IOException("Unbounded or changed absent-actor deletion proof");
        for(var loaded:level.getServer().getLevels().values()){
            if(!(loaded.getProvider() instanceof LevelDBProvider provider)||provider.getStorage()!=this)continue;
            for(long key:expected)
                if(loaded.getEntityByUniqueId(LevelDBActorStorage.getActorUniqueId(key))!=null)
                    throw new IOException("Pending actor deletion still has a live entity: "+key);
        }
        int digestRows=0;long references=0;
        try(var snapshot=db.getSnapshot()){
            var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            for(long key:expected)
                if(db.get(LevelDBActorStorage.getActorKey(key),opt)!=null)
                    throw new IOException("Pending actor deletion has a persistent actor record: "+key);
            byte[] prefix=LevelDBActorStorage.getDigestPrefix();
            try(DBIterator iterator=db.iterator(opt)){
                for(iterator.seek(prefix);iterator.hasNext();iterator.next()){
                    var entry=iterator.peekNext();
                    if(!startsWith(entry.getKey(),prefix))break;
                    byte[] value=entry.getValue();
                    if(++digestRows>65536||value.length%Long.BYTES!=0
                            ||(references+=value.length/Long.BYTES)>1000000)
                        throw new IOException("Unbounded or malformed native actor digest proof");
                    for(long key:LevelDBActorStorage.readDigest(value))
                        if(expected.contains(key))throw new IOException("Pending actor deletion has a persistent digest reference: "+key);
                }
            }
        }
        if(!pendingActorDeletions.equals(expected))throw new IOException("Pending deletions changed during absence proof");
        System.out.printf("ACTUAL_MIXED_ABSENT_ACTOR_DELETION_PROOF keys=%d digestRows=%d references=%d%n",expected.size(),digestRows,references);
    }

    synchronized Set<Long> writePendingActorDeletions(WriteBatch writeBatch) throws IOException {
        if (pendingActorDeletions.isEmpty()) return Set.of();
        Set<Long> staged = Set.copyOf(pendingActorDeletions);

        byte[] digestPrefix = LevelDBActorStorage.getDigestPrefix();

        try (DBIterator iterator = this.db.iterator()) {
            for (iterator.seek(digestPrefix); iterator.hasNext(); iterator.next()) {
                var entry = iterator.peekNext();
                if (!startsWith(entry.getKey(), digestPrefix)) break;
                List<Long> actorStorageKeys = LevelDBActorStorage.readDigest(entry.getValue());

                if (actorStorageKeys.removeIf(staged::contains)) {
                    writeBatch.put(entry.getKey(), LevelDBActorStorage.writeDigest(actorStorageKeys));
                }
            }
        }

        for (long actorStorageKey : staged) {
            writeBatch.delete(LevelDBActorStorage.getActorKey(actorStorageKey));
        }

        // Only remove these from the queue after the actual native commit.
        return staged;
    }

    synchronized void confirmActorDeletions(Set<Long> staged) {
        pendingActorDeletions.removeAll(staged);
    }

    synchronized void markDictionaryDirtyAfterFailedWrite() {
        levelChunkMetaDataDictionary.markDirty();
    }

    void writeChunkActorData(WriteBatch writeBatch, IChunk chunk) {
        writeChunkActorData(writeBatch, chunk, false);
    }

    private void writeChunkActorData(WriteBatch writeBatch, IChunk chunk, boolean strictCurrent) {
        List<Entity> entitySnapshot = new ArrayList<>(chunk.getEntities().values());
        List<Long> actorStorageKeys = new ArrayList<>();

        for (Entity entity : entitySnapshot) {
            if (entity instanceof Player || entity.closed || !entity.canBeSavedWithChunk()) continue;

            try {
                CompoundTag tag = entity.serializationSnapshot;

                if (strictCurrent) {
                    if (entity.chunk != chunk) {
                        throw new IllegalStateException("Native entity does not belong to exact durable chunk");
                    }
                    entity.saveNBT();
                    tag = entity.getNbt().copy();
                    entity.serializationSnapshot = null;
                } else if (tag != null) {
                    entity.serializationSnapshot = null;
                } else {
                    entity.saveNBT();
                    tag = entity.getNbt().copy();
                }

                long actorStorageKey = LevelDBActorStorage.getActorStorageKey(entity.uniqueIdLong());
                actorStorageKeys.add(actorStorageKey);
                writeBatch.put(LevelDBActorStorage.getActorKey(actorStorageKey), writeActorCompound(tag, actorStorageKey));
            } catch (Exception e) {
                throw new IllegalStateException("Failed to serialize entity " + entity.getIdentifier() + " in chunk [" + chunk.getX() + "," + chunk.getZ() + "]", e);
            }
        }

        writeBatch.put(LevelDBActorStorage.getDigestKey(chunk.getX(), chunk.getZ(), chunk.getProvider().getDimensionData()), LevelDBActorStorage.writeDigest(actorStorageKeys));
        writeBatch.put(LevelDBKeyUtil.ACTOR_DIGEST_VERSION.getKey(chunk.getX(), chunk.getZ(), chunk.getProvider().getDimensionData()), new byte[]{0});
    }

    static byte[] writeActorCompound(CompoundTag tag, long actorStorageKey) {
        CompoundTag internalComponents = tag.containsCompound("internalComponents")
                ? tag.getCompound("internalComponents").copy()
                : new CompoundTag();
        CompoundTag storageKeyComponent = internalComponents.containsCompound("EntityStorageKeyComponent")
                ? internalComponents.getCompound("EntityStorageKeyComponent").copy()
                : new CompoundTag();

        storageKeyComponent.putString("StorageKey", ACTOR_STORAGE_KEY_PLACEHOLDER);
        internalComponents.putCompound("EntityStorageKeyComponent", storageKeyComponent);
        tag.putCompound("internalComponents", internalComponents);

        byte[] serialized = writeLittleEndianCompound(tag);
        int storageKeyOffset = findActorStorageKeyOffset(serialized);
        byte[] actorKey = LevelDBActorStorage.getActorKey(actorStorageKey);
        System.arraycopy(actorKey, actorKey.length - Long.BYTES, serialized, storageKeyOffset, Long.BYTES);
        return serialized;
    }

    private static int findActorStorageKeyOffset(byte[] serialized) {
        int result = -1;

        for (int i = 0; i <= serialized.length - ACTOR_STORAGE_KEY_TAG_MARKER.length; i++) {
            boolean matches = true;
            for (int j = 0; j < ACTOR_STORAGE_KEY_TAG_MARKER.length; j++) {
                if (serialized[i + j] != ACTOR_STORAGE_KEY_TAG_MARKER[j]) {
                    matches = false;
                    break;
                }
            }

            if (!matches) continue;

            Preconditions.checkState(result == -1, "Actor StorageKey marker occurs more than once");
            result = i + ACTOR_STORAGE_KEY_TAG_MARKER.length - Long.BYTES;
        }

        Preconditions.checkState(result >= 0, "Actor StorageKey marker not found");
        return result;
    }

    private LevelChunkMetaData prepareChunkMetaData(WriteBatch writeBatch, IChunk chunk) {
        return prepareChunkMetaData(
                writeBatch,
                chunk,
                null,
                LevelChunkMetaData.CURRENT_NEIGHBOR_AWARE_BLOCK_UPGRADE_VERSION
        );
    }

    /**
     * Writes the chunk metadata reference using the chunk's provider generator type.
     *
     * @param writeBatch target write batch
     * @param chunk chunk to persist
     */
    public void writeChunkMetaData(WriteBatch writeBatch, IChunk chunk) {
        prepareChunkMetaData(writeBatch, chunk);
    }

    /**
     * Writes the chunk metadata reference using the specified generator type.
     *
     * @param writeBatch target write batch
     * @param chunk chunk to persist
     * @param generatorType generator type
     */
    public void writeChunkMetaData(WriteBatch writeBatch, IChunk chunk, int generatorType) {
        prepareChunkMetaData(
                writeBatch,
                chunk,
                generatorType,
                LevelChunkMetaData.CURRENT_NEIGHBOR_AWARE_BLOCK_UPGRADE_VERSION
        );
    }

    /**
     * Writes the chunk metadata reference using the specified metadata versions.
     *
     * @param writeBatch target write batch
     * @param chunk chunk to persist
     * @param generatorType generator type
     * @param neighborAwareBlockUpgradeVersion neighbor-aware block upgrade version
     */
    public void writeChunkMetaData(WriteBatch writeBatch, IChunk chunk, int generatorType, int neighborAwareBlockUpgradeVersion) {
        prepareChunkMetaData(writeBatch, chunk, generatorType, neighborAwareBlockUpgradeVersion);
    }

    private LevelChunkMetaData prepareChunkMetaData(WriteBatch writeBatch, IChunk chunk, Integer generatorType, int neighborAwareBlockUpgradeVersion) {
        LevelChunkMetaData chunkMetaData = chunk.getLevelChunkMetaData();
        NbtMap metadata;

        if (chunkMetaData.getState() == LevelChunkMetaData.State.UNINITIALIZED) {
            if (generatorType == null) {
                Preconditions.checkState(chunk.getProvider() instanceof LevelDBProvider, "LevelChunkMetaData requires LevelDBProvider");
                LevelDBProvider provider = (LevelDBProvider) chunk.getProvider();
                generatorType = provider.getLevelData().getGenerator();
            }

            NbtMap originalMetadata = LevelChunkMetaDataFactory.createForChunk(
                    chunk,
                    generatorType,
                    neighborAwareBlockUpgradeVersion
            );
            levelChunkMetaDataDictionary.register(originalMetadata);
            metadata = LevelChunkMetaDataFactory.updateForSave(originalMetadata, chunk);
        } else if (chunkMetaData.getState() == LevelChunkMetaData.State.RESOLVED) {
            metadata = LevelChunkMetaDataFactory.updateForSave(chunkMetaData.getMetadata(), chunk);
        } else {
            return null;
        }

        long hash = levelChunkMetaDataDictionary.register(metadata);

        if (chunkMetaData.hasPersistedHash() && hash == chunkMetaData.getPersistedHash()) {
            return null;
        }

        byte[] metadataKey = LevelDBKeyUtil.LEVEL_CHUNK_METADATA.getKey(
                chunk.getX(), chunk.getZ(), chunk.getProvider().getDimensionData());
        writeBatch.put(metadataKey, LevelChunkMetaDataDictionary.hashToLittleEndian(hash));
        return LevelChunkMetaData.resolved(hash, metadata);
    }

    /**
     * Writes pending LevelChunkMetaData dictionary entries.
     *
     * @param writeBatch target write batch
     */
    public void writeLevelChunkMetaDataDictionary(WriteBatch writeBatch) {
        levelChunkMetaDataDictionary.write(writeBatch);
    }

    /**
     * Commits a LevelDB write batch without forcing synchronous disk flush.
     *
     * @param writeBatch batch to commit
     */
    public void writeBatch(WriteBatch writeBatch) {
        writeBatch(writeBatch, false);
    }

    /**
     * Commits a LevelDB batch, optionally forcing the database write to stable storage.
     *
     * @param writeBatch batch to commit
     * @param synchronous whether the write must cross LevelDB's synchronous durability boundary
     */
    private void writeBatch(WriteBatch writeBatch, boolean synchronous) {
        WriteOptions writeOptions = new WriteOptions();
        writeOptions.sync(synchronous);
        this.db.write(writeBatch, writeOptions);
    }

    /**
     * Reads the global {@code TheEnd} compound.
     *
     * @return stored data, or {@code null} when absent
     */
    public CompoundTag readTheEndData() {
        return readGlobalCompound(THE_END_KEY);
    }

    /**
     * Writes the global {@code TheEnd} compound.
     *
     * @param tag data to persist, or {@code null} to delete it
     */
    public void writeTheEndData(CompoundTag tag) {
        writeGlobalCompound(THE_END_KEY, tag);
    }

    /**
     * Reads the global portal data compound.
     *
     * @return stored portal data, or {@code null} when absent
     */
    public CompoundTag readPortalsData() {
        return readGlobalCompound(PORTALS_KEY);
    }

    /**
     * Writes the global portal data compound.
     *
     * @param tag data to persist, or {@code null} to delete it
     */
    public void writePortalsData(CompoundTag tag) {
        writeGlobalCompound(PORTALS_KEY, tag);
    }

    synchronized List<LevelDBWorldClocksCodec.WorldClock> readWorldClocks() {
        if (this.worldClocks == null) {
            CompoundTag tag = readGlobalCompound(WORLD_CLOCKS_KEY);
            this.worldClocks = tag == null ? new ArrayList<>() : new ArrayList<>(LevelDBWorldClocksCodec.decode(tag));
        }
        return List.copyOf(this.worldClocks);
    }

    synchronized void writeWorldClocks(int time) {
        List<LevelDBWorldClocksCodec.WorldClock> clocks = new ArrayList<>(readWorldClocks());
        boolean overworldFound = false;

        for (int i = 0; i < clocks.size(); i++) {
            LevelDBWorldClocksCodec.WorldClock clock = clocks.get(i);
            if (!LevelDBWorldClocksCodec.OVERWORLD_CLOCK_NAME.equals(clock.name())) continue;

            clocks.set(i, new LevelDBWorldClocksCodec.WorldClock(clock.name(), time, clock.paused()));
            overworldFound = true;
            break;
        }

        if (!overworldFound) {
            clocks.add(new LevelDBWorldClocksCodec.WorldClock(LevelDBWorldClocksCodec.OVERWORLD_CLOCK_NAME, time, false));
        }

        this.worldClocks = clocks;
        writeGlobalCompound(WORLD_CLOCKS_KEY, LevelDBWorldClocksCodec.encode(clocks));
    }

    /**
     * Reads the PNX-specific global extra-data compound.
     *
     * @return stored extra data, or an empty compound when absent
     */
    public synchronized CompoundTag readPNXExtraData() {
        byte[] bytes = this.db.get(PNX_EXTRA_DATA_KEY);
        return bytes == null ? new CompoundTag() : readBigEndianCompound(bytes);
    }

    /**
     * Writes the PNX-specific global extra-data compound.
     *
     * @param tag data to persist, or {@code null} or empty to delete it
     */
    public synchronized void writePNXExtraData(CompoundTag tag) {
        try (WriteBatch writeBatch = this.db.createWriteBatch()) {
            if (tag == null || tag.isEmpty()) {
                writeBatch.delete(PNX_EXTRA_DATA_KEY);
            } else {
                writeBatch.put(PNX_EXTRA_DATA_KEY, writeBigEndianCompound(tag));
            }
            this.db.write(writeBatch, new WriteOptions().sync(false));
        } catch (IOException e) {
            throw new UncheckedIOException("Failed to write PNX extra data", e);
        }
    }

    /**
     * Reads all persisted ticking-area compounds.
     *
     * @return ticking areas indexed by UUID
     */
    public Map<UUID, CompoundTag> readTickingAreas() {
        Map<UUID, CompoundTag> areas = new HashMap<>();
        try (DBIterator iterator = this.db.iterator()) {
            for (iterator.seek(TICKING_AREA_PREFIX); iterator.hasNext(); iterator.next()) {
                var entry = iterator.peekNext();
                if (!startsWith(entry.getKey(), TICKING_AREA_PREFIX)) {
                    break;
                }
                String key = new String(entry.getKey(), StandardCharsets.UTF_8);
                String uuidText = key.substring(TICKING_AREA_KEY_PREFIX.length());
                try {
                    UUID uuid = UUID.fromString(uuidText);
                    if (uuid.toString().equals(uuidText)) {
                        areas.put(uuid, readLittleEndianCompound(entry.getValue()));
                    }
                } catch (IllegalArgumentException ignored) {
                }
            }
        }
        return areas;
    }

    /**
     * Writes a persisted ticking area.
     *
     * @param uuid ticking-area UUID
     * @param tag ticking-area data
     */
    public void writeTickingArea(UUID uuid, CompoundTag tag) {
        writeGlobalCompound(getTickingAreaKey(uuid), tag);
    }

    /**
     * Deletes a persisted ticking area.
     *
     * @param uuid ticking-area UUID
     */
    public void deleteTickingArea(UUID uuid) {
        writeGlobalCompound(getTickingAreaKey(uuid), null);
    }

    private static byte[] getTickingAreaKey(UUID uuid) {
        return (TICKING_AREA_KEY_PREFIX + uuid).getBytes(StandardCharsets.UTF_8);
    }

    NbtMap readBiomeData() {
        CompoundTag tag = readGlobalCompound(BIOME_DATA_KEY);
        return tag == null ? NbtMap.EMPTY : tag.toNetwork();
    }

    void writeBiomeData(NbtMap biomeData) {
        if (biomeData == null || biomeData.isEmpty()) return;
        writeGlobalCompound(BIOME_DATA_KEY, CompoundTag.fromNetwork(biomeData));
    }

    CompoundTag readGlobalCompound(byte[] key) {
        byte[] bytes = this.db.get(key);
        return bytes == null ? null : readLittleEndianCompound(bytes);
    }

    void writeGlobalCompound(byte[] key, CompoundTag tag) {
        try (WriteBatch writeBatch = this.db.createWriteBatch()) {
            if (tag == null) {
                writeBatch.delete(key);
            } else {
                writeBatch.put(key, writeLittleEndianCompound(tag));
            }
            this.db.write(writeBatch, new WriteOptions().sync(false));
        } catch (IOException e) {
            throw new UncheckedIOException("Failed to write global LevelDB compound", e);
        }
    }

    /**
     * Returns the cached world dynamic-properties compound, loading it when required.
     *
     * @return world dynamic-properties data
     */
    public synchronized CompoundTag getWorldDynamicProperties() {
        if (this.worldDynamicProperties == null) {
            CompoundTag tag = readWorldDynamicProperties();
            this.worldDynamicProperties = tag == null ? new CompoundTag() : tag;
        }
        return this.worldDynamicProperties;
    }

    /**
     * Replaces the cached world dynamic-properties data and marks it dirty.
     *
     * @param tag world dynamic-properties data
     */
    public synchronized void setWorldDynamicProperties(CompoundTag tag) {
        this.worldDynamicProperties = tag == null ? new CompoundTag() : tag;
        this.worldDynamicPropertiesDirty = true;
    }

    /**
     * Returns whether world dynamic properties contain unsaved changes.
     *
     * @return whether the cached data is dirty
     */
    public synchronized boolean isWorldDynamicPropertiesDirty() {
        return this.worldDynamicPropertiesDirty;
    }

    /**
     * Sets the world dynamic-properties dirty state.
     *
     * @param dirty dirty state
     */
    public synchronized void setWorldDynamicPropertiesDirty(boolean dirty) {
        this.worldDynamicPropertiesDirty = dirty;
    }

    /**
     * Persists world dynamic properties when they contain unsaved changes.
     */
    public synchronized void flushWorldDynamicProperties() {
        if (!this.worldDynamicPropertiesDirty) return;
        writeWorldDynamicProperties(this.worldDynamicProperties);
    }

    public CompoundTag readWorldDynamicProperties() {
        try {
            byte[] bytes = this.db.get(DYNAMIC_PROPERTIES_KEY);
            if (bytes == null) return null;
            try (var inputStream = new ByteArrayInputStream(bytes);
                 var nbtInputStream = NbtUtils.createReaderLE(inputStream)) {
                return CompoundTag.fromNetwork((NbtMap) nbtInputStream.readTag());
            }
        } catch (Exception e) {
            return null;
        }
    }

    public synchronized void writeWorldDynamicProperties(CompoundTag tag) {
        this.worldDynamicProperties = tag == null ? new CompoundTag() : tag;
        try (WriteBatch writeBatch = this.db.createWriteBatch()) {
            byte[] key = DYNAMIC_PROPERTIES_KEY;
            NbtMap safe = this.worldDynamicProperties.toNetwork();
            try (var outputStream = new ByteArrayOutputStream();
                 var nbtOutputStream = NbtUtils.createWriterLE(outputStream)) {
                nbtOutputStream.writeTag(safe);
                writeBatch.put(key, outputStream.toByteArray());
            }

            WriteOptions writeOptions = new WriteOptions().sync(false);
            this.db.write(writeBatch, writeOptions);
            this.worldDynamicPropertiesDirty = false;
        } catch (Exception ignored) {
        }
    }

    public List<Village> readVillages(DimensionData dimension) {
        String prefix = getVillagePrefix(dimension);
        Pattern pattern = getVillageKeyPattern(prefix);
        Map<UUID, Map<String, CompoundTag>> villageData = new HashMap<>();

        byte[] prefixBytes = prefix.getBytes(StandardCharsets.UTF_8);
        try (DBIterator iterator = this.db.iterator()) {
            for (iterator.seek(prefixBytes); iterator.hasNext(); iterator.next()) {
                var entry = iterator.peekNext();
                if (!startsWith(entry.getKey(), prefixBytes)) {
                    break;
                }
                String key = new String(entry.getKey(), StandardCharsets.UTF_8);
                var matcher = pattern.matcher(key);
                if (!matcher.matches()) {
                    continue;
                }
                UUID uuid = UUID.fromString(matcher.group(1));
                villageData.computeIfAbsent(uuid, ignored -> new HashMap<>())
                        .put(matcher.group(2), readLittleEndianCompound(entry.getValue()));
            }
        }

        List<Village> villages = new ArrayList<>();
        villageData.forEach((uuid, data) -> {
            if (data.keySet().containsAll(VILLAGE_COMPONENTS)) {
                villages.add(new Village(uuid,
                        VillageDwellers.fromCompound(data.get("DWELLERS")),
                        VillageInfo.fromCompound(data.get("INFO")),
                        VillagePlayers.fromCompound(data.get("PLAYERS")),
                        VillagePois.fromCompound(data.get("POI")),
                        data.containsKey("RAID") ? VillageRaid.fromCompound(data.get("RAID")) : null));
            }
        });
        return villages;
    }

    public void writeVillages(DimensionData dimension, List<Village> villages) {
        String prefix = getVillagePrefix(dimension);
        Pattern pattern = getVillageKeyPattern(prefix);
        Set<UUID> villageIds = new HashSet<>();
        villages.forEach(village -> villageIds.add(village.uuid()));
        byte[] prefixBytes = prefix.getBytes(StandardCharsets.UTF_8);
        try (WriteBatch batch = this.db.createWriteBatch(); DBIterator iterator = this.db.iterator()) {
            for (iterator.seek(prefixBytes); iterator.hasNext(); iterator.next()) {
                byte[] key = iterator.peekNext().getKey();
                if (!startsWith(key, prefixBytes)) break;
                var matcher = pattern.matcher(new String(key, StandardCharsets.UTF_8));
                if (matcher.matches() && !villageIds.contains(UUID.fromString(matcher.group(1)))) batch.delete(key);
            }

            for (Village village : villages) {
                String villagePrefix = prefix + village.uuid() + '_';
                batch.put(getVillageKey(villagePrefix, "DWELLERS"), writeLittleEndianCompound(village.dwellers().toCompound()));
                batch.put(getVillageKey(villagePrefix, "INFO"), writeLittleEndianCompound(village.info().toCompound()));
                batch.put(getVillageKey(villagePrefix, "PLAYERS"), writeLittleEndianCompound(village.players().toCompound()));
                batch.put(getVillageKey(villagePrefix, "POI"), writeLittleEndianCompound(village.pois().toCompound()));
                byte[] raidKey = getVillageKey(villagePrefix, "RAID");
                if (village.raid() == null) batch.delete(raidKey);
                else batch.put(raidKey, writeLittleEndianCompound(village.raid().toCompound()));
            }
            this.db.write(batch, new WriteOptions().sync(false));
        } catch (IOException e) {
            throw new UncheckedIOException("Failed to write villages", e);
        }
    }

    private static String getVillagePrefix(DimensionData dimension) {
        String dimensionName = switch (dimension.getDimensionId()) {
            case Level.DIMENSION_OVERWORLD -> "Overworld";
            case Level.DIMENSION_NETHER -> "Nether";
            case Level.DIMENSION_THE_END -> "TheEnd";
            default -> dimension.getDimensionName();
        };
        return "VILLAGE_" + dimensionName + '_';
    }

    private static Pattern getVillageKeyPattern(String prefix) {
        return Pattern.compile(Pattern.quote(prefix)
                + "([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})_"
                + "(DWELLERS|INFO|PLAYERS|POI|RAID)");
    }

    private static byte[] getVillageKey(String prefix, String component) {
        return (prefix + component).getBytes(StandardCharsets.UTF_8);
    }

    private static boolean startsWith(byte[] key, byte[] prefix) {
        if (key.length < prefix.length) {
            return false;
        }
        for (int i = 0; i < prefix.length; i++) {
            if (key[i] != prefix[i]) {
                return false;
            }
        }
        return true;
    }

    private static CompoundTag readBigEndianCompound(byte[] data) {
        try (var input = new ByteArrayInputStream(data); var reader = NbtUtils.createReader(input)) {
            return CompoundTag.fromNetwork((NbtMap) reader.readTag());
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    private static byte[] writeBigEndianCompound(CompoundTag tag) {
        try (var output = new ByteArrayOutputStream(); var writer = NbtUtils.createWriter(output)) {
            writer.writeTag(tag.toNetwork());
            return output.toByteArray();
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    private static CompoundTag readLittleEndianCompound(byte[] data) {
        try (var input = new ByteArrayInputStream(data); var reader = NbtUtils.createReaderLE(input)) {
            return CompoundTag.fromNetwork((NbtMap) reader.readTag());
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    static byte[] writeLittleEndianCompound(CompoundTag tag) {
        try (var output = new ByteArrayOutputStream(); var writer = NbtUtils.createWriterLE(output)) {
            writer.writeTag(tag.toNetwork());
            return output.toByteArray();
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    public void close() {
        // Provider acquisition already holds CACHE before incrementRefCount()
        // takes this monitor. Keep the same order during release; the former
        // synchronized method acquired them in reverse and could deadlock
        // simultaneous dimension open and close.
        synchronized (LevelDBProvider.CACHE) {
            synchronized (this) {
                refCount--;
                if (refCount <= 0) {
                    try {
                        flushWorldDynamicProperties();
                        if (portalManager != null) {
                            portalManager.save();
                        }
                        db.close();
                        LevelDBProvider.CACHE.remove(path, this);
                    } catch (IOException e) {
                        throw new UncheckedIOException(e);
                    }
                }
            }
        }
    }
}
