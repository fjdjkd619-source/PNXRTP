package org.powernukkitx.terra.validation;

import org.powernukkitx.plugin.PluginBase;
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

/** Disposable native core-only physics fixture. No live server registration. */
public final class NativeGravelPhysicsProbe extends PluginBase {
    private static final int FLOOR=190,LOW=191,HIGH=199;
    // Five original mismatch columns translated into a new isolated pool, floor y190
    // corresponds to real floor y13. Relative source/destination heights conserved.
    private record Col(int x,int z,int start,int count){}
    private static final Col[] COLUMNS={new Col(6,8,195,1),new Col(7,8,195,2),
        new Col(8,7,194,2),new Col(8,8,194,3),new Col(9,8,195,2)};
    private static final BlockState STONE=BlockStone.PROPERTIES.getDefaultState(),WATER=BlockWater.PROPERTIES.getDefaultState(),GRAVEL=BlockGravel.PROPERTIES.getDefaultState();
    @Override public void onEnable(){
        getServer().getScheduler().scheduleDelayedTask(this,()->{
            var level=getServer().getDefaultLevel();
            level.requestChunkGenerationToState(0,0,ChunkGenerationState.COMPLETE).whenComplete((chunk,error)->getServer().getScheduler().scheduleTask(this,()->{
                if(error!=null){getLogger().error("PHYSICS_PROBE_FAILURE",error);return;}
                try{prepare(level,chunk);}catch(Throwable t){getLogger().error("PHYSICS_PROBE_FAILURE",t);}
            }));
        },20);
    }
    void require(boolean yes,String message){if(!yes)throw new AssertionError(message);}
    void place(IChunk c,int x,int y,int z,BlockState b){c.setBlockState(x,y,z,b,0);c.setBlockState(x,y,z,BlockAir.STATE,1);}
    void prepare(Level level,IChunk c)throws Exception{
        require(c==level.getChunkIfLoaded(0,0)&&c.getGenerationState()==ChunkGenerationState.COMPLETE,"chunk not loaded COMPLETE");
        // Enclosed pool above natural terrain. Initial writes are raw, with no neighbour updates.
        for(int x=4;x<=12;x++)for(int z=6;z<=10;z++)for(int y=FLOOR;y<=HIGH;y++)
            place(c,x,y,z,y==FLOOR||x==4||x==12||z==6||z==10?STONE:y<=192?WATER:BlockAir.STATE);
        for(var col:COLUMNS)for(int y=col.start;y<col.start+col.count;y++)place(c,col.x,y,col.z,GRAVEL);
        // Nonfalling negative control.
        place(c,5,196,7,STONE);
        save(c);snapshot(c,"before");
        for(var col:COLUMNS){
            for(int y=col.start;y<col.start+col.count;y++)require(raw(c,col.x,y,col.z).equals("minecraft:gravel"),"prephysics gravel storage differs");
            for(int y=LOW;y<LOW+col.count;y++)require(raw(c,col.x,y,col.z).equals(y<=192?"minecraft:water":"minecraft:air"),"prephysics destination storage differs");
        }
        require(raw(c,5,196,7).equals("minecraft:stone"),"prephysics control differs");
        getLogger().info("NATIVE_PHYSICS_PRE_DURABLE 10 gravel source, 10 water/air destination, 1 inert control");
        // Same native mechanism as the adapter: schedule neighbour updates.
        for(var col:COLUMNS)level.updateAround(col.x,col.start-1,col.z);
        getServer().getScheduler().scheduleDelayedTask(this,()->{
            try{observe(level,c,0);}catch(Throwable t){getLogger().error("PHYSICS_PROBE_FAILURE",t);}
        },20);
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
        save(c);snapshot(c,"after");
        for(var col:COLUMNS){
            for(int y=LOW;y<LOW+col.count;y++)require(raw(c,col.x,y,col.z).equals("minecraft:gravel"),"landed gravel not persisted");
            for(int y=col.start;y<col.start+col.count;y++)require(raw(c,col.x,y,col.z).equals("minecraft:air"),"vacated gravel not persisted");
        }
        require(raw(c,5,196,7).equals("minecraft:stone"),"stone control changed");
        getLogger().info("NATIVE_PHYSICS_PASS 10/10 gravel conservation, ten lower gravel cells and ten air source cells persisted, inert control unchanged");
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
    String raw(IChunk c,int x,int y,int z)throws Exception{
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
            return section.getBlockState(x,y&15,z,0).getIdentifier();
        }finally{buf.release();}
    }
}
