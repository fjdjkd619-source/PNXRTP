package org.powernukkitx.terra.cloudbench;

import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.block.BlockAir;
import org.powernukkitx.block.BlockFlowingWater;
import org.powernukkitx.block.property.CommonBlockProperties;
import org.powernukkitx.block.property.type.BooleanPropertyType;
import org.powernukkitx.registry.Registries;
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

/** Cloud-only, no player/fixture auth bypass. Native explicit COMPLETE and raw/biome/ACK parity. */
public final class Stage706ProtoBench extends PluginBase {
    static final int COLUMNS=4, WIDTH=3, TARGETS=COLUMNS*WIDTH;
    static final String BASE_MARK="stage706-cloud-terrain-v1\n";
    static final String SHA="[0-9a-f]{64}";
    private Level level;
    private String phase;
    private boolean bound,done,initialized;
    private int retainedCount;
    private long ownerTid=-1,phaseStart,ownerCpuStart,ownerAllocStart,processStart,quietStart;
    private int wave,readyCount,quietTicks,warmIndex;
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
    private static void out(String type,String fields){System.out.println("P121_STAGE706_PROBE "+type+" "+fields);}
    @Override public void onEnable(){
        try{
            Path root=Path.of(".").toRealPath(), marker=root.resolve(".stage706-cloud-only");
            phase=System.getProperty("pnxterra.stage706.phase","");
            req(Boolean.getBoolean("pnxterra.stage706.cloudOnly"),"explicit cloud-only admission");
            req(root.getParent().getFileName().toString().equals("cloud-stage706")&&root.getFileName().toString().matches("paired-(off|on)"),"isolated cloud root");
            req(Files.isRegularFile(marker,LinkOption.NOFOLLOW_LINKS)&&Files.readString(marker).equals(BASE_MARK+root+"\n"),"exact cloud marker");
            req(phase.equals("fresh")||phase.equals("cold"),"exact phase");
            req(Files.readAllLines(root.resolve("server.properties")).contains("server-ip=127.0.0.1"),"loopback server only");
            var cfg=getServer().getSettings();var nn=cfg.networkSettings().netherNetSettings();req("127.0.0.1".equals(cfg.baseSettings().ip())&&"builtin".equals(nn.signalingMode())&&nn.stunServers().isEmpty()&&nn.iceServers().isEmpty()&&nn.advertiseAddresses().equals(List.of("127.0.0.1"))&&!cfg.networkSettings().enableQuery()&&nn.signalingPort()==27052&&nn.udpPort()==27052&&!getServer().isLevelThreadMode(),"actual native local-only network");
            req(Runtime.getRuntime().availableProcessors()==3,"3 CPU profile");
            req(Runtime.getRuntime().maxMemory()>=2400L*1024*1024&&Runtime.getRuntime().maxMemory()<=2560L*1024*1024,"2560 MiB heap profile");
            long seed=Long.getLong("pnxterra.stage706.seed",Long.MIN_VALUE);req(seed==999||seed==20261228||seed==7664610908521684819L,"pinned native seed");
            int bx=seed==7664610908521684819L?21736:4,bz=seed==7664610908521684819L?-71800:11;
            for(int x=bx;x<bx+COLUMNS;x++)for(int z=bz;z<bz+WIDTH;z++)targets.add(new Target(x,z));
            getServer().getScheduler().scheduleRepeatingTask(this,this::bind,10);
            out("ARMED","phase="+phase+" cpus="+Runtime.getRuntime().availableProcessors()+" heap="+Runtime.getRuntime().maxMemory()+" ip="+cfg.baseSettings().ip()+" mode="+nn.signalingMode()+" stun="+nn.stunServers().size()+" ice="+nn.iceServers().size()+" advertise="+String.join(",",nn.advertiseAddresses())+" query="+cfg.networkSettings().enableQuery()+" signaling="+nn.signalingPort()+" udp="+nn.udpPort()+" levelThread="+getServer().isLevelThreadMode());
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
            Path start=Path.of(".stage706-start");
            if(!Files.isRegularFile(start,LinkOption.NOFOLLOW_LINKS))return;
            req(Files.readString(start).equals("stage706-start "+phase+"\n"),"exact start marker");
            level=getServer().getDefaultLevel();
            if(level==null)return;
            req(level.getName().equals("world")&&level.getGenerator()!=null&&level.getGenerator().requiresDurableChunkPublication(),"native durable world required");
            req(level.getSeed()==Long.getLong("pnxterra.stage706.seed",Long.MIN_VALUE),"exact seed");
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
    private void initialize()throws Exception{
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
        Field cacheField=generator.getClass().getDeclaredField("detachedRleCache");cacheField.setAccessible(true);
        Object cache=cacheField.get(generator);
        req(cache.getClass().getName().equals("org.powernukkitx.terra.RleDetachedCache"),"actual exact detached cache class");
        Field mode=cache.getClass().getDeclaredField("enabled");mode.setAccessible(true);
        boolean actual=mode.getBoolean(cache),expected=Boolean.getBoolean("pnxterra.detachedRleCache");
        req(!actual&&!expected,"loaded detached RLE must be disabled in both arms");
        Field closeMode=runtime.getClass().getDeclaredField("CLOSE_SCHEDULED_696");closeMode.setAccessible(true);req(closeMode.getBoolean(null),"same corrected close owner both arms");
        Class<?> pos=Class.forName("org.powernukkitx.terra.crosschunk.journal.ChunkPos",false,journal.getClass().getClassLoader());
        var ctor=pos.getConstructor(int.class,int.class);
        digest=journal.getClass().getMethod("placementDigestFor",pos);
        applied=journal.getClass().getMethod("appliedDigestFor",String.class,pos);
        isApplied=journal.getClass().getMethod("isChunkApplied",String.class,pos,String.class);
        records=journal.getClass().getMethod("placementsFor",pos);
        for(Target t:targets)t.position=ctor.newInstance(t.x,t.z);
        out("JOURNAL","phase="+phase+" seed="+level.getSeed()+" worldKey="+worldKey+" cache=detached-rle enabled="+actual+" ownerTid="+ownerTid+" quiet="+quiet);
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
        req(biome!=null&&biome.length>0,"durable biome bytes absent");
        byte[] tiles=db.get(LevelDBKeyUtil.BLOCK_ENTITIES.getKey(t.x,t.z,dim),opts);
        byte[] extra=db.get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(t.x,t.z,dim),opts);
        int water0=0,water1=0,columns=0;
        for(int x=0;x<16;x++)for(int z=0;z<16;z++){boolean wet=false;
            for(int y=dim.getMinHeight();y<=dim.getMaxHeight();y++){
                if(water706(t.chunk.getBlockState(x,y,z).getIdentifier())){water0++;wet=true;}
                if(water706(t.chunk.getBlockState(x,y,z,1).getIdentifier())){water1++;wet=true;}
            }if(wet)columns++;
        }
        return "sections="+count+" raw="+hex(m.digest())+" biome="+shaRaw(biome)+" blockEntities="+shaRaw(tiles)+" extra="+shaRaw(extra)+" water0="+water0+" water1="+water1+" waterColumns="+columns;
    }
    static boolean water706(String id){return "minecraft:water".equals(id)||"minecraft:flowing_water".equals(id);}
    static BlockState native706(String id){
        var p=Registries.BLOCK.getBlockProperties(id);req(p!=null,"missing native block properties "+id);
        BlockState b=p.getDefaultState();req(id.equals(b.getIdentifier())&&Registries.BLOCKSTATE.get(b.blockStateHash())==b,"exact native canonical registry state "+id);return b;
    }
    static BlockState dynamic706(BlockState base,String variant){
        return (BlockState)Proxy.newProxyInstance(BlockState.class.getClassLoader(),new Class<?>[]{BlockState.class},(o,m,args)->{
            if(m.getName().equals("getBlockPropertyValues")){
                if(variant.equals("nullProperty"))return Arrays.asList((Object)null);
                if(variant.equals("true")||variant.equals("false"))return List.of(BooleanPropertyType.of("waterlogged",false).createValue(Boolean.parseBoolean(variant)));
            }
            
            return m.invoke(base,args);
        });
    }
    record Case706(String id,BlockState oldBase,BlockState oldLayer,Object outer,BlockState expectBase,BlockState expectLayer,String operations,String error){}
    private void contracts706()throws Exception{
        ClassLoader cl=level.getGenerator().getClass().getClassLoader();
        Class<?> pc=Class.forName("org.powernukkitx.terra.delegate.PNXProtoChunk",false,cl);
        Class<?> delegate=Class.forName("org.powernukkitx.terra.delegate.PNXBlockStateDelegate",false,cl);
        Class<?> terra=Class.forName("com.dfsek.terra.api.block.state.BlockState",false,cl);
        Class<?> wrapped=Class.forName(delegate.getName()+"$Waterlogged",false,cl);
        Class<?> entity=Class.forName("org.powernukkitx.terra.delegate.PNXBlockEntityState",false,cl);
        var mode=pc.getDeclaredField("DRY706");mode.setAccessible(true);
        var trace=pc.getDeclaredField("TRACE706");trace.setAccessible(true);
        req(mode.getBoolean(null)==Boolean.getBoolean("pnxterra.stage706.protoDry")&&trace.getBoolean(null),"actual proto mode/trace");
        var dc=delegate.getConstructor(BlockState.class);var wc=wrapped.getConstructor(delegate,boolean.class,BlockState.class);
        var ctor=pc.getConstructor(IChunk.class);var method=pc.getMethod("setBlock",int.class,int.class,int.class,terra);
        BlockState air=native706("minecraft:air"),stone=native706("minecraft:stone"),slab=native706("minecraft:oak_slab"),
                kelp=native706("minecraft:kelp"),water=native706("minecraft:water"),flow=native706("minecraft:flowing_water"),lava=native706("minecraft:lava"),log=native706("minecraft:oak_log");
        req(air==BlockAir.STATE&&slab.toBlock().getWaterloggingLevel()>0&&stone.toBlock().getWaterloggingLevel()<=0,"actual water support");
        BlockState depth=flow.setPropertyValue(BlockFlowingWater.PROPERTIES,CommonBlockProperties.LIQUID_DEPTH,7);
        req(Registries.BLOCKSTATE.get(depth.blockStateHash())==depth,"native variant water canonical");
        BlockState dynTrue=dynamic706(stone,"true"),dynFalse=dynamic706(stone,"false"),dynBad=dynamic706(stone,"nullProperty");
        var invalidId=new java.util.concurrent.atomic.AtomicBoolean(false);
        BlockState dynId=(BlockState)Proxy.newProxyInstance(BlockState.class.getClassLoader(),new Class<?>[]{BlockState.class},(o,m,args)->m.getName().equals("getIdentifier")&&invalidId.get()?null:m.invoke(stone,args));
        Object dInvalidId=dc.newInstance(dynId);invalidId.set(true);
        BlockState aliasAir=dynamic706(air,"alias");req(aliasAir!=air&&aliasAir.getIdentifier().equals(air.getIdentifier()),"noncanonical second layer AIR control");
        Object dStone=dc.newInstance(stone),dSlab=dc.newInstance(slab),dKelp=dc.newInstance(kelp),dLog=dc.newInstance(log);
        BlockState defaultFluid=(BlockState)pc.getField("water").get(null);
        req(Registries.BLOCKSTATE.get(defaultFluid.blockStateHash())==defaultFluid,"native proto fluid canonical");
        List<Case706> cases=List.of(
          new Case706("dry-air",air,air,dStone,stone,air,"R0,R1,W0","none"),
          new Case706("dry-solid-to-log",stone,air,dLog,log,air,"R0,R1,W0","none"),
          new Case706("dry-explicit-false",air,air,wc.newInstance(dSlab,false,null),slab,air,"R0,R1,W0","none"),
          new Case706("secondary-nonwater",air,lava,dStone,stone,lava,"R0,R1,W0","none"),
          new Case706("secondary-noncanonical-air",air,aliasAir,dStone,stone,aliasAir,"R0,R1,W0","none"),
          new Case706("secondary-water-clear",stone,depth,dStone,stone,air,"R0,R1,W0,W1","none"),
          new Case706("old-base-fluid-retain",depth,air,dSlab,slab,depth,"R0,R1,W0,W1","none"),
          new Case706("old-layer-fluid-retain",stone,depth,dSlab,slab,depth,"R0,R1,W0,W1","none"),
          new Case706("explicit-wrap-fluid",air,air,wc.newInstance(dSlab,true,depth),slab,depth,"R0,R1,W0,W1","none"),
          new Case706("explicit-wrap-clear",stone,depth,wc.newInstance(dSlab,false,null),slab,air,"R0,R1,W0,W1","none"),
          new Case706("explicit-wrap-default",air,air,wc.newInstance(dSlab,true,null),slab,defaultFluid,"R0,R1,W0,W1","none"),
          new Case706("intrinsic-kelp",air,air,dKelp,kelp,defaultFluid,"R0,R1,W0,W1","none"),
          new Case706("intrinsic-kelp-retain",stone,depth,dKelp,kelp,depth,"R0,R1,W0,W1","none"),
          new Case706("new-water-clears-secondary",stone,depth,dc.newInstance(water),water,air,"R0,R1,W0,W1","none"),
          new Case706("dynamic-property-true",air,air,dc.newInstance(dynTrue),dynTrue,defaultFluid,"R0,R1,W0,W1","none"),
          new Case706("dynamic-property-false",air,air,dc.newInstance(dynFalse),dynFalse,air,"R0,R1,W0","none"),
          new Case706("dynamic-wrapper-overrides-true",air,air,wc.newInstance(dc.newInstance(dynTrue),false,null),dynTrue,air,"R0,R1,W0","none"),
          new Case706("dynamic-malformed-null-property",air,air,dc.newInstance(dynBad),air,air,"R0,R1","java.lang.NullPointerException"),
          new Case706("dynamic-invalid-null-identifier",air,air,dInvalidId,air,air,"R0,R1","java.lang.NullPointerException"),
          new Case706("block-entity-refused",air,air,entity.getConstructor(terra,String.class).newInstance(dStone,"{}"),air,air,"","java.lang.IllegalStateException"));
        var counterField=pc.getDeclaredField("COUNTERS706");counterField.setAccessible(true);
        @SuppressWarnings("unchecked") ThreadLocal<long[]> counters=(ThreadLocal<long[]>)counterField.get(null);
        Set<String> eligibleCases=Set.of("dry-air","dry-solid-to-log","dry-explicit-false","dynamic-property-false","dynamic-wrapper-overrides-true");
        for(Case706 c:cases){
            long[] before=counters.get().clone();
            BlockState[] actual={c.oldBase,c.oldLayer};List<String> calls=new ArrayList<>();
            IChunk chunk=(IChunk)Proxy.newProxyInstance(IChunk.class.getClassLoader(),new Class<?>[]{IChunk.class},(o,m,args)->{
                String n=m.getName();req(args!=null&&args.length>=3&&args[0].equals(6)&&args[1].equals(70)&&args[2].equals(7),"exact contract writer coordinate");
                if(n.equals("getBlockState")){int layer=args.length==3?0:(int)args[3];req(layer==0||layer==1,"read layer");calls.add("R"+layer);return actual[layer];}
                if(n.equals("setBlockState")){int layer=args.length==4?0:(int)args[4];req(layer==0||layer==1,"write layer");calls.add("W"+layer);actual[layer]=(BlockState)args[3];return null;}
                throw new IllegalStateException("unexpected native contract chunk operation "+m);
            });
            String error="none";try{method.invoke(ctor.newInstance(chunk),6,70,7,c.outer);}catch(InvocationTargetException ex){error=ex.getCause().getClass().getName();}
            String ops=String.join(",",calls);req(ops.equals(c.operations)&&error.equals(c.error),"exact native contract calls/error "+c.id+" "+ops+" "+error);
            req(actual[0]==c.expectBase&&actual[1].blockStateHash()==c.expectLayer.blockStateHash()&&actual[1].getBlockStateTag().equals(c.expectLayer.getBlockStateTag())&&(!ops.contains("W1")?actual[1]==c.expectLayer:true),"exact native contract result "+c.id);
            long[] after=counters.get();boolean eligible=eligibleCases.contains(c.id);
            req(after[0]-before[0]==(error.equals("none")?1:0)&&after[1]-before[1]==(eligible?1:0)&&after[2]-before[2]==(eligible&&mode.getBoolean(null)?1:0),"exact per-case path witness "+c.id);
            out("CONTRACT","phase="+phase+" case="+c.id+" ops="+(ops.isEmpty()?"none":ops)+" error="+error+" eligible="+eligible+" base="+Integer.toUnsignedString(actual[0].blockStateHash())+" layer="+Integer.toUnsignedString(actual[1].blockStateHash()));
        }
        out("CONTRACT_DONE","phase="+phase+" cases="+cases.size()+" flag="+mode.getBoolean(null)+" trace="+trace.getBoolean(null));
    }
    private void ownerTick(){
        if(done)return;
        try{
            if(!initialized){initialize();return;}
            checkOwner();
            if(wave<COLUMNS){observeGeneration();return;}
            if(journal==null){
                var first=targets.get(0);var d=level.getChunkGenerationDiagnostic(first.x,first.z);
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
            contracts706();
            done=true;
            out("DONE","phase="+phase+" targets="+TARGETS+" samples="+warmIndex+" quiet="+quiet+" records="+targets.stream().mapToInt(t->t.nRecords).sum());
        }catch(Throwable failure){fail(failure);}
    }
    @Override public void onDisable(){
        if(level!=null){for(int i=0;i<retainedCount;i++){Target t=targets.get(i);level.releaseGenerationTask(Level.chunkHash(t.x,t.z));}retainedCount=0;}
    }
}
