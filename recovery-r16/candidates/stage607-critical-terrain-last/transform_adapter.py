"""Stage607 exact source additions, only advisory reads from live barrier under tryLock."""
from pathlib import Path
import sys
base=Path(sys.argv[1])
def add(path,needle,replacement):
    p=base/path;s=p.read_text()
    assert s.count(needle)==1,(path,needle,s.count(needle))
    p.write_text(s.replace(needle,replacement))
add('crosschunk/scheduler/CrossChunkDependencyScheduler.java',
    '    public CompletableFuture<Void> registerTarget(ChunkPos target, int maxReachX, int maxReachZ) {',
    '''    /** Sample the exact existing live sole incomplete source. Ordering advice only.
     * Never wait for this lock, read the journal, invoke requester, create demands or modify ownership. */
    public ChunkPos soleAcceptedMissingSource(ChunkPos target) {
        if(!lock.tryLock())return null;
        try {
            if(closed||journalFailure!=null)return null;
            TargetBarrier barrier=targets.get(target);
            if(barrier==null||barrier.ready.isDone()||barrier.envelope.size-barrier.completedCount!=1)return null;
            int bit=barrier.completedAnchors.nextClearBit(0);
            if(bit>=barrier.envelope.size)return null;
            ChunkPos source=barrier.envelope.at(bit);
            return requestedAnchors.contains(source)&&!submittingAnchors.containsKey(source)
                &&!sessions.containsKey(source)?source:null;
        } finally {lock.unlock();}
    }

    public CompletableFuture<Void> registerTarget(ChunkPos target, int maxReachX, int maxReachZ) {''')
add('crosschunk/runtime/PnxGenerationJournalRuntime.java',
    '    public CrossChunkDependencyScheduler scheduler(){return scheduler;}',
    '''    public ChunkPos soleAcceptedMissingSource(Level expected,ChunkPos target) {
        return expected==level&&state==State.OPEN&&!shutdownStarted?scheduler.soleAcceptedMissingSource(target):null;
    }
    public CrossChunkDependencyScheduler scheduler(){return scheduler;}''')
add('TerraGenerator.java',
    '    public int dependencyReach() { return dependencyReach; }',
    '''    public int dependencyReach() { return dependencyReach; }

    @Override public Long soleAcceptedMissingSource(Level level,int targetX,int targetZ){
        // No lazy runtime creation; only read an already-bound runtime in the same Level.
        var runtime=journalRuntime;
        if(runtime==null)return null;
        var source=runtime.soleAcceptedMissingSource(level,new ChunkPos(targetX,targetZ));
        return source==null?null:Level.chunkHash(source.x(),source.z());
    }''')
print('P121_CRITICAL_TERRAIN_EXACT_ADVISORY_SOURCE calls=1,1,1')
