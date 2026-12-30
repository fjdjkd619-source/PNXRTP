package org.powernukkitx.terra.delegate;

import org.powernukkitx.block.Block;
import org.powernukkitx.block.BlockAir;
import org.powernukkitx.block.BlockEntityHolder;
import org.powernukkitx.block.BlockID;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.blockentity.BlockEntitySign;
import org.powernukkitx.blockentity.BlockEntityMobSpawner;
import org.powernukkitx.blockentity.BlockEntityInventoryHolder;
import org.powernukkitx.level.generator.object.BlockManager;
import org.powernukkitx.terra.PNXAdapter;
import org.powernukkitx.terra.TerraGenerator;
import org.powernukkitx.math.BlockVector3;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.block.entity.BlockEntity;
import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.config.ConfigPack;
import com.dfsek.terra.api.entity.Entity;
import com.dfsek.terra.api.entity.EntityType;
import com.dfsek.terra.api.world.PlacementGuardHost;
import com.dfsek.terra.api.world.ServerWorld;
import com.dfsek.terra.api.world.biome.generation.BiomeProvider;
import com.dfsek.terra.api.world.chunk.Chunk;
import com.dfsek.terra.api.world.chunk.generation.ChunkGenerator;
import org.powernukkitx.terra.crosschunk.bounds.Bounds3i;
import org.powernukkitx.terra.crosschunk.bounds.OrigenBoundsCatalog;
import org.powernukkitx.terra.crosschunk.bounds.PlacementGuardContext;
import org.powernukkitx.terra.crosschunk.bounds.PlacementRuntimeGuard;
import org.powernukkitx.terra.crosschunk.bounds.ScriptBoundsProfile;
import org.powernukkitx.terra.crosschunk.diagnostics.DiagnosticSink;
import org.powernukkitx.terra.crosschunk.diagnostics.GenerationDiagnostic;
import org.powernukkitx.terra.crosschunk.journal.BlockEntityIntent;
import org.powernukkitx.terra.crosschunk.journal.EntitySpawnIntent;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.PlacementKey;
import org.powernukkitx.terra.crosschunk.journal.PhysicsIntent;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxPlacementCommitter;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockEntityNbtCodec;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxStructureLoot;
import org.powernukkitx.terra.crosschunk.state.SpongeSnbtParser;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;
import org.powernukkitx.terra.crosschunk.lifecycle.PlacementScopeLifecycle;
import org.powernukkitx.terra.crosschunk.water.WaterLayerPolicy;

import java.io.IOException;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import org.powernukkitx.level.generator.object.structures.utils.NativeStructureReservations;
import java.util.HashSet;
import java.util.Objects;
import java.util.concurrent.atomic.AtomicLong;

@lombok.extern.slf4j.Slf4j
public class PNXServerWorld implements ServerWorld, PlacementGuardHost {

    // Shared across short-lived world delegates. This counts loggable placements, not WAL records.
    private static final AtomicLong COMMITTED_PLACEMENTS = new AtomicLong();

    public static long committedPlacementCount() {
        return COMMITTED_PLACEMENTS.get();
    }

    // Per-anchor last lookup; the generator-scoped bounded cache owns immutable
    // detached target geometry across overlapping anchor sessions.
    private static final AtomicLong NATIVE_STRUCTURE_REFUSALS = new AtomicLong();
    private long lastNativeTargetKey;
    private NativeStructureReservations.Target lastNativeTarget;
    private String lastNativeCollision;
    private boolean protectsNativeStructures(){
        return anchorSession!=null&&generatorWrapper.usesScopedPlayerViewStages()
                &&generatorWrapper.getDimensionData().getDimensionId()==0
                &&Boolean.TRUE.equals(generatorWrapper.getSettings().getOrDefault("structures",true));
    }
    private boolean overlapsNative(int x,int y,int z){
        int cx=x>>4,cz=z>>4;long key=Level.chunkHash(cx,cz);
        if(lastNativeTarget==null||key!=lastNativeTargetKey){
            lastNativeTarget=NativeStructureReservations.forChunk(level.getLevel(),generatorWrapper,cx,cz);
            lastNativeTargetKey=key;
        }
        String hit=lastNativeTarget.firstHit(x,y,z);
        if(hit==null)return false;
        lastNativeCollision=hit;return true;
    }
    /** Reject the entire root before staging any journal bytes or local writes.
     * Preserve the five verified native piece plans; no live chunk read or actor deletion. */
    private boolean overlapsProtectedNative(PlacementTransaction tx,List<Block> writes){
        if(!protectsNativeStructures())return false;
        lastNativeCollision=null;
        for(var b:writes)if(overlapsNative(b.getFloorX(),b.getFloorY(),b.getFloorZ()))return true;
        for(var i:tx.tiles.local.values())if(overlapsNative(i.x(),i.y(),i.z()))return true;
        for(var i:tx.physics)if(overlapsNative(i.x(),i.y(),i.z()))return true;
        for(var e:tx.entitySpawns){var pos=e.position();if(overlapsNative((int)Math.floor(pos.getX()),(int)Math.floor(pos.getY()),(int)Math.floor(pos.getZ())))return true;}
        return false;
    }

    private TerraGenerator.BaseTerrain lastBaseTerrain;
    private int lastBaseX,lastBaseZ;
    private boolean stableReads() { return anchorSession!=null && generatorWrapper.usesImmutableBaseTerrain(); }
    private org.powernukkitx.block.BlockState stableLayer(PlacementTransaction tx,int x,int y,int z,int layer) {
        if(y<getMinHeight()||y>getMaxHeight())return BlockAir.STATE;
        var pos=new BlockVector3(x,y,z);
        // Only written state for THIS layer is authoritative. Looking up the other
        // layer from an unmodified BlockManager would fall through to mutable Level state.
        for(var cursor=tx;cursor!=null;cursor=cursor.parent)
            if(cursor.staged.isCached(pos,layer))return cursor.staged.getBlockStateAt(x,y,z,layer);
        if(level.isCached(pos,layer))return level.getBlockStateAt(x,y,z,layer);
        int cx=x>>4,cz=z>>4;
        if(lastBaseTerrain==null||cx!=lastBaseX||cz!=lastBaseZ){
            lastBaseTerrain=generatorWrapper.immutableBaseTerrainForPlacement(cx,cz);lastBaseX=cx;lastBaseZ=cz;
        }
        return lastBaseTerrain.get(x&15,y,z&15,layer);
    }

