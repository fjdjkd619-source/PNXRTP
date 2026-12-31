from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage437 preimage "+a[:120]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=S/"journal/PlacementJournal.java";s=p.read_text()
a="    @Override public void close() throws IOException {"
b='''    private final Object rootGroupLaneMonitor=new Object();
    private java.util.concurrent.ThreadPoolExecutor rootGroupLane;
    private boolean rootGroupLaneClosing;
    private static final java.util.concurrent.atomic.AtomicLong ROOT_GROUP_SUBMISSIONS=new java.util.concurrent.atomic.AtomicLong();
    java.util.concurrent.Future<Void> submitRootGroup(java.util.concurrent.Callable<Void> work)throws IOException{
        synchronized(rootGroupLaneMonitor){
            if(rootGroupLaneClosing)throw new IOException("Root group journal lane is closing");
            if(rootGroupLane==null)rootGroupLane=new java.util.concurrent.ThreadPoolExecutor(1,1,0L,java.util.concurrent.TimeUnit.MILLISECONDS,
                    new java.util.concurrent.ArrayBlockingQueue<>(2),r->{Thread t=new Thread(r,"PNX-Terra-root-group");t.setDaemon(true);return t;},new java.util.concurrent.ThreadPoolExecutor.AbortPolicy());
            try{
                var f=rootGroupLane.submit(work);
                long n=ROOT_GROUP_SUBMISSIONS.incrementAndGet();
                if(n<=16||(n&127)==0)System.out.printf("P121_ROOT_GROUP_QUEUED n=%d queued=%d%n",n,rootGroupLane.getQueue().size());
                return f;
            }catch(java.util.concurrent.RejectedExecutionException full){if(rootGroupLane.isShutdown())throw new IOException("Root group journal lane stopped",full);return null;}
        }
    }
    private void closeRootGroupLane()throws IOException{
        java.util.concurrent.ThreadPoolExecutor lane;
        synchronized(rootGroupLaneMonitor){rootGroupLaneClosing=true;lane=rootGroupLane;if(lane!=null)lane.shutdown();}
        if(lane==null)return;
        if(lock.isHeldByCurrentThread())throw new IOException("Cannot drain root group lane under journal lock");
        long end=System.nanoTime()+java.util.concurrent.TimeUnit.SECONDS.toNanos(60);
        boolean interrupted=false;
        try{
            for(;;){
                long left=end-System.nanoTime();if(left<=0L)throw new IOException("Timed out draining root group journal lane; journal remains open");
                try{if(lane.awaitTermination(left,java.util.concurrent.TimeUnit.NANOSECONDS))return;}
                catch(InterruptedException signal){interrupted=true;}
            }
        }finally{if(interrupted)Thread.currentThread().interrupt();}
    }
    @Override public void close() throws IOException {
        closeRootGroupLane();'''
at=s.rfind(a)
if at<0: raise SystemExit('outer journal close signature missing')
s=s[:at]+b+s[at+len(a):];p.write_text(s)
p=S/"journal/DiagnosticAnchorPlacementBuffer.java";s=p.read_text()
s=once(s,"    private long weight;",'''    private long weight;
    private boolean async;
    private java.util.concurrent.Future<Void> inFlight;
    private List<Held> flightHeld=List.of();
    private static final java.util.concurrent.atomic.AtomicLong ROOT_GROUP_WORKER=new java.util.concurrent.atomic.AtomicLong(),ROOT_GROUP_WAITS=new java.util.concurrent.atomic.AtomicLong();
''')
s=once(s,"        journal.requireNewWorldImmutableGrouping(world);\n        return new DiagnosticAnchorPlacementBuffer(journal,world,anchor);",'''        journal.requireNewWorldImmutableGrouping(world);
        var buffer=new DiagnosticAnchorPlacementBuffer(journal,world,anchor);
        buffer.async=Boolean.getBoolean("pnxterra.fixture.asyncRootGroup");
        return buffer;''')
