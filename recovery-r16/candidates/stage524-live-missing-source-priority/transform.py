from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage524 exact preimage "+a[:100]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=S/"crosschunk/scheduler/CrossChunkDependencyScheduler.java";s=p.read_text()
s=once(s,"    public CompletableFuture<Void> activateTarget(ChunkPos target){",'''    /** Best-effort read-only snapshot of the actual active dependency
     * barrier bits. Never takes the journal lock or performs a lookup.
     * A busy scheduler yields null instead of impeding real generation. */
    public Set<ChunkPos> liveMissingSourcePriority(ChunkPos target){
        if(!lock.tryLock())return null;
        try{
            if(closed||journalFailure!=null)return null;
            var barrier=targets.get(target);
            if(barrier==null||barrier.envelope.size>289)return null;
            var missing=new HashSet<ChunkPos>();
            for(int i=barrier.completedAnchors.nextClearBit(0);i<barrier.envelope.size;i=barrier.completedAnchors.nextClearBit(i+1))
                missing.add(barrier.envelope.at(i));
            return Set.copyOf(missing);
        }finally{lock.unlock();}
    }
    public CompletableFuture<Void> activateTarget(ChunkPos target){''')
p.write_text(s)
p=S/"crosschunk/runtime/PnxGenerationJournalRuntime.java";s=p.read_text()
s=once(s,"    public CompletableFuture<Void> activateTarget(ChunkPos target){",'''    public java.util.Set<ChunkPos> liveMissingSourcePriority(ChunkPos target){
        return scheduler.liveMissingSourcePriority(target);
    }
    public CompletableFuture<Void> activateTarget(ChunkPos target){''')
p.write_text(s)
p=S/"TerraGenerator.java";s=p.read_text()
s=once(s,"org.powernukkitx.level.generator.CertifiedSourcePriority {","org.powernukkitx.level.generator.LiveSourcePriority {")
a="    @Override public java.util.Set<Long> certifiedSourcePriority(Level level,int targetX,int targetZ){"
s=once(s,a,'''    @Override public java.util.Set<Long> liveMissingSourcePriority(Level level,int x,int z){
        // Never lazily open/create a journal for an ordering hint.
        var runtime=journalRuntime;
        if(runtime==null||!runtime.worldKey().equals(level.getName()+"|"+level.getSeed()+"|dimension="+dimensionData.getDimensionId()))return null;
        var missing=runtime.liveMissingSourcePriority(new ChunkPos(x,z));
        if(missing==null)return null;
        var result=new java.util.HashSet<Long>();
        for(var anchor:missing)result.add(Level.chunkHash(anchor.x(),anchor.z()));
        return java.util.Set.copyOf(result);
    }
'''+a)
p.write_text(s)
