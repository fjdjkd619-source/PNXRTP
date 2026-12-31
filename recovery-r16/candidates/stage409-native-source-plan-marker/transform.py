from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/TerraGenerator.java")
s=p.read_text()
a="    class PopulateStage extends GenerateStage {"
assert s.count(a)==1
s=s.replace(a,'''    private void requireDetachedAnchorFixture()throws java.io.IOException{
        if(!Boolean.getBoolean("pnxterra.fixture.detachedAnchorTranscript")||!Boolean.getBoolean("pnxterra.fixture.sourcePlanV1")
            ||!productionImmutableBase||dimensionData.getDimensionId()!=0||!org.powernukkitx.Server.getInstance().getOnlinePlayers().isEmpty())
            throw new IllegalStateException("native source plan fixture only");
        java.nio.file.Path root=java.nio.file.Path.of(".").toRealPath(),marker=root.resolve(".pnxterra-local-protocol-fixture");
        if(!java.nio.file.Files.isRegularFile(marker,java.nio.file.LinkOption.NOFOLLOW_LINKS)
            ||!java.nio.file.Files.readString(marker).equals("pnxterra-local-protocol-fixture-v1\\n"+root+"\\n"))throw new IllegalStateException("missing exact disposable marker");
    }
    private int fixturePhysicalCount(int x,int z){
        int n=0;for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++)if(level.getPhysicalChunkIfLoaded(x+dx,z+dz)!=null)n++;
        return n;
    }
    private static String fixturePlanText(org.powernukkitx.terra.crosschunk.journal.JournalEvent.AnchorPlanReady p){
        return "digest="+p.transcriptSha256()+" roots="+p.rootCount()+" localSha="+p.localSha256()+" markerSeq="+p.sequence();
    }
    public String fixtureDetachedAnchorTranscript(int x,int z)throws Exception{
        requireDetachedAnchorFixture();if(!"plan".equals(System.getProperty("pnxterra.fixture.planPhase"))||fixturePhysicalCount(x,z)!=0)
            throw new IllegalStateException("detached plan requires absent physical chunks");
        var runtime=getJournalRuntime(level);var anchor=new ChunkPos(x,z);
        var token=runtime.journal().beginFreshSourcePlanFixture(runtime.worldKey(),anchor);
        boolean published=false;
        try(var session=runtime.openAnchor(anchor)){
            session.enableBoundImmutableGrouping();
            var world=new PNXServerWorld(this,level,session,runtime.worldKey(),diagnostic->log.warn("Detached native source diagnostic {}",diagnostic));
            var proto=new PNXProtoWorld(world,x,z);
            for(var stage:configPack.getStages())stage.populate(proto);
            session.drainDiagnosticGrouping();session.requireDiagnosticReadyForApply();
            if(fixturePhysicalCount(x,z)!=0)throw new IllegalStateException("detached native source acquired physical chunks");
            var plan=runtime.journal().finishFreshSourcePlanFixture(token,world.fixtureLocalDigest());published=true;
            if(runtime.journal().isAnchorCompleted(runtime.worldKey(),anchor))throw new IllegalStateException("source incorrectly completed");
            return fixturePlanText(plan)+" completed=false physical=0 staged="+world.stagedBlockCount();
        }finally{
            if(!published)try{runtime.journal().abortFreshSourcePlanFixture(token);}catch(Exception cleanup){log.warn("Fixture source cleanup",cleanup);}
        }
    }
    public void fixtureSealPlannedSources()throws Exception{
        requireDetachedAnchorFixture();if(!"plan".equals(System.getProperty("pnxterra.fixture.planPhase")))throw new IllegalStateException("seal fixture phase");
        getJournalRuntime(level).journal().fixtureSealPlannedSources();
    }
    public String fixtureLoadDetachedPlan(int x,int z)throws Exception{
        requireDetachedAnchorFixture();var runtime=getJournalRuntime(level);var anchor=new ChunkPos(x,z);
        var marker=runtime.journal().sourcePlanFixture(runtime.worldKey(),anchor);
        if(marker==null||runtime.journal().isAnchorCompleted(runtime.worldKey(),anchor)||fixturePhysicalCount(x,z)!=0)
            throw new IllegalStateException("cold marker not an exact unmaterialized source");
        return fixturePlanText(marker)+" completed=false physical=0";
    }
    public String fixtureOrdinaryAnchorTranscript(int x,int z)throws Exception{
        requireDetachedAnchorFixture();var runtime=getJournalRuntime(level);var anchor=new ChunkPos(x,z);
        if(!runtime.journal().isAnchorCompleted(runtime.worldKey(),anchor))throw new IllegalStateException("physical marker missing");
        var plan=runtime.journal().sourcePlanFixture(runtime.worldKey(),anchor);
        String prefix=plan==null?"digest=none roots=-1 localSha=none markerSeq=0":fixturePlanText(plan);
        return prefix+" completed=true physical="+fixturePhysicalCount(x,z)+" raw="+
            org.powernukkitx.terra.crosschunk.journal.DetachedAnchorTranscript.raw(java.util.Objects.requireNonNull(level.getPhysicalChunkIfLoaded(x,z)));
    }
'''+a)
p.write_text(s)

