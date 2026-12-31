from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/TerraGenerator.java")
s=p.read_text()
a='    class PopulateStage extends GenerateStage {'
assert s.count(a)==1
s=s.replace(a,'''    private void requireDetachedAnchorFixture()throws java.io.IOException{
        if(!Boolean.getBoolean("pnxterra.fixture.detachedAnchorTranscript")||!productionImmutableBase||dimensionData.getDimensionId()!=0
            ||!org.powernukkitx.Server.getInstance().getOnlinePlayers().isEmpty())throw new IllegalStateException("detached anchor transcript is fixture only");
        java.nio.file.Path root=java.nio.file.Path.of(".").toRealPath(),marker=root.resolve(".pnxterra-local-protocol-fixture");
        if(!java.nio.file.Files.isRegularFile(marker,java.nio.file.LinkOption.NOFOLLOW_LINKS)
           ||!java.nio.file.Files.readString(marker).equals("pnxterra-local-protocol-fixture-v1\\n"+root+"\\n"))
            throw new IllegalStateException("missing exact disposable fixture marker");
    }
    private int fixturePhysicalCount(int x,int z){
        int n=0;for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++)
            if(level.getPhysicalChunkIfLoaded(x+dx,z+dz)!=null)n++;
        return n;
    }
    /** Transcript diagnostic: commit real native placement records, but do not
     * pretend physical population finished. The uncompleted anchor is never
     * served, finalized, or used as a dependency in this no-client fixture. */
    public String fixtureDetachedAnchorTranscript(int x,int z)throws Exception{
        requireDetachedAnchorFixture();
        if(fixturePhysicalCount(x,z)!=0)throw new IllegalStateException("detached anchor unexpectedly loaded");
        PnxGenerationJournalRuntime runtime=getJournalRuntime(level);ChunkPos anchor=new ChunkPos(x,z);
        if(runtime.journal().isAnchorCompleted(runtime.worldKey(),anchor)||runtime.journal().isAnchorStarted(runtime.worldKey(),anchor))
            throw new IllegalStateException("detached fixture anchor not fresh");
        var session=runtime.openAnchor(anchor);
        int stageCount=0,staged=0;
        try{
            session.enableBoundImmutableGrouping();
            var world=new PNXServerWorld(this,level,session,runtime.worldKey(),diagnostic->log.warn("Detached transcript diagnostic {}",diagnostic));
            var proto=new PNXProtoWorld(world,x,z);
            for(var stage:configPack.getStages()){stage.populate(proto);stageCount++;}
            session.drainDiagnosticGrouping();session.requireDiagnosticReadyForApply();staged=world.stagedBlockCount();
            // Deliberately no world.apply and no finishPopulation.
        }finally{session.close();}
        int physical=fixturePhysicalCount(x,z);
        if(physical!=0)throw new IllegalStateException("detached fixture acquired native chunks");
        return org.powernukkitx.terra.crosschunk.journal.DetachedAnchorTranscript.of(runtime.journal(),runtime.worldKey(),anchor,false)
            +" physical="+physical+" stages="+stageCount+" staged="+staged;
    }
    public int[][] fixtureNaturalGridCandidates()throws Exception{
        requireDetachedAnchorFixture();
        if(sparseReach==null)throw new IllegalStateException("exact sparse certificate unavailable");
        return sparseReach.fixtureNaturalGridCandidates(level.getSeed());
    }
    public String fixtureOrdinaryAnchorTranscript(int x,int z)throws Exception{
        requireDetachedAnchorFixture();var runtime=getJournalRuntime(level);var anchor=new ChunkPos(x,z);
        return org.powernukkitx.terra.crosschunk.journal.DetachedAnchorTranscript.of(runtime.journal(),runtime.worldKey(),anchor,true)
            +" physical="+fixturePhysicalCount(x,z)+" stages="+configPack.getStages().size()+" staged=-1";
    }
'''+a)
p.write_text(s)

q=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/bounds/P121SparseReach.java")
s=q.read_text()
a="    public void verifyTarget(long seed,ChunkPos anchor,int tx,int tz){"
assert s.count(a)==1
s=s.replace(a,'''    /** Observational exact candidate enumerator. Never changes source closure or feature admission. */
    public synchronized int[][] fixtureNaturalGridCandidates(long seed){
        if(!Boolean.getBoolean("pnxterra.fixture.detachedAnchorTranscript"))throw new IllegalStateException("fixture only");
        var result=new LinkedHashMap<ChunkPos,TreeSet<String>>();
        for(int ring=0;ring<=8&&result.size()<24;ring++)for(int cx=-ring;cx<=ring&&result.size()<24;cx++)
            for(int cz=-ring;cz<=ring&&result.size()<24;cz++){
                if(Math.max(Math.abs(cx),Math.abs(cz))!=ring)continue;
                for(var f:info){
                    if(f.grid==null)continue;
                    long x=(long)cx*f.grid.cellWidth,z=(long)cz*f.grid.cellWidth;
                    for(var pos:f.grid.origins(seed,x,z,x+f.grid.cellWidth-1,z+f.grid.cellWidth-1)){
                        int px=(int)pos[0],pz=(int)pos[1];var anchor=ChunkPos.fromBlock(px,pz);
                        if(Math.max(Math.abs(anchor.x()),Math.abs(anchor.z()))<32||!mayAt(f,px,pz,seed))continue;
                        if(!result.containsKey(anchor)&&result.size()>=24)continue;
                        result.computeIfAbsent(anchor,k->new TreeSet<>()).add(f.feature.getID());
                    }
                }
            }
        for(var entry:result.entrySet())System.out.printf("P121_GRID_CANDIDATE x=%d z=%d features=%s%n",entry.getKey().x(),entry.getKey().z(),String.join(",",entry.getValue()));
        if(result.isEmpty())throw new IllegalStateException("no certified candidate in bounded scan");
        return result.keySet().stream().map(a2->new int[]{a2.x(),a2.z()}).toArray(int[][]::new);
    }
'''+a)
q.write_text(s)
