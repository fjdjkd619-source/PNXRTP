from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage482 exact preimage "+a[:140]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=S/"JournalHeapBudget.java";s=p.read_text()
s=once(s,'''    static LookupEnvelope openSelectedLookupEnvelope()throws IOException{
        Lease retained=null;''','''    private static final boolean TARGET_DIGEST_ENVELOPE=Boolean.getBoolean("pnxterra.fixture.targetDigestEnvelope");
    private static final ThreadLocal<LookupEnvelope> TARGET_SCOPE=new ThreadLocal<>();
    private static final java.util.concurrent.atomic.AtomicLong TARGET_ENVELOPES=new java.util.concurrent.atomic.AtomicLong(),TARGET_LOOKUPS=new java.util.concurrent.atomic.AtomicLong(),TARGET_RETRIES=new java.util.concurrent.atomic.AtomicLong();
    /** Fresh retained scratch for a bounded, synchronous, read-only target
     * digest. Selected per-record phases and raw digest phase are sequential;
     * other existing admissions remain independently charged. No state or
     * quota sample escapes the digest operation. */
    static TargetDigestScope openTargetDigestScope()throws IOException{
        if(!TARGET_DIGEST_ENVELOPE||!LOOKUP_ENVELOPE_ENABLED||RECOVERY_SCOPE.get()!=null)return null;
        if(TARGET_SCOPE.get()!=null)throw new IllegalStateException("nested target digest scope");
        Lease retained;
        try{retained=tryRetainThinEnvelope(SELECTED_LOOKUP_ENVELOPE);}
        catch(HeapAdmissionDeniedException denied){return null;}
        LookupEnvelope envelope=new LookupEnvelope(retained);TARGET_SCOPE.set(envelope);
        long n=TARGET_ENVELOPES.incrementAndGet();if(n<=8||(n&127)==0)System.out.printf("P121_TARGET_DIGEST_ENVELOPE n=%d lookups=%d retries=%d%n",n,TARGET_LOOKUPS.get(),TARGET_RETRIES.get());
        return new TargetDigestScope(envelope);
    }
    static final class TargetDigestScope implements AutoCloseable{
        private final LookupEnvelope envelope;private boolean closed;
        TargetDigestScope(LookupEnvelope e){envelope=e;}
        @Override public void close(){
            if(closed||TARGET_SCOPE.get()!=envelope)throw new IllegalStateException("target digest scope owner/lifecycle");
            TARGET_SCOPE.remove();closed=true;envelope.close();
        }
    }
    static boolean canRetryTargetDigestPressure(Throwable failure){return pureAdmissionPressure(failure,0);}
    private static boolean pureAdmissionPressure(Throwable failure,int depth){
        if(depth>8||!(failure instanceof HeapAdmissionDeniedException))return false;
        if(failure.getCause()!=null&&!pureAdmissionPressure(failure.getCause(),depth+1))return false;
        for(Throwable previous:failure.getSuppressed())if(!pureAdmissionPressure(previous,depth+1))return false;
        return true;
    }
    static void targetDigestRetry(){
        long n=TARGET_RETRIES.incrementAndGet();if(n<=8||(n&127)==0)System.out.printf("P121_TARGET_DIGEST_RETRY n=%d%n",n);
    }
    static LookupPhase targetDigestPhase(long bytes)throws IOException{
        var root=TARGET_SCOPE.get();return root!=null&&root.retained!=null?root.phase(bytes):reserve(bytes);
    }
    static LookupEnvelope openSelectedLookupEnvelope()throws IOException{
        var root=TARGET_SCOPE.get();
        if(root!=null&&root.retained!=null){TARGET_LOOKUPS.incrementAndGet();return new LookupEnvelope(root);}
        Lease retained=null;''')
s=once(s,'''        private Lease retained;
        private boolean active,closed;
        LookupEnvelope(Lease retained){this.retained=retained;}''','''        private Lease retained;
        private final LookupEnvelope parent;
        private boolean active,closed;
        LookupEnvelope(Lease retained){this.retained=retained;this.parent=null;}
        LookupEnvelope(LookupEnvelope parent){this.parent=parent;}''')
s=once(s,'''            if(bytes<0L)throw new IOException("negative selected lookup phase");
            if(retained!=null&&bytes<=SELECTED_LOOKUP_ENVELOPE){''','''            if(bytes<0L)throw new IOException("negative selected lookup phase");
            if(parent!=null){
                LookupPhase borrowed=parent.phase(bytes);active=true;return new BorrowedLookupPhase(this,borrowed);
            }
            if(retained!=null&&bytes<=SELECTED_LOOKUP_ENVELOPE){''')
s=once(s,'''        private final LookupEnvelope envelope;private final Lease actual;private boolean closed;
        BorrowedLookupPhase(LookupEnvelope envelope,Lease actual)''','''        private final LookupEnvelope envelope;private final LookupPhase actual;private boolean closed;
        BorrowedLookupPhase(LookupEnvelope envelope,LookupPhase actual)''')
p.write_text(s)
p=S/"PlacementJournal.java";s=p.read_text()
a='''        String digest=PlacementDigest.computeStreamingRaw(target,targetIndex.count(target),consumer->
            targetIndex.forEach(target,id->{
                byte[] raw=readPlacementBytes(id);
                if(raw==null)throw new IOException("Target placement index references a missing placement: "+id);
                try(var lease=JournalHeapBudget.reserve(JournalHeapBudget.estimateWeight(raw.length,2L,64L*1024L))){
                    Objects.requireNonNull(lease);consumer.accept(id,raw);
                }
            }));'''
b='''        String digest;
        var scope=JournalHeapBudget.openTargetDigestScope();
        if(scope==null)digest=computeRawTargetDigest(target);
        else{
            try(scope){digest=computeRawTargetDigest(target);}
            catch(JournalHeapBudget.HeapAdmissionDeniedException denied){
                // The attempted operation computes a digest only, no WAL/index
                // writes or native save. Retry exact ordinary admissions after
                // full optional scope release; never hide any other error.
                if(poisoned||!JournalHeapBudget.canRetryTargetDigestPressure(denied))throw denied;
                JournalHeapBudget.targetDigestRetry();digest=computeRawTargetDigest(target);
            }
        }'''
s=once(s,a,b)
s=once(s,'''    private String placementDigestDecodedForUnsafe(ChunkPos target) throws IOException {''','''    private String computeRawTargetDigest(ChunkPos target)throws IOException{
        return PlacementDigest.computeStreamingRaw(target,targetIndex.count(target),consumer->
            targetIndex.forEach(target,id->{
                byte[] raw=readPlacementBytes(id);
                if(raw==null)throw new IOException("Target placement index references a missing placement: "+id);
                try(var lease=JournalHeapBudget.targetDigestPhase(JournalHeapBudget.estimateWeight(raw.length,2L,64L*1024L))){
                    Objects.requireNonNull(lease);consumer.accept(id,raw);
                }
            }));
    }
    private String placementDigestDecodedForUnsafe(ChunkPos target) throws IOException {''')
p.write_text(s)