s=once(s,"            if(n>CAP)journal.appendPlacement(record); // oversized singleton, original safe API","            if(n>CAP){awaitFlight();journal.appendPlacement(record);} // oversized singleton follows its own prior group")
s=once(s,'''        var records=pending.stream().map(Held::record).toList();
        publish(records);
        discard();''','''        if(!async){var records=pending.stream().map(Held::record).toList();publish(records);discard();return;}
        // Owner holds existing heap leases through asynchronous publication;
        // one in-flight group per anchor, plus ordinary bounded pending group.
        awaitFlight();
        var held=List.copyOf(pending);
        var records=held.stream().map(Held::record).toList();
        var submitted=journal.submitRootGroup(()->{
            long start=System.nanoTime();
            try{publish(records);return null;}
            finally{long n=ROOT_GROUP_WORKER.incrementAndGet();if(n<=16||(n&127)==0)System.out.printf(java.util.Locale.ROOT,"P121_ROOT_GROUP_WORKER n=%d records=%d ms=%.3f%n",n,records.size(),(System.nanoTime()-start)/1e6);}
        });
        if(submitted==null){publish(records);discard();return;} // bounded queue full, original synchronous fallback
        inFlight=submitted;flightHeld=held;pending.clear();weight=0L;''')
a="    private void publish(List<PlacementRecord> records)throws IOException {"
b='''    private void awaitFlight()throws IOException{
        requireOwner();var f=inFlight;if(f==null)return;
        long start=System.nanoTime();boolean interrupted=false;
        try{
            for(;;){
                try{f.get();break;}
                catch(InterruptedException signal){interrupted=true;}
                catch(java.util.concurrent.ExecutionException failure){
                    Throwable cause=failure.getCause();
                    if(cause instanceof IOException io)throw io;
                    if(cause instanceof RuntimeException re)throw re;
                    if(cause instanceof Error error)throw error;
                    throw new IOException("Asynchronous root group failed",cause);
                }
            }
            if(interrupted)throw new IOException("Interrupted while retaining ownership until root group durability");
        }finally{
            // No lease is transferred to another thread; release after actual
            // completion, even when interrupted or the journal writer failed.
            for(var h:flightHeld)h.lease.close();
            flightHeld=List.of();inFlight=null;
            if(interrupted)Thread.currentThread().interrupt();
            long n=ROOT_GROUP_WAITS.incrementAndGet();if(n<=16||(n&127)==0)System.out.printf(java.util.Locale.ROOT,"P121_ROOT_GROUP_OWNER_WAIT n=%d ms=%.3f%n",n,(System.nanoTime()-start)/1e6);
        }
    }
    private void publish(List<PlacementRecord> records)throws IOException {'''
s=once(s,a,b)
s=once(s,"open();try{drain();ready=true;}","open();try{drain();awaitFlight();ready=true;}")
s=once(s,"if(!ready||failed||closed||!pending.isEmpty())","if(!ready||failed||closed||!pending.isEmpty()||inFlight!=null)")
s=once(s,"@Override public void close(){requireOwner();discard();closed=true;}","@Override public void close(){requireOwner();try{awaitFlight();}catch(IOException failedGroup){failed=true;throw new UncheckedIOException(failedGroup);}finally{discard();closed=true;}}")
p.write_text(s)
p=S/"scheduler/CrossChunkDependencyScheduler.java";s=p.read_text()
a='''                if(diagnosticBuffer!=null) diagnosticBuffer.close();
                if(!completed){
                    failed=true;
                    sessions.remove(anchor, this);
                    requestedAnchors.remove(anchor);
                    submittingAnchors.remove(anchor);
                    quiescent.signalAll();
                }'''
b='''                try{if(diagnosticBuffer!=null) diagnosticBuffer.close();}
                finally{if(!completed){
                    failed=true;
                    sessions.remove(anchor, this);
                    requestedAnchors.remove(anchor);
                    submittingAnchors.remove(anchor);
                    quiescent.signalAll();
                }}'''
s=once(s,a,b);p.write_text(s)
