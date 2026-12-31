from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage538 exact preimage "+a[:100]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=S/"journal/PlacementJournal.java";s=p.read_text()
s=once(s,"    public boolean isAnchorCompleted(String worldKey, ChunkPos anchor) {",'''    /** Bounded batch uses the same selected native index and the same journal
     * open/poison check as individual reads. No negative or recovered hint is
     * retained across calls, and partial results are never returned on failure. */
    public Set<ChunkPos> completedAnchorBatch(String worldKey,List<ChunkPos> anchors){
        Objects.requireNonNull(worldKey,"world");Objects.requireNonNull(anchors,"anchors");
        if(anchors.size()>32)throw new IllegalArgumentException("completed anchor batch exceeds 32");
        var input=List.copyOf(anchors);var completed=new HashSet<ChunkPos>();
        lock.lock();
        try{
            ensureOpen();
            for(var anchor:input)if(readAnchorSequence("completed-anchors",new AnchorId(worldKey,anchor))!=null)completed.add(anchor);
            return Set.copyOf(completed);
        }catch(IOException failure){throw new IllegalStateException("Could not read completed-anchor index",failure);}
        finally{lock.unlock();}
    }
    public boolean isAnchorCompleted(String worldKey, ChunkPos anchor) {''')
p.write_text(s)
p=S/"scheduler/CrossChunkDependencyScheduler.java";s=p.read_text()
s=once(s,"    private final Set<ChunkPos> requestedAnchors = new HashSet<>();",'''    private final Set<ChunkPos> requestedAnchors = new HashSet<>();
    private static final boolean BATCH_REFRESH=Boolean.getBoolean("pnxterra.fixture.recentAnchorRefresh");
    /** Only successful live durable AnchorCompleted events in this exact
     * scheduler/world. FIFO hint, not a retained-history index or authority. */
    private final LinkedHashSet<ChunkPos> recentDurableAnchors=new LinkedHashSet<>();
    private final java.util.concurrent.atomic.AtomicLong refreshes=new java.util.concurrent.atomic.AtomicLong(),recentHits=new java.util.concurrent.atomic.AtomicLong(),activeSkipped=new java.util.concurrent.atomic.AtomicLong(),diskCandidates=new java.util.concurrent.atomic.AtomicLong(),batchReads=new java.util.concurrent.atomic.AtomicLong();
    private void noteRefresh(int cached,int live,int candidates,int batches){
        if(!BATCH_REFRESH)return;
        long n=refreshes.incrementAndGet(),h=recentHits.addAndGet(cached),a=activeSkipped.addAndGet(live),d=diskCandidates.addAndGet(candidates),b=batchReads.addAndGet(batches);
        if(n<=8||(n&127L)==0)System.out.printf("P121_RECENT_ANCHOR_REFRESH n=%d cacheHits=%d activeSkips=%d diskCandidates=%d batches=%d%n",n,h,a,d,b);
    }''')
a='''    private void refreshCompletedAnchors(TargetBarrier barrier){
        List<ChunkPos> candidates=new ArrayList<>();
        lock.lock();try{
            if(closed||journalFailure != null||barrier.ready.isDone()||targets.get(barrier.target)!=barrier)return;
            for (int i = barrier.completedAnchors.nextClearBit(0); i < barrier.envelope.size;
                 i = barrier.completedAnchors.nextClearBit(i + 1)) {
                candidates.add(barrier.envelope.at(i));
            }
        }finally{lock.unlock();}
        if(candidates.isEmpty())return;

        Set<ChunkPos> completed=new HashSet<>();
        for(ChunkPos anchor:candidates){
            if(isAnchorComplete(anchor))completed.add(anchor);
        }
        if(completed.isEmpty())return;'''
b='''    private void refreshCompletedAnchors(TargetBarrier barrier){
        List<ChunkPos> candidates=new ArrayList<>();int cached=0,live=0,batches=0;
        lock.lock();try{
            if(closed||journalFailure != null||barrier.ready.isDone()||targets.get(barrier.target)!=barrier)return;
            for (int i = barrier.completedAnchors.nextClearBit(0); i < barrier.envelope.size;
                 i = barrier.completedAnchors.nextClearBit(i + 1)) {
                ChunkPos anchor=barrier.envelope.at(i);
                if(BATCH_REFRESH&&recentDurableAnchors.contains(anchor)){
                    // Exact same-world successful completed event already owned
                    // by this running scheduler; like a live reverse-index bit.
                    barrier.markCompleted(anchor);cached++;continue;
                }
                if(BATCH_REFRESH&&sessions.containsKey(anchor)){
                    // Active session cannot be complete under scheduler lock.
                    // This registered barrier is already in the reverse index;
                    // the ordinary durable completion callback will mark it.
                    live++;continue;
                }
                candidates.add(anchor);
            }
            if(BATCH_REFRESH)refresh(barrier);
        }finally{lock.unlock();}
        if(candidates.isEmpty()){noteRefresh(cached,live,0,0);return;}

        Set<ChunkPos> completed=new HashSet<>();
        if(BATCH_REFRESH){
            for(int at=0;at<candidates.size();at+=32){
                var batch=candidates.subList(at,Math.min(candidates.size(),at+32));
                try{completed.addAll(accessJournal(()->journal.completedAnchorBatch(worldKey,batch)));}
                catch(IOException impossible){throw new AssertionError("read-only anchor batch threw checked I/O",impossible);}
                batches++;
            }
        }else for(ChunkPos anchor:candidates){
            if(isAnchorComplete(anchor))completed.add(anchor);
        }
        noteRefresh(cached,live,candidates.size(),batches);
        if(completed.isEmpty())return;'''
s=once(s,a,b)
s=once(s,'''                accessJournal(() -> journal.appendAnchorCompleted(worldKey,anchor));
                completed=true;''','''                accessJournal(() -> journal.appendAnchorCompleted(worldKey,anchor));
                if(BATCH_REFRESH&&!closed){
                    recentDurableAnchors.add(anchor);
                    if(recentDurableAnchors.size()>4096)recentDurableAnchors.removeFirst();
                }
                completed=true;''')
s=once(s,"            journalFailure = marker;","            journalFailure = marker;\n            recentDurableAnchors.clear();")
s=once(s,"            closed = true;","            closed = true;\n            recentDurableAnchors.clear();")
p.write_text(s)
