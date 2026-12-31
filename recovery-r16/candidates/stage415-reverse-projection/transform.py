from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk")
def once(s,a,b):
    if s.count(a)!=1:raise SystemExit("Stage415 preimage "+a[:120]+" count="+str(s.count(a)))
    return s.replace(a,b)
p=S/"journal"/"PlacementProjection.java";s=p.read_text()
a="    public static NavigableMap<Position, Winner> resolve(Collection<PlacementRecord> records, ChunkPos target) {"
s=once(s,a,'''    private static final java.util.concurrent.atomic.AtomicLong REVERSE_CALLS=new java.util.concurrent.atomic.AtomicLong();
    public static NavigableMap<Position, Winner> resolve(Collection<PlacementRecord> records, ChunkPos target) {
        if(!Boolean.getBoolean("pnxterra.fixture.reverseProjection")&&!Boolean.getBoolean("pnxterra.fixture.projectionTiming"))return resolveOriginal(records,target);
        boolean reverse=Boolean.getBoolean("pnxterra.fixture.reverseProjection");long begin=System.nanoTime();
        var selected=reverse?resolveReverse(records,target):resolveOriginal(records,target);long chosen=System.nanoTime()-begin;
        long n=REVERSE_CALLS.incrementAndGet();long shadow=0;
        if(reverse&&Boolean.getBoolean("pnxterra.fixture.reverseProjectionShadow")&&n<=64){
            long at=System.nanoTime();
            var original=resolveOriginal(records,target);shadow=System.nanoTime()-at;
            if(!selected.equals(original))throw new IllegalStateException("reverse projection differs from native root/local winner semantics");
            System.out.println("P121_REVERSE_PROJECTION_SHADOW n="+n);
        }
        if(n<=16||(n&63)==0)System.out.printf(java.util.Locale.ROOT,"P121_REVERSE_PROJECTION n=%d reverse=%s records=%d winners=%d chosenMs=%.3f shadowMs=%.3f%n",n,reverse,records.size(),selected.size(),chosen/1e6,shadow/1e6);
        return selected;
    }
    /** Root order unchanged; reverse script order means the first local occurrence
     * is its last write. putIfAbsent simultaneously retains the first stable root.
     * TreeMap final position order identical, no per-record temporary local map. */
    static NavigableMap<Position,Winner> resolveReverse(Collection<PlacementRecord> records,ChunkPos target){
        Objects.requireNonNull(target,"target");var winners=new TreeMap<Position,Winner>();
        for(var record:orderedRecords(records)){
            String id=record.key().stableId();var writes=record.writes();
            for(int i=writes.size()-1;i>=0;i--){
                var w=writes.get(i);
                if((w.x()>>4)!=target.x()||(w.z()>>4)!=target.z())continue;
                var at=new Position(w.x(),w.y(),w.z(),w.layer());
                winners.putIfAbsent(at,new Winner(id,w));
            }
        }
        return Collections.unmodifiableNavigableMap(winners);
    }
    static NavigableMap<Position, Winner> resolveOriginal(Collection<PlacementRecord> records, ChunkPos target) {''')
p.write_text(s)
p=S/"scheduler"/"CrossChunkDependencyScheduler.java";s=p.read_text()
a="                ensureOpen();\n                boolean accepted = requester.request(anchor);"
assert s.count(a)==2
s=s.replace(a,"                ensureRequestOpen();\n                boolean accepted = requester.request(anchor);")
a="    private void ensureOpen() {"
s=once(s,a,'''    private void ensureRequestOpen(){
        ensureHealthy();
        if(closed)throw new org.powernukkitx.level.generator.ControlledGenerationShutdownException("Cross-chunk dependency request cancelled during scheduler close");
    }
'''+a)
p.write_text(s)
p=S/"runtime"/"PnxGenerationJournalRuntime.java";s=p.read_text()
s=once(s,"    private boolean requestAnchor(ChunkPos anchor){\n        ensureOpen();","""    private boolean requestAnchor(ChunkPos anchor){
        scheduler.ensureHealthy();
        if(shutdownStarted||state!=State.OPEN)throw new org.powernukkitx.level.generator.ControlledGenerationShutdownException("Source request cancelled during level close");""")
p.write_text(s)
