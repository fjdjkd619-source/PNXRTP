package org.powernukkitx.terra.crosschunk.bounds;
import com.dfsek.terra.api.config.ConfigPack;
import com.dfsek.terra.api.structure.IdentifiedStructure;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.structure.feature.Feature;
import com.dfsek.terra.api.registry.key.StringIdentifiable;
import com.dfsek.terra.api.properties.PropertyKey;
import com.dfsek.terra.api.util.collection.ProbabilityCollection;
import com.dfsek.terra.api.world.biome.Biome;
import com.dfsek.terra.api.noise.NoiseSampler;
import com.dfsek.terra.api.util.MathUtil;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import java.lang.reflect.Field;
import java.util.*;
/** Exact certified P121 immutable pack only. An unknown provider result or
 * arithmetic boundary never silently narrows the source closure. All published
 * placement targets are independently checked against the selected set. */
public final class P121SparseReach {
    private static final Map<String,Integer> LEGACY=Map.ofEntries(
        Map.entry("andesite_wall_boulder",6),
        Map.entry("autumnal_birch_tree_procedural",7),
        Map.entry("azalea_tree_procedural",31),
        Map.entry("bamboo",1),
        Map.entry("baobab_tree_procedural",11),
        Map.entry("bare_fossil_ribcage_procedural",34),
        Map.entry("barren_large_birch_tree_procedural",31),
        Map.entry("beetroot_patch",6),
        Map.entry("birch_tree_procedural",7),
        Map.entry("carrot_patch",6),
        Map.entry("cave_carver",51),
        Map.entry("cherry_blossom_tree_procedural",31),
        Map.entry("coral_tree_procedural",45),
        Map.entry("coral_tube_procedural",45),
        Map.entry("crossing_vines",17),
        Map.entry("dark_oak_tree_procedural",7),
        Map.entry("dead_large_pale_oak_tree_procedural",31),
        Map.entry("dead_medium_swamp_tree_procedural",31),
        Map.entry("dead_tree_procedural",31),
        Map.entry("douglas_fir_procedural_2",7),
        Map.entry("douglas_fir_procedural_3",7),
        Map.entry("douglas_fir_procedural_4",7),
        Map.entry("dragon_blood_procedural",27),
        Map.entry("dripstone_column",11),
        Map.entry("eucalyptus_tree_procedural",31),
        Map.entry("fallen_acacia_tree_procedural",22),
        Map.entry("fallen_aspen_tree_procedural",22),
        Map.entry("fallen_baobab_tree_procedural",22),
        Map.entry("fallen_birch_tree_procedural",22),
        Map.entry("fallen_cherry_tree_procedural",22),
        Map.entry("fallen_dark_oak_tree_procedural",22),
        Map.entry("fallen_large_dark_oak_tree_procedural",22),
        Map.entry("fallen_large_jungle_tree_procedural",22),
        Map.entry("fallen_large_pine_tree_procedural",22),
        Map.entry("fallen_medium_jungle_tree_procedural",22),
        Map.entry("fallen_oak_tree_procedural",22),
        Map.entry("fallen_pale_oak_tree_procedural",22),
        Map.entry("fallen_palm_tree_procedural",22),
        Map.entry("fallen_pine_tree_procedural",22),
        Map.entry("fallen_spruce_tree_procedural",22),
        Map.entry("fallen_swamp_tree_procedural",22),
        Map.entry("firefly_bush",6),
        Map.entry("fossil_ribcage_procedural",34),
        Map.entry("general_sherman_tree_procedural",26),
        Map.entry("giant_clam_procedural",32),
        Map.entry("giant_sequoia_tree_procedural",26),
        Map.entry("hornito",21),
        Map.entry("hydrothermal_vent",14),
        Map.entry("ice_spike",58),
        Map.entry("ice_stalactite",58),
        Map.entry("ice_stalagmite",58),
        Map.entry("large_autumnal_birch_tree_procedural",31),
        Map.entry("large_bee_nest",21),
        Map.entry("large_birch_tree_procedural",31),
        Map.entry("large_ceiling_pointed_dripstone",1),
        Map.entry("large_ceiling_vines",1),
        Map.entry("large_cherry_blossom_tree_procedural",31),
        Map.entry("large_dark_oak_tree_procedural",31),
        Map.entry("large_dry_tree_procedural",31),
        Map.entry("large_flat_acacia_tree_procedural",31),
        Map.entry("large_flat_dry_tree_procedural",31),
        Map.entry("large_jungle_tree_procedural",31),
        Map.entry("large_mixed_mushroom_procedural",41),
        Map.entry("large_oak_tree_procedural",31),
        Map.entry("large_oak_tree_procedural_2",31),
        Map.entry("large_pale_oak_tree_procedural",31),
        Map.entry("large_pine_tree_procedural",47),
        Map.entry("large_swamp_tree_procedural",31),
        Map.entry("large_thin_autumnal_birch_tree_procedural",31),
        Map.entry("large_thin_birch_tree_procedural",31),
        Map.entry("lava_column",1),
        Map.entry("mangrove_tree_procedural",31),
        Map.entry("medium_jungle_tree_procedural",31),
        Map.entry("medium_mixed_mushroom_procedural",41),
        Map.entry("medium_swamp_tree_procedural",31),
        Map.entry("melon_patch",6),
        Map.entry("mesquite_tree_procedural",31),
        Map.entry("mob_room",16),
        Map.entry("oak_tree_procedural",7),
        Map.entry("pale_hanging_moss_caves",1),
        Map.entry("pale_oak_tendril",23),
        Map.entry("palm_tree_procedural",20),
        Map.entry("place_cave_entrance",62),
        Map.entry("place_great_azalea_tree_underground",62),
        Map.entry("place_great_baobab_tree_underground",62),
        Map.entry("place_great_mushroom_underground",62),
        Map.entry("place_lava_tunnel_underground",62),
        Map.entry("place_weeping_willow_tree_underground",62),
        Map.entry("potato_patch",6),
        Map.entry("procedural_cobweb",42),
        Map.entry("pumpkin_patch",6),
        Map.entry("sculk_blob",18),
        Map.entry("sculk_upward_tendril",23),
        Map.entry("sequoia_tree_procedural",26),
        Map.entry("small_azalea_tree_procedural",7),
        Map.entry("small_brown_mushroom_disk",6),
        Map.entry("small_ceiling_pointed_dripstone",1),
        Map.entry("small_floor_pointed_dripstone",1),
        Map.entry("small_sculk_upward_tendril",23),
        Map.entry("spider_nest",33),
        Map.entry("spruce_tree_procedural",7),
        Map.entry("spruce_tree_procedural_2",20),
        Map.entry("stone_column",11),
        Map.entry("stone_spike",58),
        Map.entry("stone_wall_boulder",6),
        Map.entry("submerged_dead_tree_procedural",31),
        Map.entry("sweet_berry_bush_patch",6),
        Map.entry("tall_spruce_tree_procedural",7),
        Map.entry("tall_thin_pine_tree_procedural",31),
        Map.entry("underground_lava_stream",20),
        Map.entry("underground_water_stream",20),
        Map.entry("web_cross_strand",33),
        Map.entry("wheat_patch",6)
    );
    private static String id(Structure s){
        if(s instanceof IdentifiedStructure i)return i.getID();
        if(s instanceof StringIdentifiable i)return i.getID();
        return s.getClass().getName();
    }
    private static int horiz(Bounds3i b){return Math.max(Math.max(Math.abs(b.minX()),Math.abs(b.maxX())),Math.max(Math.abs(b.minZ()),Math.abs(b.maxZ())));}
    private static int radius(String f,Structure s){
        var p=OrigenBoundsCatalog.resolveRuntimeProfile(f,id(s));
        if(!p.evidence().contains("RUNTIME_BOUNDED_FALLBACK"))return horiz(p.writeBounds());
        if(p==OrigenBoundsCatalog.boundedFallbackProfile())throw new IllegalStateException("unknown "+f+"/"+id(s));
        String key=p.structureId().toLowerCase(Locale.ROOT);
        if(key.equals("fantasy_floating_island_giant"))return 108;
        if(key.equals("fantasy_elder_tree"))return 28;
        Integer n=LEGACY.get(key);if(n==null)throw new IllegalStateException("missing exact dynamic cap "+key);return n;
    }
    private static Field field(Class<?> c,String n)throws Exception{var f=c.getDeclaredField(n);if(!f.trySetAccessible())throw new IllegalStateException(n);return f;}
    private record Stage(int id,Object stage,int resolution,boolean blend,NoiseSampler sampler,double amplitude){}
    private record Grid(int width,int cellWidth,int salt){
        List<long[]> origins(long seed,long x0,long z0,long x1,long z1){
            if(x0<Integer.MIN_VALUE||z0<Integer.MIN_VALUE||x1>Integer.MAX_VALUE||z1>Integer.MAX_VALUE)throw new IllegalArgumentException("probe signed boundary");
            int a=Math.floorDiv((int)x0,cellWidth),b=Math.floorDiv((int)x1,cellWidth),c=Math.floorDiv((int)z0,cellWidth),d=Math.floorDiv((int)z1,cellWidth);
            var positions=new ArrayList<long[]>();
            for(long x=a;x<=b;x++)for(long z=c;z<=d;z++){var rng=new Random((MathUtil.murmur64(MathUtil.squash((int)x,(int)z))^seed)+salt);
                long bx=x*cellWidth,bz=z*cellWidth;
                if(bx<Integer.MIN_VALUE||bz<Integer.MIN_VALUE||bx+width-1>Integer.MAX_VALUE||bz+width-1>Integer.MAX_VALUE)
                    throw new ArithmeticException("grid bounds");
                long ox=bx+rng.nextInt(width),oz=bz+rng.nextInt(width);if(ox>=x0&&ox<=x1&&oz>=z0&&oz<=z1)positions.add(new long[]{ox,oz});}
            return positions;
        }
    }
    private record Info(Feature feature,int radius,Grid grid,Map<Stage,Set<Biome>> allowed){}
    private record SampleKey(long seed,int stage,int baseX,int baseZ){}
    private final ConfigPack pack;private final List<Info> info=new ArrayList<>();
    private final Set<Biome> knownBiomes=Collections.newSetFromMap(new IdentityHashMap<>());
    private record TargetKey(long seed,int x,int z){}
    private final LinkedHashMap<TargetKey,Set<ChunkPos>> targetCache=new LinkedHashMap<>(256,.75f,true);
    private final LinkedHashMap<SampleKey,Set<Biome>> sampleCache=new LinkedHashMap<>(256,.75f,true);
    private long samples, hits, comparisons;
    private static final boolean LOCAL=Boolean.getBoolean("pnxterra.sparse.target.local");
    private static final boolean SHADOW=Boolean.getBoolean("pnxterra.sparse.target.shadow");
    private static final ThreadLocal<SparseTargetMemo> RECENT=ThreadLocal.withInitial(SparseTargetMemo::new);
    @SuppressWarnings({"rawtypes","unchecked"})
    private P121SparseReach(ConfigPack pack)throws Exception{
        this.pack=pack;for(var biome:pack.getBiomeProvider().getBiomes())knownBiomes.add(biome);
        if(knownBiomes.size()!=282)throw new IllegalStateException("unknown P121 biome inventory");
        var stages=new ArrayList<Stage>();int sid=0;
        for(var s:pack.getStages()){
            Class<?> c=s.getClass();int r=field(c,"resolution").getInt(s);if(r<=0||16%r!=0)throw new IllegalStateException("resolution");
            stages.add(new Stage(sid++,s,r,field(c,"doBlending").getBoolean(s),(NoiseSampler)field(c,"blendSampler").get(s),field(c,"blendAmplitude").getDouble(s)));
        }
        var allowed=new IdentityHashMap<Feature,Map<Stage,Set<Biome>>>();
        for(var biome:pack.getBiomeProvider().getBiomes())for(var stage:stages){
            var key=(PropertyKey)field(stage.stage.getClass(),"biomeFeaturesKey").get(stage.stage);
            Object props=biome.getContext().get(key);var map=(Map<?,?>)props.getClass().getMethod("getFeatures").invoke(props);
            Object value=map.get(stage.stage);if(value==null)continue;for(Object v:(List<?>)value){
              var f=(Feature)v;allowed.computeIfAbsent(f,k->new HashMap<>()).computeIfAbsent(stage,k->Collections.newSetFromMap(new IdentityHashMap<>())).add(biome);
            }
        }
        int longCount=0,gridCount=0,nonGrid=0,active=0;
        for(var f:pack.getCheckedRegistry(Feature.class).entries()){
            var coll=(ProbabilityCollection<?>)field(f.getClass(),"structures").get(f);int max=0;
            for(var root:coll.getContents())max=Math.max(max,radius(f.getID(),(Structure)root));
            if(max<=32)continue;longCount++;
            var d=f.getDistributor();Grid grid=null;if(d.getClass().getName().equals("com.dfsek.terra.addons.feature.distributor.distributors.PaddedGridDistributor")){
                var c=d.getClass();grid=new Grid(field(c,"width").getInt(d),field(c,"cellWidth").getInt(d),field(c,"salt").getInt(d));gridCount++;
            }else nonGrid++;
            var a=allowed.get(f);if(a!=null){active++;info.add(new Info(f,max,grid,a));}
            if(grid==null)System.out.printf("SPARSE_NONGRID feature=%s max=%d distributor=%s stages=%d%n",f.getID(),max,d.getClass().getName(),a==null?0:a.size());
        }
        if(longCount!=191||gridCount!=187||nonGrid!=4||active!=105)throw new IllegalStateException("sparse exact inventory drift");
        System.out.printf("SPARSE_INVENTORY long=%d grid=%d nongrid=%d active=%d%n",longCount,gridCount,nonGrid,active);
    }
    private Set<Biome> sample(Stage stage,int x,int z,long seed){
        int r=stage.resolution,baseX=Math.floorDiv(x,r)*r,baseZ=Math.floorDiv(z,r)*r;
        var k=new SampleKey(seed,stage.id,baseX,baseZ);var cached=sampleCache.get(k);if(cached!=null){hits++;return cached;}
        samples++;
        int sx=baseX,sz=baseZ;if(stage.blend){sx+=(int)(stage.sampler.noise(seed,baseX,baseZ)*stage.amplitude);sz+=(int)(stage.sampler.noise(seed+1,baseX,baseZ)*stage.amplitude);}
        Set<Biome> result=Collections.newSetFromMap(new IdentityHashMap<>());
        pack.getBiomeProvider().getColumn(sx,sz,seed,-64,319).forRanges(r,(from,to,biome)->{
            if(!knownBiomes.contains(biome))throw new IllegalStateException("unknown provider biome in sparse sample");
            result.add(biome);
        });
        sampleCache.put(k,result);if(sampleCache.size()>32768)sampleCache.remove(sampleCache.firstEntry().getKey());return result;
    }
    private boolean mayAt(Info f,int x,int z,long seed){
        for(var e:f.allowed.entrySet()){comparisons++;for(var biome:sample(e.getKey(),x,z,seed))if(e.getValue().contains(biome))return true;}
        return false;
    }
    private boolean mayInAnchor(Info f,int cx,int cz,long seed){
        // For each relevant stage, probing one coordinate per resolution cell is enough.
        for(var e:f.allowed.entrySet()){int r=e.getKey().resolution;
          for(int x=0;x<16;x+=r)for(int z=0;z<16;z+=r){comparisons++;for(var biome:sample(e.getKey(),(cx<<4)+x,(cz<<4)+z,seed))if(e.getValue().contains(biome))return true;}
        }return false;
    }
    private Set<ChunkPos> compute(long seed,int cx,int cz){
        var result=new TreeSet<ChunkPos>();
        for(int x=cx-2;x<=cx+2;x++)for(int z=cz-2;z<=cz+2;z++)result.add(new ChunkPos(x,z));
        long x=(long)cx*16,z=(long)cz*16;
        for(var f:info){
            if(f.grid!=null){
              for(var pos:f.grid.origins(seed,x-f.radius,z-f.radius,x+15+f.radius,z+15+f.radius)){
                ChunkPos anchor=ChunkPos.fromBlock((int)pos[0],(int)pos[1]);if(!result.contains(anchor)&&mayAt(f,(int)pos[0],(int)pos[1],seed))result.add(anchor);
              }
            }else{int r=(f.radius+15)/16;for(int sx=cx-r;sx<=cx+r;sx++)for(int sz=cz-r;sz<=cz+r;sz++){
              var a=new ChunkPos(sx,sz);if(!result.contains(a)&&mayInAnchor(f,sx,sz,seed))result.add(a);}}
        }
        return result;
    }
    public static P121SparseReach create(ConfigPack pack) {
        try { return new P121SparseReach(pack); }
        catch(Exception e){throw new IllegalStateException("P121 sparse reach proof refused",e);}
    }

