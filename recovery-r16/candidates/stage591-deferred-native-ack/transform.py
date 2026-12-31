from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/finalize")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage591 preimage "+a[:100]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=S/"ChunkFinalizationCoordinator.java";s=p.read_text()
assert "PERSIST_TIMING_COUNT" in s
s=once(s,"    private static void validate(ChunkPos target, ChunkHandle chunk) {",r'''    /** Experimental split: owner-thread native checks/save/actor/physics remain
     * identical. The returned token contains only immutable journal identity;
     * no ChunkHandle or native mutation reaches the acknowledgement worker. */
    static final class DeferredAck {
        private final PlacementJournal journal;
        private final String world;
        private final ChunkPos target;
        private final String digest;
        private final long preNanos,nativeNanos;
        private boolean used;
        private DeferredAck(PlacementJournal journal,String world,ChunkPos target,String digest,long preNanos,long nativeNanos){
            this.journal=journal;this.world=world;this.target=target;this.digest=digest;this.preNanos=preNanos;this.nativeNanos=nativeNanos;
        }
        synchronized void commit() throws IOException {
            if(used)throw new IllegalStateException("Deferred ACK reused");
            used=true;long begin=System.nanoTime();
            try{journalOperation(journal,()->journal.appendChunkApplied(world,target,digest));}
            catch(Exception failure){throw new IOException("Target finalization failed; applied acknowledgement withheld for "+target,failure);}
            if(Boolean.getBoolean("pnxterra.fixture.persistTiming")){
                long n=PERSIST_TIMING_COUNT.incrementAndGet();
                if(n<=16||(n&31)==0)System.out.printf(java.util.Locale.ROOT,"P121_PERSIST_DIGEST n=%d preMs=%.3f nativeMs=%.3f ackMs=%.3f%n",n,preNanos/1e6,nativeNanos/1e6,(System.nanoTime()-begin)/1e6);
            }
        }
    }
    DeferredAck saveForDeferredAck(Prepared<C> prepared,Supplier<C> loadedOnlyLookup)throws IOException{
        Objects.requireNonNull(prepared,"prepared");Objects.requireNonNull(loadedOnlyLookup,"loadedOnlyLookup");
        if(!worldKey.equals(prepared.worldKey))throw new IllegalArgumentException("Prepared target belongs to another world");
        C current=loadedOnlyLookup.get();validate(prepared.target,current);
        if(current!=prepared.chunk)throw new IOException("Target chunk instance changed before persistence: "+prepared.target);
        long begin=System.nanoTime();
        String currentDigest=journalOperation(journal,()->journal.placementDigestFor(prepared.target));
        long preEnd=System.nanoTime();
        if(!currentDigest.equals(prepared.digest))throw new IOException("Projection changed after prepare; refusing to publish stale target "+prepared.target);
        if(journalRead(journal,()->journal.isChunkApplied(worldKey,prepared.target,prepared.digest)))return null;
        boolean durableSaved=false;
        try{
            current.saveDurably();durableSaved=true;
            current.confirmEntitySpawnIntents();
            current.confirmBlockEntityIntents();
            if(!prepared.physics.isEmpty())current.applyPhysicsIntents(prepared.physics);
            return new DeferredAck(journal,worldKey,prepared.target,prepared.digest,preEnd-begin,System.nanoTime()-preEnd);
        }catch(Exception failure){
            if(!durableSaved)try{current.rollbackEntitySpawnIntents();}
            catch(Throwable rollbackFailure){if(rollbackFailure!=failure)failure.addSuppressed(rollbackFailure);}
            throw new IOException("Target finalization failed; applied acknowledgement withheld for "+prepared.target,failure);
        }
    }

    private static void validate(ChunkPos target, ChunkHandle chunk) {''')
