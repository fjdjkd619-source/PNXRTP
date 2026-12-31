from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage521 exact preimage "+a[:140]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=S/"JournalHeapBudget.java";s=p.read_text()
s=once(s,'    static final class TargetDigestScope implements AutoCloseable{','''    private static final boolean PROJECTION_LOOKUP_SCOPE=Boolean.getBoolean("pnxterra.fixture.projectionLookupEnvelope");
    private static final java.util.concurrent.atomic.AtomicLong PROJECTION_SCOPES=new java.util.concurrent.atomic.AtomicLong(),PROJECTION_LOOKUPS=new java.util.concurrent.atomic.AtomicLong();
    // Same independent bounded scratch lease as target digest. Only selected
    // lookup page/row/frame children borrow. Decoded lists and every decode
    // admission remain independent, with no data retained in this scope.
    static TargetDigestScope openProjectionLookupScope()throws IOException{
        if(!PROJECTION_LOOKUP_SCOPE)return null;
        var scope=openTargetDigestScope();
        if(scope!=null)scope.envelope.projection=true;
        return scope;
    }
    static boolean canRetryProjectionPressure(Throwable wrapper){
        return wrapper!=null&&wrapper.getClass()==IllegalStateException.class
            &&wrapper.getSuppressed().length==0&&canRetryTargetDigestPressure(wrapper.getCause());
    }
    static final class TargetDigestScope implements AutoCloseable{''')
s=once(s,'            TARGET_SCOPE.remove();closed=true;envelope.close();','''            TARGET_SCOPE.remove();closed=true;envelope.close();
            if(envelope.projection){
                long n=PROJECTION_SCOPES.incrementAndGet(),lookups=PROJECTION_LOOKUPS.addAndGet(envelope.projectionLookups);
                if(n<=8||(n&127L)==0)System.out.printf("P121_PROJECTION_LOOKUP_SCOPE n=%d lookups=%d%n",n,lookups);
            }''')
s=once(s,'        if(root!=null&&root.retained!=null){TARGET_LOOKUPS.incrementAndGet();return new LookupEnvelope(root);}','''        if(root!=null&&root.retained!=null){
            TARGET_LOOKUPS.incrementAndGet();
            if(root.projection)root.projectionLookups++;
            return new LookupEnvelope(root);
        }''')
s=once(s,'        private boolean active,closed;\n        LookupEnvelope(Lease retained)', '        private boolean active,closed,projection;\n        private long projectionLookups;\n        LookupEnvelope(Lease retained)')
p.write_text(s)
p=S/"PlacementJournal.java";s=p.read_text()
s=once(s,'''            ensureOpen();
            return placementsForUnsafe(target);''','''            ensureOpen();
            var scope=JournalHeapBudget.openProjectionLookupScope();
            if(scope==null)return placementsForUnsafe(target);
            try(scope){return placementsForUnsafe(target);}
            catch(IllegalStateException denied){
                // Same read-only target list, never retry mutation, poison,
                // generic IO, or a failed scope cleanup.
                if(poisoned||!JournalHeapBudget.canRetryProjectionPressure(denied))throw denied;
                JournalHeapBudget.targetDigestRetry();
                return placementsForUnsafe(target);
            }''')
p.write_text(s)
