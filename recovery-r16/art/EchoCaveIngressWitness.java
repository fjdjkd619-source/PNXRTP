package org.powernukkitx.terra;

import org.powernukkitx.registry.Registries;
import com.dfsek.terra.api.block.state.BlockState;
import java.nio.file.*;
import java.util.*;

/** Separate read-only proposal for a bounded horizontal, dry entrance tunnel.
 * Uses real base blocks, never noise approximations. A short continuous route
 * cannot certify the connected cave network. No production world mutation. */
public final class EchoCaveIngressWitness {
    record Point(int x,int z) {}
    record Site(long seed,int x,int y,int z,int quarter) {}
    private static final Set<String> ROCK=Set.of("minecraft:stone","minecraft:deepslate",
            "minecraft:andesite","minecraft:diorite","minecraft:granite","minecraft:tuff",
            "minecraft:calcite","minecraft:clay","minecraft:sandstone","minecraft:red_sandstone",
            "minecraft:terracotta","minecraft:mud","minecraft:packed_mud","minecraft:dripstone_block",
            // Actual Rootwound cave native blocks; still require solid and exclude fluids,
            // unstable sand/gravel, foliage, ores and all authored/actor materials.
            "minecraft:pale_moss_block","minecraft:moss_block","minecraft:dirt_with_roots");
    static boolean rock(BlockState b){return b.getBlockType().isSolid()&&ROCK.contains(NativeTidalTerrain.id(b));}
    static boolean air(BlockState b){return b.isAir();}
    public static void main(String[] args)throws Exception{
        if(args.length!=2)throw new IllegalArgumentException("native sites TSV, fresh proposal TSV");
        Registries.BLOCK.init();Registries.BIOME.init();
        var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();
        if(packs.size()!=1)throw new AssertionError("exact pack required");
        var pack=packs.iterator().next();var generator=pack.getGeneratorProvider().newInstance(pack);
        var provider=pack.getBiomeProvider();var air=platform.getWorldHandle().air();
        try(var out=Files.newBufferedWriter(Path.of(args[1]),StandardOpenOption.CREATE_NEW)){
            out.write("seed\tx\ty\tz\tquarter\tlength\tcarve_rock\tverdict\tfirst_blocker\n");
            for(String line:Files.readAllLines(Path.of(args[0])).stream().skip(1).toList()){
                var t=line.split("\t",-1);
                var site=new Site(Long.parseLong(t[1]),Integer.parseInt(t[2]),Integer.parseInt(t[3]),Integer.parseInt(t[4]),Integer.parseInt(t[6]));
                Map<Point,NativeTidalTerrain.Capture> cache=new HashMap<>();
                class Terrain{
                    BlockState at(int x,int dy,int z){
                        var p=NaturalArchitectureRouteWitness.rotate(x,z,site.quarter);
                        int wx=site.x+p.x(),wz=site.z+p.z(),wy=site.y+dy;
                        if(wy< -64||wy>319)throw new IllegalArgumentException("outside vertical bounds");
                        var k=new Point(wx>>4,wz>>4);
                        var c=cache.computeIfAbsent(k,n->{var result=new NativeTidalTerrain.Capture(air);
                            generator.generateChunkData(result,new NativeTidalTerrain.World(site.seed),provider,n.x,n.z);return result;});
                        return c.getBlock(wx&15,wy,wz&15);
                    }
                }
                var base=new Terrain();
                int endpoint=-1,carves=0;String verdict="NO_DRY_CAVE_WITHIN_48";String blocker="-";
                // Starting at z=-60 is immediately beyond the owned gate footprint.
                // Keep a 3-wide, 3-high corridor on existing geological footing.
                for(int d=0;d<48;d++){
                    int z=-60-d;boolean traversable=true,open=true;
                    for(int x=-1;x<=1;x++){
                        if(!rock(base.at(x,0,z))){traversable=false;if(blocker.equals("-"))blocker="floor:"+NativeTidalTerrain.id(base.at(x,0,z));}
                        for(int y=1;y<=3;y++){
                            var b=base.at(x,y,z);
                            if(rock(b)){carves++;open=false;}
                            else if(!air(b)){traversable=false;open=false;if(blocker.equals("-"))blocker="interior:"+NativeTidalTerrain.id(b);}
                        }
                    }
                    // Never approach fluid directly at the sides or ceiling.
                    for(int x=-2;x<=2;x++)for(int y=0;y<=4;y++)
                        if(NaturalArchitectureRouteWitness.fluid(base.at(x,y,z))){traversable=false;if(blocker.equals("-"))blocker="boundary:"+NativeTidalTerrain.id(base.at(x,y,z));}
                    if(!traversable){verdict="REJECT_NONROCK_OR_FLUID_AT_"+d;break;}
                    if(open&&d+2<48){
                        boolean naturalPocket=true;
                        for(int zz=z-1;zz>=z-2;zz--)for(int x=-1;x<=1;x++){
                            if(!rock(base.at(x,0,zz)))naturalPocket=false;
                            for(int y=1;y<=3;y++)if(!air(base.at(x,y,zz)))naturalPocket=false;
                        }
                        if(naturalPocket){endpoint=d;verdict="DRY_STRAIGHT_PROPOSAL_NOT_CONNECTED_CAVE";break;}
                    }
                }
                out.write(String.join("\t",Long.toString(site.seed),Integer.toString(site.x),Integer.toString(site.y),
                        Integer.toString(site.z),Integer.toString(site.quarter),Integer.toString(endpoint),
                        Integer.toString(carves),verdict,blocker)+"\n");out.flush();
                System.out.printf("ECHO_INGRESS %s q=%d endpoint=%d %s%n",site.seed,site.quarter,endpoint,verdict);
            }
        }
    }
}
