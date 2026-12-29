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
import org.powernukkitx.terra.crosschunk.physics.NativeFrontierCheckpoint;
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
    private final Set<ChunkPos> owners,boundary,expected;
    private final Object frontierToken=new Object();
    private final Map<ChunkPos,Chunk> frontierPins=new TreeMap<>();
    private PnxGenerationJournalRuntime.PreparedGroupClaim activeClaim;
    private final IndependentFinalTerrain predictor;
    private record Arrival(IChunk nativeOwner,CompletableFuture<Void> result){}
    private final Map<ChunkPos,Arrival> arrivals=new TreeMap<>();
    private final Set<ChunkPos> demanded=new TreeSet<>();
    private boolean scheduled,started,terminal;
    private long deadline;
    private WarmPreparedNativeCheckpoint.Held checkpoint;
    private NativeFrontierCheckpoint.WarmLease warmEnvelope;
    private volatile org.powernukkitx.level.OwnedNormalUpdateBatch nativeBatch;
    private Map<ChunkPos,String> finalTerrain;
    private FixtureWarmGroupPublication(Level level,PnxGenerationJournalRuntime runtime,List<ChunkPos> requested,
            Set<ChunkPos> owners,Set<ChunkPos> boundary,IndependentFinalTerrain predictor){
        this.level=level;this.runtime=runtime;this.requested=requested;this.owners=owners;this.boundary=boundary;
        var all=new TreeSet<>(owners);all.addAll(boundary);this.expected=Set.copyOf(all);this.predictor=predictor;
    }
    /** Scope is marked by the separate native fixture runner, not accessible
     * as a config switch for ordinary worlds. */
    public static FixtureWarmGroupPublication install(Level level,PnxGenerationJournalRuntime runtime,
            Collection<ChunkPos> requested,Collection<ChunkPos> owners,IndependentFinalTerrain predictor)throws IOException{
        return install(level,runtime,requested,owners,List.of(),predictor);
    }
    public static FixtureWarmGroupPublication install(Level level,PnxGenerationJournalRuntime runtime,
            Collection<ChunkPos> requested,Collection<ChunkPos> owners,Collection<ChunkPos> boundary,IndependentFinalTerrain predictor)throws IOException{
        if(!Boolean.getBoolean("pnxterra.privategroup.nativeHookTest")||!Files.readString(Path.of(".pnxterra-private-group-fixture"))
                .equals("private-group-fixture-v1\n"+Path.of("").toRealPath()+"\n")
                ||!level.getServer().isPrimaryThread()||level.getServer().isLevelThreadMode()
                ||!level.getServer().getOnlinePlayers().isEmpty()||!level.getPlayers().isEmpty())
            throw new IOException("Marked native fixture required for grouped post-storage hook");
        var group=new FixtureWarmGroupPublication(level,runtime,List.copyOf(requested),Set.copyOf(owners),Set.copyOf(boundary),Objects.requireNonNull(predictor));
        if(group.requested.isEmpty()||!group.owners.containsAll(group.requested))throw new IOException("Fixture requested roots not in exact owners");
        if(group.boundary.isEmpty())runtime.installFixtureGroupPublication(group.owners,group);
        else runtime.installFixtureBoundaryPublication(group.owners,group.boundary,group);
        return group;
    }
    @Override public CompletableFuture<Void> offer(IChunk storageComplete){
        var target=new ChunkPos(storageComplete.getX(),storageComplete.getZ());Arrival arrival;boolean wake=false;
        synchronized(this){
            if(terminal||!expected.contains(target)||!(storageComplete instanceof Chunk c)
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
                for(var p:new TreeSet<>(expected))if(!ready.containsKey(p)&&demanded.add(p))missing.add(p);
            }
            if(level.isClosing()||System.nanoTime()-deadline>=0)throw new IOException("Fixture group readiness expired");
            if(ready.size()!=expected.size()){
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
            Map<ChunkPos,org.powernukkitx.terra.crosschunk.finalize.ChunkFinalizationCoordinator.Prepared<?>> exactPrepared=new TreeMap<>();
            PnxGenerationJournalRuntime.PreparedGroupClaim claim;
            if(boundary.isEmpty()){
                var closure=runtime.snapshotPreparedClosure(requested);
                if(!closure.plan().hasCompleteDirectClosure()||!Set.copyOf(closure.plan().owners()).equals(owners)||!closure.prepared().keySet().equals(owners))
                    throw new IOException("Actual prepared closure differs from declared fixture owners");
                exactPrepared.putAll(closure.prepared());claim=runtime.claimPreparedClosure(closure);
            }else{
                var closure=runtime.snapshotPreparedBoundaryClosure(requested);
                if(!closure.plan().complete()||!closure.owners().keySet().equals(owners)||!closure.boundary().keySet().equals(boundary))
                    throw new IOException("Actual prepared boundary closure differs from declared fixture envelope");
                exactPrepared.putAll(closure.owners());exactPrepared.putAll(closure.boundary());claim=runtime.claimPreparedBoundaryClosure(closure);
            }
            activeClaim=claim;
            try{
                var physical=new TreeMap<ChunkPos,Chunk>();
                for(var e:ready.entrySet()){
                    var p=e.getKey();var c=(Chunk)e.getValue().nativeOwner();
                    if(level.getPhysicalChunkIfLoaded(p.x(),p.z())!=c||!(exactPrepared.get(p).chunk() instanceof PnxChunkHandle handle)||handle.chunk()!=c)
                        throw new IOException("Exact callback/prepared handle mismatch "+p);
                    if(owners.contains(p))physical.put(p,c);
                    else {
                        c.pinWarmGenerationCheckpoint(frontierToken);
                        try{level.retainGenerationTask(c.getIndex());frontierPins.put(p,c);}
                        catch(Throwable failure){c.unpinWarmGenerationCheckpoint(frontierToken);throw failure;}
                    }
                }
                verifyBoundaryPins();claim.verifyPinnedBoundary();
                finalTerrain=Map.copyOf(predictor.predict(Map.copyOf(physical)));
                checkNotTerminal();
                if(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeOnlyTest")){
                    if(boundary.isEmpty())throw new IOException("Marked native envelope requires exterior");
                    NativeFrontierCheckpoint.Recorder recorder=(receipt,members)->{
                        StringBuilder data=new StringBuilder(receipt.encode()).append('\n');
                        for(var e:new TreeMap<>(members).entrySet()){
                            var m=e.getValue();data.append(e.getKey().x()).append('\t').append(e.getKey().z()).append('\t').append(m.terrain());
                            for(var t:List.of(m.ticks().scheduled(),m.ticks().random()))data.append('\t').append(t.count()).append('\t').append(t.clock()).append('\t').append(t.nativeIdentity()).append('\t').append(t.delayIdentity());
                            data.append('\n');
                        }
                        Files.writeString(Path.of("native-envelope-pending.tsv"),data,StandardOpenOption.CREATE_NEW);
                    };
                    if(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeWarmTest")){
                        warmEnvelope=NativeFrontierCheckpoint.armWarmFixture(level,runtime,claim,frontierPins,frontierToken,recorder);
                        nativeBatch=warmEnvelope.start();
                        level.getScheduler().scheduleDelayedTask(this::pollWarmEnvelope,1);
                        return;
                    }
                    var proof=NativeFrontierCheckpoint.armFixture(level,runtime,claim,frontierPins,frontierToken,recorder);
                    System.out.printf("FIXTURE_NATIVE_ENVELOPE_PENDING_DURABLE owners=%d boundary=%d rawCells=%d ACK=0%n",owners.size(),boundary.size(),proof.cells());
                    return;
                }
                if(Boolean.getBoolean("pnxterra.privategroup.boundaryReceiptOnlyTest")){
                    if(boundary.isEmpty())throw new IOException("Marked boundary receipt requires an exterior");
                    checkpoint=WarmPreparedNativeCheckpoint.armBoundaryReceiptOnly(level,runtime,claim,(receipt,ticks)->{
                        StringBuilder data=new StringBuilder(receipt.encode()).append('\n');
                        for(var e:new TreeMap<>(ticks).entrySet()){
                            var q=e.getValue();data.append(e.getKey().x()).append('\t').append(e.getKey().z());
                            for(var t:List.of(q.scheduled(),q.random()))data.append('\t').append(t.count()).append('\t').append(t.clock()).append('\t').append(t.nativeIdentity()).append('\t').append(t.delayIdentity());
                            data.append('\n');
                        }
                        Files.writeString(Path.of("boundary-pending-proof.tsv"),data,StandardOpenOption.CREATE_NEW);
                    });
                    verifyBoundaryPins();claim.verifyPinnedBoundary();var proof=checkpoint.verify();
                    if(runtime.journal().stats().appliedChunkCount()!=0)throw new IOException("Receipt-only fixture manufactured ACK");
                    System.out.printf("FIXTURE_V4_BOUNDARY_PENDING_DURABLE owners=%d boundary=%d rawCells=%d ACK=0%n",owners.size(),boundary.size(),proof.inspectedCells());
                    return; // controlled fixture termination, no public COMPLETE
                }
                checkpoint=WarmPreparedNativeCheckpoint.arm(level,runtime,claim);
                checkNotTerminal();verifyBoundaryPins();claim.verifyPinnedBoundary();
                nativeBatch=checkpoint.startDryNativeEffects();
                checkNotTerminal();
            }catch(Throwable failure){
                if(!claim.nativeCheckpointStarted()){
                    try{releaseBoundaryPins();}catch(RuntimeException cleanup){failure.addSuppressed(cleanup);}
                    try{claim.close();}catch(RuntimeException cleanup){failure.addSuppressed(cleanup);}
                }
                throw failure;
            }
            System.out.printf("FIXTURE_GROUP_ACTUAL_HOOK_READY owners=%d demanded=%d boundary=%d%n",owners.size(),demanded.size(),boundary.size());
            level.getScheduler().scheduleDelayedTask(this::poll,1);
        }catch(Throwable failure){fail(failure);}
    }
    private void pollWarmEnvelope(){
        try{
            checkNotTerminal();
            if(level.isClosing()||System.nanoTime()-deadline>=0)throw new IOException("Warm native envelope effect deadline");
            if(!warmEnvelope.ready()){level.getScheduler().scheduleDelayedTask(this::pollWarmEnvelope,1);return;}
            org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt phase;
            if(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidCaptureTest")){
                var captured=warmEnvelope.verifyLiquidCaptureFixture();
                var rows=new ArrayList<String>();
                for(var i:captured)rows.add(i.x()+"\t"+i.y()+"\t"+i.z()+"\t"+i.layer()+"\t"+i.delay()+"\t"+i.priority()+"\t"+i.checkBlockWhenUpdate()+"\t"+HexFormat.of().formatHex(org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec.encode(i.state())));
                Collections.sort(rows);var expected=new ArrayList<>(Files.readAllLines(Path.of("native-liquid-expected.tsv")));Collections.sort(expected);
                int directExpected=24+(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeWaterloggedCaptureTest")?expected.size():0);
                if(rows.isEmpty()||!rows.equals(expected)||nativeBatch.drained().join()!=directExpected||nativeBatch.synchronousCascadesDrained().join()!=0||nativeBatch.actorCascadesProcessed()!=0)
                    throw new IOException("Native liquid captured schedule differs from independent expected multiset");
                Files.write(Path.of("native-liquid-captured.tsv"),rows,StandardOpenOption.CREATE_NEW);
                if(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidSealTest")){
                    var sealed=warmEnvelope.sealLiquidFixture(finalTerrain,captured);
                    int count=sealed.finalTicks().values().stream().mapToInt(t->t.scheduled().count()).sum();
                    System.out.printf("FIXTURE_WARM_NATIVE_LIQUID_SETTLED_PASS direct=%d intents=%d scheduled=%d nativeCells=2359296 ACK=0 all held pins=12 effects=%s%n",directExpected,rows.size(),count,sealed.phase().effectsSha256());
                    if(!Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidReleaseTest"))return; // marked held checkpoint only.
                    phase=warmEnvelope.completeLiquidFixture(sealed);
                }else {
                    System.out.printf("FIXTURE_WARM_NATIVE_LIQUID_CAPTURE_PASS direct=%d intents=%d nativeCells=2359296 rawLiveBaseline=12 ACK=0 all held pins=12 no queue change or settlement%n",directExpected,rows.size());
                    return; // controlled fixture termination; explicitly no callback publication.
                }
            }else phase=warmEnvelope.complete(finalTerrain);
            for(var c:frontierPins.values())level.releaseGenerationTask(c.getIndex());
            frontierPins.clear();
            runtime.finishFixtureGroupPublication(this);
            List<Arrival> complete;
            synchronized(this){if(terminal)throw new IOException("Warm envelope already failed");complete=List.copyOf(arrivals.values());}
            for(var a:complete){var c=(Chunk)a.nativeOwner();
                if(!c.isGenerationPublicationPending()||c.isAvailable()||c.hasPersistentGenerationPublicationHold()||c.hasGenerationCheckpointPin())
                    throw new IOException("Warm native envelope escaped before actual Core hook completion");
            }
            synchronized(this){if(terminal)throw new IOException("Warm envelope already failed");terminal=true;}
            System.out.printf("FIXTURE_WARM_NATIVE_ENVELOPE_ACKED owners=%d boundary=%d ACK=%d effects=%s%n",owners.size(),boundary.size(),expected.size(),phase.effectsSha256());
            complete.forEach(a->a.result().complete(null));
        }catch(Throwable failure){fail(failure);}
    }
    private void poll(){
        try{
            checkNotTerminal();
            if(level.isClosing()||System.nanoTime()-deadline>=0)throw new IOException("Fixture group native effect deadline");
            if(!checkpoint.readyToSettle()){level.getScheduler().scheduleDelayedTask(this::poll,1);return;}
            verifyBoundaryPins();activeClaim.verifyPinnedBoundary();
            var settled=checkpoint.settleDryNativeEffects(finalTerrain);
            verifyBoundaryPins();releaseBoundaryPins();
            if(boundary.isEmpty())runtime.finishFixtureGroupPublication(this);
            else {
                // No boundary mutation by this group. Its ordinary individual
                // persistence starts only after actual group ACK/release and
                // exact frontier reservation cleanup. The same original Core
                // callbacks remain pending; no public future is awaited.
                runtime.releaseFixtureBoundaryPublication(this,boundary);
                for(var p:new TreeSet<>(boundary)){
                    var c=arrivals.get(p).nativeOwner();
                    if(!runtime.scheduleTargetPersistence(p))throw new IOException("Boundary ordinary persistence unavailable "+p);
                    try{PnxCrossChunkFinalizer.persistTarget(runtime,level,c);}
                    finally{runtime.clearScheduledTargetPersistence(p);}
                }
                System.out.printf("FIXTURE_GROUP_BOUNDARY_RELEASED ordinary=%d groupOwners=%d%n",boundary.size(),owners.size());
            }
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
    private void verifyBoundaryPins()throws IOException{
        if(!frontierPins.keySet().equals(boundary))throw new IOException("Incomplete native frontier pin");
        for(var e:frontierPins.entrySet())if(level.getPhysicalChunkIfLoaded(e.getKey().x(),e.getKey().z())!=e.getValue()
                ||!e.getValue().matchesWarmGenerationCheckpoint(frontierToken,null))throw new IOException("Native read-only frontier changed "+e.getKey());
    }
    private void releaseBoundaryPins(){
        for(var it=frontierPins.entrySet().iterator();it.hasNext();){var c=it.next().getValue();c.unpinWarmGenerationCheckpoint(frontierToken);level.releaseGenerationTask(c.getIndex());it.remove();}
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
