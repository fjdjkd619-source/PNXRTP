package org.powernukkitx.terra.validation;

import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.terra.crosschunk.physics.InitialPhysicsTicket;
import org.powernukkitx.terra.crosschunk.physics.InitialPhysicsTicket.Phase;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.PhysicsIntent;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;
import java.nio.ByteBuffer;
import org.powernukkitx.entity.item.EntityFallingBlock;
import org.cloudburstmc.nbt.NbtMap;
import org.cloudburstmc.nbt.NbtUtils;
import java.io.ByteArrayInputStream;
import java.security.MessageDigest;
import java.nio.charset.StandardCharsets;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.ChunkSection;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.block.*;
import org.powernukkitx.registry.Registries;
import org.iq80.leveldb.ReadOptions;
import io.netty.buffer.Unpooled;
import java.util.*;
import java.nio.file.*;

/** Disposable core-only native boundary witness for ticket metadata and one contained gravel pool. No production recovery registration. */
public class NativeInitialPhysicsTicketProbe extends PluginBase {
    private static final int FLOOR=190,LOW=191,HIGH=199;
    // Five original mismatch columns translated into a new isolated pool, floor y190
    // corresponds to real floor y13. Relative source/destination heights conserved.
    private record Col(int x,int z,int start,int count){}
    private static final Col[] COLUMNS={new Col(6,8,195,1),new Col(7,8,195,2),
        new Col(8,7,194,2),new Col(8,8,194,3),new Col(9,8,195,2)};
    private static final BlockState STONE=BlockStone.PROPERTIES.getDefaultState(),WATER=BlockWater.PROPERTIES.getDefaultState(),GRAVEL=BlockGravel.PROPERTIES.getDefaultState();
    private Level.ChunkPrewarmView retained;
    static final ChunkPos TARGET=new ChunkPos(0,0);
    static final String WORLD="world|20261228|dimension=0";
    static final List<PhysicsIntent> INTENTS=Arrays.stream(COLUMNS)
            .map(c->new PhysicsIntent(c.x,c.start-1,c.z,true)).toList();
    static final String KEY=InitialPhysicsTicket.EXTRA_DATA_KEY;
    @Override public void onDisable(){if(retained!=null){retained.close();retained=null;}}
    @Override public void onEnable(){
        getServer().getScheduler().scheduleDelayedTask(this,()->{
            var level=getServer().getDefaultLevel();
            level.requestChunkGenerationToState(0,0,ChunkGenerationState.COMPLETE).whenComplete((chunk,error)->getServer().getScheduler().scheduleTask(this,()->{
                if(error!=null){getLogger().error("PHYSICS_PROBE_FAILURE",error);return;}
                try{runMode(level,chunk);}catch(Throwable t){getLogger().error("PHYSICS_PROBE_FAILURE",t);}
            }));
        },20);
    }
    void require(boolean yes,String message){if(!yes)throw new AssertionError(message);}
    void place(IChunk c,int x,int y,int z,BlockState b){c.setBlockState(x,y,z,b,0);c.setBlockState(x,y,z,BlockAir.STATE,1);}
    BlockState expected(int x,int y,int z){
        if(y==FLOOR||x==4||x==12||z==6||z==10||x==5&&y==196&&z==7)return STONE;
        for(var col:COLUMNS)if(x==col.x&&z==col.z&&y>=col.start&&y<col.start+col.count)return GRAVEL;
        return y<=192?WATER:BlockAir.STATE;
    }
    String digest(IChunk c,boolean raw,boolean initial)throws Exception{
        var hash=MessageDigest.getInstance("SHA-256");
        hash.update("pnxterra-native-fixture-pool-v2".getBytes(StandardCharsets.US_ASCII));
        ByteBuffer coords=ByteBuffer.allocate(20);
        for(int x=4;x<=12;x++)for(int z=6;z<=10;z++)for(int y=FLOOR;y<=HIGH;y++)for(int layer=0;layer<=1;layer++){
            BlockState value=initial?(layer==0?expected(x,y,z):BlockAir.STATE):raw?rawState(c,x,y,z,layer):c.getBlockState(x,y,z,layer);
            byte[] canonical=PnxBlockStateCodec.encode(value);
            coords.clear();coords.putInt(x).putInt(y).putInt(z).putInt(layer).putInt(canonical.length);
            hash.update(coords.array());hash.update(canonical);
        }
        return HexFormat.of().formatHex(hash.digest());
    }
    InitialPhysicsTicket ticket(IChunk c)throws Exception{
        String encoded=c.getExtraData().getString(KEY);
        var db=((LevelDBProvider)c.getProvider()).getStorage().getDb();
        byte[] raw=db.get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(c.getX(),c.getZ()),new ReadOptions().verifyChecksums(true));
        require(raw!=null,"missing raw ticket metadata");
        try(var reader=NbtUtils.createReader(new ByteArrayInputStream(raw))){
            require(reader.readTag() instanceof NbtMap n&&encoded.equals(n.getString(KEY)),"raw/live ticket differ");
        }
        var result=InitialPhysicsTicket.decode(encoded);
        result.verifyInputs(WORLD,TARGET,digest(c,false,true),INTENTS);
        return result;
    }
    void store(IChunk c,InitialPhysicsTicket ticket)throws Exception{
        c.getExtraData().putString(KEY,ticket.encode());c.setChanged();
        save(c);require(ticket.equals(ticket(c)),"durable ticket readback differs");
    }
    void preparePending(IChunk c)throws Exception{
        require(!c.getExtraData().contains(KEY),"fresh target already has ticket");
        String initial=digest(c,false,true);
        for(int x=4;x<=12;x++)for(int z=6;z<=10;z++)for(int y=FLOOR;y<=HIGH;y++)
            place(c,x,y,z,y==FLOOR||x==4||x==12||z==6||z==10?STONE:y<=192?WATER:BlockAir.STATE);
        for(var col:COLUMNS)for(int y=col.start;y<col.start+col.count;y++)place(c,col.x,y,col.z,GRAVEL);
        place(c,5,196,7,STONE);
        store(c,InitialPhysicsTicket.prepare(WORLD,TARGET,initial,INTENTS));
        require(digest(c,true,false).equals(initial),"initial raw pool differs");
        getLogger().info("TICKET_PENDING_DURABLE "+initial);
    }
    void runMode(Level level,IChunk c)throws Exception{
        require(Files.readString(Path.of(".pnxterra-ticket-fixture")).equals("ticket-fixture-v1\n"+Path.of("").toRealPath()+"\n"),"isolated marked runtime only");
        require(level.getName().equals("world")&&level.getSeed()==20261228&&level.getDimension()==0,"fixture world identity");
        require(c==level.getChunkIfLoaded(0,0)&&c.getGenerationState()==ChunkGenerationState.COMPLETE,"chunk not loaded COMPLETE");
        String mode=System.getProperty("pnxterra.ticket.mode","");
        String initial=digest(c,false,true);
        if(mode.equals("pending")){
            preparePending(c);
            return; // external harness kills after proven durable PENDING, before any dispatch
        }
        InitialPhysicsTicket state=ticket(c);
        if(mode.equals("inspect")){
            require(state.phase()==Phase.SETTLED,"settled ticket required");
            require(digest(c,true,false).equals(state.effectsSha256()),"settled raw native effects differ");
            require(c.getEntities().values().stream().noneMatch(e->e instanceof EntityFallingBlock&&!e.isClosed()),"in-flight actor in settled pool");
            getLogger().info("TICKET_SETTLED_COLD_PASS "+state.effectsSha256());return;
        }
        if(mode.equals("uncertain")){
            require(InitialPhysicsTicket.recovery(state)==InitialPhysicsTicket.Recovery.EFFECT_RECOVERY_REQUIRED,"expected uncertain native effects");
            getLogger().info("TICKET_RUNNING_RECOVERY_REFUSED");return; // do not blindly dispatch
        }
        require(mode.equals("resume")||mode.equals("running-only")||mode.equals("mid-effect"),"unknown mode");
        require(state.phase()==Phase.PENDING&&digest(c,true,false).equals(initial)&&digest(c,false,false).equals(initial),"unstarted recovery input differs");
        retained=level.beginChunkPrewarm();
        require(retained.retainLoadedChunk(0,0)&&level.isChunkInUse(Level.chunkHash(0,0)),"native chunk owner not retained");
        store(c,state.beginNativeEffects());
        getLogger().info("TICKET_RUNNING_DURABLE");
        if(mode.equals("running-only"))return; // actual crash boundary before/within effect execution is uncertain
        for(var intent:INTENTS)level.updateAround(intent.x(),intent.y(),intent.z());
        if(mode.equals("mid-effect")){
            getServer().getScheduler().scheduleDelayedTask(this,()->observeInFlight(c,0),1);
            return;
        }
        getServer().getScheduler().scheduleDelayedTask(this,()->{
            try{observe(level,c,0);}catch(Throwable t){getLogger().error("PHYSICS_PROBE_FAILURE",t);}
        },20);
    }
    void observeInFlight(IChunk c,int round){
        try {
            long live=c.getEntities().values().stream().filter(e->e instanceof EntityFallingBlock&&!e.isClosed()).count();
            if(live==0){
                require(round<20,"no live native falling entity");
                getServer().getScheduler().scheduleDelayedTask(this,()->observeInFlight(c,round+1),1);return;
            }
            require(ticket(c).phase()==Phase.RUNNING,"missing durable RUNNING");
            getLogger().info("TICKET_MID_EFFECT_NATIVE_ACTIVE count="+live);
            // Diagnostic boundary only: do not advance to the next tick while
            // the controller validates the actual direct child and sends SIGKILL.
            Thread.sleep(10000);
            throw new AssertionError("diagnostic SIGKILL controller did not arrive");
        } catch(Throwable failure){getLogger().error("PHYSICS_PROBE_FAILURE",failure);}
    }
    void observe(Level level,IChunk c,int round)throws Exception{
        require(c==level.getChunkIfLoaded(0,0),"chunk unloaded");
        int gravel=0,landed=0,sources=0;
        for(var col:COLUMNS){
            for(int y=LOW;y<=HIGH;y++)if(c.getBlockState(col.x,y,col.z,0).getIdentifier().equals("minecraft:gravel")){
                gravel++;if(y>=LOW&&y<LOW+col.count)landed++;if(y>=col.start&&y<col.start+col.count)sources++;
            }
        }
        if(gravel!=10||landed!=10||sources!=0){
            if(round>=20)throw new AssertionError("gravity did not settle: gravel="+gravel+" landed="+landed+" source="+sources);
            getServer().getScheduler().scheduleDelayedTask(this,()->{try{observe(level,c,round+1);}catch(Throwable t){getLogger().error("PHYSICS_PROBE_FAILURE",t);}},20);return;
        }
        require(c.getEntities().values().stream().noneMatch(e->e instanceof EntityFallingBlock&&!e.isClosed()),"unsettled falling actor");
        String effects=digest(c,false,false);require(!effects.equals(digest(c,false,true)),"no changed native effect");
        store(c,ticket(c).settleAfterNativeDurability(effects));
        require(digest(c,true,false).equals(effects),"raw effects differ from durable ticket");
        snapshot(c,"after");
        for(var col:COLUMNS){
            for(int y=LOW;y<LOW+col.count;y++)require(raw(c,col.x,y,col.z).equals("minecraft:gravel"),"landed gravel not persisted");
            for(int y=col.start;y<col.start+col.count;y++)require(raw(c,col.x,y,col.z).equals("minecraft:air"),"vacated gravel not persisted");
        }
        require(raw(c,5,196,7).equals("minecraft:stone"),"stone control changed");
        getLogger().info("TICKET_SETTLED_DURABLE 10/10 native gravel sources and destinations "+effects);
    }
    void save(IChunk c)throws Exception {
        require(c.getProvider() instanceof LevelDBProvider,"not LevelDB");
        ((LevelDBProvider)c.getProvider()).getStorage().writeChunkDurable(c);
    }
    void snapshot(IChunk c,String name)throws Exception{
        var db=((LevelDBProvider)c.getProvider()).getStorage().getDb();
        for(int sy=FLOOR>>4;sy<=HIGH>>4;sy++){
            byte[] data=db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(c.getX(),c.getZ(),sy),new ReadOptions().verifyChecksums(true));
            require(data!=null,"missing snapshot section");
            Files.write(Path.of(name+"-subchunk-"+sy+".bin"),data,StandardOpenOption.CREATE_NEW);
        }
    }
    String raw(IChunk c,int x,int y,int z)throws Exception{return rawState(c,x,y,z,0).getIdentifier();}
    BlockState rawState(IChunk c,int x,int y,int z,int layer)throws Exception{
        var db=((LevelDBProvider)c.getProvider()).getStorage().getDb();
        int sectionY=Math.floorDiv(y,16);
        byte[] value=db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(c.getX(),c.getZ(),sectionY),new ReadOptions().verifyChecksums(true));
        require(value!=null,"missing subchunk");
        var buf=Unpooled.wrappedBuffer(value);
        try{
            int version=buf.readUnsignedByte(),layers=buf.readUnsignedByte(),stored=buf.readByte();
            require(version==9&&stored==sectionY&&layers>=1&&layers<=2,"bad subchunk");
            var section=new ChunkSection((byte)sectionY);
            for(int l=0;l<layers;l++)section.blockLayer()[l].readFromStoragePersistent(buf,hash->{
                BlockState state=Registries.BLOCKSTATE.get(hash);
                if(state==null||state.getIdentifier().equals("minecraft:unknown"))throw new IllegalStateException("unknown persisted state");
                return state;
            });
            require(!buf.isReadable(),"trailing bytes");
            return section.getBlockState(x,y&15,z,layer);
        }finally{buf.release();}
    }
}