    private final AtomicLong unavailableTerrainReads = new AtomicLong();

    private final TerraGenerator generatorWrapper;
    private final BlockManager level;
    private PlacementTransaction activePlacement;
    private final CrossChunkDependencyScheduler.AnchorSession anchorSession;
    private final String worldKey;
    private final DiagnosticSink diagnostics;

    public PNXServerWorld(TerraGenerator generatorWrapper, Level level) {
        this(generatorWrapper, level, null, null, DiagnosticSink.ignoring());
    }

    public PNXServerWorld(TerraGenerator generatorWrapper, Level level,
                          CrossChunkDependencyScheduler.AnchorSession anchorSession, String worldKey) {
        this(generatorWrapper, level, anchorSession, worldKey, DiagnosticSink.ignoring());
    }

    public PNXServerWorld(TerraGenerator generatorWrapper, Level level,
                          CrossChunkDependencyScheduler.AnchorSession anchorSession, String worldKey,
                          DiagnosticSink diagnostics) {
        this.generatorWrapper = generatorWrapper;
        this.level = new BlockManager(level);
        this.anchorSession = anchorSession;
        this.worldKey = worldKey;
        this.diagnostics = Objects.requireNonNull(diagnostics, "diagnostics");
        if ((anchorSession == null) != (worldKey == null)) {
            throw new IllegalArgumentException("Anchor session and world key must be supplied together");
        }
    }

    public TerraGenerator generatorWrapper() { return generatorWrapper; }
    public Level level() { return level.getLevel(); }
    /** Number of block writes currently staged in this anchor-local manager. */
    public int stagedBlockCount() { return level.getBlocks().size(); }

    public void apply(IChunk chunk) {
        if(anchorSession!=null) anchorSession.requireDiagnosticReadyForApply();
        // The WAL owns cross-chunk writes. This stage-local manager may contain only anchor writes.
        // Never force-load a neighbouring chunk from this generation worker; Stage18 applies WAL projections.
        List<Block> finalWrites = level.getBlocks();
        for (Block block : finalWrites) {
            if (block.getChunkX() != chunk.getX() || block.getChunkZ() != chunk.getZ()) {
                throw new IllegalStateException("Cross-chunk Terra writes reached PNX apply before journal integration");
            }
        }
        if (anchorSession != null) {
            // All feature stages have finished and every staged write is already in
            // the WAL. BlockManager would create default tiles for losing holders,
            // or close a foreign tile overwritten by an early inert block. Defer
            // both cases to the authoritative winner preflight; never remove or
            // rewrite an actor here.
            deferJournaledBlockEntities(level, finalWrites, chunk);
        }
        level.applySubChunkUpdate();
    }

    /** Compatibility entry for the existing native validation witness. */
    static void deferJournaledBeds(BlockManager manager, Iterable<Block> finalWrites) {
        deferJournaledBlockEntities(manager, finalWrites, null);
    }

    /** Remove pending writes only, never actors, NBT, or already-applied states. */
    static void deferJournaledBlockEntities(BlockManager manager, Iterable<Block> finalWrites, IChunk anchor) {
        for (Block block : finalWrites) {
            if (block.layer == 0 && (block instanceof BlockEntityHolder<?>
                    || (anchor != null && anchor.getTile(block.getFloorX() & 15,
                    block.getFloorY(), block.getFloorZ() & 15) != null))) {
                manager.unsetBlockStateAt(block);
            }
        }
    }

    /** Begin a root feature placement. Structures without a static or runtime-bounded profile are rejected before staging. */
    @Override
    public PlacementGuardHost.PlacementScope beginPlacement(String featureId, String structureId,
                                                             Vector3Int origin, Rotation rotation) {
        if (activePlacement != null) {
            throw new IllegalStateException("A root Terra placement is already active on this world adapter");
        }
        if ("blank".equals(structureId)) {
            return PlacementGuardHost.PlacementScope.rejected();
        }
        ScriptBoundsProfile profile;
        try {
            profile = OrigenBoundsCatalog.resolveRuntimeProfile(featureId, structureId);
            if (profile == OrigenBoundsCatalog.boundedFallbackProfile()) {
                publishUnsupported(featureId, structureId, origin,
                        "No audited bounds profile in world " + worldKey + "; placement skipped (fail-closed)");
                return PlacementGuardHost.PlacementScope.rejected();
            }
        } catch (IllegalArgumentException invalidId) {
            publishUnsupported(featureId, structureId, origin,
                    "Structure has no usable identifier in world " + worldKey + "; placement skipped");
            return PlacementGuardHost.PlacementScope.rejected();
        }
        Bounds3i.QuarterTurn turn = switch (rotation) {
            case NONE -> Bounds3i.QuarterTurn.NONE;
            // Terra 6.6.1's CW_90 uses the same quarter-turn convention as the bounds guard.
            case CW_90 -> Bounds3i.QuarterTurn.COUNTERCLOCKWISE_90;
            case CW_180 -> Bounds3i.QuarterTurn.HALF;
            case CCW_90 -> Bounds3i.QuarterTurn.CLOCKWISE_90;
        };
        PlacementRuntimeGuard guard = new PlacementRuntimeGuard(profile, origin.getX(), origin.getY(), origin.getZ(), turn);
        PlacementGuardContext.Scope guardScope = PlacementGuardContext.installRoot(guard);
        CrossChunkDependencyScheduler.PlacementTicket journalTicket = null;
        try {
            journalTicket = anchorSession == null ? null : anchorSession.beginPlacement();
            PlacementKey journalKey = anchorSession == null ? null : new PlacementKey(worldKey, level.getSeed(),
                    anchorSession.anchor(), featureId, structureId,
                    origin.getX(), origin.getY(), origin.getZ(), turn.ordinal(), journalTicket.ordinal());
            PlacementTransaction root = new PlacementTransaction(featureId, structureId,
                    origin.getX(), origin.getY(), origin.getZ(), guard, new BlockManager(level.getLevel()),
                    null, new StagedTiles(null), new ArrayList<>(), new ArrayList<>(), guardScope,
                    Thread.currentThread(), journalTicket, journalKey, new FloatingSiteAdmission(stableReads(),structureId));
            PlacementGuardHost.PlacementScope placementScope = scopeFor(root, true);
            activePlacement = root;
            return placementScope;
        } catch (RuntimeException | Error setupFailure) {
            // Installing the thread-local root guard precedes journal ticket acquisition.
            // If acquisition/key construction fails, do not leak either resource into the
            // next feature placement running on this generation worker.
            if (journalTicket != null) {
                try {
                    journalTicket.abort();
                } catch (RuntimeException | Error cleanupFailure) {
                    setupFailure.addSuppressed(cleanupFailure);
                }
            }
            try {
                guard.abort();
            } catch (RuntimeException | Error cleanupFailure) {
                setupFailure.addSuppressed(cleanupFailure);
            }
            try {
                guardScope.close();
            } catch (RuntimeException | Error cleanupFailure) {
                setupFailure.addSuppressed(cleanupFailure);
            }
            throw setupFailure;
        }
    }


