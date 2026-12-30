package org.powernukkitx.terra;
import java.nio.file.*;
import java.util.*;
import org.powernukkitx.registry.Registries;

/** Actual exact pack biome provider, not a registry count or test-double. No claim of rendered appearance. */
public final class ExactBiomeProviderProbe {
    public static void main(String[] args)throws Exception {
        Path scope=Path.of(args[0]), output=Path.of(args[1]);
        var groups=new TreeMap<String,String>();
        for(String row:Files.readAllLines(scope)){String[] p=row.split("\t");if(p.length!=2||groups.put(p[0],p[1])!=null)throw new IllegalArgumentException(row);}
        if(groups.size()!=60 || groups.values().stream().filter("ordinary"::equals).count()!=30 || groups.values().stream().filter("rare"::equals).count()!=30)throw new IllegalArgumentException("60 named scope entries required");
        Registries.BLOCK.init();Registries.BIOME.init();var plat=PNXPlatform.getInstance();var packs=plat.getConfigRegistry().entries();
        if(packs.size()!=1)throw new IllegalStateException("pack count "+packs.size());var pack=packs.iterator().next();
        System.out.println("ACTUAL PACK REACH "+plat.dependencyReach(pack));var provider=pack.getBiomeProvider();
        var possible=new TreeSet<String>();
        for(var b:provider.getBiomes())possible.add(b.getID());
        var declared=new ArrayList<String>();declared.add("biome\tcategory\tprovider_declares_possible");
        for(var e:groups.entrySet())declared.add(e.getKey()+"\t"+e.getValue()+"\t"+possible.contains(e.getKey()));
        Files.write(output.resolveSibling("provider-declared.tsv"),declared);
        System.out.println("provider declares "+possible.size()+" distinct IDs; target scope declared="+groups.keySet().stream().filter(possible::contains).count()+"/60");
        int[] heights={-48,-32,0,32,64,96,144,192};var summaries=new ArrayList<String>();
        try(var w=Files.newBufferedWriter(output)){
            w.write("seed\tbiome\tcategory\twhole_panel_hits\tby_y_neg48_neg32_0_32_64_96_144_192\tfirst_observed_xyz\n");
            for(int arg=2;arg<args.length;arg++) {
                long seed=Long.parseLong(args[arg]);var hits=new TreeMap<String,int[]>();var first=new HashMap<String,String>();
                // Deterministic stratified coordinates covering 32768x32768, not independent samples
                // of global rarity. Query every point at all eight elevations incl. cave layers.
                var random=new Random(9483501L);
                for(int ix=0;ix<40;ix++)for(int iz=0;iz<40;iz++){
                    int x=-16384+(int)(((ix+random.nextDouble())/40)*32768);
                    int z=-16384+(int)(((iz+random.nextDouble())/40)*32768);
                    for(int i=0;i<heights.length;i++){
                        String id=provider.getBiome(x,heights[i],z,seed).getID();
                        hits.computeIfAbsent(id,k->new int[heights.length])[i]++;
                        first.putIfAbsent(id,x+","+heights[i]+","+z);
                    }
                }
                // Include expected profiles with zero observations and all non-targets actually observed.
                for(var id:groups.keySet())hits.computeIfAbsent(id,k->new int[heights.length]);
                int total=0,seenOrd=0,seenRare=0;
                for(var en:hits.entrySet()){
                    var id=en.getKey();var n=en.getValue();int sum=Arrays.stream(n).sum();total+=sum;
                    if(sum>0&&"ordinary".equals(groups.get(id)))seenOrd++;
                    if(sum>0&&"rare".equals(groups.get(id)))seenRare++;
                    w.write(seed+"\t"+id+"\t"+groups.getOrDefault(id,"outside_target_scope")+"\t"+sum+"\t"+Arrays.toString(n)+"\t"+first.getOrDefault(id,"-")+"\n");
                }
                if(total!=40*40*heights.length)throw new AssertionError("incorrect sample count");
                w.flush();summaries.add(seed+" samples="+total+" targetOrdinary="+seenOrd+"/30 targetRare="+seenRare+"/30");
            }
        }
        summaries.forEach(System.out::println);
    }
}
