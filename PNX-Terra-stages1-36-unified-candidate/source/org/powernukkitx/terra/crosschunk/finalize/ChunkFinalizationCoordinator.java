package org.powernukkitx.terra.crosschunk.finalize;

import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.PlacementDigest;
import org.powernukkitx.terra.crosschunk.journal.PlacementJournal;
import org.powernukkitx.terra.crosschunk.journal.PlacementProjection;
import org.powernukkitx.terra.crosschunk.journal.PlacementRecord;
import org.powernukkitx.terra.crosschunk.journal.PhysicsIntent;

import java.io.IOException;

import static org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler.journalOperation;
import static org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler.journalRead;
import java.util.List;
import java.util.NavigableMap;
import java.util.Objects;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.Executor;
import java.util.function.Supplier;

/**
 * Two-phase target finalization. prepare() applies a deterministic projection after the dependency
 * barrier; persist() saves the chunk before writing the durable applied-digest acknowledgement.
 */
public final class ChunkFinalizationCoordinator<C extends ChunkFinalizationCoordinator.ChunkHandle> {
    private final String worldKey;
    private final PlacementJournal journal;
    private final Executor executor;
    private final Executor intentExecutor;

    public ChunkFinalizationCoordinator(String worldKey, PlacementJournal journal, Executor executor) {
        this(worldKey, journal, executor, executor);
    }

    /** Separate the block projection worker from PNX-owned intent application. */
    public ChunkFinalizationCoordinator(String worldKey, PlacementJournal journal, Executor executor,
                                        Executor intentExecutor) {
        if (worldKey == null || worldKey.isBlank()) throw new IllegalArgumentException("worldKey is blank");
        this.worldKey = worldKey;
        this.journal = Objects.requireNonNull(journal, "journal");
        this.executor = Objects.requireNonNull(executor, "executor");
        this.intentExecutor = Objects.requireNonNull(intentExecutor, "intentExecutor");
    }

    public CompletableFuture<Prepared<C>> prepare(ChunkPos target, CompletableFuture<Void> dependencyBarrier,
                                                   Supplier<C> loadedOnlyLookup) {
        return prepare(target, dependencyBarrier, loadedOnlyLookup, null);
    }

    /** Lighting neighbours require the final blocks, but must not acquire actor or save ownership. */
    public String projectForLighting(ChunkPos target, Supplier<C> loadedOnlyLookup) {
        C chunk = loadedOnlyLookup.get();
        validate(target, chunk);
        List<PlacementRecord> records = journalRead(journal, () -> journal.placementsFor(target));
        String digest = PlacementDigest.compute(records, target);
        if (journalRead(journal, () -> journal.isChunkApplied(worldKey, target, digest))) {
            throw new FinalizationException("Refusing to regenerate an acknowledged target without storage: " + target);
        }
        applyBlocks(target, chunk, records);
        return digest;
    }

    private static void applyBlocks(ChunkPos target, ChunkHandle chunk, List<PlacementRecord> records) {
        try {
            chunk.applyProjection(PlacementProjection.resolve(records, target));
        } catch (Exception failure) {
            throw new FinalizationException("Could not apply block projection to " + target, failure);
        }
    }

    public CompletableFuture<Prepared<C>> prepareProjected(ChunkPos target, Supplier<C> loadedOnlyLookup,
                                                           String projectedDigest) {
        return prepare(target, CompletableFuture.completedFuture(null), loadedOnlyLookup,
                Objects.requireNonNull(projectedDigest, "projectedDigest"));
    }