    private void publishUnsupported(String featureId, String structureId, Vector3Int origin, String message) {
        diagnostics.publish(new GenerationDiagnostic(Instant.now(), GenerationDiagnostic.Severity.WARNING,
                "terra_populate", featureId, structureId,
                new ChunkPos(origin.getX() >> 4, origin.getZ() >> 4), origin.getX(), origin.getY(), origin.getZ(),
                message, "none"));
    }

    /** Nested TerraScript structures are savepoints under the same root guard and envelope. */
    @Override
    public PlacementGuardHost.PlacementScope beginNestedPlacement(String structureId) {
        PlacementTransaction parent = requirePlacement();
        if (structureId == null || !parent.guard.profile().allowsNestedStructure(structureId)) {
            return PlacementGuardHost.PlacementScope.rejected();
        }
        PlacementTransaction child = new PlacementTransaction(parent.featureId, structureId,
                parent.originX, parent.originY, parent.originZ, parent.guard, new BlockManager(level.getLevel()), parent,
                new StagedTiles(parent.tiles), new ArrayList<>(), new ArrayList<>(), null, parent.owner,
                parent.journalTicket, parent.journalKey, parent.floatingAdmission);
        activePlacement = child;
        return scopeFor(child, false);
    }

    private PlacementGuardHost.PlacementScope scopeFor(PlacementTransaction transaction, boolean root) {
        return new PlacementGuardHost.PlacementScope() {
            private final PlacementScopeLifecycle lifecycle = new PlacementScopeLifecycle(
                    transaction.owner, () -> activePlacement == transaction);

            @Override public boolean accepted() { return !lifecycle.finished() && activePlacement == transaction; }

            @Override
            public boolean commit() {
                if (!lifecycle.beginCompletion()) return false;
                try {
                PlacementRuntimeGuard.Snapshot guardState = transaction.guard.snapshot();
                if (guardState.state() != PlacementRuntimeGuard.State.OPEN) {
                    String reason = transaction.guard.failureReason();
                    abort();
                    if (reason != null) {
                        throw new IllegalStateException("Placement guard rejected " + transaction.featureId + "/"
                                + transaction.structureId + ": " + reason);
                    }
                    return false;
                }
                if (transaction.floatingAdmission.refused()) {
                    if(root){
                        // No partial historical island can reach the durable WAL or
                        // local anchor when any final placement site was obstructed.
                        if(transaction.journalTicket!=null)transaction.journalTicket.abort();
                        transaction.guard.complete();
                    }
                    finish();
                    return true;
                }
                if (!root) {
                    try {
                        transaction.parent.staged.merge(transaction.staged);
                        transaction.tiles.mergeInvalidations();
                        for (BlockEntityIntent intent : transaction.tiles.local.values()) {
                            recordBlockEntityIntent(transaction.parent, intent);
                        }
                        transaction.parent.physics.addAll(transaction.physics);
                        transaction.parent.entitySpawns.addAll(transaction.entitySpawns);
                    } catch (RuntimeException | Error nestedMergeFailure) {
                        // A nested merge mutates several parent collections. If any step fails,
                        // poison the shared root guard so partially merged child state can never
                        // be committed by the parent scope.
                        try {
                            transaction.guard.abort();
                        } catch (RuntimeException | Error guardFailure) {
                            nestedMergeFailure.addSuppressed(guardFailure);
                        }
                        throw nestedMergeFailure;
                    }
                    finish();
                    return true;
                }
                if (transaction.journalTicket != null) {
                    var finalWrites = transaction.staged.getBlocks();
                    if(overlapsProtectedNative(transaction,finalWrites)){
                        long refused=NATIVE_STRUCTURE_REFUSALS.incrementAndGet();
                        if(refused==1||refused%1024==0)log.info("Native structure piece reservation refused Terra root count={} native={} feature={} structure={} origin=({}, {}, {})",
                                refused,lastNativeCollision,transaction.featureId,transaction.structureId,transaction.originX,transaction.originY,transaction.originZ);
                        // A deliberate protected-site no-op is a successful transaction
                        // completion, not a population failure. Exactly the same ticket
                        // abort/guard completion as an empty ore attempt; no WAL or local
                        // writes, tile or entity intent can escape the rejected root.
                        transaction.journalTicket.abort();
                        transaction.guard.complete();
                        finish();
                        return true;
                    }
                    var finalIntents = new ArrayList<>(transaction.tiles.local.values());
                    reconcileTileIntents(finalIntents, finalWrites);
                    transaction.tiles.local.clear();
                    for (var intent : finalIntents) transaction.tiles.put(intent);
                    captureDefaultBlockEntityIntents(transaction, finalWrites);
                }
                int anchorChunkX = transaction.originX >> 4;
                int anchorChunkZ = transaction.originZ >> 4;
                if (transaction.journalTicket == null) {
                    // Legacy construction remains fail-closed until the PopulateStage journal service is supplied.
                    if (!transaction.tiles.local.isEmpty() || !transaction.physics.isEmpty()
                            || !transaction.entitySpawns.isEmpty()) { abort(); return false; }
                    for (Block block : transaction.staged.getBlocks()) {
                        if (block.getChunkX() != anchorChunkX || block.getChunkZ() != anchorChunkZ) {
                            abort();
                            return false;
                        }
                    }
                    level.merge(transaction.staged);
                } else if (transaction.staged.getBlocks().isEmpty()
                        && transaction.tiles.local.isEmpty() && transaction.physics.isEmpty()
                        && transaction.entitySpawns.isEmpty()) {
                    transaction.journalTicket.abort();
                } else {
                    // Ordinary mode durably commits first. Only the explicitly marked stable
                    // diagnostic can stage until the anchor drain. Neither path publishes here.
                    // Only anchor-local writes enter this stage's BlockManager;
                    // cross-chunk writes are left for the Stage18 journal applier after its barrier.
                    try {
                        List<EntitySpawnIntent> entityIntents = new ArrayList<>(transaction.entitySpawns.size());
                        for (int ordinal = 0; ordinal < transaction.entitySpawns.size(); ordinal++) {
                            entityIntents.add(transaction.entitySpawns.get(ordinal).toIntent(transaction.journalKey, ordinal));
                        }
                        if(generatorWrapper.usesAnchorGrouping()) {
                            PnxPlacementCommitter.stageDiagnostic(transaction.journalTicket, transaction.journalKey,
                                    transaction.staged, List.copyOf(transaction.tiles.local.values()), transaction.physics, entityIntents,
                                    generatorWrapper.dependencyReach());
                        } else PnxPlacementCommitter.commit(transaction.journalTicket, transaction.journalKey,
                                transaction.staged, List.copyOf(transaction.tiles.local.values()), transaction.physics, entityIntents,
                                generatorWrapper.dependencyReach());
                    } catch (IOException | RuntimeException | Error journalFailure) {
                        try {
                            if (!CrossChunkDependencyScheduler.isJournalFailure(journalFailure))
                                diagnostics.publish(GenerationDiagnostic.failure("terra_populate", transaction.featureId,
                                    transaction.structureId, new ChunkPos(anchorChunkX, anchorChunkZ),
                                    transaction.originX, transaction.originY, transaction.originZ, journalFailure));
                        } catch (RuntimeException | Error diagnosticFailure) {
                            journalFailure.addSuppressed(diagnosticFailure);
                        }
                        try {
                            abort();
                        } catch (RuntimeException | Error cleanupFailure) {
                            journalFailure.addSuppressed(cleanupFailure);
                        }
                        if (journalFailure instanceof IOException ioFailure) {
                            throw new IllegalStateException("Failed to durably commit Terra placement", ioFailure);
                        }
                        if (journalFailure instanceof RuntimeException runtimeFailure) throw runtimeFailure;
                        throw (Error) journalFailure;
                    }
                    BlockManager anchorWrites = new BlockManager(level.getLevel());
                    for (Block block : transaction.staged.getBlocks()) {
                        if (block.getChunkX() == anchorChunkX && block.getChunkZ() == anchorChunkZ) {
                            anchorWrites.setBlockStateAt(block.getFloorX(), block.getFloorY(), block.getFloorZ(),
                                    block.layer, block.getBlockState());
                        }
                    }
                    level.merge(anchorWrites);
                }
                transaction.guard.complete();
                int committedWrites = transaction.staged.getBlocks().size();
                if (committedWrites > 0 || !transaction.tiles.local.isEmpty()
                        || !transaction.physics.isEmpty() || !transaction.entitySpawns.isEmpty()) {
                    long count = COMMITTED_PLACEMENTS.incrementAndGet();
                    if (count == 1 || count % 1024 == 0) {
                        log.info("[PNX-Terra] Structure placement progress count={}", count);
                    }
                    log.debug("[PNX-Terra] Structure placement {} feature={} structure={} origin=({}, {}, {}) writes={} blockEntities={} physics={} entities={}",
                            generatorWrapper.usesAnchorGrouping() ? "anchor-local staged" : "durably committed", transaction.featureId, transaction.structureId,
                            transaction.originX, transaction.originY, transaction.originZ,
                            committedWrites, transaction.tiles.local.size(),
                            transaction.physics.size(), transaction.entitySpawns.size());
                }
                finish();
                return true;
                } catch (RuntimeException | Error commitFailure) {
                    if (!lifecycle.finished()) {
                        try {
                            abort();
                        } catch (RuntimeException | Error cleanupFailure) {
                            commitFailure.addSuppressed(cleanupFailure);
                        }
                    }
                    throw commitFailure;
                }
            }

            @Override
            public void abort() {
                if (!lifecycle.beginCompletion()) return;
                if (root && transaction.guard.snapshot().state() != PlacementRuntimeGuard.State.COMPLETED) {
                    transaction.guard.abort();
                }
                try {
                    if (root && transaction.journalTicket != null) transaction.journalTicket.abort();
                } finally {
                    finish();
                }
            }

            @Override public void close() { abort(); }

            private void finish() {
                lifecycle.finish();
                activePlacement = transaction.parent;
                if (root) transaction.guardScope.close();
            }
        };
    }

