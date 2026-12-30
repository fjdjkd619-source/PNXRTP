package org.powernukkitx.terra;

import org.powernukkitx.registry.Registries;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;

/** Exact coordinate-by-coordinate final biome IDs and native base block state hashes. */
public final class BiomeTagCacheWitness {
    public static void main(String[] args)throws Exception {
        if(args.length!=1)throw new IllegalArgumentException("output TSV");
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();if(loaded.size()!=1)throw new AssertionError("pack count");
        var pack=loaded.iterator().next();if(pack.getStages().size()!=13||platform.dependencyReach(pack)!=256)throw new AssertionError("unexpected pack");
        var provider=pack.getBiomeProvider();var generator=pack.getGeneratorProvider().newInstance(pack);var air=platform.getWorldHandle().air();
        try(var out=Files.newBufferedWriter(Path.of(args[0]),StandardOpenOption.CREATE_NEW)) {
            out.write("kind\tseed\tcoord_or_count\tsha256\tunique_or_nonair\n");
            // Fixed stratified positions, same order, no aggregate-count-only comparison.
            for(long seed:new long[]{20261227,20261228,0,-1}){
                var random=new Random(9483501L);var md=MessageDigest.getInstance("SHA-256");var names=new TreeSet<String>();int count=0;
                for(int ix=0;ix<40;ix++)for(int iz=0;iz<40;iz++){
                    int x=-16384+(int)(((ix+random.nextDouble())/40)*32768),z=-16384+(int)(((iz+random.nextDouble())/40)*32768);
                    for(int y:new int[]{-48,-32,0,32,64,96,144,192}){
                        String id=provider.getBiome(x,y,z,seed).getID();names.add(id);count++;
                        md.update((x+","+y+","+z+":"+id+"\n").getBytes(StandardCharsets.UTF_8));
                    }
                }
                out.write("provider\t"+seed+"\t"+count+"\t"+HexFormat.of().formatHex(md.digest())+"\t"+names.size()+"\n");out.flush();
                for(int[] p:new int[][]{{0,0},{-1,0},{-629,486},{771,-1011}}){
                    var chunk=new NativeTidalTerrain.Capture(air);generator.generateChunkData(chunk,new NativeTidalTerrain.World(seed),provider,p[0],p[1]);
                    var h=MessageDigest.getInstance("SHA-256");var buf=ByteBuffer.allocate(4);int nonair=0;
                    for(int y=NativeTidalTerrain.LOW;y<=NativeTidalTerrain.MAX;y++)for(int z=0;z<16;z++)for(int x=0;x<16;x++){
                        var state=chunk.getBlock(x,y,z);var raw=(org.powernukkitx.block.BlockState)state.getHandle();h.update(buf.clear().putInt(raw.blockStateHash()).array());if(!state.isAir())nonair++;
                    }
                    out.write("terrain\t"+seed+"\t"+p[0]+","+p[1]+"\t"+HexFormat.of().formatHex(h.digest())+"\t"+nonair+"\n");out.flush();
                }
            }
        }
        System.out.println("BIOME_CACHE_WITNESS_PASS provider_coordinates=51200 terrain_chunks=16");
    }
}
