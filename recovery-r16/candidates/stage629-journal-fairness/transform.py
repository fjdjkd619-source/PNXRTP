from pathlib import Path
from hashlib import sha256
base=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk")
def change(path,expected,changes):
 p=base/path;s=p.read_text()
 assert sha256(s.encode()).hexdigest()==expected,(path,"exact preimage",sha256(s.encode()).hexdigest(),expected)
 for old,new in changes:
  assert s.count(old)==1,(path,"exact anchor",s.count(old))
  s=s.replace(old,new)
 p.write_text(s)
 print("P121_FAIR_JOURNAL_SOURCE",path,expected,sha256(s.encode()).hexdigest())
old_j="""    public boolean isAnchorCompleted(String worldKey, ChunkPos anchor) {
        lock.lock();
        try {
            ensureOpen(); return readAnchorSequence("completed-anchors", new AnchorId(worldKey, anchor)) != null; }
        catch (IOException failure) { throw new IllegalStateException("Could not read completed-anchor index", failure); }
        finally { lock.unlock(); }
    }"""
new_j=old_j+"""
    /** Exact single native completion read under the actual journal lock.
     * Same checks, exception semantics and lock release as isAnchorCompleted.
     * No batches or caches; both fixture arms take one lock for one row. */
    public record TimedAnchorCompletion(boolean positive,long waitNs,long holdNs,boolean hadQueued){}
    public TimedAnchorCompletion readAnchorCompletionTimed(String worldKey, ChunkPos anchor){
        if(!AnchorFairTrace.TRACE || lock.isHeldByCurrentThread() || lock.isFair()!=AnchorFairTrace.ENABLED)
            throw new IllegalStateException("Invalid fixture timed completion read");
        boolean queued=lock.hasQueuedThreads();
        long before=System.nanoTime();
        lock.lock();
        long entered=System.nanoTime(),hold;
        boolean positive;
        try{
            ensureOpen();
            positive=readAnchorSequence("completed-anchors",new AnchorId(worldKey,anchor))!=null;
        }catch(IOException failure){throw new IllegalStateException("Could not read completed-anchor index",failure);}
        finally{hold=System.nanoTime()-entered;lock.unlock();}
        return new TimedAnchorCompletion(positive,entered-before,hold,queued);
    }
"""
change("journal/PlacementJournal.java","22852e3ca8a152b424578aa115f01689844eef81cbf2c864c98be7251647f9aa",[
 ("private final ReentrantLock lock = new ReentrantLock();","private final ReentrantLock lock = new ReentrantLock(AnchorFairTrace.ENABLED);"),
 (old_j,new_j)])
old_s="""        Set<ChunkPos> completed=new HashSet<>();
        for(ChunkPos anchor:candidates){
            if(isAnchorComplete(anchor))completed.add(anchor);
        }
        if(completed.isEmpty())return;"""
new_s="""        Set<ChunkPos> completed=new HashSet<>();
        if(!AnchorFairTrace.TRACE){
            for(ChunkPos anchor:candidates){
                if(isAnchorComplete(anchor))completed.add(anchor);
            }
        }else{
            long wait=0,hold=0,maxWait=0,maxHold=0;
            int queued=0,over10=0,over100=0;
            for(ChunkPos anchor:candidates){
                ensureHealthy();
                PlacementJournal.TimedAnchorCompletion read;
                try {read=accessJournal(()->journal.readAnchorCompletionTimed(worldKey,anchor));}
                catch(IOException impossible){throw new AssertionError("read-only journal call threw checked I/O",impossible);}
                if(read.positive())completed.add(anchor);
                wait+=read.waitNs();hold+=read.holdNs();
                maxWait=Math.max(maxWait,read.waitNs());
                maxHold=Math.max(maxHold,read.holdNs());
                queued+=read.hadQueued()?1:0;
                over10+=read.waitNs()>=10_000_000L?1:0;
                over100+=read.waitNs()>=100_000_000L?1:0;
            }
            AnchorFairTrace.record(candidates.size(),completed.size(),queued,over10,over100,wait,hold,maxWait,maxHold);
        }
        if(completed.isEmpty())return;"""
change("scheduler/CrossChunkDependencyScheduler.java","0c6d8940565159bcfda464f9e43cbf50bab4d7a15e0d01067a2498c50bd59cdd",[(old_s,new_s)])