p.write_text(s)
p=S/"PnxCrossChunkFinalizer.java";s=p.read_text()
s=once(s,"    private static PnxChunkHandle loadedHandle(",r'''    private static final boolean DEFER_ACK=Boolean.getBoolean("pnxterra.fixture.deferNativeAck");
    private static final java.util.concurrent.Semaphore ACK_SLOTS=new java.util.concurrent.Semaphore(4);
    private static final java.util.concurrent.ThreadPoolExecutor ACK_EXECUTOR=new java.util.concurrent.ThreadPoolExecutor(
        1,1,30L,java.util.concurrent.TimeUnit.SECONDS,new java.util.concurrent.ArrayBlockingQueue<>(4),r->{
            var t=new Thread(r,"PNX-Terra-native-ack");t.setDaemon(true);return t;
        });
    static { ACK_EXECUTOR.allowCoreThreadTimeOut(true); }
    private static final java.util.concurrent.atomic.AtomicLong ACK_COUNT=new java.util.concurrent.atomic.AtomicLong();

    private static CompletableFuture<Void> deferAcknowledgement(PnxGenerationJournalRuntime runtime,Level level,IChunk generatingChunk,ChunkPos target){
        var result=new CompletableFuture<Void>();
        try{
            PnxLevelExecutor.forLevel(level).execute(()->{
                Prepared<PnxChunkHandle> prepared=null;boolean claimed=false;
                try{
                    prepared=runtime.getPendingFinalization(target);
                    if(prepared==null)throw new IOException("Missing prepared cross-chunk finalization for "+target);
                    runtime.beginTargetPersistence(target,prepared);claimed=true;
                    var coordinator=new ChunkFinalizationCoordinator<PnxChunkHandle>(runtime.worldKey(),runtime.journal(),Runnable::run);
                    final Prepared<PnxChunkHandle> owned=prepared;
                    var ack=coordinator.saveForDeferredAck(owned,()->{
                        PnxChunkHandle handle=owned.chunk();
                        IChunk loaded=level.getChunkIfLoaded(target.x(),target.z());
                        return loaded==handle.chunk()&&loaded==generatingChunk?handle:null;
                    });
                    if(ack==null){finishDeferred(runtime,target,owned,true,null,result);return;}
                    // The original exact runtime persistence owner remains held until
                    // the true durable ACK and owner-lane completion. During close,
                    // activePersistOperations blocks WAL close and native re-persist.
                    ACK_EXECUTOR.execute(()->{
                        Throwable failure=null;
                        try{
                            ack.commit();
                            long n=ACK_COUNT.incrementAndGet();
                            if(n<=8||(n&31)==0)System.out.println("P121_DEFERRED_NATIVE_ACK n="+n+" worker="+Thread.currentThread().getName()+" slots="+(4-ACK_SLOTS.availablePermits()));
                        }catch(Throwable e){failure=e;}
                        final Throwable outcome=failure;
                        try{PnxLevelExecutor.forLevel(level).execute(()->finishDeferred(runtime,target,owned,true,outcome,result));}
                        catch(Throwable rejected){
                            if(outcome!=null&&outcome!=rejected)rejected.addSuppressed(outcome);
                            // No native mutation or successful publication on a rejected
                            // owner continuation. Release ownership with failure, leaving
                            // exact durable evidence as authority for recovery.
                            finishDeferred(runtime,target,owned,true,rejected,result);
                        }
                    });
                }catch(Throwable failure){
                    finishDeferred(runtime,target,prepared,claimed,failure,result);
                }
            });
        }catch(Throwable failure){
            try{runtime.clearScheduledTargetPersistence(target);}finally{ACK_SLOTS.release();result.completeExceptionally(failure);}
        }
        return result;
    }

    private static void finishDeferred(PnxGenerationJournalRuntime runtime,ChunkPos target,Prepared<PnxChunkHandle> prepared,boolean claimed,Throwable original,CompletableFuture<Void> result){
        Throwable failure=original;
        try{
            if(failure==null){
                if(!claimed||!runtime.clearPendingFinalization(target,prepared))throw new IOException("Durably persisted target lost exact pending ownership: "+target);
                LOGGER.info("[PNX-Terra] Cross-chunk target persisted chunk={}",target);
            }else if(claimed)runtime.reportJournalFailure(failure);
        }catch(Throwable cleanup){
            if(failure==null)failure=cleanup;else if(cleanup!=failure)failure.addSuppressed(cleanup);
        }finally{
            try{if(claimed)runtime.endTargetPersistence(target);}
            catch(Throwable cleanup){if(failure==null)failure=cleanup;else if(cleanup!=failure)failure.addSuppressed(cleanup);}
            try{runtime.clearScheduledTargetPersistence(target);}
            catch(Throwable cleanup){if(failure==null)failure=cleanup;else if(cleanup!=failure)failure.addSuppressed(cleanup);}
            ACK_SLOTS.release();
        }
        if(failure==null)result.complete(null);
        else{LOGGER.error("[PNX-Terra] Durable target persistence failed chunk={}",target,failure);result.completeExceptionally(failure);}
    }

    private static PnxChunkHandle loadedHandle(''')
s=once(s,"        var result = new CompletableFuture<Void>();","        if(DEFER_ACK&&ACK_SLOTS.tryAcquire())return deferAcknowledgement(runtime,level,chunk,target);\n        var result = new CompletableFuture<Void>();")
p.write_text(s)
