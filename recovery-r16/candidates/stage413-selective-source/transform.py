from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra")
def once(s,a,b):
    if s.count(a)!=1:raise SystemExit("Stage413 preimage "+a[:140]+" count="+str(s.count(a)))
    return s.replace(a,b)
p=S/"TerraGenerator.java";s=p.read_text()
a="    private volatile boolean fixtureSourceClosing;"
s=once(s,a,a+'''
    private final java.util.concurrent.atomic.LongAdder fixtureSourceAbsent=new java.util.concurrent.atomic.LongAdder(),
        fixtureSourcePlaceholder=new java.util.concurrent.atomic.LongAdder(),fixtureSourceViewRejected=new java.util.concurrent.atomic.LongAdder(),
        fixtureSourceTerrainRejected=new java.util.concurrent.atomic.LongAdder(),fixtureSourceBusyRejected=new java.util.concurrent.atomic.LongAdder(),
        fixtureSourceStartedRejected=new java.util.concurrent.atomic.LongAdder(),fixtureSourceRaceRejected=new java.util.concurrent.atomic.LongAdder();
    // Explicit live state checks, not the non-atomic generation diagnostic.
    private int fixtureSourcePolicy(ChunkPos a){
        int x=a.x(),z=a.z(),role=level.getChunkViewProgressCeiling(org.powernukkitx.level.Level.chunkHash(x,z));
        if(role>=ChunkGenerationState.NEEDS_LIGHTING.getNativeId()||level.hasCompleteChunkGenerationDemand(x,z))return 2;
        if(level.isChunkGenerating(x,z))return 4;
        var center=level.getPhysicalChunkIfLoaded(x,z);
        if(center==null)return 0;
        if(center.getGenerationState()==ChunkGenerationState.NEEDS_GENERATION&&!center.isGenerated())return 1;
        return 3;
    }
    private void fixtureRecordSourcePolicy(int choice){
        switch(choice){
            case 0->fixtureSourceAbsent.increment();case 1->fixtureSourcePlaceholder.increment();
            case 2->fixtureSourceViewRejected.increment();case 3->fixtureSourceTerrainRejected.increment();
            default->fixtureSourceBusyRejected.increment();
        }
    }
    private void fixtureSourcePolicyStats(){
        System.out.printf("P121_SOURCE_POLICY_STATS absent=%d placeholder=%d view=%d terrain=%d busy=%d started=%d race=%d%n",
            fixtureSourceAbsent.sum(),fixtureSourcePlaceholder.sum(),fixtureSourceViewRejected.sum(),fixtureSourceTerrainRejected.sum(),fixtureSourceBusyRejected.sum(),fixtureSourceStartedRejected.sum(),fixtureSourceRaceRejected.sum());
    }''')
s=once(s,"        for(var f:cancelled)f.done.completeExceptionally(new org.powernukkitx.level.generator.ControlledGenerationShutdownException(\"source plan canceled before dispatch\"));","        for(var f:cancelled)f.done.completeExceptionally(new org.powernukkitx.level.generator.ControlledGenerationShutdownException(\"source plan canceled before dispatch\"));\n        fixtureSourcePolicyStats();")
s=once(s,"        if(runtime.journal().isAnchorStarted(runtime.worldKey(),anchor)||level.isChunkGenerating(anchor.x(),anchor.z()))return -1;","""        if(runtime.journal().isAnchorStarted(runtime.worldKey(),anchor)){fixtureSourceStartedRejected.increment();return -1;}
        int allowed=fixtureSourcePolicy(anchor);fixtureRecordSourcePolicy(allowed);
        if(allowed>1)return -1; // native already needed or already built terrain; avoid duplicate work.""")
s=once(s,"                    if(!fixtureSourceClosing&&!runtime.journal().isAnchorStarted(runtime.worldKey(),anchor)){","""                    int current=fixtureSourcePolicy(anchor);
                    if(!fixtureSourceClosing&&!runtime.journal().isAnchorStarted(runtime.worldKey(),anchor)&&current<=1){""")
s=once(s,"                        System.out.printf(java.util.Locale.ROOT,\"P121_SOURCE_PLAN_READY x=%d z=%d ms=%.3f %s%n\",anchor.x(),anchor.z(),(System.nanoTime()-begin)/1e6,result);\n                    }","""                        System.out.printf(java.util.Locale.ROOT,"P121_SOURCE_PLAN_READY x=%d z=%d ms=%.3f %s centerPolicy=%d%n",anchor.x(),anchor.z(),(System.nanoTime()-begin)/1e6,result,current);
                    }else fixtureSourceRaceRejected.increment();""")
p.write_text(s)
p=S/"crosschunk"/"scheduler"/"CrossChunkDependencyScheduler.java";s=p.read_text()
a="                ensureOpen();\n                boolean accepted = requester.request(anchor);"
assert s.count(a)==2
s=s.replace(a,"                ensureRequestOpen();\n                boolean accepted = requester.request(anchor);")
a="    private void ensureOpen() {"
s=once(s,a,'''    private void ensureRequestOpen(){
        ensureHealthy();
        // A retry racing a real close is controlled withdrawal, not a generation error.
        // Other journal/request failures retain their original error, never relabeled.
        if(closed)throw new org.powernukkitx.level.generator.ControlledGenerationShutdownException("Cross-chunk dependency request cancelled during scheduler close");
    }
'''+a)
p.write_text(s)
p=S/"crosschunk"/"runtime"/"PnxGenerationJournalRuntime.java";s=p.read_text()
s=once(s,"    private boolean requestAnchor(ChunkPos anchor){\n        ensureOpen();","""    private boolean requestAnchor(ChunkPos anchor){
        scheduler.ensureHealthy();
        if(shutdownStarted||state!=State.OPEN)throw new org.powernukkitx.level.generator.ControlledGenerationShutdownException("Source request cancelled during level close");""")
p.write_text(s)
