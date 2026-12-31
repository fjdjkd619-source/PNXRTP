from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra")
def once(s,a,b):
    if s.count(a)!=1:raise SystemExit("Stage411 exact preimage "+a[:160])
    return s.replace(a,b)
p=S/"TerraGenerator.java";s=p.read_text()
s=once(s,"||!productionImmutableBase||dimensionData.getDimensionId()!=0||!org.powernukkitx.Server.getInstance().getOnlinePlayers().isEmpty())","||!productionImmutableBase||dimensionData.getDimensionId()!=0||(!Boolean.getBoolean(\"pnxterra.fixture.sourcePlanScheduling\")&&!org.powernukkitx.Server.getInstance().getOnlinePlayers().isEmpty()))")
a="        var runtime=getJournalRuntime(level);var anchor=new ChunkPos(x,z);\n        var token=runtime.journal().beginFreshSourcePlanFixture(runtime.worldKey(),anchor);"
s=once(s,a,'''        return fixturePlanAnchor(getJournalRuntime(level),new ChunkPos(x,z),true);
    }
    private String fixturePlanAnchor(PnxGenerationJournalRuntime runtime,ChunkPos anchor,boolean requireAbsent)throws Exception{
        requireDetachedAnchorFixture();int x=anchor.x(),z=anchor.z();int before=fixturePhysicalCount(x,z);
        var token=runtime.journal().beginFreshSourcePlanFixture(runtime.worldKey(),anchor);''')
