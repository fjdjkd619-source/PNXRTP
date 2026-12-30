package org.powernukkitx.terra;
import java.nio.file.*;
import java.util.*;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.structure.feature.Feature;
import com.dfsek.terra.api.registry.key.StringIdentifiable;
import com.dfsek.terra.api.properties.PropertyKey;
import org.powernukkitx.registry.Registries;
/** Actual native Terra pack compilation, registration and biome routes only.
 * No claim of natural placement frequency, actor persistence or client art. */
public final class InitialAuthorOverlayRegistryWitness {
    private static void must(boolean v,String s){if(!v)throw new AssertionError(s);}
    @SuppressWarnings({"rawtypes","unchecked"})
    public static void main(String[] args)throws Exception{
        if(args.length!=3&&args.length!=4&&args.length!=6)throw new IllegalArgumentException("author route TSV, 60 site TSV, fresh report TSV [exact catalog tree or - [count natural]]");
        boolean exactCatalog=args.length>=4&&!args[3].equals("-");
        int expectedCount=args.length==6?Integer.parseInt(args[4]):59,expectedNatural=args.length==6?Integer.parseInt(args[5]):31;
        must(expectedCount>=59&&expectedCount<=151&&expectedNatural>=0&&expectedNatural<=expectedCount,"bounded exact author count");
        var requested=new TreeMap<String,String[]>();
        for(var l:Files.readAllLines(Path.of(args[0]))){var f=l.split("\\t",-1);must(f.length==4&&requested.put(f[1],f)==null,"bad duplicate author alias");}
        must(requested.size()==expectedCount,"exact alias count required");
        if(exactCatalog){
            var catalog=org.powernukkitx.terra.crosschunk.bounds.OrigenBoundsCatalog.allProfiles();
            must(org.powernukkitx.terra.crosschunk.bounds.OrigenBoundsCatalog.PACK_SOURCE.equals("archive-sha256:"+args[3])&&catalog.size()==391+expectedCount,"actual catalog tree/root count differs");
            for(var f:requested.values()){
                var profile=org.powernukkitx.terra.crosschunk.bounds.OrigenBoundsCatalog.requireVerified(f[0]);
                must(profile.maxBlockWrites()>0&&profile.maxBlockWrites()<=2000000&&profile.maxBlockReads()<=2000000&&profile.evidence().contains("exact guarded flagship lexical finite loops"),"unproved author runtime profile "+f[0]);
            }
            System.out.printf("ACTUAL_AUTHOR_BOUNDS_CATALOG profiles=%d aliasesVerified=%d source=%s%n",catalog.size(),expectedCount,args[3]);
        }
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();must(loaded.size()==1,"expected unique actual pack");
        var pack=loaded.iterator().next();must(pack.getStages().size()==13&&platform.dependencyReach(pack)==256,"actual complete stages/full conservative reach");
        var structures=pack.getRegistry(Structure.class);var features=pack.getRegistry(Feature.class);
        var stage=pack.getStages().stream().filter(s->s instanceof StringIdentifiable i&&i.getID().equals("structures")).findFirst().orElseThrow();
        var field=stage.getClass().getDeclaredField("biomeFeaturesKey");field.setAccessible(true);var key=(PropertyKey)field.get(stage);
        var provider=pack.getBiomeProvider();var observed=new TreeMap<String,Set<String>>();var historical=new TreeSet<String>();
        for(var b:provider.getBiomes()){
            var props=b.getContext().get(key);var method=props.getClass().getMethod("getFeatures");
            Map<?,?> stageMap=(Map<?,?>)method.invoke(props);for(var e:stageMap.entrySet())for(var obj:(List<?>)e.getValue()){
                String id=((Feature)obj).getID();if(id.startsWith("FANTASY_"))historical.add(id);
                if(id.startsWith("R16_AUTHOR_")){must(e.getKey()==stage,"author feature in wrong generation stage "+id);observed.computeIfAbsent(id,k->new TreeSet<>()).add(b.getID());}
            }
        }
        int registered=0,natural=0,lab=0;try(var output=Files.newBufferedWriter(Path.of(args[2]),StandardOpenOption.CREATE_NEW)){
            output.write("alias\tfeature\tmode\trequested_biome\tactual_biomes\n");
            for(var e:requested.entrySet()){
                var f=e.getValue();must(structures.getByID(f[0]).isPresent(),"missing actual structure "+f[0]);
                must(features.getByID(f[1]).isPresent(),"missing actual feature "+f[1]);registered++;
                var actual=observed.getOrDefault(f[1],Set.of());
                if(f[2].equals("dry_natural")){must(!f[3].isBlank()&&actual.contains(f[3]),"natural declared biome route missing "+f[1]+" "+actual);natural++;}
                else {must(f[3].isBlank()&&actual.isEmpty(),"lab-only alias accidentally naturally routed "+f[1]);lab++;}
                output.write(String.join("\t",f[0],f[1],f[2],f[3],String.join(",",actual))+"\n");
            }
        }
        var sites=Files.readAllLines(Path.of(args[1]));must(sites.size()==61,"need exact 60 biome witnesses");int ordinary=0,rare=0;
        for(var l:sites.subList(1,sites.size())){var s=l.split("\\t");String actual=provider.getBiome(Integer.parseInt(s[3]),Integer.parseInt(s[4]),Integer.parseInt(s[5]),Long.parseLong(s[2])).getID();must(actual.equals(s[0]),"prior biome witness changed "+s[0]+" -> "+actual);if(s[1].equals("ordinary"))ordinary++;else if(s[1].equals("rare"))rare++;else throw new AssertionError("unknown category");}
        System.out.printf("NATIVE_AUTHOR_COUNTS aliases=%d natural=%d lab=%d historical=%d ordinary=%d rare=%d%n",registered,natural,lab,historical.size(),ordinary,rare);
        must(registered==expectedCount&&natural==expectedNatural&&lab==expectedCount-expectedNatural&&historical.size()==169&&ordinary==30&&rare==30,"native route/biome counts differ");
        System.out.printf("ACTUAL_AUTHOR_OVERLAY_REGISTRY_PASS aliases=%d naturalRoutes=%d labOnly=%d historicalRouted=%d previousBiomeWitnesses=%d+%d reach=%d stages=%d no placement/client%n",registered,natural,lab,historical.size(),ordinary,rare,platform.dependencyReach(pack),pack.getStages().size());
    }
}
