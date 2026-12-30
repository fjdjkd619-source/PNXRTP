package org.powernukkitx.terra;

import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.bounds.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;
import org.powernukkitx.terra.delegate.PNXBlockEntityState;
import java.lang.reflect.Proxy;
import java.nio.ByteBuffer;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;

/** Recheck each exact separately-witnessed natural origin on the combined pack,
 * with the actual generated conservative bounds guard (not an override).
 * Native detached terrain; not authentic whole scheduler or client acceptance. */
public final class TenFlagshipBoundsWitness {
    record Site(String root,long seed,int x,int y,int z,int writes,int actors){}
    record P(int x,int y,int z){}
    static final List<Site> SITES=List.of(
        new Site("fantasy_ancient_city",20261227, -5162,71,-3616,283763,8),
        new Site("fantasy_sky_burial",20261228,13323,73,12426,97526,8),
        new Site("fantasy_worldheart_suspended_forge",20261227,64823,75,-73666,179685,8),
        new Site("fantasy_dark_citadel",20261228,-37291,76,-18198,463503,10),
        new Site("fantasy_leviathan_cage",20261227,-13386,-15,9838,105092,10),
        new Site("fantasy_canopy_walk",20261227,-31358,68,21682,279737,8),
        new Site("fantasy_ashen_sky_observatory",20261227,42500,76,-1148,254900,9),
        new Site("fantasy_snow_labyrinth",20261227,36525,71,-63173,296631,9),
        new Site("fantasy_dragon_roost",20261227,-55591,65,21051,406610,11),
        new Site("fantasy_glasshouse",20261227,8373,68,-37657,365326,11));
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    @SuppressWarnings({"rawtypes","unchecked"})
    public static void main(String[] args)throws Exception{
        boolean thirteen=args.length==2&&args[1].equals("--thirteen");
        boolean twelve=thirteen||args.length==2&&args[1].equals("--twelve");
        boolean eleven=twelve||args.length==2&&args[1].equals("--eleven");
        must(args.length==1||eleven,"new TSV output [--eleven|--twelve|--thirteen]");
        must(OrigenBoundsCatalog.PACK_SOURCE.equals(thirteen?"archive-sha256:99d4e066b8d0bfe28f3083c506244297da51b809200a9105fedf6523694d495a":twelve?"archive-sha256:a46176e78e7475d4bed50d717c657580b265bdf92539cb29b94cd4405aa02f2e":eleven?"archive-sha256:ba64a28050c0e0758c7ee61e93fba1a33dc85b9853205fd880e0ef53cebcef6e":"archive-sha256:a35ef03043504bc7c9e9383fb4b08074feab5ad1efd0c853d9b4529533362891"),"exact combined profile");
        Registries.BLOCK.init();Registries.BIOME.init();
        var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();must(packs.size()==1,"pack");
        var pack=packs.iterator().next();var generator=pack.getGeneratorProvider().newInstance(pack);var provider=pack.getBiomeProvider();var air=platform.getWorldHandle().air();
        try(var writer=Files.newBufferedWriter(Path.of(args[0]),StandardOpenOption.CREATE_NEW)){
            writer.write("root\tseed\tx\ty\tz\twrites\tactors\treads\twrite_bound\tread_bound\tchunks\tphysical_sha256\n");
            var sites=new ArrayList<>(SITES);if(eleven)sites.add(new Site("fantasy_astral_gate",20261227,-11112,69,-10201,313564,11));if(twelve)sites.add(new Site("fantasy_echo_labyrinth",20261227,-6923,7,-8948,449929,11));if(thirteen)sites.add(new Site("fantasy_prism_engine",0,8972,67,15981,179814,11));
            for(var s:sites){
                var script=pack.getRegistry(Structure.class).getByID(s.root).orElseThrow();
                var profile=OrigenBoundsCatalog.requireProfile(s.root);
                var guard=new PlacementRuntimeGuard(profile,s.x,s.y,s.z,Bounds3i.QuarterTurn.NONE);
                Map<Long,NativeTidalTerrain.Capture> cache=new HashMap<>();
                Map<P,BlockState> writes=new HashMap<>();long[] reads={0};
                WritableWorld world=(WritableWorld)Proxy.newProxyInstance(TenFlagshipBoundsWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)->{
                    if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);
                    return switch(m.getName()){
                        case "getSeed"->s.seed;case "getPack"->pack;case "getGenerator"->generator;case "getBiomeProvider"->provider;
                        case "getMinHeight"->-64;case "getMaxHeight"->320;
                        case "getBlockState"->{
                            int x=(int)a[0],y=(int)a[1],z=(int)a[2];guard.beforeRead(x,y,z,true);reads[0]++;
                            BlockState found=writes.get(new P(x,y,z));if(found!=null)yield found;
                            if(y< -64||y>319)yield air;
                            long key=((long)(x>>4)<<32)|((z>>4)&0xffffffffL);
                            var terrain=cache.computeIfAbsent(key,k->{var cap=new NativeTidalTerrain.Capture(air);generator.generateChunkData(cap,new NativeTidalTerrain.World(s.seed),provider,x>>4,z>>4);return cap;});
                            yield terrain.getBlock(x&15,y,z&15);
                        }
                        case "setBlockState"->{
                            int x=(int)a[0],y=(int)a[1],z=(int)a[2];
                            guard.beforeWrite(x,y,z);guard.beforeImplicitWriteRead(x,y,z,true);
                            must(writes.put(new P(x,y,z),(BlockState)a[3])==null,"duplicate physical write "+s.root);
                            yield null;
                        }
                        default->throw new IllegalStateException("unknown native access "+m.getName());
                    };
                });
                must(script.generate(Vector3Int.of(s.x,s.y,s.z),world,new Random(s.seed),Rotation.NONE),"natural guard refused combined origin "+s.root);
                var result=guard.complete();
                long actorCount=writes.values().stream().filter(x->x instanceof PNXBlockEntityState).count();
                must(writes.size()==s.writes&&actorCount==s.actors&&result.writes()==s.writes,
                    "combined prior native count changed "+s.root+" writes="+writes.size()+" actors="+actorCount);
                var sha=MessageDigest.getInstance("SHA-256");
                for(var entry:writes.entrySet().stream().sorted(Map.Entry.comparingByKey(Comparator.comparingInt(P::x).thenComparingInt(P::y).thenComparingInt(P::z))).toList()){
                    P p=entry.getKey();byte[] state=PnxBlockStateCodec.encode((org.powernukkitx.block.BlockState)entry.getValue().getHandle());
                    sha.update(ByteBuffer.allocate(16).putInt(p.x).putInt(p.y).putInt(p.z).putInt(state.length).array());sha.update(state);
                }
                String row=String.join("\t",s.root,""+s.seed,""+s.x,""+s.y,""+s.z,""+writes.size(),""+actorCount,""+reads[0],""+profile.maxBlockWrites(),""+profile.maxBlockReads(),""+cache.size(),HexFormat.of().formatHex(sha.digest()));
                writer.write(row+"\n");writer.flush();System.out.println("TEN_PANEL_BOUNDS_NATIVE_PASS "+row);
            }
        }
        System.out.println("TEN_PANEL_BOUNDS_COMPLETE "+(thirteen?"thirteen":twelve?"twelve":eleven?"eleven":"ten")+" separately known native sites under exact generated combined catalog");
    }
}
