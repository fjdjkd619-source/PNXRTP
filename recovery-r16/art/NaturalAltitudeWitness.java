package org.powernukkitx.terra;
import org.powernukkitx.registry.Registries;
import java.nio.file.*;
import java.util.*;

/** Separate no-write proposal. One common Y for all four rotations, conservative
 * clearance above immutable detached actual terrain (including water, foliage and
 * overhangs), production locator and bounds deliberately unchanged. */
public final class NaturalAltitudeWitness {
    record Point(int x,int z){}
    static Point rotate(Point p,int quarter){return switch(quarter){case 0->p;case 1->new Point(-p.z,p.x);case 2->new Point(-p.x,-p.z);case 3->new Point(p.z,-p.x);default->throw new AssertionError();};}
    public static void main(String[] args)throws Exception{
        if(args.length!=3)throw new IllegalArgumentException("proof, observed native sites TSV, output");
        var proof=Path.of(args[0]);var sites=Path.of(args[1]);var output=Path.of(args[2]);
        Registries.BLOCK.init();Registries.BIOME.init();
        var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();if(loaded.size()!=1)throw new AssertionError("pack count");
        var pack=loaded.iterator().next();var provider=pack.getBiomeProvider();var gen=pack.getGeneratorProvider().newInstance(pack);var air=platform.getWorldHandle().air();
        Map<String,Map<Point,Integer>> footprints=new HashMap<>();
        Map<String,Integer> maxY=new HashMap<>();
        for(String id:List.of("fantasy_floating_island","fantasy_floating_island_giant")){
            var shape=NaturalPlacementWitness.cells(proof.resolve(id+".tsv.gz"));
            var union=new HashMap<Point,Integer>();int roof=Integer.MIN_VALUE;
            for(var c:shape){if(c.material().equals("minecraft:air"))continue;roof=Math.max(roof,c.y());for(int q=0;q<4;q++)union.merge(rotate(new Point(c.x(),c.z()),q),c.y(),Math::min);}
            footprints.put(id,union);maxY.put(id,roof);
        }
        try(var writer=Files.newBufferedWriter(output,StandardOpenOption.CREATE_NEW)){
            writer.write("root\tseed\tx\tz\toriginal_y\tmin_clear_all_rotations_y\tproposed_y\tcap\trotated_union_columns\tminimum_vertical_distance\tverdict\n");
            for(String line:Files.readAllLines(sites).stream().skip(1).toList()){
                String[] t=line.split("\t");String id=t[0];long seed=Long.parseLong(t[1]);int x=Integer.parseInt(t[2]),y=Integer.parseInt(t[3]),z=Integer.parseInt(t[4]);String biome=t[5];
                var footprint=footprints.get(id);if(footprint==null)continue;
                Map<Point,NativeTidalTerrain.Capture> cache=new HashMap<>();
                int required=Integer.MIN_VALUE;
                for(var entry:footprint.entrySet()){
                    int bx=x+entry.getKey().x,bz=z+entry.getKey().z;Point chunk=new Point(bx>>4,bz>>4);
                    var terrain=cache.computeIfAbsent(chunk,k->{var c=new NativeTidalTerrain.Capture(air);gen.generateChunkData(c,new NativeTidalTerrain.World(seed),provider,k.x,k.z);return c;});
                    int top=-65;for(int yy=319;yy>=-64;yy--){if(!terrain.getBlock(bx&15,yy,bz&15).isAir()){top=yy;break;}}
                    required=Math.max(required,top+1-entry.getValue());
                }
                int cap=Math.min(id.endsWith("giant")?250:245,319-maxY.get(id));
                // Require eight intervening air cells, not merely non-overlap.
                int planned=Math.max(y,Math.addExact(required,8));String verdict;
                if(planned>cap)verdict="REJECT_CAP";
                else if(!provider.getBiome(x,planned,z,seed).getID().equals(biome))verdict="REJECT_BIOME_CHANGE";
                else verdict=planned==y?"KEEP":"PROPOSE_RAISE";
                writer.write(String.join("\t",id,""+seed,""+x,""+z,""+y,""+required,""+planned,""+cap,""+footprint.size(),""+(planned-required+1),verdict)+"\n");writer.flush();
            }
        }
        System.out.println("NATURAL_ALTITUDE_WITNESS complete; no placement or generation policy changed");
    }
}
