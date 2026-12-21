package org.powernukkitx.terra.crosschunk;

import org.powernukkitx.terra.crosschunk.finalize.ChunkFinalizationCoordinator;
import org.powernukkitx.terra.crosschunk.journal.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;

public final class Stage25IntentFinalizationTest {
    public static void main(String[] args) throws Exception {
        Path wal=Files.createTempDirectory("pnx-stage25-").resolve("finalize.wal");
        ChunkPos target=new ChunkPos(0,0);
        PlacementKey key=new PlacementKey("world",1,target,"feature","structure",0,64,0,0,1);
        try {
            new PlacementRecord(key, List.of(),
                    List.of(new BlockEntityIntent(1,64,1,"Chest",new byte[]{2}),
                            new BlockEntityIntent(1,64,1,"Chest",new byte[]{3})),
                    List.of(), List.of());
            throw new AssertionError("duplicate BlockEntity coordinates inside one placement accepted");
        } catch (IllegalArgumentException expected) { }
        PlacementRecord record=new PlacementRecord(key,List.of(new BlockWrite(0,64,0,0,new byte[]{1})),
                List.of(new BlockEntityIntent(1,64,1,"Chest",new byte[]{2})),
                List.of(new PhysicsIntent(0,64,0,true)));
        try(PlacementJournal journal=new PlacementJournal(wal)){
            journal.appendPlacement(record);
            ChunkFinalizationCoordinator<FakeChunk> coordinator=new ChunkFinalizationCoordinator<>("world",journal,Runnable::run);
            FakeChunk unsupported=new FakeChunk(false);
            boolean failed=false;
            try { coordinator.prepare(target,CompletableFuture.completedFuture(null),()->unsupported).join(); }
            catch(CompletionException expected){failed=true;}
            check(failed,"adapter without entity support fails closed");
            check(!journal.isChunkApplied("world",target,PlacementDigest.compute(journal.placementsFor(target),target)),"unsupported intents never acknowledged");
            FakeChunk supported=new FakeChunk(true);
            List<Runnable> levelTasks=new ArrayList<>();
            ChunkFinalizationCoordinator<FakeChunk> splitCoordinator =
                    new ChunkFinalizationCoordinator<>("world",journal,Runnable::run,levelTasks::add);
            String projected = splitCoordinator.projectForLighting(target, () -> supported);
            check(supported.blocks == 1 && supported.entities == 0 && !supported.saved && levelTasks.isEmpty(),
                    "a passive neighbour only supplies the lighting projection");
            check(!journal.isChunkApplied("world",target,projected), "passive target cannot be acknowledged");
            try {
                splitCoordinator.prepareProjected(target, () -> supported, "different").join();
                throw new AssertionError("a changed projection was promoted");
            } catch (CompletionException expected) {
                check(expected.getCause() instanceof ChunkFinalizationCoordinator.FinalizationException,
                        "projection mismatch must fail before any actor work");
            }
            CompletableFuture<ChunkFinalizationCoordinator.Prepared<FakeChunk>> prepareFuture =
                    splitCoordinator.prepareProjected(target, () -> supported, projected);
            check(supported.blocks==1&&supported.entities==0&&supported.physics==0,
                    "block projection runs before PNX-owned intent executor");
            check(!prepareFuture.isDone()&&levelTasks.size()==1,
                    "finalization waits asynchronously for PNX-owned intent execution");
            levelTasks.remove(0).run();
            var prepared=prepareFuture.join();
            check(supported.blocks==1&&supported.entities==1&&supported.physics==0,
                    "blocks and BlockEntities stage before PNX marks generation complete");
            check(!supported.saved&&supported.confirmed==0,
                    "staged BlockEntities remain rollbackable until the post-completion save");
            splitCoordinator.persist(prepared,()->supported);
            check(supported.saved&&supported.confirmed==1&&supported.physics==1,
                    "complete target is saved before physics dispatch and applied acknowledgement");
            check(journal.isChunkApplied("world",target,prepared.digest()),
                    "post-completion save precedes the WAL acknowledgement");
            FakeChunk reopened = FakeChunk.reopened(supported);
            var replayFuture = splitCoordinator.prepare(target,CompletableFuture.completedFuture(null),()->reopened);
            check(!replayFuture.isDone()&&levelTasks.size()==1,
                    "BlockEntity recovery replay remains serialized on the Level executor");
            levelTasks.remove(0).run();
            var replayPrepared = replayFuture.join();
            check(reopened.entities==0&&reopened.persistedBlockEntities.size()==1,
                    "recovery recognizes the persisted intent hash instead of registering a duplicate BlockEntity");
            splitCoordinator.persist(replayPrepared,()->reopened);
            check(journal.isChunkApplied("world",target,replayPrepared.digest()),
                    "reopened BlockEntity data retains its applied acknowledgement");
            check(reopened.persistedBlockEntities.size()==1,
                    "recovery leaves exactly one persisted BlockEntity at the target position");
            check(supported.saved,"chunk persisted after complete intent application");
            ChunkPos failureTarget = new ChunkPos(1,0);
            PlacementKey failureKey = new PlacementKey("world",1,failureTarget,"feature-failure","structure",16,64,0,0,1);
            journal.appendPlacement(new PlacementRecord(failureKey,List.of(new BlockWrite(16,64,0,0,new byte[]{3}))));
            ChunkFinalizationCoordinator<FakeChunk> failureCoordinator = new ChunkFinalizationCoordinator<>("world",journal,Runnable::run);
            FakeChunk saveFailure = new FakeChunk(true,1,0);
            saveFailure.failSave = true;
            var failedPrepared = failureCoordinator.prepare(failureTarget,CompletableFuture.completedFuture(null),()->saveFailure).join();
            boolean saveRejected=false;
            try { failureCoordinator.persist(failedPrepared,()->saveFailure); } catch (java.io.IOException expected) { saveRejected=true; }
            check(saveRejected, "durable save failure propagates");
            check(!journal.isChunkApplied("world",failureTarget,failedPrepared.digest()), "failed durable save cannot publish digest acknowledgement");
            saveFailure.failSave = false;
            failureCoordinator.persist(failedPrepared,()->saveFailure);
            check(journal.isChunkApplied("world",failureTarget,failedPrepared.digest()),
                    "retained prepared target can retry and acknowledge after the chunk save succeeds");
            ChunkPos beFailureTarget = new ChunkPos(2,0);
            PlacementKey beFailureKey = new PlacementKey("world",1,beFailureTarget,"feature-be-failure","structure",32,64,0,0,1);
            journal.appendPlacement(new PlacementRecord(beFailureKey,List.of(new BlockWrite(32,64,0,0,new byte[]{4})),
                    List.of(new BlockEntityIntent(33,64,1,"Chest",new byte[]{5})),List.of()));
            FakeChunk beSaveFailure = new FakeChunk(true,2,0);
            beSaveFailure.failSave = true;
            ChunkFinalizationCoordinator<FakeChunk> beFailureCoordinator =
                    new ChunkFinalizationCoordinator<>("world",journal,Runnable::run);
            var bePrepared = beFailureCoordinator.prepare(beFailureTarget,
                    CompletableFuture.completedFuture(null),()->beSaveFailure).join();
            boolean beSaveRejected=false;
            try { beFailureCoordinator.persist(bePrepared,()->beSaveFailure); }
            catch (java.io.IOException expected) { beSaveRejected=true; }
            check(beSaveRejected&&beSaveFailure.rollbackCount==0&&beSaveFailure.entities==1,
                    "failed post-completion save withholds the acknowledgement and retains staged BlockEntities for retry");
            beSaveFailure.failSave = false;
            beFailureCoordinator.persist(bePrepared,()->beSaveFailure);
            check(journal.isChunkApplied("world",beFailureTarget,bePrepared.digest())
                            && beSaveFailure.persistedBlockEntities.size()==1,
                    "BlockEntity retry durably saves one payload before acknowledging the target");
        }
        System.out.println("Stage25IntentFinalizationTest: PASS");
    }
    private static final class FakeChunk implements ChunkFinalizationCoordinator.ChunkHandle {
        private final boolean supports; private final int chunkX,chunkZ; int blocks,entities,physics; int rollbackCount,confirmed; boolean saved; boolean failSave;
        final Map<String,Integer> persistedBlockEntities=new HashMap<>(), stagedBlockEntities=new HashMap<>();
        FakeChunk(boolean supports){this(supports,0,0);}
        FakeChunk(boolean supports,int chunkX,int chunkZ){this.supports=supports;this.chunkX=chunkX;this.chunkZ=chunkZ;}
        static FakeChunk reopened(FakeChunk previous) {
            FakeChunk reopened=new FakeChunk(previous.supports,previous.chunkX,previous.chunkZ);
            reopened.persistedBlockEntities.putAll(previous.persistedBlockEntities);
            reopened.saved=true;
            return reopened;
        }
        public ChunkPos position(){return new ChunkPos(chunkX,chunkZ);} public boolean isGenerationComplete(){return true;} public boolean isLoaded(){return true;}
        public boolean isGenerated(){return true;} public boolean isInitiated(){return true;}
        public void applyProjection(NavigableMap<PlacementProjection.Position,PlacementProjection.Winner> p){blocks=p.size();}
        public void applyBlockEntityIntents(NavigableMap<PlacementProjection.Position,PlacementProjection.EntityWinner> p){
            if(!supports&&!p.isEmpty())throw new UnsupportedOperationException();
            for(var entry:p.entrySet()) {
                var intent=entry.getValue().intent();
                String key=entry.getKey().toString()+":"+intent.type();
                int payloadHash=Arrays.hashCode(intent.payload());
                Integer persistedHash=persistedBlockEntities.get(key);
                if(persistedHash!=null) {
                    if(persistedHash.intValue()!=payloadHash) throw new IllegalStateException("persisted BlockEntity intent hash conflicts at "+key);
                    continue;
                }
                Integer stagedHash=stagedBlockEntities.putIfAbsent(key,payloadHash);
                if(stagedHash!=null&&stagedHash.intValue()!=payloadHash)
                    throw new IllegalStateException("staged BlockEntity intent hash conflicts at "+key);
                if(stagedHash==null) entities++;
            }
        }
        public void applyPhysicsIntents(List<PhysicsIntent> p){if(!supports&&!p.isEmpty())throw new UnsupportedOperationException();physics=p.size();}
        public void rollbackBlockEntityIntents(){rollbackCount++;stagedBlockEntities.clear();entities=0;}
        public void confirmBlockEntityIntents(){confirmed++;stagedBlockEntities.clear();}
        public void saveDurably() throws java.io.IOException {
            if(failSave)throw new java.io.IOException("simulated durable write failure");
            persistedBlockEntities.putAll(stagedBlockEntities);
            saved=true;
        }
    }
    private static void check(boolean value,String message){if(!value)throw new AssertionError(message);}

}
