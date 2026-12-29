package org.powernukkitx.terra.crosschunk.finalize;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.physics.WarmPreparedNativeCheckpoint;
import org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime;
import org.powernukkitx.terra.crosschunk.runtime.PnxLevelExecutor;

/** Exact bounded group readiness at the actual post-storage-COMPLETE hook.
 * ONLY installed by a marked disposable fixture with independently authored
 * final terrain. Not a general production group selection/effect predictor;
 * no enabling unsafe rich-content groups. */
public final class FixtureWarmGroupPublication implements PnxGenerationJournalRuntime.FixtureGroupPublication {
    @FunctionalInterface public interface IndependentFinalTerrain {Map<ChunkPos,String> predict(Map<ChunkPos,Chunk> exact)throws Exception;}
    private final Level level;
    private final PnxGenerationJournalRuntime runtime;
    private final List<ChunkPos> requested;
    private final Set<ChunkPos> owners;
    private final IndependentFinalTerrain predictor;
    private record Arrival(IChunk nativeOwner,CompletableFuture<Void> result){}
    private final Map<ChunkPos,Arrival> arrivals=new TreeMap<>();
    private final Set<ChunkPos> demanded=new TreeSet<>();
    private boolean scheduled,started,terminal;
    private long deadline;
    private WarmPreparedNativeCheckpoint.Held checkpoint;
    private volatile org.powernukkitx.level.OwnedNormalUpdateBatch nativeBatch;
    private Map<ChunkPos,String> finalTerrain;
    private FixtureWarmGroupPublication(Level level,PnxGenerationJournalRuntime runtime,List<ChunkPos> requested,
            Set<ChunkPos> owners,IndependentFinalTerrain predictor){
        this.level=level;this.runtime=runtime;this.requested=requested;this.owners=owners;this.predictor=predictor;
    }
    /** Scope is marked by the separate native fixture runner, not accessible
     * as a config switch for ordinary worlds. */
    public static FixtureWarmGroupPublication install(Level level,PnxGenerationJournalRuntime runtime,
            Collection<ChunkPos> requested,Collection<ChunkPos> owners,IndependentFinalTerrain predictor)throws IOException{
        if(!Boolean.getBoolean("pnxterra.privategroup.nativeHookTest")||!Files.readString(Path.of(".pnxterra-private-group-fixture"))
                .equals("private-group-fixture-v1\n"+Path.of("").toRealPath()+"\n")
                ||!level.getServer().isPrimaryThread()||level.getServer().isLevelThreadMode()
                ||!level.getServer().getOnlinePlayers().isEmpty()||!level.getPlayers().isEmpty())
            throw new IOException("Marked native fixture required for grouped post-storage hook");
        var group=new FixtureWarmGroupPublication(level,runtime,List.copyOf(requested),Set.copyOf(owners),Objects.requireNonNull(predictor));
        if(group.requested.isEmpty()||!group.owners.containsAll(group.requested))throw new IOException("Fixture requested roots not in exact owners");
        runtime.installFixtureGroupPublication(group.owners,group);
        return group;
    }
    @Override public CompletableFuture<Void> offer(IChunk storageComplete){
        var target=new ChunkPos(storageComplete.getX(),storageComplete.getZ());Arrival arrival;boolean wake=false;
        synchronized(this){
            if(terminal||!owners.contains(target)||!(storageComplete instanceof Chunk c)
                    ||!c.isGenerationComplete()||!c.isGenerationPublicationPending()||c.isAvailable())
                return CompletableFuture.failedFuture(new IOException("Unexpected fixture group storage-COMPLETE callback "+target));
            var previous=arrivals.get(target);
            if(previous!=null)return previous.nativeOwner()==storageComplete?previous.result():CompletableFuture.failedFuture(new IOException("Fixture group owner replaced"));
            arrival=new Arrival(storageComplete,new CompletableFuture<>());arrivals.put(target,arrival);
            if(!scheduled&&!started){scheduled=true;wake=true;}
            if(deadline==0)deadline=System.nanoTime()+TimeUnit.SECONDS.toNanos(150);
        }
        if(wake)try{PnxLevelExecutor.forLevel(level).execute(this::advance);}catch(Throwable failure){fail(failure);}
        return arrival.result();
    }
    private void advance(){
        try{
            Map<ChunkPos,Arrival> ready;List<ChunkPos> missing=new ArrayList<>();
            synchronized(this){
                scheduled=false;if(terminal||started)return;
                ready=Map.copyOf(arrivals);
                for(var p:new TreeSet<>(owners))if(!ready.containsKey(p)&&demanded.add(p))missing.add(p);
            }
            if(level.isClosing()||System.nanoTime()-deadline>=0)throw new IOException("Fixture group readiness expired");
            if(ready.size()!=owners.size()){
                for(var p:missing){
                    // Not the current callback's COMPLETE future. Request missing
                    // neighbor progress and observe failure only, NEVER join/get.
                    level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE).whenComplete((c,failure)->{
                        if(failure!=null)fail(failure);
                        else {
                            boolean escaped;
                            synchronized(FixtureWarmGroupPublication.this){escaped=!terminal&&!arrivals.containsKey(p);}
                            if(escaped)fail(new IOException("Neighbor published without fixture group callback "+p));
                        }
                    });
                }
                level.getScheduler().scheduleDelayedTask(()->{
                    synchronized(this){if(terminal||started||scheduled)return;scheduled=true;}
                    advance();
                },10);
                return;
            }
            synchronized(this){if(terminal||started)return;started=true;}
            var closure=runtime.snapshotPreparedClosure(requested);
            if(!closure.plan().hasCompleteDirectClosure()||!Set.copyOf(closure.plan().owners()).equals(owners)
                    ||!closure.prepared().keySet().equals(owners))
                throw new IOException("Actual prepared closure differs from declared fixture owners");
            var physical=new TreeMap<ChunkPos,Chunk>();
            for(var e:ready.entrySet()){
                var p=e.getKey();var c=(Chunk)e.getValue().nativeOwner();
                if(level.getPhysicalChunkIfLoaded(p.x(),p.z())!=c||!(closure.prepared().get(p).chunk() instanceof PnxChunkHandle handle)||handle.chunk()!=c)
                    throw new IOException("Exact callback/prepared handle mismatch "+p);
                physical.put(p,c);
            }
            var claim=runtime.claimPreparedClosure(closure);
            try{
                finalTerrain=Map.copyOf(predictor.predict(Map.copyOf(physical)));
                checkNotTerminal();
                checkpoint=WarmPreparedNativeCheckpoint.arm(level,runtime,claim);
                checkNotTerminal();
                nativeBatch=checkpoint.startDryNativeEffects();
                checkNotTerminal();
            }catch(Throwable failure){
                if(!claim.nativeCheckpointStarted())try{claim.close();}catch(RuntimeException cleanup){failure.addSuppressed(cleanup);}
                throw failure;
            }
            System.out.printf("FIXTURE_GROUP_ACTUAL_HOOK_READY owners=%d demanded=%d%n",owners.size(),demanded.size());
            level.getScheduler().scheduleDelayedTask(this::poll,1);
        }catch(Throwable failure){fail(failure);}
    }
    private void poll(){
        try{
            checkNotTerminal();
            if(level.isClosing()||System.nanoTime()-deadline>=0)throw new IOException("Fixture group native effect deadline");
            if(!checkpoint.readyToSettle()){level.getScheduler().scheduleDelayedTask(this::poll,1);return;}
            var settled=checkpoint.settleDryNativeEffects(finalTerrain);
            runtime.finishFixtureGroupPublication(this);
            List<Arrival> complete;
            synchronized(this){if(terminal)throw new IOException("Fixture group already failed");complete=List.copyOf(arrivals.values());}
            for(var a:complete){
                var c=(Chunk)a.nativeOwner();
                if(!c.isGenerationPublicationPending()||c.isAvailable()||c.hasPersistentGenerationPublicationHold())
                    throw new IOException("Warm group escaped before actual Core hook completion");
            }
            synchronized(this){if(terminal)throw new IOException("Fixture group already failed");terminal=true;}
            System.out.printf("FIXTURE_GROUP_ACTUAL_HOOK_ACKED owners=%d effects=%s%n",owners.size(),settled.effectsSha256());
            // Only actual Core completeChunk continuation may confirm and publish.
            complete.forEach(a->a.result().complete(null));
        }catch(Throwable failure){fail(failure);}
    }
    private synchronized void checkNotTerminal()throws IOException{
        if(terminal)throw new IOException("Fixture group cancelled before native progress");
    }
    @Override public void cancelForLevelClose(){fail(new CancellationException("Fixture group Level closing"));}
    private void fail(Throwable failure){
        List<Arrival> pending;
        synchronized(this){if(terminal)return;terminal=true;pending=List.copyOf(arrivals.values());}
        var batch=nativeBatch;if(batch!=null)batch.close();
        pending.forEach(a->a.result().completeExceptionally(failure));
        System.err.println("FIXTURE_GROUP_ACTUAL_HOOK_FAILURE "+failure);
    }
}
