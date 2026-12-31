from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk")
def once(s,a,b):
    if s.count(a)!=1:raise SystemExit("Stage416 preimage "+a[:140]+" count="+str(s.count(a)))
    return s.replace(a,b)
p=S/"finalize"/"ChunkFinalizationCoordinator.java";s=p.read_text()
a="    private static void validate(ChunkPos target, ChunkHandle chunk) {"
s=once(s,a,'''    /** A single-use handoff from exact synchronous native save to pure journal ACK.
     * No native chunk mutation/lookup occurs on the acknowledgement lane. */
    public static final class DeferredSaved<C extends ChunkHandle>{
        private final ChunkFinalizationCoordinator<C> owner;private final Prepared<C> prepared;
        private final boolean needsAck;private final java.util.concurrent.atomic.AtomicBoolean consumed=new java.util.concurrent.atomic.AtomicBoolean();
        private DeferredSaved(ChunkFinalizationCoordinator<C> owner,Prepared<C> prepared,boolean needsAck){this.owner=owner;this.prepared=prepared;this.needsAck=needsAck;}
    }
    public DeferredSaved<C> persistNativeOnlyFixture(Prepared<C> prepared,Supplier<C> loadedOnlyLookup)throws IOException{
        if(!Boolean.getBoolean("pnxterra.fixture.deferredTargetAck"))throw new IllegalStateException("deferred ACK fixture only");
        Objects.requireNonNull(prepared,"prepared");Objects.requireNonNull(loadedOnlyLookup,"loadedOnlyLookup");
        if(!worldKey.equals(prepared.worldKey)||!prepared.physics.isEmpty())throw new IllegalArgumentException("Deferred ACK only for same-world actor-free/no-physics prepared target");
        C current=loadedOnlyLookup.get();validate(prepared.target,current);
        if(current!=prepared.chunk)throw new IOException("Target chunk instance changed before persistence: "+prepared.target);
        String currentDigest=journalOperation(journal,()->journal.placementDigestFor(prepared.target));
        if(!currentDigest.equals(prepared.digest))throw new IOException("Projection changed after prepare; refusing to publish stale target "+prepared.target);
        if(journalRead(journal,()->journal.isChunkApplied(worldKey,prepared.target,prepared.digest)))return new DeferredSaved<>(this,prepared,false);
        boolean durableSaved=false;
        try{
            current.saveDurably();durableSaved=true;
            current.confirmEntitySpawnIntents();current.confirmBlockEntityIntents();
            return new DeferredSaved<>(this,prepared,true);
        }catch(Exception failure){
            if(!durableSaved)try{current.rollbackEntitySpawnIntents();}catch(Throwable rollbackFailure){if(rollbackFailure!=failure)failure.addSuppressed(rollbackFailure);}
            throw new IOException("Native target save failed; deferred ACK withheld for "+prepared.target,failure);
        }
    }
    public void acknowledgeNativeOnlyFixture(DeferredSaved<C> saved)throws IOException{
        if(!Boolean.getBoolean("pnxterra.fixture.deferredTargetAck")||saved==null||saved.owner!=this||!saved.consumed.compareAndSet(false,true))throw new IllegalStateException("foreign or repeated deferred ACK proof");
        if(saved.needsAck){
            // Existing journal method independently re-reads exact current projection and
            // forces complete ACK. Never replace this with the pre-save digest alone.
            try{journalOperation(journal,()->journal.appendChunkApplied(worldKey,saved.prepared.target,saved.prepared.digest));}
            catch(Exception failure){throw new IOException("Deferred target ACK failed for "+saved.prepared.target,failure);}
        }
    }
'''+a)
p.write_text(s)
p=S/"runtime"/"PnxGenerationJournalRuntime.java";s=p.read_text()
a="    private final String worldKey;\n    private final Level level;"
s=once(s,a,'''    private final java.util.concurrent.ThreadPoolExecutor fixtureAckLane=Boolean.getBoolean("pnxterra.fixture.deferredTargetAck")?
        new java.util.concurrent.ThreadPoolExecutor(1,1,0L,TimeUnit.MILLISECONDS,new java.util.concurrent.ArrayBlockingQueue<>(16),r->{
            Thread thread=new Thread(r,"PNX-Terra-durable-ACK");thread.setDaemon(true);return thread;
        },new java.util.concurrent.ThreadPoolExecutor.AbortPolicy()):null;
'''+a)
a="    /**Called after a durable acknowledgement"
# Place before exact existing endTargetPersistence doc.
a="    /** Called after a durable acknowledgement or a retryable persistence failure. */"
s=once(s,a,'''    public synchronized boolean submitDeferredAckFixture(ChunkPos target,Runnable task){
        if(fixtureAckLane==null||state==State.CLOSED||!persistingTargets.contains(target))return false;
        try{fixtureAckLane.execute(task);return true;}
        catch(java.util.concurrent.RejectedExecutionException bounded){return false;}
    }
'''+a)
a="            journal.close();\n            PnxLevelExecutor.release(level);"
s=once(s,a,'''            // Existing close loop waited for activePersistOperations and pending
            // exact owners, including every accepted ACK runnable. Stop the lane
            // only after that drain so a Level shutdown cannot strand an ACK.
            if(fixtureAckLane!=null){
                fixtureAckLane.shutdown();
                try{if(!fixtureAckLane.awaitTermination(10,TimeUnit.SECONDS))throw new IOException("Deferred ACK lane did not terminate; WAL left open");}
                catch(InterruptedException e){Thread.currentThread().interrupt();throw new IOException("Interrupted draining deferred ACK lane; WAL left open",e);}
            }
            journal.close();
            PnxLevelExecutor.release(level);''')
