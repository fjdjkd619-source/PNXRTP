package org.powernukkitx.terra.validation;

import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.ChunkSection;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.registry.Registries;
import org.iq80.leveldb.ReadOptions;
import io.netty.buffer.Unpooled;
import java.nio.file.*;
import java.util.*;

/** A controlled native physics diagnostic on an exact stopped generated copy.
 * Does not place any blocks or synthesize the original terrain. Checks actual
 * persisted source/destination data before scheduling the native update. */
public final class GeneratedGravelTransitionProbe extends PluginBase {
    private record Column(int x,int z,int start,int count){}
    private static final Column[] COLUMNS={new Column(17,15,18,1),new Column(18,15,18,2),new Column(19,14,17,2),new Column(19,15,17,3),new Column(20,15,18,2)};
    private Level.ChunkPrewarmView retained;
    @Override public void onDisable(){if(retained!=null){retained.close();retained=null;}}
    static void require(boolean good,String reason){if(!good)throw new AssertionError(reason);}
    @Override public void onEnable(){
        getServer().getScheduler().scheduleDelayedTask(this,()->{
            try{
                require(Boolean.getBoolean("pnxterra.testOnly.traceNativeGravel"),"trace must be enabled");
                require(Files.readString(Path.of(".pnxterra-generated-gravel-copy")).equals("generated-gravel-copy-v1\n"+Path.of("").toRealPath()+"\n"),"separate marked copy only");
                Level level=getServer().getDefaultLevel();
                require(level!=null&&level.getSeed()==20261228L,"exact Study11 seed required");
                level.requestChunkGenerationToState(1,0,ChunkGenerationState.COMPLETE).whenComplete((chunk,error)->getServer().getScheduler().scheduleTask(this,()->{
                    if(error!=null){getLogger().error("GENERATED_GRAVEL_FAILURE",error);return;}
                    try{prepare(level,chunk);}catch(Throwable t){getLogger().error("GENERATED_GRAVEL_FAILURE",t);}
                }));
            }catch(Throwable t){getLogger().error("GENERATED_GRAVEL_FAILURE",t);}
        },1);
    }
    void prepare(Level level,IChunk chunk)throws Exception{
        require(chunk!=null&&chunk==level.getChunkIfLoaded(1,0)&&chunk.isInitiated()&&chunk.getGenerationState()==ChunkGenerationState.COMPLETE,"original target must already be COMPLETE");
        require(chunk.getExtraData().getString("pnxterra:projection-v1").equals("646dd0204933925edff2fe7808f6c889f2e028dc71bac5de9cdd4fd3d125cb5f"),"different original projection receipt");
        for(var col:COLUMNS){
            for(int y=col.start;y<col.start+col.count;y++)check(chunk,col,y,"minecraft:gravel");
            for(int y=14;y<14+col.count;y++)check(chunk,col,y,y<=15?"minecraft:water":"minecraft:air");
        }
        snapshot(chunk,"before");getLogger().info("GENERATED_GRAVEL_PRE_DURABLE 10/10 source gravel and 10/10 native water/air destinations on existing COMPLETE chunk");
        // The native normal update queue deliberately discards work for unused
        // chunks. This is a true storage-resolved chunk retention, not a bypass.
        retained=level.beginChunkPrewarm();require(retained.retainLoadedChunk(1,0)&&level.isChunkInUse(Level.chunkHash(1,0)),"target not retained for native physics");
        for(var col:COLUMNS){
            // Actual detached raw snapshots show two additional unprojected
            // gravel blocks at (20,16..17,15); activate the bottom of that pile.
            int lowest=col.x==20?16:col.start;
            if(col.x==20){check(chunk,col,16,"minecraft:gravel");check(chunk,col,17,"minecraft:gravel");}
            level.updateAround(col.x,lowest-1,col.z);
        }
        getServer().getScheduler().scheduleDelayedTask(this,()->{try{observe(level,chunk,0);}catch(Throwable t){getLogger().error("GENERATED_GRAVEL_FAILURE",t);}},20);
    }
    void observe(Level level,IChunk chunk,int round)throws Exception{
        require(chunk==level.getChunkIfLoaded(1,0),"target unloaded");int vacated=0,landed=0;
        for(var col:COLUMNS){
            for(int y=col.start;y<col.start+col.count;y++)if(chunk.getBlockState(col.x&15,y,col.z&15,0).getIdentifier().equals("minecraft:air"))vacated++;
            for(int y=14;y<14+col.count;y++)if(chunk.getBlockState(col.x&15,y,col.z&15,0).getIdentifier().equals("minecraft:gravel"))landed++;
        }
        if(vacated!=10||landed!=10){
            if(round>=20)throw new AssertionError("actual terrain did not settle to historical pattern: vacated="+vacated+" landed="+landed);
            getServer().getScheduler().scheduleDelayedTask(this,()->{try{observe(level,chunk,round+1);}catch(Throwable t){getLogger().error("GENERATED_GRAVEL_FAILURE",t);}},20);return;
        }
        ((LevelDBProvider)chunk.getProvider()).getStorage().writeChunkDurable(chunk);snapshot(chunk,"after");
        for(var col:COLUMNS){for(int y=col.start;y<col.start+col.count;y++)check(chunk,col,y,"minecraft:air");for(int y=14;y<14+col.count;y++)check(chunk,col,y,"minecraft:gravel");}
        getLogger().info("GENERATED_GRAVEL_TRANSITION_PASS 10/10 native sources vacated and 10/10 native destinations settled/durable; not a persistence waiver");
    }
    void check(IChunk c,Column col,int y,String expected)throws Exception{
        require(c.getBlockState(col.x&15,y,col.z&15,0).getIdentifier().equals(expected),"live pre/post state differs "+col+" y="+y);
        var db=((LevelDBProvider)c.getProvider()).getStorage().getDb();int sy=y>>4;
        var value=db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(c.getX(),c.getZ(),sy),new ReadOptions().verifyChecksums(true));require(value!=null,"missing physical section");
        var buf=Unpooled.wrappedBuffer(value);
        try{
            int version=buf.readUnsignedByte(),layers=buf.readUnsignedByte(),stored=buf.readByte();require(version==9&&stored==sy&&layers>=1&&layers<=2,"invalid raw section");
            var section=new ChunkSection((byte)sy);
            for(int l=0;l<layers;l++)section.blockLayer()[l].readFromStoragePersistent(buf,hash->{BlockState state=Registries.BLOCKSTATE.get(hash);require(state!=null&&!state.getIdentifier().equals("minecraft:unknown"),"unknown state");return state;});
            require(!buf.isReadable(),"trailing raw section data");require(section.getBlockState(col.x&15,y&15,col.z&15,0).getIdentifier().equals(expected),"raw pre/post state differs "+col+" y="+y);
        }finally{buf.release();}
    }
    void snapshot(IChunk c,String name)throws Exception{
        var db=((LevelDBProvider)c.getProvider()).getStorage().getDb();
        for(int sy=0;sy<=1;sy++){
            var data=db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(c.getX(),c.getZ(),sy),new ReadOptions().verifyChecksums(true));require(data!=null,"missing snapshot section");Files.write(Path.of(name+"-subchunk-"+sy+".bin"),data,StandardOpenOption.CREATE_NEW);
        }
    }
}
