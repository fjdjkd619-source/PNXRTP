from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage453 exact preimage "+a[:150]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=S/"JournalHeapBudget.java";s=p.read_text()
s=once(s,'''    private static IOException admissionDenied(long requested, long available) {
        return new IOException("Process-wide journal heap admission denied (requested="''','''    static final class HeapAdmissionDeniedException extends IOException {
        private static final long serialVersionUID=1L;
        HeapAdmissionDeniedException(String message){super(message);}
    }
    private static IOException admissionDenied(long requested, long available) {
        return new HeapAdmissionDeniedException("Process-wide journal heap admission denied (requested="''')
s=once(s,"        private final long bytes;","        private long bytes;")
s=once(s,"        @Override\n        public void close() {\n            synchronized (MONITOR) {\n                if (closed) return;","""        /** Only an independent retained envelope can release unused capacity.
         * No child scopes, no growth, exact global accounting. The caller must
         * constrain its future in-memory growth to the new envelope. */
        void shrinkIndependentTo(long next){
            synchronized(MONITOR){
                if(closed||borrowedFrom!=null||activeScope!=null||next<0||next>bytes)
                    throw new IllegalStateException("Cannot shrink shared or grow retained heap lease");
                long delta=bytes-next;
                if(delta>activeReservations)throw new IllegalStateException("retained heap shrink accounting");
                activeReservations-=delta;bytes=next;
            }
        }
        @Override public void close() {
            synchronized (MONITOR) {
                if (closed) return;""")
p.write_text(s)
p=S/"JournalShardedIndex.java";s=p.read_text()
s=once(s,"    private void spillThinPlacements()throws IOException{",'''    /** Trim only unused future capacity; actual retained row weight and
     * original scratch headroom remain charged. If the next roll still lacks
     * heap, the exact normal disk spill releases the retained memory lease.
     * No memory admission predicate is relaxed. */
    boolean trimForRollHeapPressure()throws IOException{
        lock.lock();try{
            ensureOpen();if(!thinMemory||thinLease==null)return false;
            long limit=Math.min(thinLimit,Math.addExact(thinWeight,1024L*1024L));
            if(limit>=thinLimit)return false;
            long old=thinLimit;thinLease.shrinkIndependentTo(limit+THIN_HEADROOM);thinLimit=limit;
            System.out.printf("P121_ROLL_HEAP_TRIM old=%d new=%d retained=%d%n",old,limit,thinWeight);
            return true;
        }finally{lock.unlock();}
    }
    boolean spillForRollHeapPressure()throws IOException{
        lock.lock();try{
            ensureOpen();if(!thinMemory||thinLease==null)return false;
            spillThinPlacements();System.out.println("P121_ROLL_HEAP_SPILL");return true;
        }finally{lock.unlock();}
    }
    private void spillThinPlacements()throws IOException{''')
p.write_text(s)
p=S/"PlacementJournal.java";s=p.read_text()
s=once(s,"    private long runtimeRollBytes=8L*1024L*1024L;","""    private long runtimeRollBytes=8L*1024L*1024L;
    private static final boolean ROLL_HEAP_RELIEF=Boolean.getBoolean("pnxterra.fixture.rollHeapPressureRelief");
    private long rollHeapRetryNanos;
    private long rollHeapDeferrals;
    private JournalMaintenanceGate.Lease admitRollMaintenance(Path maintenancePath,boolean alreadyLocked)throws IOException{
        try{return alreadyLocked?JournalMaintenanceGate.tryAcquire(maintenancePath):JournalMaintenanceGate.acquire(maintenancePath);}
        catch(JournalHeapBudget.HeapAdmissionDeniedException pressure){
            if(!ROLL_HEAP_RELIEF)throw pressure;
            boolean trimmed;
            lock.lock();try{ensureOpen();trimmed=placementStore.trimForRollHeapPressure();}finally{lock.unlock();}
            if(trimmed){
                try{return alreadyLocked?JournalMaintenanceGate.tryAcquire(maintenancePath):JournalMaintenanceGate.acquire(maintenancePath);}
                catch(JournalHeapBudget.HeapAdmissionDeniedException still){pressure=still;}
            }
            boolean spilled;
            lock.lock();try{ensureOpen();spilled=placementStore.spillForRollHeapPressure();}catch(IOException|RuntimeException|Error failure){poisoned=true;throw failure;}finally{lock.unlock();}
            if(spilled)return alreadyLocked?JournalMaintenanceGate.tryAcquire(maintenancePath):JournalMaintenanceGate.acquire(maintenancePath);
            throw pressure;
        }
    }""")
s=once(s,"        JournalMaintenanceGate.Lease admitted=alreadyLocked?JournalMaintenanceGate.tryAcquire(maintenancePath):JournalMaintenanceGate.acquire(maintenancePath);","        JournalMaintenanceGate.Lease admitted=admitRollMaintenance(maintenancePath,alreadyLocked);")
s=once(s,'''        if(ownsCompositeSession&&writableMountedTail()&&
           (channel.size()>=runtimeRollBytes||nextSequence-1L-checkpointWatermark>=COMPACTION_EVENT_INTERVAL-512)){
            try{rolloverCompositeInPlaceForFixture();}
            catch(JournalCapacityException denied){if(poisoned)throw denied;}
        }''','''        if(ownsCompositeSession&&writableMountedTail()&&
           (channel.size()>=runtimeRollBytes||nextSequence-1L-checkpointWatermark>=COMPACTION_EVENT_INTERVAL-512)){
            // Only optional early maintenance is deferred on an exact typed
            // resource denial; hard native append bounds below remain intact.
            boolean urgent=channel.size()>=IncrementalEpoch.MAX_TAIL-8L*1024*1024
                    ||nextSequence-1L-checkpointWatermark>=COMPACTION_EVENT_INTERVAL-64;
            if(!ROLL_HEAP_RELIEF||urgent||rollHeapRetryNanos==0||System.nanoTime()-rollHeapRetryNanos>=0){
                try{rolloverCompositeInPlaceForFixture();rollHeapRetryNanos=0;}
                catch(JournalCapacityException denied){if(poisoned)throw denied;}
                catch(JournalHeapBudget.HeapAdmissionDeniedException denied){
                    if(!ROLL_HEAP_RELIEF||poisoned||urgent)throw denied;
                    rollHeapRetryNanos=System.nanoTime()+250_000_000L;
                    long n=++rollHeapDeferrals;if(n<=8||(n&127)==0)System.out.printf("P121_ROLL_HEAP_DEFER n=%d tail=%d seq=%d%n",n,channel.size(),nextSequence-1);
                }
            }
        }''')
p.write_text(s)