    @Override
    public void setBlockState(int x, int y, int z, BlockState blockState, boolean physics) {
        PlacementTransaction tx = requirePlacement();
        PNXBlockEntityState blockEntityState = blockState instanceof PNXBlockEntityState state ? state : null;
        BlockState nativeState = blockEntityState == null ? blockState : blockEntityState.base();
        var wrapped = nativeState instanceof PNXBlockStateDelegate.Waterlogged state ? state : null;
        var innerBlockState = (wrapped != null ? wrapped.base() : (PNXBlockStateDelegate) nativeState).innerBlockState();
        BlockEntityIntent inlineIntent = null;
        if (blockEntityState != null) {
            Block block = innerBlockState.toBlock();
            if (!(block instanceof BlockEntityHolder<?> holder) || holder.getBlockEntityClass() == null
                    || holder.getBlockEntityType() == null) {
                throw new IllegalArgumentException("Inline Sponge NBT is attached to a block without a registered PNX BlockEntity: "
                        + innerBlockState.getIdentifier());
            }
            try {
                CompoundTag tag = SpongeSnbtParser.parseCompound(blockEntityState.snbt());
                tag = PnxStructureLoot.resolve(tx.journalKey, x, y, z, holder.getBlockEntityType(), tag);
                inlineIntent = PnxBlockEntityNbtCodec.toIntent(x, y, z, holder.getBlockEntityType(), tag);
            } catch (IOException failure) {
                throw new IllegalStateException("Could not stage inline Sponge BlockEntity NBT at "
                        + x + "," + y + "," + z, failure);
            }
        }

        tx.guard.beforeWrite(x, y, z);
        if(tx.floatingAdmission.refused())return;
        Block old = readOldBlock(tx, x, y, z);
        String oldBaseId = old.getId();
        BlockVector3 stagedPosition = new BlockVector3(x, y, z);
        boolean layerOneAvailable = stableReads() || tx.staged.isCached(stagedPosition, 1)
                || level.getLevel().isChunkLoaded(x >> 4, z >> 4);
        org.powernukkitx.block.BlockState immutableFluid=stableReads()?stableLayer(tx,x,y,z,1):null;
        String oldLayerOneId = immutableFluid!=null?immutableFluid.getIdentifier():layerOneAvailable
                ? tx.staged.getBlockIdAt(x, y, z, 1) : "minecraft:air";
        if(tx.floatingAdmission.active()){
            boolean alreadyOwnStaged=false;
            for(var cursor=tx;cursor!=null;cursor=cursor.parent)
                if(cursor.staged.isCached(stagedPosition,0)){alreadyOwnStaged=true;break;}
            if(!tx.floatingAdmission.allowsWrite(alreadyOwnStaged,oldBaseId,oldLayerOneId))return;
        }
        if (physics) tx.physics.add(new PhysicsIntent(x, y, z, true));
        boolean oldLayerOneFluid = isWaterIdentifier(oldLayerOneId);
        boolean oldBaseFluid = isWaterIdentifier(oldBaseId);
        boolean previousFluid = oldLayerOneFluid || oldBaseFluid;

        String identifier = innerBlockState.getIdentifier();
        boolean intrinsicWaterPlant = isIntrinsicWaterPlant(identifier);
        boolean explicitWaterlogged = false;
        boolean hasWaterloggedProperty = false;
        for (var property : innerBlockState.getBlockPropertyValues()) {
            if ("waterlogged".equals(property.getPropertyType().getName())) {
                hasWaterloggedProperty = true;
                explicitWaterlogged = Boolean.parseBoolean(String.valueOf(property.getValue()));
                break;
            }
        }
        if (wrapped != null) {
            hasWaterloggedProperty = true;
            explicitWaterlogged = wrapped.waterlogged();
        }
        boolean supportsWaterlogging = !hasWaterloggedProperty && previousFluid
                && innerBlockState.toBlock().getWaterloggingLevel() > 0;
        boolean waterlogged = WaterLayerPolicy.selectWaterlogged(
                hasWaterloggedProperty ? explicitWaterlogged : null, supportsWaterlogging, previousFluid);

        byte[] canonicalWaterState = null;
        if (intrinsicWaterPlant || waterlogged) {
            try {
                var waterState = PNXProtoChunk.water;
                if (wrapped != null && wrapped.waterState() != null) {
                    waterState = wrapped.waterState();
                } else if (oldLayerOneFluid) {
                    waterState = immutableFluid!=null?immutableFluid:tx.staged.getBlockStateAt(x, y, z, 1);
                } else if (oldBaseFluid) {
                    waterState = old.getBlockState();
                }
                canonicalWaterState = PnxBlockStateCodec.encode(waterState);
            } catch (IOException invalidWaterState) {
                throw new IllegalStateException("Could not encode the canonical/preserved PNX water state", invalidWaterState);
            }
        }

        WaterLayerPolicy.Result water = WaterLayerPolicy.resolve(identifier,
                intrinsicWaterPlant, waterlogged, canonicalWaterState);
        boolean newStateIsLiquid = isWaterIdentifier(identifier);
        tx.tiles.beforeBaseWrite(stagedPosition, innerBlockState);
        tx.staged.setBlockStateAt(x, y, z, innerBlockState);
        if (inlineIntent != null) recordBlockEntityIntent(tx, inlineIntent);
        if (water.writeWaterLayer() && !newStateIsLiquid) {
            try {
                tx.staged.setBlockStateAt(x, y, z, 1, PnxBlockStateCodec.decode(water.canonicalWaterState()));
            } catch (IOException invalidWaterState) {
                throw new IllegalStateException("Could not decode canonical PNX water layer state", invalidWaterState);
            }
        } else if (oldLayerOneFluid) {
            // Clear stale liquid only; preserve unrelated Bedrock layer-one content.
            tx.staged.setBlockStateAt(x, y, z, 1, BlockAir.STATE);
        }
    }