    private CompletableFuture<Prepared<C>> prepare(ChunkPos target, CompletableFuture<Void> dependencyBarrier,
                                                   Supplier<C> loadedOnlyLookup, String projectedDigest) {
        Objects.requireNonNull(target, "target");
        Objects.requireNonNull(dependencyBarrier, "dependencyBarrier");
        Objects.requireNonNull(loadedOnlyLookup, "loadedOnlyLookup");
        return dependencyBarrier.thenApplyAsync(ignored -> {
            C chunk = loadedOnlyLookup.get();
            validate(target, chunk);
            List<PlacementRecord> records = journalRead(journal, () -> journal.placementsFor(target));
            String digest = PlacementDigest.compute(records, target);
            if (projectedDigest != null && !projectedDigest.equals(digest)) {
                throw new FinalizationException("Projection changed before lighting promotion: " + target);
            }
            boolean alreadyApplied = journalRead(journal, () -> journal.isChunkApplied(worldKey, target, digest));
            if (!alreadyApplied && projectedDigest == null) applyBlocks(target, chunk, records);
            if (!alreadyApplied) chunk.rememberProjectedBaseWrites(records);
            // Resolve before touching actors. No decoded record graph is needed by the level queue.
            return new Pending<>(worldKey, target, digest, chunk, alreadyApplied,
                    alreadyApplied ? java.util.Collections.emptyNavigableMap()
                            : PlacementProjection.resolveBlockEntities(records, target),
                    alreadyApplied ? List.of() : PlacementProjection.resolveEntitySpawns(records, target),
                    alreadyApplied ? List.of() : PlacementProjection.resolvePhysics(records, target));
        }, executor).thenApplyAsync(pending -> {
            if (!pending.alreadyApplied) {
                try {
                    pending.chunk.applyBlockEntityIntents(pending.blockEntities);
                    pending.chunk.applyEntitySpawnIntents(pending.spawns);
                    if (!pending.spawns.isEmpty()) pending.chunk.prepareEntitySpawnIntentsForSave();

                    // This stage runs before PNX transitions the chunk to COMPLETE. Keep the
                    // intents staged until persist(), which runs only after that transition.
                } catch (Throwable failure) {
                    try {
                        pending.chunk.rollbackEntitySpawnIntents();
                    } catch (Throwable cleanupFailure) {
                        if (cleanupFailure != failure) failure.addSuppressed(cleanupFailure);
                    }
                    try {
                        pending.chunk.rollbackBlockEntityIntents();
                    } catch (Throwable cleanupFailure) {
                        if (cleanupFailure != failure) failure.addSuppressed(cleanupFailure);
                    }
                    if (failure instanceof Error error) throw error;
                    throw new FinalizationException("Could not stage journal intents for " + target, failure);
                }
            }
            return new Prepared<>(pending.worldKey, pending.target, pending.digest, pending.chunk,
                    pending.alreadyApplied, pending.physics);
        }, intentExecutor);
    }

    public void persist(Prepared<C> prepared, Supplier<C> loadedOnlyLookup) throws IOException {
        Objects.requireNonNull(prepared, "prepared");
        Objects.requireNonNull(loadedOnlyLookup, "loadedOnlyLookup");
        if (!worldKey.equals(prepared.worldKey)) throw new IllegalArgumentException("Prepared target belongs to another world");
        C current = loadedOnlyLookup.get();
        validate(prepared.target, current);
        if (current != prepared.chunk) throw new IOException("Target chunk instance changed before persistence: " + prepared.target);
        String currentDigest = journalOperation(journal, () -> journal.placementDigestFor(prepared.target));
        if (!currentDigest.equals(prepared.digest))
            throw new IOException("Projection changed after prepare; refusing to publish stale target " + prepared.target);
        if (journalRead(journal, () -> journal.isChunkApplied(worldKey, prepared.target, prepared.digest))) return;
        boolean durableSaved = false;
        try {
            current.saveDurably();
            durableSaved = true;
            current.confirmEntitySpawnIntents();
            current.confirmBlockEntityIntents();
            if (!prepared.physics.isEmpty()) current.applyPhysicsIntents(prepared.physics);
            journalOperation(journal, () -> journal.appendChunkApplied(worldKey, prepared.target, prepared.digest));
        } catch (Exception failure) {
            if (!durableSaved) {
                try {
                    current.rollbackEntitySpawnIntents();
                } catch (Throwable rollbackFailure) {
                    if (rollbackFailure != failure) failure.addSuppressed(rollbackFailure);
                }
            }
            throw new IOException("Target finalization failed; applied acknowledgement withheld for " + prepared.target, failure);
        }
    }

