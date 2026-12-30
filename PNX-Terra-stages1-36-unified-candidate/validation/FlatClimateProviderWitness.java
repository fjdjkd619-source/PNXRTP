package org.powernukkitx.terra;
import java.nio.file.*;
import java.io.*;
import java.util.*;
import org.powernukkitx.registry.Registries;
/** Genuine final selected biome at world coordinates, never a hard-coded stage or forced single biome. */
public final class FlatClimateProviderWitness {
    static final Set<String> FIVE=Set.of("AZURE_MIST_FEN","FANTASY_WHISPERING_PLAINS","MESQUITE_RIFTS","MOONLIT_CYPRESS_MARSH","WRAITHBONE_STEPPE");
    static final Set<String> NEAR=Set.of("COLD_STEPPE","DRY_FIR_FIELDS","MONSOON_FOREST","DRY_WOODLANDS","XERIC_SHRUBLAND","DRYBRUSH","TEMPERATE_GRASSLAND","BROADLEAF_FOREST","FANTASY_WHISPERING_VALLEYS","ANCIENT_HIGHLANDS","CRYSTAL_HIGHLANDS_MEDITERRANEAN","ARID_PALE_GARDEN","BADLANDS","ROCKY_SEA_CAVES","MUSHROOM_COAST","MUSHROOM_FIELDS");
    static long coord(int x,int z){return ((long)x<<32)|(z&0xffffffffL);}
    public static void main(String[] a)throws Exception{
        String mode=a[0];Path input=Path.of(a[1]), output=Path.of(a[2]);
        if(Files.exists(output))throw new IOException("output must be new");
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var entries=platform.getConfigRegistry().entries();
        if(entries.size()!=1)throw new IllegalStateException("expected one loaded pack");var pack=entries.iterator().next();var provider=pack.getBiomeProvider();var declared=new TreeSet<String>();for(var b:provider.getBiomes())declared.add(b.getID());
        if(pack.getStages().size()!=13||!declared.containsAll(FIVE)||platform.dependencyReach(pack)!=256)throw new IllegalStateException("requires real loaded unshortened pack with expected candidates and stages");
        try(var w=Files.newBufferedWriter(output,StandardOpenOption.CREATE_NEW)){
            w.write("seed\tx\ty\tz\tbiome\n");
            if(mode.equals("discover")){
                int seedLimit=Integer.parseInt(a[3]);if(seedLimit<1||seedLimit>16)throw new IllegalArgumentException("seed limit");
                var seeds=new LinkedHashMap<Long,LinkedHashSet<Long>>();
                for(String row:Files.readAllLines(input)){if(row.startsWith("seed\t"))continue;var p=row.split("\t");long seed=Long.parseLong(p[0]);if(p.length!=5||!NEAR.contains(p[1]))throw new IllegalArgumentException("unexpected source hints");int x=Integer.parseInt(p[2]),z=Integer.parseInt(p[4]);var points=seeds.computeIfAbsent(seed,v->new LinkedHashSet<>());points.add(coord(x,z));
                    for(int r:new int[]{32,96,224,480,768,1280,2048})for(int dx:new int[]{-1,0,1})for(int dz:new int[]{-1,0,1})if(dx!=0||dz!=0)points.add(coord(x+r*dx,z+r*dz));
                }
                var seen=new HashSet<String>();int queries=0,n=0;
                for(var e:seeds.entrySet()){if(n++>=seedLimit)break;long seed=e.getKey();var points=e.getValue();var sample=new Random(9483501L);
                    for(int ix=0;ix<40;ix++)for(int iz=0;iz<40;iz++){int x=-16384+(int)(((ix+sample.nextDouble())/40)*32768),z=-16384+(int)(((iz+sample.nextDouble())/40)*32768);points.add(coord(x,z));}
                    for(long point:points){int x=(int)(point>>32),z=(int)point;String actual=provider.getBiome(x,96,z,seed).getID();queries++;if(seen.add(actual)){w.write(seed+"\t"+x+"\t96\t"+z+"\t"+actual+"\n");w.flush();}}
                    System.out.println("NATURAL_PROVIDER seed="+seed+" totalQueries="+queries+" distinct="+seen.size()+" everSelectedFlatTargets="+FIVE.stream().filter(seen::contains).sorted().toList());
                    // Finish each seed; for observed witness proving only, stopping after all five does not estimate rarity.
                    if(seen.containsAll(FIVE))break;
                }
                System.out.println("NATURAL_DISCOVERY_COMPLETE five="+FIVE.stream().filter(seen::contains).count()+"/5");
            }else if(mode.equals("verify-red")||mode.equals("verify-green")){
                var checked=new HashSet<String>();for(String row:Files.readAllLines(input)){if(row.startsWith("seed\t"))continue;var p=row.split("\t");if(p.length!=5)throw new IllegalArgumentException(row);if(!FIVE.contains(p[4]))continue;
                    long seed=Long.parseLong(p[0]);int x=Integer.parseInt(p[1]),y=Integer.parseInt(p[2]),z=Integer.parseInt(p[3]);String actual=provider.getBiome(x,y,z,seed).getID();
                    if(!checked.add(p[4])||(mode.equals("verify-red")?FIVE.contains(actual):!actual.equals(p[4])))throw new AssertionError("old/new natural controls "+row+" got "+actual);
                    w.write(seed+"\t"+x+"\t"+y+"\t"+z+"\t"+actual+"\n");}
                if(!checked.equals(FIVE))throw new AssertionError("need all five independently witnessed, found "+checked.size());System.out.println("NATURAL_REQUERY_PASS "+mode+" 5/5");
            }else throw new IllegalArgumentException(mode);
        }
    }
}
