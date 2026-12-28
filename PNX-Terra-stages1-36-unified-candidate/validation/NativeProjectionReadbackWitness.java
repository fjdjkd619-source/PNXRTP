package org.powernukkitx.terra.crosschunk.finalize;

import java.nio.file.*;
import java.util.*;
import org.powernukkitx.block.*;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;

/** Real core-generated raw sections before/after native falling physics; strict hash mismatch controls. */
public final class NativeProjectionReadbackWitness {
    record Col(int x,int z,int start,int count){}
    static final Col[] COLUMNS={new Col(6,8,195,1),new Col(7,8,195,2),new Col(8,7,194,2),new Col(8,8,194,3),new Col(9,8,195,2)};
    static void put(NavigableMap<PlacementProjection.Position,PlacementProjection.Winner> map,int x,int y,int z,BlockState b)throws Exception{
        var pos=new PlacementProjection.Position(x,y,z,0);
        map.put(pos,new PlacementProjection.Winner("fixture",new BlockWrite(x,y,z,0,PnxBlockStateCodec.encode(b))));
    }
    static PnxDurableProjectionReadback.Proof make(boolean after,boolean mutate)throws Exception{
        var map=new TreeMap<PlacementProjection.Position,PlacementProjection.Winner>();
        var gravel=BlockGravel.PROPERTIES.getDefaultState();var water=BlockWater.PROPERTIES.getDefaultState();var air=BlockAir.STATE;
        for(var c:COLUMNS){
            for(int y=c.start;y<c.start+c.count;y++)put(map,c.x,y,c.z,after?air:gravel);
            for(int y=191;y<191+c.count;y++)put(map,c.x,y,c.z,after?gravel:y<=192?water:air);
        }
        put(map,5,196,7,mutate?air:BlockStone.PROPERTIES.getDefaultState());
        return PnxDurableProjectionReadback.capture(new ChunkPos(0,0),-64,319,map);
    }
    static Map<Integer,byte[]> load(Path dir,String phase)throws Exception{
        return Map.of(11,Files.readAllBytes(dir.resolve(phase+"-subchunk-11.bin")),12,Files.readAllBytes(dir.resolve(phase+"-subchunk-12.bin")));
    }
    static void reject(PnxDurableProjectionReadback.Proof proof,Map<Integer,byte[]> data)throws Exception{
        try{PnxDurableProjectionReadback.verify(proof,data::get);throw new AssertionError("incorrect projection accepted");}
        catch(java.io.IOException expected){if(!expected.getMessage().contains("Durable prephysics projected-cell hash mismatch"))throw expected;}
    }
    public static void main(String[] args)throws Exception{
        if(args.length!=1)throw new IllegalArgumentException("native fixture snapshot directory");
        Registries.BLOCK.init();Registries.BIOME.init();
        Path dir=Path.of(args[0]);var before=load(dir,"before");var after=load(dir,"after");
        var old=make(false,false);var moved=make(true,false);
        PnxDurableProjectionReadback.verify(old,before::get);PnxDurableProjectionReadback.verify(moved,after::get);
        reject(old,after);reject(moved,before);reject(make(false,true),before);reject(make(true,true),after);
        System.out.printf("NATIVE_DURABLE_HASH_PASS cells=%d original=%s after=%s cross_phase_and_control_rejects=4%n",old.cells(),old.sha256(),moved.sha256());
    }
}