    private static boolean isWaterIdentifier(String identifier) {
        return Objects.equals(identifier, BlockID.WATER)
                || Objects.equals(identifier, BlockID.FLOWING_WATER);
    }

    private static boolean isIntrinsicWaterPlant(String identifier) {
        return Objects.equals(identifier, BlockID.KELP)
                || "minecraft:seagrass".equals(identifier)
                || "minecraft:tall_seagrass".equals(identifier);
    }

    private Block readOldBlock(PlacementTransaction tx, int x, int y, int z) {
        if(stableReads()){
            tx.guard.beforeImplicitWriteRead(x,y,z,true);
            return stableLayer(tx,x,y,z,0).toBlock();
        }
        BlockVector3 position = new BlockVector3(x, y, z);
        PlacementTransaction cachedIn = findCached(tx, position);
        boolean inBatch = level.isCached(position);
        boolean loaded = level.getLevel().isChunkLoaded(x >> 4, z >> 4);
        if (cachedIn != null) {
            tx.guard.beforeImplicitWriteRead(x, y, z, true);
            return cachedIn.staged.getCachedBlock(x, y, z);
        }
        if (inBatch) {
            tx.guard.beforeImplicitWriteRead(x, y, z, true);
            return level.getCachedBlock(x, y, z);
        }
        if (loaded) {
            tx.guard.beforeImplicitWriteRead(x, y, z, true);
            return level.getBlockIfCachedOrLoaded(x, y, z);
        }
        // A cross-chunk WAL write may be staged before its target chunk is loaded.
        // Do not force-load it and do not guess its fluid state: use AIR only as the
        // water-preservation heuristic's unknown sentinel. With no known old fluid,
        // no layer-one mutation is staged; the target's existing fluid layer is retained.
        tx.guard.beforeDeferredWriteInspection(x, y, z);
        return BlockAir.STATE.toBlock();
    }