s=once(s,'if(fixturePhysicalCount(x,z)!=0)throw new IllegalStateException("detached native source acquired physical chunks");','if(requireAbsent&&fixturePhysicalCount(x,z)!=0)throw new IllegalStateException("detached native source acquired physical chunks");')
s=once(s,'return fixturePlanText(plan)+" completed=false physical=0 staged="+world.stagedBlockCount();','return fixturePlanText(plan)+" completed=false physical="+fixturePhysicalCount(x,z)+" staged="+world.stagedBlockCount()+" beforePhysical="+before;')
a="    class PopulateStage extends GenerateStage {"
s=once(s,a,'''    // One optional source worker at a time, leaving ordinary native terrain/near demand room.
    // Claims are independent of PNX physical generation tickets. Never wait on a compute worker.
    private final Object fixtureSourceLock=new Object();
    private final java.util.Map<ChunkPos,FixtureSourceFlight> fixtureSourceFlights=new java.util.HashMap<>();
    private final java.util.Set<ChunkPos> fixtureNativeClaims=new java.util.HashSet<>();
    private volatile boolean fixtureSourceClosing;
    private static final class FixtureSourceFlight{
        boolean started;final java.util.concurrent.CompletableFuture<Void> done=new java.util.concurrent.CompletableFuture<>();
    }
    public boolean fixtureSourceInFlight(ChunkPos anchor){
        synchronized(fixtureSourceLock){return fixtureSourceFlights.containsKey(anchor);}
    }
    public void fixtureStopSourcePlans(){
        java.util.List<FixtureSourceFlight> cancelled=new java.util.ArrayList<>();
        synchronized(fixtureSourceLock){
            fixtureSourceClosing=true;
            var iterator=fixtureSourceFlights.entrySet().iterator();
            while(iterator.hasNext()){var e=iterator.next();if(!e.getValue().started){cancelled.add(e.getValue());iterator.remove();}}
        }
        for(var f:cancelled)f.done.completeExceptionally(new org.powernukkitx.level.generator.ControlledGenerationShutdownException("source plan canceled before dispatch"));
    }
    /** -1 ordinary physical fallback, 0 bounded retry, 1 accepted/deduplicated. */
    public int fixtureRequestDetachedSource(ChunkPos anchor,PnxGenerationJournalRuntime runtime){
        if(!Boolean.getBoolean("pnxterra.fixture.sourcePlanScheduling")||!productionImmutableBase)return -1;
        try{requireDetachedAnchorFixture();}catch(Exception denied){throw new IllegalStateException("source plan fixture admission",denied);}
        if(fixtureSourceClosing)return 0;
        // Avoid lock inversion: provider/journal inspection outside the source claim lock.
        synchronized(fixtureSourceLock){if(fixtureSourceFlights.containsKey(anchor))return 1;}
        if(runtime.journal().isAnchorStarted(runtime.worldKey(),anchor)||level.isChunkGenerating(anchor.x(),anchor.z()))return -1;
        FixtureSourceFlight flight=new FixtureSourceFlight();
        synchronized(fixtureSourceLock){
            if(fixtureSourceClosing)return 0;
            if(fixtureSourceFlights.containsKey(anchor))return 1;
            if(fixtureNativeClaims.contains(anchor))return -1;
            if(!fixtureSourceFlights.isEmpty())return 0;
            fixtureSourceFlights.put(anchor,flight);
        }
        try{
            org.powernukkitx.Server.getInstance().getComputeThreadPool().execute(()->{
                synchronized(fixtureSourceLock){
                    if(fixtureSourceFlights.get(anchor)!=flight)return;
                    flight.started=true;
                }
                Throwable failed=null;long begin=System.nanoTime();
                try{
                    if(!fixtureSourceClosing&&!runtime.journal().isAnchorStarted(runtime.worldKey(),anchor)){
                        String result=fixturePlanAnchor(runtime,anchor,false);
                        if(!fixtureSourceClosing)runtime.scheduler().publishSourcePlanFixture(anchor);
                        System.out.printf(java.util.Locale.ROOT,"P121_SOURCE_PLAN_READY x=%d z=%d ms=%.3f %s%n",anchor.x(),anchor.z(),(System.nanoTime()-begin)/1e6,result);
                    }
                }catch(Throwable e){
                    if(!fixtureSourceClosing){failed=e;runtime.reportJournalFailure(e);log.error("Detached source plan failed {}",anchor,e);}
                    else failed=new org.powernukkitx.level.generator.ControlledGenerationShutdownException("source plan shutdown");
                }finally{
                    synchronized(fixtureSourceLock){fixtureSourceFlights.remove(anchor,flight);}
                    if(failed==null)flight.done.complete(null);else flight.done.completeExceptionally(failed);
                }
            });
            return 1;
        }catch(java.util.concurrent.RejectedExecutionException rejected){
            synchronized(fixtureSourceLock){fixtureSourceFlights.remove(anchor,flight);}
            flight.done.complete(null);return 0;
        }
    }
    class PopulateStage extends GenerateStage {
        @Override public java.util.concurrent.CompletableFuture<Void> applyAsync(ChunkGenerateContext context){
            if(!Boolean.getBoolean("pnxterra.fixture.sourcePlanScheduling")||!productionImmutableBase)return super.applyAsync(context);
            var anchor=new ChunkPos(context.getChunk().getX(),context.getChunk().getZ());FixtureSourceFlight flight;
            synchronized(fixtureSourceLock){
                flight=fixtureSourceFlights.get(anchor);
                if(flight==null&&!fixtureNativeClaims.add(anchor))
                    return java.util.concurrent.CompletableFuture.failedFuture(new IllegalStateException("duplicate native population ownership"));
            }
            if(flight!=null){
                System.out.println("P121_SOURCE_PLAN_WAIT x="+anchor.x()+" z="+anchor.z());
                return flight.done.thenComposeAsync(ignored->applyAsync(context),getExecutor());
            }
            try{return super.applyAsync(context).whenComplete((ignored,failure)->{synchronized(fixtureSourceLock){fixtureNativeClaims.remove(anchor);}});}
            catch(Throwable failure){synchronized(fixtureSourceLock){fixtureNativeClaims.remove(anchor);}return java.util.concurrent.CompletableFuture.failedFuture(failure);}
        }
''')
# The non-async application must be owned by the ordinary claim, never concurrently with detached work.
a="            ChunkPos anchor=new ChunkPos(chunkX,chunkZ);\n            // Only CrossChunkApplyStage"
s=once(s,a,'''            ChunkPos anchor=new ChunkPos(chunkX,chunkZ);
            if(Boolean.getBoolean("pnxterra.fixture.sourcePlanScheduling")&&productionImmutableBase){
                synchronized(fixtureSourceLock){if(!fixtureNativeClaims.contains(anchor))throw new IllegalStateException("native population missed async source ownership");}
            }
            // Only CrossChunkApplyStage''')
p.write_text(s)
p=S/"crosschunk"/"runtime"/"PnxGenerationJournalRuntime.java";s=p.read_text()
a="            @Override public boolean isInFlight(ChunkPos anchor) {"
s=once(s,a,a+'''
                if(Boolean.getBoolean("pnxterra.fixture.sourcePlanScheduling")&&level.getGenerator() instanceof org.powernukkitx.terra.TerraGenerator terra&&terra.fixtureSourceInFlight(anchor))return true;
''')
a="        scheduler.beginClose();\n    }"
s=once(s,a,'''        if(Boolean.getBoolean("pnxterra.fixture.sourcePlanScheduling")&&level.getGenerator() instanceof org.powernukkitx.terra.TerraGenerator terra)terra.fixtureStopSourcePlans();
        scheduler.beginClose();
    }''')
a="        // A retained terrain neighbour is not a population request."
s=once(s,a,'''        if(Boolean.getBoolean("pnxterra.fixture.sourcePlanScheduling")&&level.getGenerator() instanceof org.powernukkitx.terra.TerraGenerator terra){
            int plan=terra.fixtureRequestDetachedSource(anchor,this);
            if(plan>=0)return plan==1;
        }
        // A retained terrain neighbour is not a population request.''')
p.write_text(s)
