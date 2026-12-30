package org.powernukkitx.terra;

import java.io.BufferedWriter;
import java.nio.file.*;
import java.util.*;
import org.powernukkitx.registry.Registries;

/** Selected native final provider coordinates, not registration, forced biome output, or physical chunks. */
public final class RareRouteProviderSearch {
    static final Map<String,Set<String>> NEIGHBORS = Map.of(
        "ARCHIPELAGO", Set.of("MUSHROOM_COAST","MUSHROOM_FIELDS","ISLAND_SHALLOWS","SUBTROPICAL_ISLAND_SHALLOWS","TROPICAL_ISLAND_SHALLOWS"),
        "ARID_PALE_GARDEN_COAST", Set.of("ARID_PALE_GARDEN","ORANGE_ARID_PALE_GARDEN","RED_ARID_PALE_GARDEN","ARID_PALE_GARDEN_RIVER"),
        "BADLANDS_RIVER", Set.of("BADLANDS","BADLANDS_BUTTES"),
        "ANCIENT_HIGHLANDS_MEDITERRANEAN", Set.of("DRY_TEMPERATE_MOUNTAINS","DRY_TEMPERATE_WHITE_MOUNTAINS","CRYSTAL_HIGHLANDS_MEDITERRANEAN","FANTASY_CANYONLANDS","DRY_TEMPERATE_MOUNTAINS_RIVER","DRY_TEMPERATE_WHITE_MOUNTAINS_RIVER"),
        "TIDAL_GROTTO_CLIFFS", Set.of("ROCKY_SEA_CAVES","ROCKY_ARCHIPELAGO","SHALE_BEACH","PINE_BARRENS"));
    record Anchor(long seed,String observed,int x,int y,int z){}
    record Point(long seed,int x,int y,int z){}
    public static void main(String[] args) throws Exception {
        if(args.length!=3)throw new IllegalArgumentException("discover|verify panel-or-witness.tsv new-result.tsv");
        Registries.BLOCK.init();Registries.BIOME.init();
        var p=PNXPlatform.getInstance();var entries=p.getConfigRegistry().entries();
        if(entries.size()!=1)throw new IllegalStateException("packCount="+entries.size());
        var pack=entries.iterator().next();var provider=pack.getBiomeProvider();Set<String> declared=new TreeSet<>();
        for(var b:provider.getBiomes())declared.add(b.getID());
        if(!declared.containsAll(NEIGHBORS.keySet())||pack.getStages().size()!=13||p.dependencyReach(pack)!=256)throw new IllegalStateException("unverified natural provider");
        var lines=Files.readAllLines(Path.of(args[1]));var output=Path.of(args[2]);
        try(BufferedWriter w=Files.newBufferedWriter(output,StandardOpenOption.CREATE_NEW)) {
            w.write("seed\tx\ty\tz\tbiome\n");
            if(args[0].equals("verify")) {
                if(!lines.get(0).equals("seed\tx\ty\tz\tbiome"))throw new IllegalArgumentException("wrong header");
                var names=new HashSet<String>();
                for(String r:lines.subList(1,lines.size())) {
                    var s=r.split("\t");if(s.length!=5||!NEIGHBORS.containsKey(s[4])||!names.add(s[4]))throw new IllegalArgumentException("unexpected/duplicate result");
                    String actual=provider.getBiome(Integer.parseInt(s[1]),Integer.parseInt(s[2]),Integer.parseInt(s[3]),Long.parseLong(s[0])).getID();
                    if(!actual.equals(s[4]))throw new AssertionError(r+" != "+actual);w.write(r+"\n");
                }
                System.out.println("R16 NATURAL REQUERY witnessed="+names.size()+" of5 names="+new TreeSet<>(names));return;
            }
            if(!args[0].equals("discover")||!lines.get(0).startsWith("seed\tbiome\tcategory\twhole_panel_hits\t"))throw new IllegalArgumentException("invalid mode/header");
            var seeds=new LinkedHashMap<Long,List<Anchor>>();int verified=0;
            for(String r:lines.subList(1,lines.size())){
                String[] s=r.split("\t");if(s.length!=6||Integer.parseInt(s[3])<=0||NEIGHBORS.values().stream().noneMatch(n->n.contains(s[1])))continue;
                int[] pos=Arrays.stream(s[5].split(",")).mapToInt(Integer::parseInt).toArray();if(pos.length!=3)throw new IllegalArgumentException("bad coordinates");
                long seed=Long.parseLong(s[0]);String b=provider.getBiome(pos[0],pos[1],pos[2],seed).getID();
                if(!b.equals(s[1]))throw new AssertionError("prior provider witness mismatch "+s[1]+" "+b);
                seeds.computeIfAbsent(seed,k->new ArrayList<>()).add(new Anchor(seed,b,pos[0],pos[1],pos[2]));verified++;
            }
            if(seeds.size()!=16||verified<40)throw new IllegalStateException("insufficient fixed input witness set");
            Set<String> seen=new TreeSet<>();Set<Point> visited=new HashSet<>();int n=0;
            int[] radii={12,32,64,100,150,210,280,390,540,750,980,1360,1880,2630,3600};
            int[][] directions={{0,1},{1,0},{0,-1},{-1,0},{1,1},{1,-1},{-1,1},{-1,-1},{2,1},{-2,1},{2,-1},{-2,-1},{1,2},{1,-2},{-1,2},{-1,-2}};
            for(int radius:radii)for(var se:seeds.entrySet())for(Anchor a:se.getValue()) {
                if(NEIGHBORS.entrySet().stream().noneMatch(e->!seen.contains(e.getKey())&&e.getValue().contains(a.observed())))continue;
                for(int[] dir:directions) {
                    int x=Math.addExact(a.x(),radius*dir[0]),z=Math.addExact(a.z(),radius*dir[1]),y=96;var q=new Point(a.seed(),x,y,z);
                    if(!visited.add(q))continue;String b=provider.getBiome(x,y,z,a.seed()).getID();n++;
                    if(NEIGHBORS.containsKey(b)&&seen.add(b)){w.write(a.seed()+"\t"+x+"\t"+y+"\t"+z+"\t"+b+"\n");w.flush();System.out.println("R16 NATURAL FOUND "+b+" after "+n);}
                }
            }
            System.out.println("R16 NATURAL SEARCH existingAnchorsVerified="+verified+" seeds="+seeds.size()+" neighboringCoordinatesQueried="+n+" witnessed="+seen.size()+" of5 names="+seen+"; unsampled presence and physical content unverified");
        }
    }
}