    @Override
    public Entity spawnEntity(double x, double y, double z, EntityType entityType) {
        PlacementTransaction tx = requirePlacement();
        tx.guard.beforeEntitySpawn((int) Math.floor(x), (int) Math.floor(y), (int) Math.floor(z));
        if (tx.journalTicket == null || tx.journalKey == null) {
            throw new IllegalStateException("Entity spawning requires the durable placement journal");
        }
        Object handle = entityType == null ? null : entityType.getHandle();
        if (!(handle instanceof String identifier)
                || !identifier.matches("[a-z0-9_.-]+:[a-z0-9_./-]+")) {
            throw new IllegalArgumentException("Terra entity type must expose a canonical namespaced PNX identifier");
        }
        PNXStagedEntityDelegate staged = new PNXStagedEntityDelegate(identifier, x, y, z, this, tx.guard);
        tx.entitySpawns.add(staged);
        return staged;
    }

    @Override
    public BlockState getBlockState(int x, int y, int z) {
        PlacementTransaction tx = activePlacement;
        if(stableReads()){
            if(tx!=null){
                if(Thread.currentThread()!=tx.owner)throw new IllegalStateException("Placement accessed from another thread");
                tx.guard.beforeRead(x,y,z,true);
            } else if(y<getMinHeight()||y>getMaxHeight())throw new IllegalArgumentException("Terrain scan outside world height: "+y);
            return PNXBlockStateDelegate.fromLayers(stableLayer(tx,x,y,z,0),stableLayer(tx,x,y,z,1));
        }
        if (tx == null) {
            // Terra's PatternLocator/MatchPattern performs read-only terrain scans before
            // a feature has selected an origin and opened its guarded placement scope.
            // PNX DimensionData exposes an inclusive maximum Y; permit only in-range, already-loaded reads here.
            if (y < getMinHeight() || y > getMaxHeight()) {
                throw new IllegalArgumentException("Terrain scan outside world height: " + y);
            }
            if (!level.getLevel().isChunkLoaded(x >> 4, z >> 4)) {
                // Terra's PatternLocator/MatchPattern may inspect one or more blocks
                // beyond the current chunk while choosing a feature origin. Generation
                // workers must never force-load or synchronously wait for another chunk:
                // that can deadlock the async generation pool. Treat unavailable
                // neighboring terrain as AIR for this read-only probe, and keep the
                // placement/write path strictly guarded below. This can conservatively
                // reject a boundary feature, but it cannot abort the whole chunk or
                // mutate/load an unrelated chunk.
                long misses = unavailableTerrainReads.incrementAndGet();
                if (misses <= 8 || (misses & (misses - 1)) == 0) {
                    log.warn("[PNX-Terra] Terrain scan skipped unavailable neighbor block ({}, {}, {}) chunk=({}, {}) misses={}",
                            x, y, z, x >> 4, z >> 4, misses);
                }
                return PNXAdapter.adapt(BlockAir.STATE);
            }
            return PNXBlockStateDelegate.fromLayers(level.getBlockIfCachedOrLoaded(x, y, z).getBlockState(),
                    level.getBlockStateAt(x, y, z, 1));
        }
        if (Thread.currentThread() != tx.owner) {
            throw new IllegalStateException("Placement accessed from another thread");
        }
        BlockVector3 position = new BlockVector3(x, y, z);
        PlacementTransaction cachedIn = findCached(tx, position);
        boolean inBatch = level.isCached(position);
        boolean loaded = level.getLevel().isChunkLoaded(x >> 4, z >> 4);
        if (cachedIn == null && !inBatch && !loaded) {
            // Never force-load or fail a root placement for a read-only probe into an
            // unavailable neighbor. The guard still enforces the declared read envelope
            // and read budget; AIR is a conservative unknown-terrain result.
            tx.guard.beforeUnavailableRead(x, y, z);
            return PNXAdapter.adapt(BlockAir.STATE);
        }
        tx.guard.beforeRead(x, y, z, true);
        if (cachedIn != null) return PNXBlockStateDelegate.fromLayers(
                cachedIn.staged.getCachedBlock(x, y, z).getBlockState(), cachedIn.staged.getBlockStateAt(x, y, z, 1));
        if (inBatch) return PNXBlockStateDelegate.fromLayers(
                level.getCachedBlock(x, y, z).getBlockState(), level.getBlockStateAt(x, y, z, 1));
        return PNXBlockStateDelegate.fromLayers(level.getBlockIfCachedOrLoaded(x, y, z).getBlockState(),
                level.getBlockStateAt(x, y, z, 1));
    }

    private PlacementTransaction findCached(PlacementTransaction from, BlockVector3 position) {
        for (PlacementTransaction cursor = from; cursor != null; cursor = cursor.parent) {
            if (cursor.staged.isCached(position)) return cursor;
        }
        return null;
    }

    private PlacementTransaction requirePlacement() {
        PlacementTransaction tx = activePlacement;
        if (tx == null) throw new IllegalStateException("Terra block operation outside a guarded root placement");
        if (Thread.currentThread() != tx.owner) throw new IllegalStateException("Placement accessed from another thread");
        return tx;
    }

