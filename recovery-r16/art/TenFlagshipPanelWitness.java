package org.powernukkitx.terra;

import com.dfsek.terra.api.properties.PropertyKey;
import com.dfsek.terra.api.registry.key.StringIdentifiable;
import com.dfsek.terra.api.structure.IdentifiedStructure;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.structure.feature.Feature;
import com.dfsek.terra.api.world.WritableWorld;
import org.powernukkitx.registry.Registries;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;

import static org.powernukkitx.terra.NaturalArchitectureRouteWitness.field;

/** Loaded native pack registrations/route lists for the separate art panel.
 * Not a full generation or artistic-acceptance claim. */
public final class TenFlagshipPanelWitness {
    static final Map<String,String> ROOTS=Map.ofEntries(
            Map.entry("FANTASY_ANCIENT_CITIES","fantasy_ancient_city"),
            Map.entry("FANTASY_SKY_BURIALS","fantasy_sky_burial"),
            Map.entry("FANTASY_WORLDHEART_SUSPENDED_FORGES","fantasy_worldheart_suspended_forge"),
            Map.entry("FANTASY_OBSIDIAN_CROWN_STEPPE","fantasy_dark_citadel"),
            Map.entry("FANTASY_LEVIATHAN_CAGES","fantasy_leviathan_cage"),
            Map.entry("FANTASY_CANOPY_WALKS","fantasy_canopy_walk"),
            Map.entry("FANTASY_ASHEN_SKY_OBSERVATORIES","fantasy_ashen_sky_observatory"),
            Map.entry("FANTASY_STORMGLASS_NORTHERN_OBSERVATORIES","fantasy_ashen_sky_observatory"),
            Map.entry("FANTASY_SNOW_LABYRINTHS","fantasy_snow_labyrinth"),
            Map.entry("FANTASY_BOREAL_CROWN_STEPPE","fantasy_snow_labyrinth"),
            Map.entry("FANTASY_DRAGON_ROOSTS","fantasy_dragon_roost"),
            Map.entry("FANTASY_GLASSHOUSES","fantasy_glasshouse"));
    static final Set<String> ADDED=Set.of("FANTASY_STORMGLASS_NORTHERN_OBSERVATORIES","FANTASY_BOREAL_CROWN_STEPPE");
    static void require(boolean good,String reason){if(!good)throw new AssertionError(reason);}
    @SuppressWarnings({"rawtypes","unchecked"})
    public static void main(String[] args)throws Exception{
        if(args.length!=2||!Set.of("baseline","panel","eleven","twelve","thirteen").contains(args[0]))throw new IllegalArgumentException("baseline|panel new TSV");
        boolean thirteen=args[0].equals("thirteen"),twelve=thirteen||args[0].equals("twelve"),eleven=twelve||args[0].equals("eleven"),panel=!args[0].equals("baseline");
        Map<String,String> roots=new HashMap<>(ROOTS);if(eleven)roots.put("FANTASY_ASTRAL_GATES","fantasy_astral_gate");if(twelve)roots.put("FANTASY_ECHO_LABYRINTHS","fantasy_echo_labyrinth");if(thirteen)roots.put("FANTASY_PRISM_ENGINES","fantasy_prism_engine");
        Registries.BLOCK.init();Registries.BIOME.init();
        var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();require(loaded.size()==1,"pack count");
        var pack=loaded.iterator().next();var provider=pack.getBiomeProvider();var generator=pack.getGeneratorProvider().newInstance(pack);
        require(platform.dependencyReach(pack)==256,"conservative reach changed");
        var stage=pack.getStages().stream().filter(s->s instanceof StringIdentifiable i&&i.getID().equals("structures")).findFirst().orElseThrow();
        var key=(PropertyKey)field(stage,"biomeFeaturesKey");
        Map<String,Feature> selected=new TreeMap<>();Map<String,List<String>> routes=new TreeMap<>();
        Set<String> union=new TreeSet<>();int biomeCount=0;
        for(var biome:provider.getBiomes()){biomeCount++;
            var props=biome.getContext().get(key);var stageMap=(Map<?,?>)props.getClass().getMethod("getFeatures").invoke(props);
            for(var st:pack.getStages()){
                var items=(List<?>)stageMap.get(st);if(items==null)continue;
                String name=st instanceof StringIdentifiable i?i.getID():st.getClass().getName();
                var list=new ArrayList<String>();
                for(var o:items){
                    Feature f=(Feature)o;String id=f.getID();list.add(id);if(id.startsWith("FANTASY_"))union.add(id);
                    if(st==stage && roots.containsKey(id))selected.put(id,f);
                }
                require(routes.put(biome.getID()+"\t"+name,list)==null,"duplicate route key");
            }
        }
        try(var writer=Files.newBufferedWriter(Path.of(args[1]),StandardOpenOption.CREATE_NEW)){
            for(var entry:routes.entrySet())writer.write(entry.getKey()+"\t"+String.join(",",entry.getValue())+"\n");
        }
        for(var e:roots.entrySet()){
            boolean present=!ADDED.contains(e.getKey())||panel;var f=selected.get(e.getKey());
            require((f!=null)==present,"missing/unexpected feature "+e);
            if(!present)continue;
            var world=(WritableWorld)Proxy.newProxyInstance(TenFlagshipPanelWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)->{
                if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);
                return switch(m.getName()){
                    case "getSeed"->20261228L;case "getPack"->pack;case "getBiomeProvider"->provider;case "getGenerator"->generator;
                    default->throw new IllegalStateException("unexpected root selection access "+m.getName());};
            });
            Structure s=f.getStructure(world,0,64,0);
            String root=s instanceof IdentifiedStructure id?id.getID():s instanceof StringIdentifiable id?id.getID():s.getClass().getName();
            require(root.equals(e.getValue())&&pack.getRegistry(Structure.class).getByID(root).isPresent(),"native root mismatch "+root);
            System.out.printf("PANEL_FEATURE_ROOT %s %s%n",e.getKey(),root);
        }
        require(union.size()==(panel?173:171),"native fantasy route union "+union.size());
        require(biomeCount==282,"registered biome cardinality");
        System.out.printf("TEN_FLAGSHIP_PANEL_LOAD_PASS mode=%s roots=%d native_fantasy_features=%d biomes=%d stages=%d reach=%d%n",
                args[0],selected.size(),union.size(),biomeCount,pack.getStages().size(),platform.dependencyReach(pack));
    }
}
