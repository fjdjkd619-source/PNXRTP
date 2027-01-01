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
public final class Stage685OwnerBench extends PluginBase {
    static final int COLUMNS=4, WIDTH=3, TARGETS=COLUMNS*WIDTH, ROUNDS=3;
    static final String BASE_MARK="stage685-cloud-owner-v1\n";
    static final String SHA="[0-9a-f]{64}";
    private Level level;
    private String phase;
    private boolean bound,done,initialized;
    private int retainedCount;
    private long ownerTid=-1,phaseStart,ownerCpuStart,ownerAllocStart,processStart,quietStart;
    private int wave,readyCount,quietTicks,warmIndex,measureIndex;
    private boolean quiet;
    private int peakPending,peakSuspended,peakFlight;
    private double minLevelTps=Double.POSITIVE_INFINITY;
    private ThreadMXBean threads;
    private OperatingSystemMXBean os;
    private Object journal;
    private Method digest,applied,records,isApplied;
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
        int nRecords;
        Target(int x,int z){this.x=x;this.z=z;}
    }
    static void req(boolean value,String what){if(!value)throw new IllegalStateException(what);}
    private static void out(String type,String fields){System.out.println("P121_STAGE685 "+type+" "+fields);}
    @Override public void onEnable(){
        try{
            Path root=Path.of(".").toRealPath(), marker=root.resolve(".stage685-cloud-only");
            phase=System.getProperty("pnxterra.stage685.phase","");
            req(Boolean.getBoolean("pnxterra.stage685.cloudOnly"),"explicit cloud-only admission");
            boolean centerReuseFlag=Boolean.getBoolean("pnxterra.stage724.centerReuse"),centerShadowFlag=Boolean.getBoolean("pnxterra.stage724.centerShadow");
            req(!centerShadowFlag||centerReuseFlag,"invalid isolated cloud shadow flags");
            String expectedArm=centerShadowFlag?"shadow":centerReuseFlag?"on":"off";
            req(root.getParent().getFileName().toString().equals("cloud-stage685")&&root.getFileName().toString().equals("paired-"+expectedArm),"isolated cloud root");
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
            Path start=Path.of(".stage685-start");
            if(!Files.isRegularFile(start,LinkOption.NOFOLLOW_LINKS))return;
            req(Files.readString(start).equals("stage685-start "+phase+"\n"),"exact start marker");
            level=getServer().getDefaultLevel();
            if(level==null)return;
            req(level.getName().equals("world")&&level.getGenerator()!=null&&level.getGenerator().requiresDurableChunkPublication(),"native durable world required");
            req(level.getSeed()==Long.getLong("pnxterra.stage685.seed",Long.MIN_VALUE),"exact seed");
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
        Object nativeChunkGenerator=generator.getClass().getMethod("getHandle").invoke(generator);
        req(nativeChunkGenerator!=null&&nativeChunkGenerator.getClass().getName().equals("com.dfsek.terra.addons.chunkgenerator.generation.NoiseChunkGenerator3D"),"native NoiseChunkGenerator3D handle absent");
        Object nativeProvider=generator.getClass().getMethod("getBiomeProvider").invoke(generator);
        req(nativeProvider.getClass().getName().equals("com.dfsek.terra.addons.biome.extrusion.BiomeExtrusionProvider"),"actual exact Overworld provider absent");
        req(classSha(nativeProvider.getClass()).equals("45f2750e55746a2407264d26d900447a5d934c6f5bf6cf37a48034cfb64e2b63"),"native provider SHA");
        req(classSha(nativeChunkGenerator.getClass()).equals("12d8c540792efe044d5b2ea1c677b14787d28c78ef89b6124b8e8c397c10f2f1"),"native chunk generator SHA");
        Class<?> nativeInterpolator=Class.forName("com.dfsek.terra.addons.chunkgenerator.generation.math.interpolation.ChunkInterpolator",false,nativeChunkGenerator.getClass().getClassLoader());
        req(nativeInterpolator.getClassLoader()==nativeChunkGenerator.getClass().getClassLoader()&&classSha(nativeInterpolator).equals("6e836781d62c06cf56ac97948de6284d1465ae15e824fd2e0e213d31d9b3ceaa"),"actual interpolator addon origin/SHA mismatch");
        Class<?> reachCert=Class.forName("org.powernukkitx.terra.crosschunk.bounds.P121ReachCertificate",false,cl);
        req(classSha(reachCert).equals("0701570af6523702f03fc464a7b662e1fa6fa3e022e6c954af1ed1bc9d422518"),"actual reach certificate SHA");
        Class<?> helper=Class.forName("com.dfsek.terra.addons.chunkgenerator.generation.math.interpolation.CenterRead724",true,nativeChunkGenerator.getClass().getClassLoader());
        req(helper.getClassLoader()==nativeChunkGenerator.getClass().getClassLoader()&&classSha(helper).equals("5e9a6ed6ec7ee4a39fc978d267e0d88a699e6f2a9b0f4306d1400aa93e202fb8"),"actual local center helper origin/SHA");
        Field mode=helper.getDeclaredField("ENABLED"),centerShadow=helper.getDeclaredField("SHADOW"),apiPins=helper.getDeclaredField("API_PINS");
        mode.setAccessible(true);centerShadow.setAccessible(true);apiPins.setAccessible(true);
        boolean actual=mode.getBoolean(null),expected=Boolean.getBoolean("pnxterra.stage724.centerReuse");
        boolean actualShadow=centerShadow.getBoolean(null),expectedShadow=Boolean.getBoolean("pnxterra.stage724.centerShadow");
        req(actual==expected&&actualShadow==expectedShadow&&(!actual||apiPins.getBoolean(null)),"loaded local center mode/API pin mismatch");
        Field cacheField=generator.getClass().getDeclaredField("detachedRleCache");cacheField.setAccessible(true);Object cache=cacheField.get(generator);
        Field enabled=cache.getClass().getDeclaredField("enabled"),shadow=cache.getClass().getDeclaredField("shadow");enabled.setAccessible(true);shadow.setAccessible(true);
        Field header=Class.forName("org.powernukkitx.terra.crosschunk.finalize.PnxDurableProjectionReadback",false,cl).getDeclaredField("HEADER689");header.setAccessible(true);
        Field close=runtime.getClass().getDeclaredField("CLOSE_SCHEDULED_696");close.setAccessible(true);
        req(enabled.getBoolean(cache)&&!shadow.getBoolean(cache)&&header.getBoolean(null)&&close.getBoolean(null),"Stage703 RLE/header/close ON shadow OFF proof");
        Class<?> pos=Class.forName("org.powernukkitx.terra.crosschunk.journal.ChunkPos",false,journal.getClass().getClassLoader());
        var ctor=pos.getConstructor(int.class,int.class);
        digest=journal.getClass().getMethod("placementDigestFor",pos);
        applied=journal.getClass().getMethod("appliedDigestFor",String.class,pos);
        isApplied=journal.getClass().getMethod("isChunkApplied",String.class,pos,String.class);
        records=journal.getClass().getMethod("placementsFor",pos);
        for(Target t:targets)t.position=ctor.newInstance(t.x,t.z);
        out("JOURNAL","phase="+phase+" seed="+level.getSeed()+" worldKey="+worldKey+" store=legacy-sharded center="+actual+" centerShadow="+actualShadow+" providerExact=true interpolatorExact=true reachCertExact=true ownerTid="+ownerTid+" quiet="+quiet);
    }
    private static String classSha(Class<?> c)throws Exception {
        try(var in=c.getResourceAsStream("/"+c.getName().replace('.','/')+".class")){
            if(in==null)throw new IllegalStateException("missing exact class resource "+c.getName());
            return java.util.HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(in.readAllBytes()));
        }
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
        for(int y=Math.floorDiv(dim.getMinHeight(),16);y<=Math.floorDiv(dim.getMaxHeight(),16);y++){
            byte[] data=db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(t.x,t.z,y,dim),opts);
            m.update(header(y,data==null?-1:data.length));if(data!=null){m.update(data);count++;}
        }
        req(count>0,"no durable raw section bytes");
        byte[] biome=db.get(LevelDBKeyUtil.DATA_3D.getKey(t.x,t.z,dim),opts);
        byte[] tiles=db.get(LevelDBKeyUtil.BLOCK_ENTITIES.getKey(t.x,t.z,dim),opts);
        byte[] extra=db.get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(t.x,t.z,dim),opts);
        return "sections="+count+" raw="+hex(m.digest())+" biome="+shaRaw(biome)+" blockEntities="+shaRaw(tiles)+" extra="+shaRaw(extra);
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
                out("PROOF","phase="+phase+" x="+t.x+" z="+t.z+" records="+t.nRecords+" digest="+t.expected+" ack="+ack+" "+raw(t));
                return;
            }
            if(measureIndex<TARGETS*ROUNDS){
                Target t=targets.get(measureIndex%TARGETS);int round=measureIndex/TARGETS;
                // The exact full native digest call is the only measured operation.
                // ACK, proof, logging and raw section reads deliberately stay outside this interval.
                req(level.getPhysicalChunkIfLoaded(t.x,t.z)==t.chunk&&nativeReady(t.chunk),"target state lost after readiness");
                long c0=cpu(),a0=alloc(),w0=System.nanoTime();
                String actual=(String)digest.invoke(journal,t.position);
                long wall=System.nanoTime()-w0,usedCpu=cpu()-c0,usedAlloc=alloc()-a0;
                req(actual!=null&&actual.matches(SHA)&&actual.equals(t.expected),"digest changed between rounds");
                exactAck(t,actual);
                req(wall>0&&usedCpu>0&&usedAlloc>0,"nonpositive native timing or allocation");
                var q=level.getChunkGenerationDiagnostic(t.x,t.z);
                out("MEASURE","phase="+phase+" round="+round+" x="+t.x+" z="+t.z+" records="+t.nRecords+" digest="+actual+" wallNs="+wall+" cpuNs="+usedCpu+" allocBytes="+usedAlloc+" ownerTid="+ownerTid+" pending="+q.pendingCount()+" suspended="+q.suspended()+" inFlight="+q.inFlightCount());
                measureIndex++;return;
            }
            done=true;
            out("DONE","phase="+phase+" targets="+TARGETS+" samples="+measureIndex+" quiet="+quiet+" records="+targets.stream().mapToInt(t->t.nRecords).sum());
        }catch(Throwable failure){fail(failure);}
    }
    @Override public void onDisable(){
        if(level!=null){for(int i=0;i<retainedCount;i++){Target t=targets.get(i);level.releaseGenerationTask(Level.chunkHash(t.x,t.z));}retainedCount=0;}
    }
}
