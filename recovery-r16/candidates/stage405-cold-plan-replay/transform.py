from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/TerraGenerator.java")
s=p.read_text()
a='    class PopulateStage extends GenerateStage {'
assert s.count(a)==1
s=s.replace(a,'''    private final java.util.concurrent.ConcurrentHashMap<ChunkPos,String[]> fixtureDetachedPlans=new java.util.concurrent.ConcurrentHashMap<>();
    private void requireDetachedAnchorFixture()throws java.io.IOException{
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
        int stageCount=0,staged=0; String localDigest;
        try{
            session.enableBoundImmutableGrouping();
            var world=new PNXServerWorld(this,level,session,runtime.worldKey(),diagnostic->log.warn("Detached transcript diagnostic {}",diagnostic));
            var proto=new PNXProtoWorld(world,x,z);
            for(var stage:configPack.getStages()){stage.populate(proto);stageCount++;}
            session.drainDiagnosticGrouping();session.requireDiagnosticReadyForApply();staged=world.stagedBlockCount();localDigest=world.fixtureLocalDigest();
            // Deliberately no world.apply and no finishPopulation.
        }finally{session.close();}
        int physical=fixturePhysicalCount(x,z);
        if(physical!=0)throw new IllegalStateException("detached fixture acquired native chunks");
        String transcript=org.powernukkitx.terra.crosschunk.journal.DetachedAnchorTranscript.of(runtime.journal(),runtime.worldKey(),anchor,false);
        if(fixtureDetachedPlans.putIfAbsent(anchor,new String[]{transcript,localDigest})!=null)throw new IllegalStateException("duplicate plan");
        if("plan".equals(System.getProperty("pnxterra.fixture.planPhase")))fixturePersistPlan(runtime.worldKey(),anchor,transcript,localDigest);
        return transcript+" physical="+physical+" stages="+stageCount+" staged="+staged;
    }
    private java.nio.file.Path fixturePlanPath(ChunkPos anchor)throws Exception{
        requireDetachedAnchorFixture();
        var root=java.nio.file.Path.of(".").toRealPath().resolve(".stage405-plans");
        if(!java.nio.file.Files.isDirectory(root,java.nio.file.LinkOption.NOFOLLOW_LINKS))throw new IllegalStateException("missing fixture plan directory");
        return root.resolve(anchor.x()+"_"+anchor.z()+".plan");
    }
    private void fixturePersistPlan(String world,ChunkPos anchor,String transcript,String digest)throws Exception{
        var target=fixturePlanPath(anchor);var temp=target.resolveSibling(target.getFileName()+".tmp");
        var bytes=new java.io.ByteArrayOutputStream();
        try(var data=new java.io.DataOutputStream(bytes)){
            data.writeUTF("P121-FIXTURE-PLAN-1");data.writeUTF(world);data.writeInt(anchor.x());data.writeInt(anchor.z());data.writeUTF(transcript);data.writeUTF(digest);
        }
        var payload=bytes.toByteArray();var sha=java.security.MessageDigest.getInstance("SHA-256").digest(payload);
        try(var channel=java.nio.channels.FileChannel.open(temp,java.nio.file.StandardOpenOption.CREATE_NEW,java.nio.file.StandardOpenOption.WRITE)){
            var buffer=java.nio.ByteBuffer.wrap(payload);while(buffer.hasRemaining())channel.write(buffer);
            buffer=java.nio.ByteBuffer.wrap(sha);while(buffer.hasRemaining())channel.write(buffer);channel.force(true);
        }
        if(java.nio.file.Files.exists(target,java.nio.file.LinkOption.NOFOLLOW_LINKS))throw new IllegalStateException("plan already exists");
        java.nio.file.Files.move(temp,target,java.nio.file.StandardCopyOption.ATOMIC_MOVE);
        try(var dir=java.nio.channels.FileChannel.open(target.getParent(),java.nio.file.StandardOpenOption.READ)){dir.force(true);}
    }
    public String fixtureLoadDetachedPlan(int x,int z)throws Exception{
        requireDetachedAnchorFixture();if(!"replay".equals(System.getProperty("pnxterra.fixture.planPhase")))throw new IllegalStateException("cold replay fixture only");
        var runtime=getJournalRuntime(level);var anchor=new ChunkPos(x,z);var path=fixturePlanPath(anchor);
        if(!java.nio.file.Files.isRegularFile(path,java.nio.file.LinkOption.NOFOLLOW_LINKS)||java.nio.file.Files.size(path)>4096)throw new IllegalStateException("invalid plan marker");
        var bytes=java.nio.file.Files.readAllBytes(path);if(bytes.length<=32)throw new IllegalStateException("truncated plan descriptor");
        var payload=java.util.Arrays.copyOf(bytes,bytes.length-32);var digest=java.util.Arrays.copyOfRange(bytes,bytes.length-32,bytes.length);
        if(!java.security.MessageDigest.isEqual(digest,java.security.MessageDigest.getInstance("SHA-256").digest(payload)))throw new IllegalStateException("plan checksum mismatch");
        String transcript,local;
        try(var data=new java.io.DataInputStream(new java.io.ByteArrayInputStream(payload))){
            if(!data.readUTF().equals("P121-FIXTURE-PLAN-1")||!data.readUTF().equals(runtime.worldKey())||data.readInt()!=x||data.readInt()!=z)
                throw new IllegalStateException("foreign plan descriptor");
            transcript=data.readUTF();local=data.readUTF();if(data.available()!=0||!local.matches("[0-9a-f]{64}"))throw new IllegalStateException("invalid plan descriptor");
        }
        var actual=org.powernukkitx.terra.crosschunk.journal.DetachedAnchorTranscript.of(runtime.journal(),runtime.worldKey(),anchor,false);
        if(!actual.equals(transcript)||fixturePhysicalCount(x,z)!=0)throw new IllegalStateException("cold plan identity mismatch");
        if(fixtureDetachedPlans.putIfAbsent(anchor,new String[]{transcript,local})!=null)throw new IllegalStateException("duplicate cold plan");
        return transcript+" physical=0";
    }
    public String fixtureOrdinaryAnchorTranscript(int x,int z)throws Exception{
        requireDetachedAnchorFixture();var runtime=getJournalRuntime(level);var anchor=new ChunkPos(x,z);
        return org.powernukkitx.terra.crosschunk.journal.DetachedAnchorTranscript.of(runtime.journal(),runtime.worldKey(),anchor,true)
            +" physical="+fixturePhysicalCount(x,z)+" stages="+configPack.getStages().size()+" staged=-1 raw="+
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
s=s.replace(a,'''            var fixturePlan=fixtureDetachedPlans.get(anchor);
            if(fixturePlan!=null){
                try{
                    requireDetachedAnchorFixture();
                    var transcript=org.powernukkitx.terra.crosschunk.journal.DetachedAnchorTranscript.of(runtime.journal(),runtime.worldKey(),anchor,false);
                    if(!transcript.equals(fixturePlan[0]))throw new IllegalStateException("fixture plan changed before real native materialization");
                    var records=org.powernukkitx.terra.crosschunk.journal.DetachedAnchorTranscript.records(runtime.journal(),runtime.worldKey(),anchor);
                    try(var replay=runtime.openAnchor(anchor)){
                        var world=new PNXServerWorld(TerraGenerator.this,context.getLevel(),replay,runtime.worldKey());
                        world.fixtureReplayLocal(records,chunk,fixturePlan[1]);
                        replay.finishPopulation(); // real native local application already completed
                    }
                    if(!fixtureDetachedPlans.remove(anchor,fixturePlan))throw new IllegalStateException("fixture replay ownership changed");
                    System.out.println("P121_NATIVE_LOCAL_REPLAY x="+chunkX+" z="+chunkZ+" local="+fixturePlan[1]);
                    return;
                }catch(Exception e){throw new IllegalStateException("fixture local replay failed",e);}
            }
'''+a)
p.write_text(s)
