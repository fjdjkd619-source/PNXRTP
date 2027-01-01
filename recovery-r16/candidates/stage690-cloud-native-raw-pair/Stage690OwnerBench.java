package org.powernukkitx.terra.cloudbench;

import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.iq80.leveldb.ReadOptions;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.nio.ByteBuffer;
import java.lang.management.ManagementFactory;
import java.lang.reflect.*;
import java.security.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import com.sun.management.ThreadMXBean;
import com.sun.management.OperatingSystemMXBean;

/** Cloud-only, no player/fixture auth bypass. Native explicit COMPLETE and read-only owner digest work. */
public final class Stage690OwnerBench extends PluginBase {
    static final int COLUMNS=4, WIDTH=3, TARGETS=COLUMNS*WIDTH, ROUNDS=3, REPS=8;
    static final String BASE_MARK="stage690-cloud-owner-v1\n";
    static final String SHA="[0-9a-f]{64}";
    private Level level;
    private String phase;
    private boolean bound,done,initialized;
    private int retainedCount;
    private long ownerTid=-1,phaseStart,ownerCpuStart,ownerAllocStart,processStart,quietStart;
    private int wave,readyCount,quietTicks,warmIndex,measureIndex;
    private boolean quiet;
    private int comparableSamples;
    private int peakPending,peakSuspended,peakFlight;
    private double minLevelTps=Double.POSITIVE_INFINITY;
    private ThreadMXBean threads;
    private OperatingSystemMXBean os;
    private Object journal;
    private Method digest,applied,records,isApplied,resolveProjection,captureProof,verifyProof,proofCells,proofSha;
    private String worldKey;
    private final List<Target> targets=new ArrayList<>(TARGETS);
    static final class Target {
        final int x,z;
        CompletableFuture<IChunk> future;
        long submittedNs;
        boolean wasReady,observed;
        Chunk chunk;
        Object position;
        String expected;
        int nRecords,cells;
        Object proof;
        NavigableMap<?,?> winners;
        java.util.function.IntFunction<byte[]> rawSource;
        String projectionSha,readbackMatch,storageProof;
        Target(int x,int z){this.x=x;this.z=z;}
    }
    static void req(boolean value,String what){if(!value)throw new IllegalStateException(what);}
    private static void out(String type,String fields){System.out.println("P121_STAGE690 "+type+" "+fields);}
    @Override public void onEnable(){
        try{
            Path root=Path.of(".").toRealPath(), marker=root.resolve(".stage690-cloud-only");
            phase=System.getProperty("pnxterra.stage690.phase","");
            req(Boolean.getBoolean("pnxterra.stage690.cloudOnly"),"explicit cloud-only admission");
            req(root.getParent().getFileName().toString().equals("cloud-stage690")&&root.getFileName().toString().matches("paired-(off|on)"),"isolated cloud root");
            req(Files.isRegularFile(marker,LinkOption.NOFOLLOW_LINKS)&&Files.readString(marker).equals(BASE_MARK+root+"\n"),"exact cloud marker");
            req(phase.equals("fresh")||phase.equals("cold"),"exact phase");
            req(Files.readAllLines(root.resolve("server.properties")).contains("server-ip=127.0.0.1"),"loopback server only");
            req(Runtime.getRuntime().availableProcessors()==3,"3 CPU profile");
            req(Runtime.getRuntime().maxMemory()>=2400L*1024*1024&&Runtime.getRuntime().maxMemory()<=2560L*1024*1024,"2560 MiB heap profile");
            for(int x=4;x<4+COLUMNS;x++)for(int z=11;z<11+WIDTH;z++)targets.add(new Target(x,z));
            getServer().getScheduler().scheduleRepeatingTask(this,this::bind,10);
            out("ARMED","phase="+phase+" cpus="+Runtime.getRuntime().availableProcessors()+" heap="+Runtime.getRuntime().maxMemory());
        }catch(Exception e){fail(e);}
    }
    private void fail(Throwable problem){
        done=true;
        out("ERROR","phase="+phase+" type="+problem.getClass().getName()+" detail="+Objects.toString(problem.getMessage(),"none").replace('\n',' ').replace('\r',' '));
        problem.printStackTrace(System.out);
    }
    private void bind(){
        if(bound||done)return;
        try{
            Path start=Path.of(".stage690-start");
            if(!Files.isRegularFile(start,LinkOption.NOFOLLOW_LINKS))return;
            req(Files.readString(start).equals("stage690-start "+phase+"\n"),"exact start marker");
            level=getServer().getDefaultLevel();
            if(level==null)return;
            req(level.getName().equals("world")&&level.getGenerator()!=null&&level.getGenerator().requiresDurableChunkPublication(),"native durable world required");
            req(level.getSeed()==Long.getLong("pnxterra.stage690.seed",Long.MIN_VALUE),"exact seed");
            req(level.getPlayers().isEmpty()&&getServer().getOnlinePlayers().isEmpty(),"no connected players allowed");
            level.getScheduler().scheduleRepeatingTask(this,this::ownerTick,1);
            bound=true;
        }catch(Exception e){fail(e);}
    }
    private static boolean nativeReady(Chunk c){
        return c!=null&&!c.isDiscarded()&&c.isStorageResolved()&&c.isInitiated()&&c.isGenerationComplete()
                &&c.isLightingReady()&&!c.isGenerationPublicationPending()&&c.isAvailable();
    }
    private void checkOwner(){
        req(Thread.currentThread().threadId()==ownerTid,"Level owner thread changed");
        req(!level.isClosing()&&level.getPlayers().isEmpty()&&getServer().getOnlinePlayers().isEmpty(),"headless running Level required");
    }
    private long cpu(){long n=threads.getCurrentThreadCpuTime();req(n>=0,"owner CPU time unavailable");return n;}
    private long alloc(){long n=threads.getThreadAllocatedBytes(ownerTid);req(n>=0,"owner allocation unavailable");return n;}
    private long process(){long n=os.getProcessCpuTime();req(n>=0,"process CPU unavailable");return n;}
    private void initialize(){
        ownerTid=Thread.currentThread().threadId();
        req(ManagementFactory.getThreadMXBean() instanceof ThreadMXBean,"native ThreadMXBean");
        threads=(ThreadMXBean)ManagementFactory.getThreadMXBean();
        req(threads.isCurrentThreadCpuTimeSupported()&&threads.isThreadAllocatedMemorySupported(),"owner metrics unsupported");
        if(!threads.isThreadCpuTimeEnabled())threads.setThreadCpuTimeEnabled(true);
        if(!threads.isThreadAllocatedMemoryEnabled())threads.setThreadAllocatedMemoryEnabled(true);
        req(ManagementFactory.getOperatingSystemMXBean() instanceof OperatingSystemMXBean,"native process bean");
        os=(OperatingSystemMXBean)ManagementFactory.getOperatingSystemMXBean();
        ownerCpuStart=cpu();ownerAllocStart=alloc();processStart=process();phaseStart=System.nanoTime();
        for(Target t:targets){level.retainGenerationTask(Level.chunkHash(t.x,t.z));retainedCount++;}
        requestWave();
        initialized=true;
        out("GEN_BEGIN","phase="+phase+" ownerTid="+ownerTid+" primary="+getServer().isPrimaryThread()+" levelScheduler=true workers="+getServer().getComputeThreadPool().getParallelism()+" targets="+TARGETS);
    }
    private void requestWave(){
        req(wave<COLUMNS,"wave exceeded");
        for(int i=wave*WIDTH;i<(wave+1)*WIDTH;i++){
            Target t=targets.get(i);
            var prior=level.getPhysicalChunkIfLoaded(t.x,t.z);
            t.wasReady=prior instanceof Chunk c&&nativeReady(c);
            t.submittedNs=System.nanoTime();
            t.future=level.requestChunkGenerationToState(t.x,t.z,ChunkGenerationState.COMPLETE);
            out("REQUEST","phase="+phase+" x="+t.x+" z="+t.z+" wave="+wave+" preReady="+t.wasReady);
        }
    }
    private void observeGeneration(){
        var d=level.getChunkGenerationDiagnostic(targets.get(wave*WIDTH).x,targets.get(wave*WIDTH).z);
        peakPending=Math.max(peakPending,d.pendingCount());peakSuspended=Math.max(peakSuspended,d.suspended());peakFlight=Math.max(peakFlight,d.inFlightCount());
        minLevelTps=Math.min(minLevelTps,level.getMeasuredTps());
        boolean finished=true;
        for(int i=wave*WIDTH;i<(wave+1)*WIDTH;i++){
            Target t=targets.get(i);
            if(t.observed)continue;
            if(!t.future.isDone()){finished=false;continue;}
            IChunk exact=t.future.join();
            req(exact instanceof Chunk&&level.getPhysicalChunkIfLoaded(t.x,t.z)==exact,"future did not return exact owner "+t.x+","+t.z);
            Chunk c=(Chunk)exact;
            if(!nativeReady(c)){finished=false;continue;}
            t.chunk=c;t.observed=true;readyCount++;
            out("READY","phase="+phase+" x="+t.x+" z="+t.z+" wave="+wave+" preReady="+t.wasReady+" wallNs="+(System.nanoTime()-t.submittedNs)+" exact=true lighting=true available=true pending=false");
        }
        if(!finished)return;
        wave++;
        if(wave<COLUMNS){requestWave();return;}
        req(readyCount==TARGETS,"target count");
        out("GEN_DONE","phase="+phase+" targets="+readyCount+" wallNs="+(System.nanoTime()-phaseStart)+" ownerCpuNs="+(cpu()-ownerCpuStart)+" ownerAllocBytes="+(alloc()-ownerAllocStart)+" processCpuNs="+(process()-processStart)+" peakPending="+peakPending+" peakSuspended="+peakSuspended+" peakFlight="+peakFlight+" minLevelTps="+minLevelTps);
        quietStart=System.nanoTime();
    }
    private void initializeJournal()throws Exception{
        Object generator=level.getGenerator();
        req(generator.getClass().getName().equals("org.powernukkitx.terra.TerraGenerator"),"exact adapter generator class");
        Method mount=generator.getClass().getDeclaredMethod("getJournalRuntime",Level.class);
        mount.setAccessible(true);
        Object runtime=mount.invoke(generator,level);
        worldKey=(String)runtime.getClass().getMethod("worldKey").invoke(runtime);
        req(worldKey.equals("world|"+level.getSeed()+"|dimension=0"),"actual logical world key mismatch");
        journal=runtime.getClass().getMethod("journal").invoke(runtime);
        req(journal.getClass().getName().equals("org.powernukkitx.terra.crosschunk.journal.PlacementJournal"),"exact journal runtime");
        Field store=journal.getClass().getDeclaredField("placementStore");store.setAccessible(true);
        Object index=store.get(journal);
        req(index.getClass().getName().equals("org.powernukkitx.terra.crosschunk.journal.JournalShardedIndex"),"actual legacy shard index required");
        ClassLoader cl=journal.getClass().getClassLoader();
        Class<?> pos=Class.forName("org.powernukkitx.terra.crosschunk.journal.ChunkPos",false,cl);
        Class<?> reader=Class.forName("org.powernukkitx.terra.crosschunk.finalize.PnxDurableProjectionReadback",false,cl);
        Class<?> proof=Class.forName("org.powernukkitx.terra.crosschunk.finalize.PnxDurableProjectionReadback$Proof",false,cl);
        Class<?> projector=Class.forName("org.powernukkitx.terra.crosschunk.journal.PlacementProjection",false,cl);
        req(reader.getClassLoader()==cl&&proof.getClassLoader()==cl&&projector.getClassLoader()==cl,"exact loaded adapter class identity");
        Field mode=reader.getDeclaredField("HEADER689");mode.setAccessible(true);
        boolean actual=mode.getBoolean(null),expected=Boolean.getBoolean("pnxterra.readback.stage689.headerReuse");
        req(actual==expected,"loaded header reuse mode mismatch");
        // Resolve/capture original WAL winners, never derive expected projection from actual raw.
        resolveProjection=projector.getMethod("resolve",Collection.class,pos);
        captureProof=reader.getMethod("capture",pos,int.class,int.class,NavigableMap.class);
        verifyProof=reader.getMethod("verify",proof,java.util.function.IntFunction.class);
        proofCells=proof.getMethod("cells");proofSha=proof.getMethod("sha256");
        var ctor=pos.getConstructor(int.class,int.class);
        digest=journal.getClass().getMethod("placementDigestFor",pos);
        applied=journal.getClass().getMethod("appliedDigestFor",String.class,pos);
        isApplied=journal.getClass().getMethod("isChunkApplied",String.class,pos,String.class);
        records=journal.getClass().getMethod("placementsFor",pos);
        for(Target t:targets)t.position=ctor.newInstance(t.x,t.z);
        out("JOURNAL","phase="+phase+" seed="+level.getSeed()+" worldKey="+worldKey+" store=legacy-sharded headerReuse="+actual+" ownerTid="+ownerTid+" quiet="+quiet);
    }
    private String digest(Target t)throws Exception{
        req(level.getPhysicalChunkIfLoaded(t.x,t.z)==t.chunk&&nativeReady(t.chunk),"target state lost after readiness");
        String v=(String)digest.invoke(journal,t.position);
        req(v!=null&&v.matches(SHA),"invalid digest");
        return v;
    }
    private String exactAck(Target t,String d)throws Exception{
        Object e=applied.invoke(journal,worldKey,t.position);
        req(e instanceof Optional<?>,"invalid applied state");
        Object v=((Optional<?>)e).orElseThrow(()->new IllegalStateException("missing durable ACK "+t.x+","+t.z));
        req(v.equals(d)&&Boolean.TRUE.equals(isApplied.invoke(journal,worldKey,t.position,d)),"durable ACK/digest mismatch");
        return (String)v;
    }
    static byte[] header(int id,int size){return ByteBuffer.allocate(8).putInt(id).putInt(size).array();}
    static String hex(byte[] data){return HexFormat.of().formatHex(data);}
    static String shaRaw(byte[] raw)throws Exception{
        MessageDigest m=MessageDigest.getInstance("SHA-256");m.update(header(0,raw==null?-1:raw.length));if(raw!=null)m.update(raw);return hex(m.digest());
    }
    private String raw(Target t)throws Exception{
        req(level.getProvider() instanceof LevelDBProvider,"actual LevelDB provider");
        LevelDBProvider provider=(LevelDBProvider)level.getProvider();
        var db=provider.getStorage().getDb();var dim=t.chunk.getDimensionData();
        req(dim.getMinHeight()==-64&&dim.getMaxHeight()==319,"exact Overworld height");
        ReadOptions opts=new ReadOptions().verifyChecksums(true);
        MessageDigest m=MessageDigest.getInstance("SHA-256");int count=0;
        Map<Integer,byte[]> snapshot=new TreeMap<>();
        for(int y=Math.floorDiv(dim.getMinHeight(),16);y<=Math.floorDiv(dim.getMaxHeight(),16);y++){
            byte[] data=db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(t.x,t.z,y,dim),opts);
            m.update(header(y,data==null?-1:data.length));
            if(data!=null){m.update(data);count++;snapshot.put(y,data.clone());}
        }
        // Actual checksummed LevelDB bytes, privately retained by this diagnostic only.
        // No DB reads or snapshot creation inside the measured verify interval.
        Map<Integer,byte[]> fixed=Collections.unmodifiableMap(snapshot);
        t.rawSource=fixed::get;
        req(count>0,"no durable raw section bytes");
        byte[] biome=db.get(LevelDBKeyUtil.DATA_3D.getKey(t.x,t.z,dim),opts);
        byte[] tiles=db.get(LevelDBKeyUtil.BLOCK_ENTITIES.getKey(t.x,t.z,dim),opts);
        byte[] extra=db.get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(t.x,t.z,dim),opts);
        return "sections="+count+" raw="+hex(m.digest())+" biome="+shaRaw(biome)+" blockEntities="+shaRaw(tiles)+" extra="+shaRaw(extra);
    }
    private Object captureExact(Target t)throws Exception{
        return captureProof.invoke(null,t.position,-64,319,t.winners);
    }
    private void checkProof(Target t,Object proof)throws Exception{
        req(((Integer)proofCells.invoke(proof))==t.cells&&t.projectionSha.equals(proofSha.invoke(proof)),"canonical projection digest changed");
    }
    private boolean verifyCurrentRaw(Target t)throws Exception{
        try{verifyProof.invoke(null,t.proof,t.rawSource);return true;}
        catch(InvocationTargetException problem){
            Throwable cause=problem.getCause();
            // The production prephysics proof preceded publication. Later physics may
            // legitimately change a projected cell. Exclude only the exact hash-mismatch
            // diagnostic from timing; all other validation/decoder failures remain fatal.
            if(cause instanceof java.io.IOException && Objects.toString(cause.getMessage(),"").startsWith("Durable prephysics projected-cell hash mismatch "))
                return false;
            throw problem;
        }
    }
    private void ownerTick(){
        if(done)return;
        try{
            if(!initialized){initialize();return;}
            checkOwner();
            if(wave<COLUMNS){observeGeneration();return;}
            if(journal==null){
                var d=level.getChunkGenerationDiagnostic(4,11);
                if(d.pendingCount()==0&&d.suspended()==0&&d.inFlightCount()==0)quietTicks++;else quietTicks=0;
                if(quietTicks<10&&System.nanoTime()-quietStart<45_000_000_000L)return;
                quiet=quietTicks>=10;
                initializeJournal();return;
            }
            if(warmIndex<TARGETS){
                Target t=targets.get(warmIndex++);
                t.expected=digest(t);
                String ack=exactAck(t,t.expected);
                Object r=records.invoke(journal,t.position);
                req(r instanceof List<?>,"journal records type");
                t.nRecords=((List<?>)r).size();
                Object projection=resolveProjection.invoke(null,r,t.position);
                req(projection instanceof NavigableMap<?,?>,"actual projection resolution");
                t.winners=(NavigableMap<?,?>)projection;
                t.proof=captureExact(t);
                t.cells=(Integer)proofCells.invoke(t.proof);t.projectionSha=(String)proofSha.invoke(t.proof);
                req(t.cells==t.winners.size()&&t.projectionSha.matches(SHA),"exact journal winner count and SHA");
                t.storageProof=raw(t);
                boolean matches=verifyCurrentRaw(t);
                req(matches||t.cells>0,"empty projection cannot mismatch");
                t.readbackMatch=t.cells==0?"empty":matches?"exact":"postphysics-different";
                // Warm the same native methods on the comparable actual snapshot before any timing.
                if(t.readbackMatch.equals("exact")){
                    for(int i=0;i<REPS;i++){checkProof(t,captureExact(t));verifyProof.invoke(null,t.proof,t.rawSource);}
                    req(raw(t).equals(t.storageProof),"stored raw bytes changed during warmup");
                }
                out("PROOF","phase="+phase+" x="+t.x+" z="+t.z+" records="+t.nRecords+" digest="+t.expected+" ack="+ack
                    +" cells="+t.cells+" projectionSha="+t.projectionSha+" readbackMatch="+t.readbackMatch+" "+t.storageProof);
                return;
            }
            if(measureIndex<TARGETS*ROUNDS){
                Target t=targets.get(measureIndex%TARGETS);int round=measureIndex/TARGETS;
                req(level.getPhysicalChunkIfLoaded(t.x,t.z)==t.chunk&&nativeReady(t.chunk),"target state lost after readiness");
                req(digest(t).equals(t.expected),"journal digest changed before measurement");
                exactAck(t,t.expected);
                req(raw(t).equals(t.storageProof),"actual stored raw/biome/tile/extra bytes changed before measurement");
                boolean matches=verifyCurrentRaw(t);
                req(matches==!t.readbackMatch.equals("postphysics-different"),"native readback comparison changed between rounds");
                var q=level.getChunkGenerationDiagnostic(t.x,t.z);
                String common="phase="+phase+" round="+round+" x="+t.x+" z="+t.z+" records="+t.nRecords
                    +" digest="+t.expected+" cells="+t.cells+" projectionSha="+t.projectionSha+" readbackMatch="+t.readbackMatch
                    +" ownerTid="+ownerTid+" pending="+q.pendingCount()+" suspended="+q.suspended()+" inFlight="+q.inFlightCount();
                if(!t.readbackMatch.equals("exact")){
                    out("SKIP",common);
                    measureIndex++;return;
                }
                // Independent native APIs: eight actual captures, then eight actual
                // verifies of the original journal proof on actual checksummed raw bytes.
                // Reflection invocation is identical in both arms. No DB reads, ACK,
                // resolution, logging or digest-identity checks inside timed intervals.
                Object[] captured=new Object[REPS];
                long c0=cpu(),a0=alloc(),w0=System.nanoTime();
                for(int i=0;i<REPS;i++)captured[i]=captureExact(t);
                long captureWall=System.nanoTime()-w0,captureCpu=cpu()-c0,captureAlloc=alloc()-a0;
                for(Object proof:captured)checkProof(t,proof);
                c0=cpu();a0=alloc();w0=System.nanoTime();
                for(int i=0;i<REPS;i++)verifyProof.invoke(null,t.proof,t.rawSource);
                long verifyWall=System.nanoTime()-w0,verifyCpu=cpu()-c0,verifyAlloc=alloc()-a0;
                req(captureWall>0&&captureCpu>0&&captureAlloc>0&&verifyWall>0&&verifyCpu>0&&verifyAlloc>0,"nonpositive native metrics");
                req(raw(t).equals(t.storageProof),"stored raw bytes changed during measured operations");
                req(digest(t).equals(t.expected),"journal digest changed during measured operations");
                exactAck(t,t.expected);
                var post=level.getChunkGenerationDiagnostic(t.x,t.z);
                out("MEASURE",common+" postPending="+post.pendingCount()+" postSuspended="+post.suspended()+" postInFlight="+post.inFlightCount()+" reps="+REPS+" captureWallNs="+captureWall+" captureCpuNs="+captureCpu+" captureAllocBytes="+captureAlloc
                    +" verifyWallNs="+verifyWall+" verifyCpuNs="+verifyCpu+" verifyAllocBytes="+verifyAlloc);
                comparableSamples++;measureIndex++;return;
            }
            done=true;
            out("DONE","phase="+phase+" targets="+TARGETS+" samples="+measureIndex+" comparableSamples="+comparableSamples+" quiet="+quiet+" records="+targets.stream().mapToInt(t->t.nRecords).sum());
        }catch(Throwable failure){fail(failure);}
    }
    @Override public void onDisable(){
        if(level!=null){for(int i=0;i<retainedCount;i++){Target t=targets.get(i);level.releaseGenerationTask(Level.chunkHash(t.x,t.z));}retainedCount=0;}
    }
}