    private static void validate(ChunkPos target, ChunkHandle chunk) {
        if (chunk == null) throw new FinalizationException("Target chunk is not loaded; refusing to force-load " + target);
        if (!target.equals(chunk.position())) throw new FinalizationException("Loaded chunk lookup returned the wrong coordinates");
        if (!chunk.isLoaded() || !chunk.isGenerated() || !chunk.isInitiated())
            throw new FinalizationException("Target chunk is not loaded/generated/initiated: " + target);
    }

    public interface ChunkHandle {
        ChunkPos position();
        boolean isGenerationComplete();
        boolean isLoaded();
        boolean isGenerated();
        boolean isInitiated();
        /** Native adapters can retain a target-local write mask, never the whole records, so
         * post-lighting/presave checks do not reject unrelated, untouched native actors. */
        default void rememberProjectedBaseWrites(List<PlacementRecord> records) { }
        void applyProjection(NavigableMap<PlacementProjection.Position, PlacementProjection.Winner> projection) throws Exception;
        default void applyBlockEntityIntents(NavigableMap<PlacementProjection.Position, PlacementProjection.EntityWinner> intents) throws Exception {
            if (!intents.isEmpty()) throw new UnsupportedOperationException("Block entity intents are not supported by this chunk adapter");
        }
        default void rollbackBlockEntityIntents() { }
        default void confirmBlockEntityIntents() { }
        default void applyEntitySpawnIntents(List<org.powernukkitx.terra.crosschunk.journal.EntitySpawnIntent> intents) throws Exception {
            if (!intents.isEmpty()) throw new UnsupportedOperationException("Entity spawn intents are not supported by this chunk adapter");
        }
        default void rollbackEntitySpawnIntents() { }
        default void prepareEntitySpawnIntentsForSave() { }
        default void confirmEntitySpawnIntents() { }
        default void applyPhysicsIntents(List<org.powernukkitx.terra.crosschunk.journal.PhysicsIntent> intents) throws Exception {
            if (intents.stream().anyMatch(org.powernukkitx.terra.crosschunk.journal.PhysicsIntent::applyPhysics))
                throw new UnsupportedOperationException("Physics intents are not supported by this chunk adapter");
        }
        void saveDurably() throws Exception;
    }

    private record Pending<C extends ChunkHandle>(String worldKey, ChunkPos target, String digest,
            C chunk, boolean alreadyApplied,
            NavigableMap<PlacementProjection.Position, PlacementProjection.EntityWinner> blockEntities,
            List<org.powernukkitx.terra.crosschunk.journal.EntitySpawnIntent> spawns, List<PhysicsIntent> physics) { }

    public static final class Prepared<C extends ChunkHandle> {
        private final String worldKey;
        private final ChunkPos target;
        private final String digest;
        private final C chunk;
        private final boolean alreadyApplied;
        private final List<PhysicsIntent> physics;
        private Prepared(String worldKey, ChunkPos target, String digest, C chunk, boolean alreadyApplied,
                         List<PhysicsIntent> physics) {
            this.worldKey = worldKey; this.target = target; this.digest = digest;
            this.chunk = chunk; this.alreadyApplied = alreadyApplied; this.physics = List.copyOf(physics);
        }
        /** Exact handle mutated during prepare; persistence must retain this same handle. */
        public C chunk() { return chunk; }
        public boolean alreadyApplied() { return alreadyApplied; }
        public ChunkPos target() { return target; }
        public String digest() { return digest; }
        public String worldKey(){return worldKey;}
        /** Immutable, already-resolved winning WAL physics intents. */
        public List<PhysicsIntent> physicsIntents(){return physics;}
    }

    public static final class FinalizationException extends RuntimeException {
        private static final long serialVersionUID = 1L;
        public FinalizationException(String message) { super(message); }
        public FinalizationException(String message, Throwable cause) { super(message, cause); }
    }
}
