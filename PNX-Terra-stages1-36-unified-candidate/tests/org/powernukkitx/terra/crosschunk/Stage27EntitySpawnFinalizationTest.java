package org.powernukkitx.terra.crosschunk;

import org.powernukkitx.terra.crosschunk.finalize.ChunkFinalizationCoordinator;
import org.powernukkitx.terra.crosschunk.journal.*;
import java.nio.file.Files;
import java.util.*;
import java.util.concurrent.*;

public final class Stage27EntitySpawnFinalizationTest {
    public static void main(String[] args) throws Exception {
        var target=new ChunkPos(0,0); var key=new PlacementKey("world",3,target,"f","origen:bee_nest",0,64,0,0,0);
        var spawn=new EntitySpawnIntent(EntitySpawnIntent.deterministicUuid(key.stableId(),0),"minecraft:bee",1.5,65,1.5,0,0,new byte[0]);
        try(var journal=new PlacementJournal(Files.createTempDirectory("stage27-finalize").resolve("world.wal"))) {
            journal.appendPlacement(new PlacementRecord(key,List.of(),List.of(),List.of(),List.of(spawn)));
            var fake=new FakeChunk(); var tasks=new ArrayList<Runnable>();
            var coordinator=new ChunkFinalizationCoordinator<FakeChunk>("world",journal,Runnable::run,tasks::add);
            var future=coordinator.prepare(target,CompletableFuture.completedFuture(null),()->fake);
            if(future.isDone() || tasks.size()!=1) throw new AssertionError("spawn work did not wait for Level executor");
            tasks.remove(0).run(); var prepared=future.join();
            if(fake.spawnCount!=1 || fake.saved || fake.confirmCount!=0) throw new AssertionError("spawn must be staged until the chunk is finalized");
            if(!fake.phases.equals(List.of("apply", "chunk-save-stage")))
                throw new AssertionError("entity staging ran in the wrong order: " + fake.phases);
            coordinator.persist(prepared,()->fake);
            if(!fake.saved || fake.confirmCount!=1) throw new AssertionError("spawn was not saved and confirmed after chunk finalization");
            if(!fake.phases.equals(List.of("apply", "chunk-save-stage", "durable-save", "activate")))
                throw new AssertionError("entity activation crossed the durable-save boundary in the wrong order: " + fake.phases);
            if(!journal.isChunkApplied("world",target,prepared.digest())) throw new AssertionError("durable target was not acknowledged");
            var crashTarget = new ChunkPos(1,0);
            var crashKey = new PlacementKey("world",3,crashTarget,"f","origen:bee_nest",16,64,0,0,1);
            var crashSpawn = new EntitySpawnIntent(EntitySpawnIntent.deterministicUuid(crashKey.stableId(),0),"minecraft:bee",17.5,65,1.5,0,0,new byte[0]);
            journal.appendPlacement(new PlacementRecord(crashKey,List.of(),List.of(),List.of(),List.of(crashSpawn)));
            var crashChunk = new FakeChunk(1,0); crashChunk.failAfterConfirm=true;
            var crashTasks = new ArrayList<Runnable>();
            var crashCoordinator = new ChunkFinalizationCoordinator<FakeChunk>("world",journal,Runnable::run,crashTasks::add);
            var crashFuture = crashCoordinator.prepare(crashTarget,CompletableFuture.completedFuture(null),()->crashChunk);
            crashTasks.remove(0).run();
            var crashPrepared = crashFuture.join();
            try { crashCoordinator.persist(crashPrepared,()->crashChunk); throw new AssertionError("simulated post-save interruption was ignored"); }
            catch(java.io.IOException expected) { }
            // Simulate process death after the durable chunk save and entity activation,
            // but before the WAL's applied-digest acknowledgement.
            if(journal.isChunkApplied("world",crashTarget,crashPrepared.digest())) throw new AssertionError("test setup unexpectedly acknowledged before simulated crash");
            FakeChunk reopenedChunk = FakeChunk.reopened(crashChunk);
            var replayTasks = new ArrayList<Runnable>();
            var replayCoordinator = new ChunkFinalizationCoordinator<FakeChunk>("world",journal,Runnable::run,replayTasks::add);
            var replayFuture = replayCoordinator.prepare(crashTarget,CompletableFuture.completedFuture(null),()->reopenedChunk);
            if(replayFuture.isDone() || replayTasks.size()!=1) throw new AssertionError("recovery replay did not use the Level executor");
            replayTasks.remove(0).run();
            var replayPrepared = replayFuture.join();
            if(reopenedChunk.spawnCount!=0 || reopenedChunk.confirmCount!=0 || reopenedChunk.persistedSpawns.size()!=1)
                throw new AssertionError("recovery duplicated or reactivated an entity already committed to chunk storage");
            replayCoordinator.persist(replayPrepared,()->reopenedChunk);
            if(!journal.isChunkApplied("world",crashTarget,replayPrepared.digest())) throw new AssertionError("replayed spawn digest not acknowledged after durable save");
            if(reopenedChunk.persistedSpawns.size()!=1) throw new AssertionError("recovery duplicated persisted entity UUID");
            var failTarget=new ChunkPos(2,0);
            var failKey=new PlacementKey("world",3,failTarget,"f","origen:bee_nest",32,64,0,0,2);
            var failSpawn=new EntitySpawnIntent(EntitySpawnIntent.deterministicUuid(failKey.stableId(),0),"minecraft:bee",33.5,65,1.5,0,0,new byte[0]);
            journal.appendPlacement(new PlacementRecord(failKey,List.of(),List.of(),List.of(),List.of(failSpawn)));
            var failedChunk=new FakeChunk(2,0); failedChunk.failSave=true;
            var failedTasks=new ArrayList<Runnable>();
            var failedCoordinator=new ChunkFinalizationCoordinator<FakeChunk>("world",journal,Runnable::run,failedTasks::add);
            var failedFuture=failedCoordinator.prepare(failTarget,CompletableFuture.completedFuture(null),()->failedChunk);
            failedTasks.remove(0).run();
            var failedPrepared=failedFuture.join();
            try { failedCoordinator.persist(failedPrepared,()->failedChunk); throw new AssertionError("failed entity save accepted"); }
            catch(java.io.IOException expected) { }
            if(failedChunk.spawnCount!=0 || failedChunk.rollbackCount!=1) throw new AssertionError("failed durable save did not roll back entity registrations");
        }
        System.out.println("Stage27EntitySpawnFinalizationTest: PASS");
    }
    private static final class FakeChunk implements ChunkFinalizationCoordinator.ChunkHandle {
        int spawnCount,rollbackCount,confirmCount; boolean saved,failSave,failAfterConfirm; final int chunkX,chunkZ; final List<String> phases=new ArrayList<>();
        final Set<java.util.UUID> persistedSpawns=new HashSet<>(), stagedSpawns=new HashSet<>(), activeSpawns=new HashSet<>();
        FakeChunk(){this(0,0);} FakeChunk(int chunkX,int chunkZ){this.chunkX=chunkX;this.chunkZ=chunkZ;}
        static FakeChunk reopened(FakeChunk previous) {
            FakeChunk reopened = new FakeChunk(previous.chunkX,previous.chunkZ);
            reopened.persistedSpawns.addAll(previous.persistedSpawns);
            reopened.activeSpawns.addAll(previous.activeSpawns);
            reopened.saved = true;
            return reopened;
        }
        public ChunkPos position(){return new ChunkPos(chunkX,chunkZ);} public boolean isGenerationComplete(){return true;} public boolean isLoaded(){return true;} public boolean isGenerated(){return true;} public boolean isInitiated(){return true;}
        public void applyProjection(NavigableMap<PlacementProjection.Position,PlacementProjection.Winner> p) { }
        public void applyEntitySpawnIntents(List<EntitySpawnIntent> intents) {
            for(EntitySpawnIntent intent:intents) if(!persistedSpawns.contains(intent.stableUuid())) {
                if(stagedSpawns.add(intent.stableUuid())) spawnCount++;
            }
            phases.add("apply");
        }
        public void prepareEntitySpawnIntentsForSave(){phases.add("chunk-save-stage");}
        public void rollbackEntitySpawnIntents(){rollbackCount++;stagedSpawns.clear();spawnCount=0;}
        public void confirmEntitySpawnIntents(){
            if(!stagedSpawns.isEmpty()) {
                confirmCount++; activeSpawns.addAll(stagedSpawns); phases.add("activate");
                if(failAfterConfirm) throw new IllegalStateException("simulated interruption after activation");
            }
            stagedSpawns.clear();
        }
        public void saveDurably() throws java.io.IOException {
            phases.add("durable-save");
            if(failSave)throw new java.io.IOException("simulated save failure");
            persistedSpawns.addAll(stagedSpawns);
            saved=true;
        }
    }
}
