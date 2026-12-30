package org.powernukkitx.terra;
import java.nio.file.*;
import java.util.*;
import com.dfsek.terra.api.world.biome.generation.BiomeProvider;
import org.powernukkitx.registry.Registries;
/** Guided whole-provider queries, never force a biome, alter its weight or mock its climate.
 * Emit actual results even on misses. Time/area limits are deliberate. */
public final class NativeProviderRouteSearch {
    record Point(long seed,int x,int y,int z){}
    record Anchor(Point p,String group){}
    static final Set<String> newTypes=Set.of("BADLANDS_RIVER","ARID_PALE_GARDEN_COAST","PALE_GARDEN_COAST","POLAR_PALE_GARDEN_COAST","RED_ARID_PALE_GARDEN_COAST","ORANGE_ARID_PALE_GARDEN_COAST","TIDAL_GROTTO_CLIFFS");
    static final Set<String> river=Set.of("BADLANDS","RED_DESERT_RIVER","BADLANDS_BUTTES");static final Set<String> tidal=Set.of("ROCKY_SEA_CAVES","SHALE_BEACH","PINE_BARRENS");
    static String query(BiomeProvider b,Point p) {return b.getBiome(p.x,p.y,p.z,p.seed).getID();}
    static String row(Point p,String id){return p.seed+"\t"+p.x+"\t"+p.y+"\t"+p.z+"\t"+id;}
    public static void main(String[] args)throws Exception {
        if(args.length!=3)throw new IllegalArgumentException("scan|verify input output");
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();if(packs.size()!=1)throw new AssertionError("pack count");var pack=packs.iterator().next();var provider=pack.getBiomeProvider();
        if(pack.getStages().size()!=13||platform.dependencyReach(pack)!=256)throw new AssertionError("use complete conservative probe");
        var lines=Files.readAllLines(Path.of(args[1]));var out=Path.of(args[2]);var counts=new TreeMap<String,Integer>();try(var w=Files.newBufferedWriter(out,StandardOpenOption.CREATE_NEW)){
            w.write("seed\tx\ty\tz\tbiome\n");
            if(args[0].equals("verify")) {
                if(!lines.get(0).equals("seed\tx\ty\tz\tbiome")||lines.size()>1700)throw new AssertionError("witness shape");
                for(String l:lines.subList(1,lines.size())) {var t=l.split("\t");if(t.length!=5)throw new IllegalArgumentException(l);var p=new Point(Long.parseLong(t[0]),Integer.parseInt(t[1]),Integer.parseInt(t[2]),Integer.parseInt(t[3]));var n=query(provider,p);counts.merge(n,1,Integer::sum);w.write(row(p,n)+"\n");}
                System.out.println("NATIVE PAIRED COORDINATES "+(lines.size()-1)+" "+counts);return;
            }
            if(!args[0].equals("scan")||!lines.get(0).equals("seed\tx\ty\tz\tbiome"))throw new IllegalArgumentException("expected natural anchors");
            var list=new ArrayList<Anchor>();for(String l:lines.subList(1,lines.size())) {var t=l.split("\t");if(t.length!=5)throw new IllegalArgumentException(l);var p=new Point(Long.parseLong(t[0]),Integer.parseInt(t[1]),Integer.parseInt(t[2]),Integer.parseInt(t[3]));String n=query(provider,p);w.write(row(p,n)+"\n");counts.merge(n,1,Integer::sum);list.add(new Anchor(p,t[4]));}w.flush();
            // Work near genuine coast/river/cliff candidates; coordinates stay fixed even if old/new categories differ.
            Set<Point> seen=new HashSet<>();int visits=0;int[][] dirs={{1,0},{-1,0},{0,1},{0,-1},{1,1},{1,-1},{-1,1},{-1,-1},{2,1},{2,-1},{-2,1},{-2,-1},{1,2},{1,-2},{-1,2},{-1,-2}};
            scan: for(var a:list){String group=a.group;boolean rf=river.contains(group),tf=tidal.contains(group),sf=group.contains("PALE_GARDEN");if(!(rf||tf||sf))continue;
                int[] distance=rf?new int[]{8,20,36,64,100,150,240,350,500}:new int[]{32,64,96,128,168,224,288,352,448,528,640,800,1024,1280};
                for(int d:distance)for(int[] xy:dirs){
                    if(rf && counts.getOrDefault("BADLANDS_RIVER",0)>=6)continue;
                    if(tf && counts.getOrDefault("TIDAL_GROTTO_CLIFFS",0)>=2)continue;
                    if(sf && counts.getOrDefault("ARID_PALE_GARDEN_COAST",0)>=6 &&counts.getOrDefault("PALE_GARDEN_COAST",0)>=3&&counts.getOrDefault("POLAR_PALE_GARDEN_COAST",0)>=3)continue;
                    var p=new Point(a.p.seed,a.p.x+d*xy[0],96,a.p.z+d*xy[1]);if(!seen.add(p))continue;String n=query(provider,p);visits++;
                    if(newTypes.contains(n)&&counts.getOrDefault(n,0)<8){w.write(row(p,n)+"\n");w.flush();counts.merge(n,1,Integer::sum);System.out.println("NATURAL ROUTE "+row(p,n)+" visits="+visits);}
                    if(visits>=24000)break scan;
                }
                if(visits>=24000)break scan;
            }
            System.out.println("NATIVE GUIDED SCAN anchors="+list.size()+" neighborhoodQueries="+visits+" limits=bounded/no rarity proof counts="+counts);
        }
    }
}