    @Override
    public BlockEntity getBlockEntity(int x, int y, int z) {
        if (y < getMinHeight() || y > getMaxHeight())
            throw new IllegalArgumentException("Block entity read outside world height: " + y);
        PlacementTransaction transaction = activePlacement;
        if (transaction != null) {
            if (Thread.currentThread() != transaction.owner)
                throw new IllegalStateException("Block entity read from another thread during placement");
            BlockVector3 position = new BlockVector3(x, y, z);
            PlacementTransaction cachedIn = findCached(transaction, position);
            boolean inBatch = level.isCached(position);
            boolean loaded = !stableReads() && level.getLevel().isChunkLoaded(x >> 4, z >> 4);
            transaction.guard.beforeRead(x, y, z, stableReads() || cachedIn != null || inBatch || loaded);
            Block block = cachedIn != null ? cachedIn.staged.getCachedBlock(x, y, z)
                    : inBatch ? level.getCachedBlock(x, y, z)
                    : loaded ? level.getBlockIfCachedOrLoaded(x, y, z) : null;
            if ((cachedIn != null || inBatch) && block instanceof BlockEntityHolder<?> holder) {
                Class<? extends org.powernukkitx.blockentity.BlockEntity> blockEntityClass = holder.getBlockEntityClass();
                if (blockEntityClass != null) {
                    String type = holder.getBlockEntityType();
                    var pending = transaction.tiles.lookup(position);
                    CompoundTag initial;
                    try { initial = pending == null ? new CompoundTag() : PnxBlockEntityNbtCodec.fromIntent(pending); }
                    catch (IOException invalid) { throw new IllegalStateException("Invalid staged tile read", invalid); }
                    var lease = transaction.tiles.observe(position, type);
                    java.util.function.Consumer<BlockEntityIntent> sink = intent -> {
                        if (activePlacement != transaction || transaction.tiles.leases.get(position) != lease)
                            throw new IllegalStateException("Stale staged tile handle after replacement or scope exit");
                        recordBlockEntityIntent(transaction, intent);
                    };
                    if (BlockEntitySign.class.isAssignableFrom(blockEntityClass)) {
                        return new PNXStagedSignDelegate(x, y, z, type, PNXAdapter.adapt(block.getBlockState()),
                                initial, sink);
                    }
                    if (BlockEntityMobSpawner.class.isAssignableFrom(blockEntityClass)) {
                        return new PNXStagedMobSpawnerDelegate(x, y, z, type, PNXAdapter.adapt(block.getBlockState()),
                                initial, sink);
                    }
                    if (BlockEntityInventoryHolder.class.isAssignableFrom(blockEntityClass)) {
                        int inventorySize = stagedInventorySize(blockEntityClass);
                        return new PNXStagedContainerDelegate(x, y, z, type, PNXAdapter.adapt(block.getBlockState()),
                                initial, inventorySize, null,
                                sink);
                    }
                }
            }
            // A staged non-holder (or unsupported holder) shadows any live actor from this
            // coordinate; handing it to a worker could mutate an unrelated/obsolete tile.
            if (cachedIn != null || inBatch || transaction.tiles.invalidated.contains(position)) return null;
        }
        // Raw terrain generation contains no live tile entities. Only explicitly staged
        // placement intents are visible to a diagnostic worker, never another owner's Level tiles.
        if (stableReads()) return null;
        IChunk chunk = level.getLevel().getChunkIfLoaded(x >> 4, z >> 4);
        if (chunk == null || !chunk.isLoaded() || !chunk.isInitiated()) {
            throw new IllegalStateException("Terra requested a block entity from an unloaded/uninitiated chunk; refusing force-load at "
                    + x + "," + y + "," + z);
        }
        org.powernukkitx.blockentity.BlockEntity blockEntity = chunk.getTile(x & 15, y, z & 15);
        return blockEntity == null ? null : new PNXBlockEntityDelegate(blockEntity);
    }

    private static int stagedInventorySize(Class<? extends org.powernukkitx.blockentity.BlockEntity> type) {
        String name = type.getSimpleName().toLowerCase(java.util.Locale.ROOT);
        if (name.contains("chest") || name.contains("barrel") || name.contains("shulker")) return 27;
        if (name.contains("dispenser") || name.contains("dropper") || name.contains("crafter")) return 9;
        if (name.contains("hopper")) return 5;
        if (name.contains("brewingstand")) return 5;
        if (name.contains("furnace") || name.contains("smoker")) return 3;
        throw new UnsupportedOperationException("No safe Terra inventory size mapping for PNX BlockEntity " + type.getName());
    }

    /** Sparse tile ownership savepoint. No per-block map for ordinary stone/vegetation.
     * An intervening incompatible base invalidates old payloads/handles even if a later
     * write restores the same holder class. Abandoning a child has no effect on a parent. */
    static final class StagedTiles {
        private record Lease(String type) { }
        private final StagedTiles parent;
        final java.util.LinkedHashMap<BlockVector3,BlockEntityIntent> local = new java.util.LinkedHashMap<>();
        final HashSet<BlockVector3> invalidated = new HashSet<>();
        final HashMap<BlockVector3,Lease> leases = new HashMap<>();
        StagedTiles(StagedTiles parent) { this.parent=parent; }
        BlockEntityIntent lookup(BlockVector3 pos) {
            var value=local.get(pos);
            return value!=null || parent==null || invalidated.contains(pos) ? value : parent.lookup(pos);
        }
        private Lease lookupLease(BlockVector3 pos) {
            var value=leases.get(pos);
            return value!=null || parent==null || invalidated.contains(pos) ? value : parent.lookupLease(pos);
        }
        Lease observe(BlockVector3 pos,String type) {
            var old=leases.get(pos);if(old!=null && type.equals(old.type())) return old;
            var next=new Lease(type);leases.put(pos,next);return next;
        }
        void put(BlockEntityIntent i) {local.put(new BlockVector3(i.x(),i.y(),i.z()),i);}
        private void invalidate(BlockVector3 pos) {
            local.remove(pos);leases.remove(pos);
            if(parent!=null && (parent.lookup(pos)!=null || parent.lookupLease(pos)!=null)) invalidated.add(pos);
        }
        private static boolean accepts(Block block,String name) {
            var type=org.powernukkitx.registry.Registries.BLOCKENTITY.get(name);
            if(type==null || !name.equals(org.powernukkitx.registry.Registries.BLOCKENTITY.getSaveId(type)))
                throw new IllegalStateException("Unknown/noncanonical staged tile type: "+name);
            return block instanceof BlockEntityHolder<?> h && h.getBlockEntityClass()!=null && h.getBlockEntityClass().isAssignableFrom(type);
        }
        void beforeBaseWrite(BlockVector3 pos,org.powernukkitx.block.BlockState state) {
            var intent=lookup(pos);var lease=lookupLease(pos);
            if(intent==null && lease==null)return;
            var next=state.toBlock();
            if(intent!=null && !accepts(next,intent.type()) || lease!=null && !accepts(next,lease.type())) invalidate(pos);
        }
        void mergeInvalidations() {
            if(parent==null)throw new IllegalStateException("Root has no parent");
            for(var pos:invalidated) parent.invalidate(pos);
        }
    }