q=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXServerWorld.java")
w=q.read_text()
a="    public void apply(IChunk chunk) {"
assert w.count(a)==1
w=w.replace(a,'''    public String fixtureLocalDigest()throws Exception{
        if(!Boolean.getBoolean("pnxterra.fixture.detachedAnchorTranscript")||!level.getHooks().isEmpty())
            throw new IllegalStateException("unverified local replay hooks");
        return org.powernukkitx.terra.crosschunk.journal.DetachedAnchorTranscript.local(level.getBlocks());
    }
    public void fixtureReplayLocal(java.util.List<org.powernukkitx.terra.crosschunk.journal.PlacementRecord> records,IChunk chunk,String expected)throws Exception{
        if(!Boolean.getBoolean("pnxterra.fixture.detachedAnchorTranscript")||stagedBlockCount()!=0)throw new IllegalStateException("fixture only");
        for(var r:records)for(var w:r.writes())if(w.chunk().x()==chunk.getX()&&w.chunk().z()==chunk.getZ())
            level.setBlockStateAt(w.x(),w.y(),w.z(),w.layer(),PnxBlockStateCodec.decode(w.canonicalState()));
        if(!fixtureLocalDigest().equals(expected))throw new IllegalStateException("local staged replay mismatch");
        apply(chunk);
    }
'''+a)
q.write_text(w)
s=p.read_text()
a="            var anchorSession=runtime.openAnchor(anchor);"
assert s.count(a)==1
s=s.replace(a,'''            if(Boolean.getBoolean("pnxterra.fixture.sourcePlanV1")&&Boolean.getBoolean("pnxterra.fixture.detachedAnchorTranscript")){
                try{
                    var plan=runtime.journal().sourcePlanFixture(runtime.worldKey(),anchor);
                    if(plan!=null){
                        requireDetachedAnchorFixture();
                        // Existing bounded target index, never whole-journal events().
                        var records=runtime.journal().placementsFor(anchor).stream().filter(r->r.key().anchor().equals(anchor)&&r.key().worldKey().equals(runtime.worldKey()))
                            .sorted(java.util.Comparator.comparingLong(r->r.key().placementOrdinal())).toList();
                        try(var replay=runtime.openAnchor(anchor)){
                            var world=new PNXServerWorld(TerraGenerator.this,context.getLevel(),replay,runtime.worldKey());
                            world.fixtureReplayLocal(records,chunk,plan.localSha256());
                            replay.finishPopulation();
                        }
                        System.out.println("P121_NATIVE_LOCAL_REPLAY x="+chunkX+" z="+chunkZ+" local="+plan.localSha256());
                        return;
                    }
                }catch(Exception e){throw new IllegalStateException("exact indexed replay fixture failed",e);}
            }
'''+a)
p.write_text(s)
q=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java")
s=q.read_text()
for a,b in [("    static final class FreshSourcePlan {","    public static final class FreshSourcePlan {"),("    JournalEvent.AnchorPlanReady sourcePlanFixture(","    public JournalEvent.AnchorPlanReady sourcePlanFixture("),("    FreshSourcePlan beginFreshSourcePlanFixture(","    public FreshSourcePlan beginFreshSourcePlanFixture("),("    void abortFreshSourcePlanFixture(","    public void abortFreshSourcePlanFixture("),("    JournalEvent.AnchorPlanReady finishFreshSourcePlanFixture(","    public JournalEvent.AnchorPlanReady finishFreshSourcePlanFixture(")]:
    assert s.count(a)==1
    s=s.replace(a,b)
q.write_text(s)

s=q.read_text()
a="    void rolloverCompositeInPlaceForFixture()throws IOException{"
assert s.count(a)==1
s=s.replace(a,'''    public void fixtureSealPlannedSources()throws IOException{
        requireSourcePlanFixture();if(!"plan".equals(System.getProperty("pnxterra.fixture.planPhase")))throw new IOException("incorrect source plan phase");
        lock.lock();try{ensureOpen();if(!freshSourcePlans.isEmpty())throw new IOException("cannot force fixture seal during active source plan");}finally{lock.unlock();}
        // Acquire maintenance before the journal lock, as in ordinary rollover.
        rolloverCompositeInPlaceForFixture();
    }
'''+a)
q.write_text(s)
