from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java")
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage373 exact preimage mismatch "+a[:120])
 s=s.replace(a,b)
once("    private boolean ownsCompositeSession;","""    private boolean ownsCompositeSession;
    private java.util.concurrent.ThreadPoolExecutor derivedRetirementExecutor;
    private final java.util.concurrent.atomic.AtomicReference<IOException> derivedRetirementFailure=new java.util.concurrent.atomic.AtomicReference<>();
    private record DeferredDerived(Path authority,Path activeAtPublication,IncrementalEpoch.Segment segment,long epoch){}
    private void retireDeferred(DeferredDerived target){
        long start=System.nanoTime();
        try{
            int count=JournalCommittedDiskUsage.withoutInventoryTraversal(()->{
                int retired=retireDetachedDerived(target.authority(),target.activeAtPublication(),target.segment());
                if(retired>0)SealedRegionalWal.forceDirectory(target.authority());
                return retired;
            });
            // Deliberately do NOT invalidate or subtract the current snapshot.
            // Old derived bytes stay conservatively charged until ordinary
            // native reconciliation on next rollover/close. No new quota.
            System.out.printf(Locale.ROOT,"COMPOSITE_DERIVED_ASYNC_DONE epoch=%d dirs=%d ms=%.3f%n",target.epoch(),count,(System.nanoTime()-start)/1e6);
        }catch(IOException|RuntimeException failure){
            IOException problem=failure instanceof IOException io?io:new IOException("Deferred derived retirement failed",failure);
            derivedRetirementFailure.compareAndSet(null,problem);
            System.err.println("COMPOSITE_DERIVED_ASYNC_FAILURE "+problem);
        }
    }
    private void submitDerived(DeferredDerived target)throws IOException{
        IOException problem=derivedRetirementFailure.get();if(problem!=null)throw problem;
        if(derivedRetirementExecutor==null){
            derivedRetirementExecutor=new java.util.concurrent.ThreadPoolExecutor(1,1,10,java.util.concurrent.TimeUnit.SECONDS,
              new java.util.concurrent.ArrayBlockingQueue<>(3),r->{Thread t=new Thread(r,"PNX-Terra-derived-retire");t.setDaemon(true);t.setPriority(Thread.MIN_PRIORITY);return t;},
              new java.util.concurrent.ThreadPoolExecutor.AbortPolicy());
            derivedRetirementExecutor.allowCoreThreadTimeOut(true);
        }
        try{derivedRetirementExecutor.execute(()->retireDeferred(target));}
        catch(java.util.concurrent.RejectedExecutionException full){
            // Bounded backlog: caller performs same exact cleanup if worker/queue full.
            retireDeferred(target);
        }
        problem=derivedRetirementFailure.get();if(problem!=null)throw problem;
    }
    private void awaitDerivedRetirement()throws IOException{
        var executor=derivedRetirementExecutor;
        if(executor!=null){
            executor.shutdown();boolean interrupted=false;
            try{
                while(!executor.isTerminated())try{executor.awaitTermination(250,java.util.concurrent.TimeUnit.MILLISECONDS);}
                catch(InterruptedException wake){interrupted=true;}
            }finally{if(interrupted)Thread.currentThread().interrupt();}
        }
        IOException failure=derivedRetirementFailure.get();if(failure!=null)throw failure;
    }""")
once("    private static int retireOneDerived(Path authority,IncrementalEpoch.Session session,IncrementalEpoch.Segment segment)throws IOException{\n        Path sealed=authority.resolve(segment.file()).toAbsolutePath().normalize();\n        if(!sealed.getParent().equals(authority)||sealed.equals(session.activePath().toAbsolutePath().normalize())||","""    private static int retireOneDerived(Path authority,IncrementalEpoch.Session session,IncrementalEpoch.Segment segment)throws IOException{
        return retireDetachedDerived(authority,session.activePath().toAbsolutePath().normalize(),segment);
    }
    private static int retireDetachedDerived(Path authority,Path activeAtPublication,IncrementalEpoch.Segment segment)throws IOException{
        Path sealed=authority.resolve(segment.file()).toAbsolutePath().normalize();
        if(!sealed.getParent().equals(authority)||sealed.equals(activeAtPublication)||""")
once("                    var roots=CompositeEpoch.open(c.authority(),next);\n                    if(Boolean.getBoolean(\"pnxterra.fixture.retireDerived\")){","""                    var roots=CompositeEpoch.open(c.authority(),next);
                    DeferredDerived deferred=null;
                    if(Boolean.getBoolean("pnxterra.fixture.retireDerived")){""")
once("                        int retired=retireOneDerived(c.authority(),c.session(),segment);\n                        if(retired>0){SealedRegionalWal.forceDirectory(c.authority());JournalCommittedDiskUsage.reconcileRoot();}\n                        System.out.printf(\"COMPOSITE_DERIVED_RETIRE epoch=%d dirs=%d%n\",next.epoch(),retired);","""                        if(ownsCompositeSession&&Boolean.getBoolean("pnxterra.fixture.deferDerived")){
                            deferred=new DeferredDerived(c.authority(),c.session().activePath().toAbsolutePath().normalize(),segment,next.epoch());
                        }else{
                            int retired=retireOneDerived(c.authority(),c.session(),segment);
                            if(retired>0){SealedRegionalWal.forceDirectory(c.authority());JournalCommittedDiskUsage.reconcileRoot();}
                            System.out.printf("COMPOSITE_DERIVED_RETIRE epoch=%d dirs=%d%n",next.epoch(),retired);
                        }""")
once("                        cleanupFailedOpen(failure,nh,ns,nl,nc);JournalCommittedDiskUsage.unregisterActiveScratch(scratchDirectory);throw failure;\n                    }\n                }","""                        cleanupFailedOpen(failure,nh,ns,nl,nc);JournalCommittedDiskUsage.unregisterActiveScratch(scratchDirectory);throw failure;
                    }
                    if(deferred!=null){try{submitDerived(deferred);}catch(IOException x){poisoned=true;throw x;}}
                }""")
once("                this::closeNative,()->{System.out.printf(Locale.ROOT,\"COMPOSITE_DIRECT_LOOKUP","                this::awaitDerivedRetirement,this::closeNative,()->{System.out.printf(Locale.ROOT,\"COMPOSITE_DIRECT_LOOKUP")
once("    private void ensureOpen() throws IOException {\n        if (closed","    private void ensureOpen() throws IOException {\n        IOException cleanup=derivedRetirementFailure.get();if(cleanup!=null)throw cleanup;\n        if (closed")
p.write_text(s)
