"""Stage620 adds one bounded read-only snapshot after Stage607's guarded adapter transform."""
from pathlib import Path
import sys
base=Path(sys.argv[1])
def add(path,needle,replacement):
    p=base/path;s=p.read_text()
    assert s.count(needle)==1,(path,needle,s.count(needle))
    p.write_text(s.replace(needle,replacement))
add('crosschunk/scheduler/CrossChunkDependencyScheduler.java',
    '    public CompletableFuture<Void> registerTarget(ChunkPos target, int maxReachX, int maxReachZ) {',
    '''    /** Return a bounded snapshot of actual missing accepted/active anchors.
     * No requester, journal, waiting lock or native state query under lock. */
    public java.util.Set<ChunkPos> closingAcceptedMissingSources(ChunkPos target) {
        if(!lock.tryLock())return null;
        try {
            if(closed||journalFailure!=null)return null;
            TargetBarrier barrier=targets.get(target);
            if(barrier==null||barrier.ready.isDone())return null;
            int missing=barrier.envelope.size-barrier.completedCount;
            if(missing<2||missing>8)return null;
            var result=new java.util.HashSet<ChunkPos>(missing);
            for(int bit=barrier.completedAnchors.nextClearBit(0);bit<barrier.envelope.size;bit=barrier.completedAnchors.nextClearBit(bit+1)){
                if(result.size()>=missing)return null;
                ChunkPos source=barrier.envelope.at(bit);
                // Pending submission is not an accepted native request. Active sessions
                // remain part of the closure cost, but only native pending work is scored.
                if(submittingAnchors.containsKey(source)||(!requestedAnchors.contains(source)&&!sessions.containsKey(source)))return null;
                if(!result.add(source))return null;
            }
            return result.size()==missing?java.util.Set.copyOf(result):null;
        } finally {lock.unlock();}
    }

    public CompletableFuture<Void> registerTarget(ChunkPos target, int maxReachX, int maxReachZ) {''')
add('crosschunk/runtime/PnxGenerationJournalRuntime.java',
    '    public CrossChunkDependencyScheduler scheduler(){return scheduler;}',
    '''    public java.util.Set<ChunkPos> closingAcceptedMissingSources(Level expected,ChunkPos target) {
        return expected==level&&state==State.OPEN&&!shutdownStarted?scheduler.closingAcceptedMissingSources(target):null;
    }
    public CrossChunkDependencyScheduler scheduler(){return scheduler;}''')
add('TerraGenerator.java',
    '    public int dependencyReach() { return dependencyReach; }',
    '''    public int dependencyReach() { return dependencyReach; }

    @Override public java.util.Set<Long> closingAcceptedMissingSources(Level level,int targetX,int targetZ){
        var runtime=journalRuntime;
        if(runtime==null)return null;
        // The adapter lock has been released before native coordinates are examined.
        var sources=runtime.closingAcceptedMissingSources(level,new ChunkPos(targetX,targetZ));
        if(sources==null)return null;
        var packed=new java.util.HashSet<Long>(sources.size());
        for(var source:sources)packed.add(Level.chunkHash(source.x(),source.z()));
        return packed.size()==sources.size()?java.util.Set.copyOf(packed):null;
    }''')
print('P121_CLOSING_COHORT_EXACT_ADVISORY_SOURCE calls=1,1,1')
