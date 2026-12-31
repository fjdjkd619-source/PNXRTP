from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk")
def once(s,a,b):
    if s.count(a)!=1:raise SystemExit("Stage410 preimage "+a[:100])
    return s.replace(a,b)
p=S/"journal"/"PlacementJournal.java";s=p.read_text()
a="    JournalEvent.AnchorPlanReady sourcePlanFixture("
# Stage409 may already expose package-private marker APIs. Do not change marker ownership.
if a not in s:a="    public JournalEvent.AnchorPlanReady sourcePlanFixture("
s=once(s,a,'''    public boolean isSourceReadyForFixture(String world,ChunkPos anchor)throws IOException{
        lock.lock();try{
            ensureOpen();requirePolicyWorld(world);
            if(readAnchorSequence("completed-anchors",new AnchorId(world,anchor))!=null)return true;
            if(!Boolean.getBoolean("pnxterra.fixture.sourcePlanScheduling"))return false;
            requireSourcePlanFixture();return readSourcePlanUnsafe(new AnchorId(world,anchor))!=null;
        }finally{lock.unlock();}
    }
    public boolean isSourcePlanPublishedForFixture(String world,ChunkPos anchor)throws IOException{
        lock.lock();try{ensureOpen();requireSourcePlanFixture();requirePolicyWorld(world);return readSourcePlanUnsafe(new AnchorId(world,anchor))!=null;}
        finally{lock.unlock();}
    }
'''+a)
p.write_text(s)
p=S/"scheduler"/"CrossChunkDependencyScheduler.java";s=p.read_text()
s=once(s,"            if(isAnchorComplete(anchor))completed.add(anchor);",'''            // Own target must still have its real local population marker.
            // Only foreign contributing source anchors may consume an immutable plan proof.
            if(anchor.equals(barrier.target)?isAnchorComplete(anchor):isAnchorSourceReadyFixture(anchor))completed.add(anchor);''')
a="    private void refreshDependents(ChunkPos completedAnchor) {"
s=once(s,a,'''    public boolean isAnchorSourceReadyFixture(ChunkPos anchor){
        if(!Boolean.getBoolean("pnxterra.fixture.sourcePlanScheduling"))return isAnchorComplete(anchor);
        try{return accessJournal(()->journal.isSourceReadyForFixture(worldKey,anchor));}
        catch(IOException failure){throw new JournalCommitException(failure);}
    }
    /** A distinct source-only notification: never marks the same coordinate's own target. */
    public void publishSourcePlanFixture(ChunkPos anchor)throws IOException{
        if(!Boolean.getBoolean("pnxterra.fixture.sourcePlanScheduling"))throw new IllegalStateException("source plan scheduling fixture only");
        if(!accessJournal(()->journal.isSourcePlanPublishedForFixture(worldKey,anchor)))throw new IllegalStateException("no durable source plan marker");
        lock.lock();try{
            ensureOpen();
            var dependents=barriersByAnchor.get(anchor);
            if(dependents!=null)for(var barrier:List.copyOf(dependents))if(!barrier.target.equals(anchor)){
                barrier.markCompleted(anchor);refresh(barrier);
            }
            // A source plan does not claim the target's physical generation slot.
            quiescent.signalAll();
        }finally{lock.unlock();}
    }
'''+a)
p.write_text(s)
