package org.powernukkitx.terra;

import com.dfsek.terra.api.registry.key.StringIdentifiable;
import com.dfsek.terra.api.properties.PropertyKey;
import com.dfsek.terra.api.structure.feature.Feature;
import org.powernukkitx.registry.Registries;
import java.util.*;

/** Inspect actual loaded stage feature lists, not only YAML. No placement or frequency claim. */
public final class FeatureRouteWitness {
    record Site(String biome,String feature,long seed,int x,int y,int z) {}
    private static final List<Site> SITES=List.of(
        new Site("DENSELY_WOODED_HIGHLANDS","FANTASY_CHARCOAL_KILNS",20261227,12354,64,-16164),
        new Site("CRYSTAL_HIGHLANDS","FANTASY_CLIFFSIDE_LIBRARIES",20261227,-10075,64,7783),
        new Site("FANTASY_WHISPERING_VALLEYS","FANTASY_PILGRIM_HOSPICES",20261228,-15890,64,-12328),
        new Site("OAK_FOREST","FANTASY_ROYAL_ARCHIVES",20261227,-15890,64,-12328));
    @SuppressWarnings({"rawtypes","unchecked"})
    public static void main(String[] args)throws Exception {
        if(args.length!=1||!Set.of("baseline","routed").contains(args[0]))throw new IllegalArgumentException("baseline or routed required");
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();
        if(loaded.size()!=1)throw new AssertionError("expected one pack");var pack=loaded.iterator().next();
        if(pack.getStages().size()!=13||platform.dependencyReach(pack)!=256)throw new AssertionError("pack stages/reach");
        var stage=pack.getStages().stream().filter(s->s instanceof StringIdentifiable i&&i.getID().equals("structures")).findFirst().orElseThrow();
        // Same private key that this exact pinned addon uses in populate(). Fail if its contract changes.
        var field=stage.getClass().getDeclaredField("biomeFeaturesKey");field.setAccessible(true);var key=(PropertyKey)field.get(stage);
        var provider=pack.getBiomeProvider();Set<String> union=new TreeSet<>();Map<String,Set<String>> structureRoutes=new TreeMap<>();
        for(var biome:provider.getBiomes()){
            var props=biome.getContext().get(key);var method=props.getClass().getMethod("getFeatures");
            Map<?,?> stageMap=(Map<?,?>)method.invoke(props);Set<String> roots=new TreeSet<>();
            for(var entry:stageMap.entrySet())for(var value:(List<?>)entry.getValue()){
                String id=((Feature)value).getID();if(id.startsWith("FANTASY_"))union.add(id);
                if(entry.getKey()==stage)roots.add(id);
            }
            structureRoutes.put(biome.getID(),roots);
        }
        boolean routed=args[0].equals("routed");int good=0;
        for(var site:SITES){var actual=provider.getBiome(site.x,site.y,site.z,site.seed).getID();
            if(!actual.equals(site.biome))throw new AssertionError("provider witness "+actual+" != "+site.biome);
            boolean found=structureRoutes.get(site.biome).contains(site.feature);
            if(found!=routed||union.contains(site.feature)!=routed)throw new AssertionError("unexpected route "+site+" present="+found);
            System.out.printf("FEATURE_ROUTE_NATIVE %s %s %d %d %d %d %s%n",site.biome,site.feature,site.seed,site.x,site.y,site.z,found);if(found)good++;
        }
        if(routed && union.size()!=169)throw new AssertionError("native fantasy union "+union.size());
        System.out.printf("FEATURE_ROUTE_NATIVE_COMPLETE mode=%s roots=%d repaired=%d/4%n",args[0],union.size(),good);
    }
}
