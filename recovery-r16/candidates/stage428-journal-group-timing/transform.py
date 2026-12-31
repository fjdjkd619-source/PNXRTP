from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk")
p=S/"journal/PlacementJournal.java"
s=p.read_text()
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage428 preimage "+a[:120]+" count="+str(s.count(a)))
 return s.replace(a,b)
s=once(s,"    public boolean isAnchorCompleted(String worldKey, ChunkPos anchor) {",'''    /** Exact positive completion rows read under one lock; no cached authority. */
    public Set<ChunkPos> completedAnchorsBatch(String worldKey,List<ChunkPos> candidates){
        Objects.requireNonNull(candidates,"candidates");
        if(candidates.size()>16)throw new IllegalArgumentException("completed anchor read batch limit");
        lock.lock();
        try{
            ensureOpen();Set<ChunkPos> result=new HashSet<>();
            for(ChunkPos a:candidates)if(readAnchorSequence("completed-anchors",new AnchorId(worldKey,Objects.requireNonNull(a)))!=null)result.add(a);
            long n=COMPLETION_BATCH_READS.incrementAndGet();
            if(n<=8||(n&255)==0)System.out.printf("P121_ANCHOR_BATCH n=%d requested=%d positives=%d%n",n,candidates.size(),result.size());
            return Set.copyOf(result);
        }catch(IOException failure){throw new IllegalStateException("Could not read completed-anchor index",failure);}
        finally{lock.unlock();}
    }
    private static final java.util.concurrent.atomic.AtomicLong COMPLETION_BATCH_READS=new java.util.concurrent.atomic.AtomicLong();
    private static final java.util.concurrent.atomic.AtomicLong GROUP_PROFILE_COUNT=new java.util.concurrent.atomic.AtomicLong();
    public boolean isAnchorCompleted(String worldKey, ChunkPos anchor) {''')
a=s.index("    List<Long> appendPlacementGroupForTest(");b=s.index("    /** Bounded group frame write",a);x=s[a:b]
x=once(x,"        lock.lock();",'''        long profileN=GROUP_PROFILE_COUNT.incrementAndGet();
        boolean profile=Boolean.getBoolean("pnxterra.fixture.groupTiming")&&(profileN<=16||(profileN&15)==0);
        long lockStart=profile?System.nanoTime():0L;
        lock.lock();
        long locked=profile?System.nanoTime():0L,loadNs=0,encodeNs=0,targetNs=0;''')
x=once(x,"                Map<String,PreparedPlacement> staged=new HashMap<>();","                long planStart=profile?System.nanoTime():0L;\n                Map<String,PreparedPlacement> staged=new HashMap<>();")
x=once(x,"                    PlacementRecord old=loadPlacement(id);","                    long itemStart=profile?System.nanoTime():0L;\n                    PlacementRecord old=loadPlacement(id);\n                    if(profile)loadNs+=System.nanoTime()-itemStart;")
x=once(x,"                    try{payload=encodeCurrentEvent","                    itemStart=profile?System.nanoTime():0L;\n                    try{payload=encodeCurrentEvent")
x=once(x,"                    weight=Math.addExact(weight,payload.length);","                    if(profile)encodeNs+=System.nanoTime()-itemStart;\n                    weight=Math.addExact(weight,payload.length);")
x=once(x,"                    mutations.addAll(projectedTargets.plan(id,record.targetChunks()));","                    itemStart=profile?System.nanoTime():0L;\n                    mutations.addAll(projectedTargets.plan(id,record.targetChunks()));\n                    if(profile)targetNs+=System.nanoTime()-itemStart;")
x=once(x,"                history.ensureEncodedBatchCapacity(frames);","                long planEnd=profile?System.nanoTime():0L,preflightEnd=0L,forceEnd=0L;\n                history.ensureEncodedBatchCapacity(frames);")
x=once(x,"                    appendBoundedFrameGroup(frames,frameBytes,transferred);","                    preflightEnd=profile?System.nanoTime():0L;\n                    appendBoundedFrameGroup(frames,frameBytes,transferred);\n                    forceEnd=profile?System.nanoTime():0L;")
x=once(x,"                    nextSequence=sequence;","                    nextSequence=sequence;\n                    if(profile)System.out.printf(java.util.Locale.ROOT,\"P121_GROUP_PHASE n=%d input=%d new=%d bytes=%d waitMs=%.3f reserveMs=%.3f planMs=%.3f loadMs=%.3f encodeMs=%.3f targetMs=%.3f preflightMs=%.3f forceMs=%.3f publishMs=%.3f%n\",profileN,records.size(),prepared.size(),frameBytes,(locked-lockStart)/1e6,(planStart-locked)/1e6,(planEnd-planStart)/1e6,loadNs/1e6,encodeNs/1e6,targetNs/1e6,(preflightEnd-planEnd)/1e6,(forceEnd-preflightEnd)/1e6,(System.nanoTime()-forceEnd)/1e6);")
s=s[:a]+x+s[b:];p.write_text(s)
p=S/"scheduler/CrossChunkDependencyScheduler.java";s=p.read_text()
a='''        Set<ChunkPos> completed=new HashSet<>();
        for(ChunkPos anchor:candidates){
            if(isAnchorComplete(anchor))completed.add(anchor);
        }'''
b='''        Set<ChunkPos> completed=new HashSet<>();
        if(Boolean.getBoolean("pnxterra.fixture.batchAnchorRead")){
            for(int from=0;from<candidates.size();from+=16){
                int until=Math.min(from+16,candidates.size());
                List<ChunkPos> part=candidates.subList(from,until);
                ensureHealthy();
                try{completed.addAll(accessJournal(()->journal.completedAnchorsBatch(worldKey,part)));}
                catch(IOException impossible){throw new AssertionError("read-only batch journal call threw checked I/O",impossible);}
            }
        }else for(ChunkPos anchor:candidates){
            if(isAnchorComplete(anchor))completed.add(anchor);
        }'''
s=once(s,a,b);p.write_text(s)
