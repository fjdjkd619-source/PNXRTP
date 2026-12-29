package org.powernukkitx.terra;
import com.dfsek.terra.api.noise.NoiseSampler;
import com.dfsek.terra.api.properties.PropertyKey;
import com.dfsek.terra.api.registry.key.StringIdentifiable;
import com.dfsek.terra.api.structure.IdentifiedStructure;
import com.dfsek.terra.api.structure.feature.Feature;
import com.dfsek.terra.api.world.WritableWorld;
import com.dfsek.terra.api.world.chunk.generation.util.Column;
import org.powernukkitx.registry.Registries;
import java.lang.reflect.Proxy;
import java.util.*;
import static org.powernukkitx.terra.NaturalArchitectureRouteWitness.*;
/** Revalidate exact known natural origins against the new min-Y locator. */
public final class HollowAbyssLocatorWitness {
    record Site(long seed,int x,int y,int z){}
    record Range(int min,int max,String biome,Feature feature){}
    @SuppressWarnings({"rawtypes","unchecked"}) public static void main(String[] args)throws Exception{
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var pack=platform.getConfigRegistry().entries().iterator().next();var generator=pack.getGeneratorProvider().newInstance(pack);var provider=pack.getBiomeProvider();var air=platform.getWorldHandle().air();
        var stage=pack.getStages().stream().filter(s->s instanceof StringIdentifiable i&&i.getID().equals("structures")).findFirst().orElseThrow();int resolution=(Integer)field(stage,"resolution");boolean blend=(Boolean)field(stage,"doBlending");double amplitude=(Double)field(stage,"blendAmplitude");NoiseSampler sampler=(NoiseSampler)field(stage,"blendSampler");var key=(PropertyKey)field(stage,"biomeFeaturesKey");
        for(var site:List.of(new Site(20261227,-6923,7,-8948),new Site(20261228,-5471,20,17789))){
            Map<Point,NativeTidalTerrain.Capture> cache=new HashMap<>();WritableWorld world=(WritableWorld)Proxy.newProxyInstance(HollowAbyssLocatorWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)->{if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);return switch(m.getName()){
                case "getSeed"->site.seed;case "getPack"->pack;case "getGenerator"->generator;case "getBiomeProvider"->provider;case "getMinHeight"->-64;case "getMaxHeight"->320;
                case "getBlockState"->{int x=(int)a[0],y=(int)a[1],z=(int)a[2];if(y< -64||y>=320)yield air;var c=cache.computeIfAbsent(new Point(x>>4,z>>4),n->{var cc=new NativeTidalTerrain.Capture(air);generator.generateChunkData(cc,new NativeTidalTerrain.World(site.seed),provider,n.x(),n.z());return cc;});yield c.getBlock(x&15,y,z&15);}
                default->throw new IllegalStateException("unexpected "+m.getName());};});
            int tx=Math.floorDiv(site.x,resolution)*resolution,tz=Math.floorDiv(site.z,resolution)*resolution;int bx=tx+(blend?(int)(sampler.noise(site.seed,tx,tz)*amplitude):0),bz=tz+(blend?(int)(sampler.noise(site.seed+1,tx,tz)*amplitude):0);var ranges=new ArrayList<Range>();
            provider.getColumn(bx,bz,world).forRanges(resolution,(min,max,biome)->{try{var props=biome.getContext().get(key);Map<?,?> stageMap=(Map<?,?>)props.getClass().getMethod("getFeatures").invoke(props);var items=(List<?>)stageMap.get(stage);if(items!=null)for(var item:items){Feature f=(Feature)item;if(f.getID().equals("FANTASY_ECHO_LABYRINTHS"))ranges.add(new Range(min,max,biome.getID(),f));}}catch(ReflectiveOperationException e){throw new IllegalStateException(e);}});
            boolean found=false;for(var range:ranges){if(!range.feature.getDistributor().matches(site.x,site.z,site.seed))throw new AssertionError("distributor");var ys=new ArrayList<Integer>();range.feature.getLocator().getSuitableCoordinates(new Column<>(site.x,site.z,world).clamp(range.min,range.max)).forEach(ys::add);if(!ys.contains(site.y))continue;var s=range.feature.getStructure(world,site.x,site.y,site.z);String root=s instanceof IdentifiedStructure id?id.getID():s instanceof StringIdentifiable id?id.getID():s.getClass().getName();if(!root.equals("fantasy_echo_labyrinth"))throw new AssertionError("root "+root);found=true;System.out.println("ABYSS_REGISTERED_LOCATOR_PASS "+site+" biome="+range.biome+" heights="+ys);}
            if(!found)throw new AssertionError("new locator did not retain "+site);
        }
    }
}
