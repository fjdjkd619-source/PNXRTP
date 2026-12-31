from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage572 exact preimage "+a[:120]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=S/"JournalHeapBudget.java";s=p.read_text()
s=once(s,'    /** The exact same sampled headroom decides admission AND its diagnostic.', '''    private static final java.util.concurrent.atomic.AtomicLong STAGING_WAITS=new java.util.concurrent.atomic.AtomicLong();
    /** Only diagnostic anchor-buffer admission invokes this: no WAL mutation
     * for the current record, never under the journal's lock or recovery envelope.
     * Existing full admission/reclaim runs first. Wait only for a typed resource
     * denial, re-sampling actual limits with the identical global predicate.
     * No extra forced GC, accounting bypass, or generic I/O retry. */
    static Lease reserveAnchorStaging(long bytes)throws IOException{
        if(!Boolean.getBoolean("pnxterra.fixture.anchorStagingWait")||RECOVERY_SCOPE.get()!=null)return reserve(bytes);
        try{return reserve(bytes);}
        catch(HeapAdmissionDeniedException pressure){
            long n=STAGING_WAITS.incrementAndGet(),start=System.nanoTime();
            System.out.println("P121_ANCHOR_STAGING_WAIT n="+n+" requested="+bytes);
            Lease result=waitForIndependentStaging(bytes,JournalHeapBudget::availableBeforeReservations,pressure,1_500_000_000L);
            System.out.println("P121_ANCHOR_STAGING_RESUMED n="+n+" requested="+bytes+" elapsedMs="+((System.nanoTime()-start)/1_000_000L));
            return result;
        }
    }
    static Lease waitForIndependentStaging(long bytes,HeadroomSampler sampler,HeapAdmissionDeniedException original,long budgetNanos)throws IOException{
        if(bytes<0||budgetNanos<=0||budgetNanos>1_500_000_000L||RECOVERY_SCOPE.get()!=null)throw new IllegalArgumentException("invalid independent staging retry");
        long start=System.nanoTime();
        while(System.nanoTime()-start<budgetNanos){
            if(Thread.currentThread().isInterrupted())throw original;
            // No MONITOR, journal or maintenance lock is held during the park.
            java.util.concurrent.locks.LockSupport.parkNanos(Math.min(20_000_000L,Math.max(1L,budgetNanos-(System.nanoTime()-start))));
            if(Thread.currentThread().isInterrupted())throw original;
            synchronized(MONITOR){
                long available=checkedSample(sampler);
                Lease lease=tryReserveUnsafe(bytes,available);
                if(lease!=null)return lease;
            }
        }
        throw original;
    }

    /** The exact same sampled headroom decides admission AND its diagnostic.''')
p.write_text(s)
p=S/"DiagnosticAnchorPlacementBuffer.java";s=p.read_text()
s=once(s,'                var lease=JournalHeapBudget.reserve(n);','                var lease=JournalHeapBudget.reserveAnchorStaging(n);')
p.write_text(s)