    private static void recordBlockEntityIntent(PlacementTransaction transaction, BlockEntityIntent intent) {
        transaction.guard.beforeBlockEntityIntent(intent.x(), intent.y(), intent.z());
        transaction.tiles.put(intent);
    }

    /** Reconcile only layer-zero writes actually owned by this root (including merged children).
     * Unknown/noncanonical metadata is malformed, not a stale record to silently discard.
     * An independent tile-only mutation still undergoes native holder/intent preflight. */
    static void reconcileTileIntents(List<BlockEntityIntent> intents, Iterable<Block> finalWrites) {
        if (intents.isEmpty()) return;
        var local = new HashMap<BlockVector3, BlockEntityIntent>();
        for (var intent : intents) {
            var type = org.powernukkitx.registry.Registries.BLOCKENTITY.get(intent.type());
            if (type == null || !intent.type().equals(org.powernukkitx.registry.Registries.BLOCKENTITY.getSaveId(type)))
                throw new IllegalStateException("Unknown/noncanonical staged tile type: " + intent.type());
            try { PnxBlockEntityNbtCodec.fromIntent(intent); }
            catch (IOException invalid) { throw new IllegalStateException("Invalid staged tile payload", invalid); }
            var prev = local.put(new BlockVector3(intent.x(), intent.y(), intent.z()), intent);
            if (prev != null) throw new IllegalStateException("Duplicate staged tile coordinate");
        }
        var stale = new HashSet<BlockEntityIntent>();
        for (Block block : finalWrites) {
            if (block.layer != 0) continue;
            var intent = local.get(block.asBlockVector3());
            if (intent == null) continue;
            var type = org.powernukkitx.registry.Registries.BLOCKENTITY.get(intent.type());
            if (!(block instanceof BlockEntityHolder<?> h) || h.getBlockEntityClass() == null
                    || !h.getBlockEntityClass().isAssignableFrom(type)) stale.add(intent);
        }
        intents.removeIf(stale::contains);
    }

    private static void captureDefaultBlockEntityIntents(PlacementTransaction transaction, List<Block> finalWrites) {
        for (Block block : finalWrites) {
            if (block.layer != 0 || !(block instanceof BlockEntityHolder<?> holder)) continue;
            Class<? extends org.powernukkitx.blockentity.BlockEntity> type = holder.getBlockEntityClass();
            if (type == null) throw new IllegalStateException("Journaled holder has no BlockEntity class");
            boolean alreadyStaged = transaction.tiles.lookup(block.asBlockVector3()) != null;
            if (alreadyStaged) continue;
            try {
                recordBlockEntityIntent(transaction, org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockEntityNbtCodec
                        .toIntent(block.getFloorX(), block.getFloorY(), block.getFloorZ(),
                                holder.getBlockEntityType(), new CompoundTag()));
            } catch (IOException failure) {
                throw new IllegalStateException("Could not stage default BlockEntity for Terra block at "
                        + block.getFloorX() + "," + block.getFloorY() + "," + block.getFloorZ(), failure);
            }
        }
    }

    @Override public ChunkGenerator getGenerator() { return generatorWrapper.getHandle(); }
    @Override public BiomeProvider getBiomeProvider() { return generatorWrapper.getBiomeProvider(); }
    @Override public ConfigPack getPack() { return generatorWrapper.getConfigPack(); }
    @Override public long getSeed() { return level.getSeed(); }
    @Override public int getMaxHeight() { return generatorWrapper.getDimensionData().getMaxHeight(); }
    @Override public int getMinHeight() { return generatorWrapper.getDimensionData().getMinHeight(); }
    @Override public Level getHandle() { return level.getLevel(); }
    @Override public Chunk getChunkAt(int x, int z) {
        if (stableReads()) throw new UnsupportedOperationException("Mutable chunk handles unavailable to isolated terrain-read diagnostic");
        // Level.getChunk(x,z) calls forceLoadChunk when the chunk is absent, even with create=false.
        // Terra's guarded placement path must never synchronously load a neighbour from a worker.
        IChunk chunk = level.getLevel().getChunkIfLoaded(x, z);
        if (chunk == null || !chunk.isLoaded() || !chunk.isInitiated()) {
            throw new IllegalStateException("Terra requested an unloaded/uninitiated chunk; refusing force-load at "
                    + x + "," + z);
        }
        return new PNXChunkDelegate(this, chunk);
    }

    private record PlacementTransaction(String featureId, String structureId, int originX, int originY, int originZ,
                                        PlacementRuntimeGuard guard, BlockManager staged, PlacementTransaction parent,
                                        StagedTiles tiles, List<PhysicsIntent> physics,
                                        List<PNXStagedEntityDelegate> entitySpawns,
                                        PlacementGuardContext.Scope guardScope, Thread owner,
                                        CrossChunkDependencyScheduler.PlacementTicket journalTicket, PlacementKey journalKey, FloatingSiteAdmission floatingAdmission) { }
}
