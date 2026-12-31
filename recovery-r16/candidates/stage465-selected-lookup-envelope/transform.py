from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage465 exact preimage "+a[:150]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=S/"JournalHeapBudget.java";s=p.read_text()
s=once(s,"    static final class HeapAdmissionDeniedException extends IOException {",'''    private static final long SELECTED_LOOKUP_ENVELOPE=32L*1024*1024;
    private static final boolean LOOKUP_ENVELOPE_ENABLED=Boolean.getBoolean("pnxterra.fixture.selectedLookupEnvelope");
    private static final java.util.concurrent.atomic.AtomicLong LOOKUP_ENVELOPE_N=new java.util.concurrent.atomic.AtomicLong(),LOOKUP_BORROW_N=new java.util.concurrent.atomic.AtomicLong(),LOOKUP_FALLBACK_N=new java.util.concurrent.atomic.AtomicLong();
    /** One short synchronous selected historical lookup, fresh outer
     * admission. Page, selected row, and exact frame phases never overlap.
     * No retained data or quota sample persists across lookups.
     * Existing recovery-borrow semantics stay unchanged.
     */
    static LookupEnvelope openSelectedLookupEnvelope()throws IOException{
        Lease retained=null;
        if(LOOKUP_ENVELOPE_ENABLED&&RECOVERY_SCOPE.get()==null){
            try{retained=tryRetainThinEnvelope(SELECTED_LOOKUP_ENVELOPE);}
            catch(HeapAdmissionDeniedException denied){LOOKUP_FALLBACK_N.incrementAndGet();}
        }
        if(retained!=null){long n=LOOKUP_ENVELOPE_N.incrementAndGet();if(n<=8||(n&4095)==0)System.out.printf("P121_LOOKUP_ENVELOPE n=%d borrowed=%d fallback=%d%n",n,LOOKUP_BORROW_N.get(),LOOKUP_FALLBACK_N.get());}
        return retained==null?null:new LookupEnvelope(retained);
    }
    static LookupPhase lookupPhase(LookupEnvelope envelope,long bytes)throws IOException{
        return envelope==null?reserve(bytes):envelope.phase(bytes);
    }
    static final class LookupEnvelope implements AutoCloseable{
        private final Thread owner=Thread.currentThread();
        private Lease retained;
        private boolean active,closed;
        LookupEnvelope(Lease retained){this.retained=retained;}
        private void check(){if(owner!=Thread.currentThread()||closed)throw new IllegalStateException("selected lookup envelope owner/lifecycle");}
        LookupPhase phase(long bytes)throws IOException{
            check();if(active)throw new IllegalStateException("selected lookup phases overlap");
            if(bytes<0L)throw new IOException("negative selected lookup phase");
            if(retained!=null&&bytes<=SELECTED_LOOKUP_ENVELOPE){
                active=true;LOOKUP_BORROW_N.incrementAndGet();return new BorrowedLookupPhase(this,null);
            }
            // Large phase uses the exact existing global or recovery
            // reservation, after releasing optional retained scratch.
            if(retained!=null){retained.close();retained=null;LOOKUP_FALLBACK_N.incrementAndGet();}
            Lease actual=reserve(bytes);active=true;return new BorrowedLookupPhase(this,actual);
        }
        @Override public void close(){check();if(active)throw new IllegalStateException("selected lookup phase leaked");closed=true;if(retained!=null)retained.close();}
    }
    interface LookupPhase extends AutoCloseable{ @Override void close(); }
    static final class BorrowedLookupPhase implements LookupPhase{
        private final LookupEnvelope envelope;private final Lease actual;private boolean closed;
        BorrowedLookupPhase(LookupEnvelope envelope,Lease actual){this.envelope=envelope;this.actual=actual;}
        @Override public void close(){if(closed)return;if(envelope!=null)envelope.check();if(actual!=null)actual.close();closed=true;if(envelope!=null)envelope.active=false;}
    }
    static final class HeapAdmissionDeniedException extends IOException {''')
s=once(s,"    static final class Lease implements AutoCloseable {","    static final class Lease implements LookupPhase {")
p.write_text(s)
p=Path("recovery-r16/candidates/stage364-packed-cow/CowNativeIndex.java");s=p.read_text()
s=once(s,""" static byte[] getAdmitted(Path root,Open o,String family,String key)throws IOException{
  int id=NativeShardCatalog.shard""",""" static byte[] getAdmitted(Path root,Open o,String family,String key)throws IOException{
  return getAdmitted(root,o,family,key,null);
 }
 static byte[] getAdmitted(Path root,Open o,String family,String key,JournalHeapBudget.LookupEnvelope envelope)throws IOException{
  int id=NativeShardCatalog.shard""")
s=once(s,"try(var pageLease=JournalHeapBudget.reserve(24L*1024*1024))","try(var pageLease=JournalHeapBudget.lookupPhase(envelope,24L*1024*1024))")
s=once(s,"try(var rowLease=JournalHeapBudget.reserve(reserved))","try(var rowLease=JournalHeapBudget.lookupPhase(envelope,reserved))")
p.write_text(s)
p=Path("recovery-r16/candidates/stage397-compact-locator-capacity/CompositeEpoch.java");s=p.read_text()
a=""" static byte[] readStablePayload(Path dir,IncrementalEpoch.Session session,Roots roots,String id)throws IOException{
  byte[] value=CowNativeIndex.getAdmitted(dir.resolve("locator"),roots.locator(),FAMILY,id);"""
b=""" static byte[] readStablePayload(Path dir,IncrementalEpoch.Session session,Roots roots,String id)throws IOException{
  try(var envelope=JournalHeapBudget.openSelectedLookupEnvelope()){
  byte[] value=CowNativeIndex.getAdmitted(dir.resolve("locator"),roots.locator(),FAMILY,id,envelope);"""
s=once(s,a,b)
s=once(s,"try(var lease=JournalHeapBudget.reserve(reserved)){","try(var lease=JournalHeapBudget.lookupPhase(envelope,reserved)){")
s=once(s,"   return payload;\n  }\n }\n}","   return payload;\n  }\n  } // all selected sequential phases complete\n }\n}")
p.write_text(s)
