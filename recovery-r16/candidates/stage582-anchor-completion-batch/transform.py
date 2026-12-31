from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage582 exact preimage "+a[:140]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=S/"journal/PlacementJournal.java";s=p.read_text()
s=once(s,'    public boolean isAnchorCompleted(String worldKey, ChunkPos anchor) {','''    private static final java.util.concurrent.atomic.AtomicLong COMPLETION_BATCH_READS=new java.util.concurrent.atomic.AtomicLong();
    /** Same exact durable read/validation as isAnchorCompleted, at most eight
     * anchors under one ordinary journal lock. No positive or negative cache,
     * no authority change, no lock held across scheduler callbacks. */
    public Set<ChunkPos> completedAnchorsAmong(String worldKey,List<ChunkPos> candidates){
        Objects.requireNonNull(worldKey,"world");Objects.requireNonNull(candidates,"candidates");
        if(candidates.isEmpty()||candidates.size()>8)throw new IllegalArgumentException("bounded completion batch");
        var input=List.copyOf(candidates);
        lock.lock();try{
            ensureOpen();
            var completed=new HashSet<ChunkPos>();
            for(var anchor:input)if(readAnchorSequence("completed-anchors",new AnchorId(worldKey,anchor))!=null)completed.add(anchor);
            long n=COMPLETION_BATCH_READS.incrementAndGet();
            if(n<=8||(n&127)==0)System.out.println("P121_ANCHOR_COMPLETION_BATCH n="+n+" count="+input.size()+" completed="+completed.size());
            return Set.copyOf(completed);
        }catch(IOException failure){throw new IllegalStateException("Could not read completed-anchor index",failure);}
        finally{lock.unlock();}
    }
    public boolean isAnchorCompleted(String worldKey, ChunkPos anchor) {''')
p.write_text(s)
p=S/"scheduler/CrossChunkDependencyScheduler.java";s=p.read_text()
s=once(s,'''        Set<ChunkPos> completed=new HashSet<>();
        for(ChunkPos anchor:candidates){
            if(isAnchorComplete(anchor))completed.add(anchor);
        }''','''        Set<ChunkPos> completed=new HashSet<>();
        if(Boolean.getBoolean("pnxterra.fixture.anchorCompletionBatch")){
            for(int i=0;i<candidates.size();i+=8){
                ensureHealthy();var batch=candidates.subList(i,Math.min(i+8,candidates.size()));
                try{completed.addAll(accessJournal(()->journal.completedAnchorsAmong(worldKey,batch)));}
                catch(IOException impossible){throw new AssertionError("read-only completion batch threw checked I/O",impossible);}
            }
        }else for(ChunkPos anchor:candidates){
            if(isAnchorComplete(anchor))completed.add(anchor);
        }''')
p.write_text(s)
