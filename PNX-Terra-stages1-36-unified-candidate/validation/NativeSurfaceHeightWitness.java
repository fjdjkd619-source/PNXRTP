package org.powernukkitx.terra;

import com.dfsek.terra.api.world.info.WorldProperties;
import com.dfsek.terra.api.world.biome.generation.BiomeProvider;
import org.powernukkitx.registry.Registries;
import java.nio.file.*;
import java.util.*;

/** Compare a read-only carved solid-surface sampler against actual detached generateChunkData. */
public final class NativeSurfaceHeightWitness {
    record Site(long seed,int x,int z){}
    public static void main(String[] args)throws Exception {
        if(args.length!=2)throw new IllegalArgumentException("real locator site TSV, NEW output TSV");
        Registries.BLOCK.init();Registries.BIOME.init();
        var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();
        if(loaded.size()!=1)throw new AssertionError("pack count");
        var pack=loaded.iterator().next();var provider=pack.getBiomeProvider();var gen=pack.getGeneratorProvider().newInstance(pack);
        var air=platform.getWorldHandle().air();
        var method=gen.getClass().getMethod("sampleSolidSurfaceHeights", WorldProperties.class, BiomeProvider.class,int.class,int.class);
        Set<Site> sites=new LinkedHashSet<>();
        for(long seed:new long[]{20261227,20261228,0,-1})
            for(int[] p:new int[][]{{0,0},{-1,0},{-629,486},{771,-1011}})sites.add(new Site(seed,p[0],p[1]));
        for(String row:Files.readAllLines(Path.of(args[0])).stream().skip(1).toList()){
            String[] t=row.split("\t");long seed=Long.parseLong(t[1]);int x=Integer.parseInt(t[2])>>4,z=Integer.parseInt(t[4])>>4;
            for(int[] offset:new int[][]{{0,0},{2,2},{-2,-2}})sites.add(new Site(seed,x+offset[0],z+offset[1]));
        }
        int checked=0;long fullNanos=0,queryNanos=0;
        try(var out=Files.newBufferedWriter(Path.of(args[1]),StandardOpenOption.CREATE_NEW)){
            out.write("seed\tchunk_x\tchunk_z\tmatched_columns\tmin_solid_y\tmax_solid_y\tfull_ns\tsurface_ns\n");
            for(var p:sites){
                var world=new NativeTidalTerrain.World(p.seed);
                var actual=new NativeTidalTerrain.Capture(air);
                long f=System.nanoTime();gen.generateChunkData(actual,world,provider,p.x,p.z);long ftime=System.nanoTime()-f;
                long q=System.nanoTime();int[] heights=(int[])method.invoke(gen,world,provider,p.x,p.z);long qtime=System.nanoTime()-q;
                if(heights.length!=256)throw new AssertionError("height array length");
                int min=320,max=-65;
                for(int z=0;z<16;z++)for(int x=0;x<16;x++){
                    int top=-65;for(int y=319;y>=-64;y--)if(actual.getBlock(x,y,z).getBlockType().isSolid()){top=y;break;}
                    if(heights[z*16+x]!=top)throw new AssertionError("solid surface mismatch "+p+" local="+x+","+z+" actual="+top+" sampled="+heights[z*16+x]);
                    min=Math.min(min,top);max=Math.max(max,top);checked++;
                }
                fullNanos+=ftime;queryNanos+=qtime;
                out.write(p.seed+"\t"+p.x+"\t"+p.z+"\t256\t"+min+"\t"+max+"\t"+ftime+"\t"+qtime+"\n");out.flush();
            }
        }
        System.out.printf("NATIVE_SURFACE_HEIGHT_PASS chunks=%d columns=%d full_ms=%d read_ms=%d (diagnostic, not production benchmark)%n",sites.size(),checked,fullNanos/1000000,queryNanos/1000000);
    }
}