# Exact controlled request race fix from Stage413, common to both arms.
s=once(s,"    private boolean requestAnchor(ChunkPos anchor){\n        ensureOpen();","""    private boolean requestAnchor(ChunkPos anchor){
        scheduler.ensureHealthy();
        if(shutdownStarted||state!=State.OPEN)throw new org.powernukkitx.level.generator.ControlledGenerationShutdownException("Source request cancelled during level close");""")
p.write_text(s)
p=S/"scheduler"/"CrossChunkDependencyScheduler.java";s=p.read_text()
a="                ensureOpen();\n                boolean accepted = requester.request(anchor);"
assert s.count(a)==2
s=s.replace(a,"                ensureRequestOpen();\n                boolean accepted = requester.request(anchor);")
a="    private void ensureOpen() {"
s=once(s,a,'''    private void ensureRequestOpen(){
        ensureHealthy();
        if(closed)throw new org.powernukkitx.level.generator.ControlledGenerationShutdownException("Cross-chunk dependency request cancelled during scheduler close");
    }
'''+a)
p.write_text(s)
p=S/"finalize"/"PnxCrossChunkFinalizer.java";s=p.read_text()
a="    private static PnxChunkHandle loadedHandle(Level level, ChunkPos target, IChunk expected) {"
s=once(s,a,'''    private static final java.util.concurrent.atomic.AtomicLong ACK_SEQUENCE=new java.util.concurrent.atomic.AtomicLong();
    private static boolean canDeferAckFixture(PnxGenerationJournalRuntime runtime,Level level,IChunk chunk,ChunkPos target){
        if(!Boolean.getBoolean("pnxterra.fixture.deferredTargetAck"))return false;
        if(!(level.getGenerator() instanceof org.powernukkitx.terra.TerraGenerator terra)||!terra.usesScopedPlayerViewStages())return false;
        try{
            var root=java.nio.file.Path.of(".").toRealPath();var marker=root.resolve(".pnxterra-local-protocol-fixture");
            if(!java.nio.file.Files.isRegularFile(marker,java.nio.file.LinkOption.NOFOLLOW_LINKS)||java.nio.file.Files.size(marker)>4096
                ||!java.nio.file.Files.readString(marker).equals("pnxterra-local-protocol-fixture-v1\\n"+root+"\\n"))return false;
        }catch(IOException denied){return false;}
        Prepared<PnxChunkHandle> p=runtime.getPendingFinalization(target);
        return p!=null&&p.physicsIntents().isEmpty()&&chunk.getBlockEntities().isEmpty()&&chunk.getEntities().isEmpty()
            &&chunk instanceof org.powernukkitx.level.format.Chunk concrete&&concrete.isGenerationPublicationPending()&&!concrete.isAvailable();
    }
    private static void requirePendingAckGate(Level level,IChunk chunk)throws IOException{
        if(!(chunk instanceof org.powernukkitx.level.format.Chunk concrete)||concrete.isDiscarded()||!concrete.isGenerationComplete()
            ||!concrete.isGenerationPublicationPending()||concrete.isAvailable()||level.getPhysicalChunkIfLoaded(chunk.getX(),chunk.getZ())!=chunk)
            throw new IOException("Deferred ACK lost exact unpublished native target");
    }
    private static void persistDeferredAckFixture(PnxGenerationJournalRuntime runtime,Level level,IChunk chunk,ChunkPos target,CompletableFuture<Void> result){
        Prepared<PnxChunkHandle> prepared=runtime.getPendingFinalization(target);boolean owned=false;
        try{
            if(prepared==null)throw new IOException("Missing prepared deferred target");
            requirePendingAckGate(level,chunk);
            var coordinator=new ChunkFinalizationCoordinator<PnxChunkHandle>(runtime.worldKey(),runtime.journal(),Runnable::run);
            runtime.beginTargetPersistence(target,prepared);owned=true;long begin=System.nanoTime();
            var saved=coordinator.persistNativeOnlyFixture(prepared,()->{
                IChunk loaded=level.getChunkIfLoaded(target.x(),target.z());
                return loaded==chunk&&prepared.chunk().chunk()==chunk?prepared.chunk():null;
            });
            long nativeEnd=System.nanoTime(),seq=ACK_SEQUENCE.incrementAndGet();
            Runnable ack=()->{
                Throwable failed=null;long started=System.nanoTime();
                try{
                    requirePendingAckGate(level,chunk);coordinator.acknowledgeNativeOnlyFixture(saved);requirePendingAckGate(level,chunk);
                    if(!runtime.clearPendingFinalization(target,prepared))throw new IOException("Deferred ACK lost exact prepared owner");
                    LOGGER.info("[PNX-Terra] Cross-chunk target persisted chunk={}",target);
                    System.out.printf(java.util.Locale.ROOT,"P121_DEFERRED_ACK n=%d x=%d z=%d nativeMs=%.3f queueMs=%.3f ackMs=%.3f%n",seq,target.x(),target.z(),(nativeEnd-begin)/1e6,(started-nativeEnd)/1e6,(System.nanoTime()-started)/1e6);
                }catch(Throwable failure){
                    failed=failure;
                    try{runtime.reportJournalFailure(failure);}catch(Throwable report){if(report!=failure)failure.addSuppressed(report);}
                    LOGGER.error("Deferred WAL ACK failed {}",target,failure);
                }finally{
                    try{runtime.endTargetPersistence(target);}catch(Throwable cleanup){if(failed==null)failed=cleanup;else if(cleanup!=failed)failed.addSuppressed(cleanup);}
                    try{runtime.clearScheduledTargetPersistence(target);}catch(Throwable cleanup){if(failed==null)failed=cleanup;else if(cleanup!=failed)failed.addSuppressed(cleanup);}
                }
                if(failed==null)result.complete(null);else result.completeExceptionally(failed);
            };
            // Queue cap exceeded -> exact synchronous ACK, never drop ownership/work.
            if(!runtime.submitDeferredAckFixture(target,ack)){System.out.println("P121_DEFERRED_ACK_FALLBACK n="+seq);ack.run();}
        }catch(Throwable failure){
            try{runtime.reportJournalFailure(failure);}catch(Throwable report){if(report!=failure)failure.addSuppressed(report);}
            if(owned)try{runtime.endTargetPersistence(target);}catch(Throwable cleanup){if(cleanup!=failure)failure.addSuppressed(cleanup);}
            runtime.clearScheduledTargetPersistence(target);result.completeExceptionally(failure);
        }
    }
'''+a)
a="                Throwable failure = null;\n                try {\n                    persistTarget(runtime, level, chunk);"
s=once(s,a,'''                if(canDeferAckFixture(runtime,level,chunk,target)){persistDeferredAckFixture(runtime,level,chunk,target,result);return;}
                Throwable failure = null;
                try {
                    persistTarget(runtime, level, chunk);''')
p.write_text(s)
