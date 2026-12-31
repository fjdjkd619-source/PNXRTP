from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage493 exact preimage "+a[:120]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=S/"JournalHeapBudget.java";s=p.read_text()
s=once(s,'''    static Lease reserve(long estimatedBytes) throws IOException {''','''    private static final java.util.concurrent.atomic.AtomicLong SOFT_SAMPLE_N=new java.util.concurrent.atomic.AtomicLong();
    /** Optional early maintenance only: identical fresh predicate, no forced
     * global GC while the journal lock is owned. Hard/recovery/close operations
     * continue through reserveWithSamples and its original reclamation. */
    static Lease reserveFreshOnly(long estimatedBytes)throws IOException{
        if(estimatedBytes<0)throw new IOException("negative fresh-only journal weight");
        RecoveryScope scope=RECOVERY_SCOPE.get();if(scope!=null)return scope.reserve(estimatedBytes);
        synchronized(MONITOR){
            long available=checkedSample(JournalHeapBudget::availableBeforeReservations);
            Lease admitted=tryReserveUnsafe(estimatedBytes,available);
            long n=SOFT_SAMPLE_N.incrementAndGet();if(n<=8||(n&127)==0)System.out.printf("P121_SOFT_SAMPLE_ONLY n=%d admitted=%s%n",n,admitted!=null);
            if(admitted==null)throw admissionDenied(estimatedBytes,remainingUnsafe(available));
            return admitted;
        }
    }
    static Lease reserve(long estimatedBytes) throws IOException {''')
p.write_text(s)
p=S/"JournalMaintenanceGate.java";s=p.read_text()
s=once(s,'''    private static Lease tryAcquireInternal(Path path) throws IOException {
        if (!GATE.tryAcquire()) return null;''','''    static Lease tryAcquireSoft(Path path)throws IOException{return tryAcquireInternal(path,true);}
    private static Lease tryAcquireInternal(Path path) throws IOException {return tryAcquireInternal(path,false);}
    private static Lease tryAcquireInternal(Path path,boolean sampleOnly) throws IOException {
        if (!GATE.tryAcquire()) return null;''')
s=once(s,'''            heapReservation = JournalHeapBudget.reserve(MAINTENANCE_HEAP_RESERVATION_BYTES);''','''            heapReservation = sampleOnly?JournalHeapBudget.reserveFreshOnly(MAINTENANCE_HEAP_RESERVATION_BYTES)
                    :JournalHeapBudget.reserve(MAINTENANCE_HEAP_RESERVATION_BYTES);''')
p.write_text(s)
p=S/"PlacementJournal.java";s=p.read_text()
s=once(s,'''    private static final boolean ROLL_HEAP_RELIEF=Boolean.getBoolean("pnxterra.fixture.rollHeapPressureRelief");''','''    private static final boolean ROLL_HEAP_RELIEF=Boolean.getBoolean("pnxterra.fixture.rollHeapPressureRelief");
    private static final boolean SOFT_SAMPLE_ONLY=Boolean.getBoolean("pnxterra.fixture.softRollSampleOnly");
    private long softNoSpillDeferrals;''')
s=once(s,'''    private JournalMaintenanceGate.Lease admitRollMaintenance(Path maintenancePath,boolean alreadyLocked)throws IOException{
        try{return alreadyLocked?JournalMaintenanceGate.tryAcquire(maintenancePath):JournalMaintenanceGate.acquire(maintenancePath);}''','''    private static JournalMaintenanceGate.Lease tryRollGate(Path path,boolean alreadyLocked,boolean sampleOnly)throws IOException{
        return alreadyLocked?(sampleOnly?JournalMaintenanceGate.tryAcquireSoft(path):JournalMaintenanceGate.tryAcquire(path)):JournalMaintenanceGate.acquire(path);
    }
    private JournalMaintenanceGate.Lease admitRollMaintenance(Path maintenancePath,boolean alreadyLocked,boolean sampleOnly)throws IOException{
        try{return tryRollGate(maintenancePath,alreadyLocked,sampleOnly);}''')
s=once(s,'''                try{return alreadyLocked?JournalMaintenanceGate.tryAcquire(maintenancePath):JournalMaintenanceGate.acquire(maintenancePath);}
                catch(JournalHeapBudget.HeapAdmissionDeniedException still){pressure=still;}
            }
            boolean spilled;''','''                try{return tryRollGate(maintenancePath,alreadyLocked,sampleOnly);}
                catch(JournalHeapBudget.HeapAdmissionDeniedException still){pressure=still;}
            }
            if(sampleOnly){
                long n=++softNoSpillDeferrals;if(n<=8||(n&127)==0)System.out.printf("P121_SOFT_NO_SPILL_DEFER n=%d%n",n);
                throw pressure;
            }
            boolean spilled;''')
s=once(s,'''    void rolloverCompositeInPlaceForFixture()throws IOException{
        Path maintenancePath=logicalWalForReceiptAndInventory();''','''    void rolloverCompositeInPlaceForFixture()throws IOException{rolloverCompositeInPlaceForFixture(false);}
    private void rolloverCompositeInPlaceForFixture(boolean optionalSoft)throws IOException{
        Path maintenancePath=logicalWalForReceiptAndInventory();''')
s=once(s,'''        JournalMaintenanceGate.Lease admitted=admitRollMaintenance(maintenancePath,alreadyLocked);''','''        boolean sampleOnly=SOFT_SAMPLE_ONLY&&optionalSoft&&alreadyLocked;
        JournalMaintenanceGate.Lease admitted=admitRollMaintenance(maintenancePath,alreadyLocked,sampleOnly);''')
s=once(s,'''                try{rolloverCompositeInPlaceForFixture();rollHeapRetryNanos=0;}''','''                try{rolloverCompositeInPlaceForFixture(ROLL_HEAP_RELIEF&&!urgent);rollHeapRetryNanos=0;}''')
p.write_text(s)