    public Set<ChunkPos> target(long seed,int cx,int cz){
        if(!LOCAL)return nativeTarget(seed,cx,cz);
        var local=RECENT.get();local.owner(this);var cached=local.get(seed,cx,cz);
        if(cached!=null){
            if(SHADOW){var oracle=nativeTarget(seed,cx,cz);if(!SparseTargetMemo.sameOrdered(cached,oracle))throw new IllegalStateException("Sparse target local proof mismatch");local.shadowMatches++;}
            long n=++local.hits;if(n==1||(n&65535L)==0)System.out.printf("P121_SPARSE_LOCAL thread=%s hits=%d shadow=%d%n",Thread.currentThread().getName(),n,local.shadowMatches);
            return cached;
        }
        var result=nativeTarget(seed,cx,cz);local.put(seed,cx,cz,result);return result;
    }
    private synchronized Set<ChunkPos> nativeTarget(long seed,int cx,int cz){
        var key=new TargetKey(seed,cx,cz);
        var hit=targetCache.get(key);if(hit!=null)return hit;
        long bx=(long)cx*16,bz=(long)cz*16;
        Set<ChunkPos> result;
        if(bx<Integer.MIN_VALUE+4096L||bz<Integer.MIN_VALUE+4096L||bx>Integer.MAX_VALUE-4096L||bz>Integer.MAX_VALUE-4096L)
            result=Collections.unmodifiableSet(new LinkedHashSet<>(org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler.expectedAnchors(new ChunkPos(cx,cz),128,128)));
        else {
            try { result=Collections.unmodifiableSet(compute(seed,cx,cz)); }
            catch(ArithmeticException boundary){result=Collections.unmodifiableSet(new LinkedHashSet<>(org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler.expectedAnchors(new ChunkPos(cx,cz),128,128)));}
        }
        targetCache.put(key,result);if(targetCache.size()>4096)targetCache.remove(targetCache.firstEntry().getKey());
        return result;
    }

    public void verifyTarget(long seed,ChunkPos anchor,int tx,int tz){
        if(!target(seed,tx,tz).contains(anchor))
            throw new IllegalStateException("Certified sparse source exclusion contradicted by actual placement: anchor="+anchor+" target="+tx+","+tz);
    }
}
