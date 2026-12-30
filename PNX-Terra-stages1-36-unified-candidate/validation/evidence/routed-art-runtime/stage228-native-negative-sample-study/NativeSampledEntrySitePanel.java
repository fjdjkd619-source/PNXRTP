package org.powernukkitx.terra;

import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import com.dfsek.terra.api.world.chunk.generation.ChunkGenerator;
import com.dfsek.terra.api.world.biome.generation.BiomeProvider;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.bounds.*;
import org.powernukkitx.terra.delegate.PNXBlockEntityState;
import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;

/** A bounded native terrain eligibility panel, NOT a natural distributor or
 * actual world placement. Every candidate uses the native NOISE_3D/carver
 * base, never a flattened/fabricated suitable surface. No world writes. */
public final class NativeSampledEntrySitePanel {
    record Site(long seed,int x,int y,int z) {}
    record Expected(int writes,int actors) {}
    record Sample(int x,int y,int z,Set<String> materials) {
        boolean matches(Terrain t,int ox,int oy,int oz){
            int by=Math.addExact(oy,y);
            if(by<NativeTidalTerrain.LOW||by>NativeTidalTerrain.MAX)return false;
            return materials.contains(NativeTidalTerrain.id(t.at(Math.addExact(ox,x),by,Math.addExact(oz,z))));
        }
    }
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    static final class Terrain {
        final long seed; final ChunkGenerator generator; final BiomeProvider provider; final BlockState air;
        final LinkedHashMap<Long,NativeTidalTerrain.Capture> cache=new LinkedHashMap<>(128,0.75f,true);
        int generated;
        Terrain(long seed,ChunkGenerator g,BiomeProvider p,BlockState air){this.seed=seed;generator=g;provider=p;this.air=air;}
        BlockState at(int x,int y,int z){
            if(y<NativeTidalTerrain.LOW||y>NativeTidalTerrain.MAX)throw new AssertionError("outside native dimension "+y);
            int cx=x>>4,cz=z>>4;long k=((long)cx<<32)^(cz&0xffffffffL);var c=cache.get(k);
            if(c==null){c=new NativeTidalTerrain.Capture(air);generator.generateChunkData(c,new NativeTidalTerrain.World(seed),provider,cx,cz);generated++;cache.put(k,c);if(cache.size()>128)cache.remove(cache.keySet().iterator().next());}
            return c.getBlock(x&15,y,z&15);
        }
        int surface(int x,int z){for(int y=NativeTidalTerrain.MAX;y>=NativeTidalTerrain.LOW;y--){var b=at(x,y,z);if(b.isAir())continue;return b.getBlockType().isSolid()&&!b.getBlockType().isWater()?y+1:Integer.MIN_VALUE;}return Integer.MIN_VALUE;}
    }
    public static void main(String[] args)throws Exception {
        must(args.length==7,"routes, 60 known provider sites, geometry TSV, exact catalog tree, fresh results TSV, exact first route-goal TSV, exact negative-only sampled predicates TSV");
        must(OrigenBoundsCatalog.PACK_SOURCE.equals("archive-sha256:"+args[3]),"wrong catalog");
        var sites=new HashMap<String,Site>();var siteRows=Files.readAllLines(Path.of(args[1]));for(var row:siteRows.subList(1,siteRows.size())){var f=row.split("\\t");must(sites.put(f[0],new Site(Long.parseLong(f[2]),Integer.parseInt(f[3]),Integer.parseInt(f[4]),Integer.parseInt(f[5])))==null,"duplicate biome");}
        var expected=new HashMap<String,Expected>();var geometryRows=Files.readAllLines(Path.of(args[2]));for(var row:geometryRows.subList(1,geometryRows.size())){var f=row.split("\\t");must(expected.put(f[0],new Expected(Integer.parseInt(f[4]),Integer.parseInt(f[5])))==null,"duplicate geometry");}
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();must(packs.size()==1,"one pack");var pack=packs.iterator().next();must(platform.dependencyReach(pack)==256&&pack.getStages().size()==13,"full pack");var generator=pack.getGeneratorProvider().newInstance(pack);var provider=pack.getBiomeProvider();var air=platform.getWorldHandle().air();
        var routeRows=Files.readAllLines(Path.of(args[0]));var sought=new TreeSet<String>();for(var row:routeRows){var f=row.split("\\t",-1);if(f[2].equals("dry_natural"))sought.add(f[3]);}
        sites.entrySet().removeIf(e->{var s=e.getValue();return !provider.getBiome(s.x(),s.y(),s.z(),s.seed()).getID().equals(e.getKey());});
        var missing=new TreeSet<>(sought);missing.removeAll(sites.keySet());int providerQueries=0;
        scan:for(long seed:new long[]{20261227L,20261228L,0L,1L,-1L,20261229L,-15371L,Long.MIN_VALUE}){
            var rng=new Random(9483501L);for(int ix=0;ix<40;ix++)for(int iz=0;iz<40;iz++){
                int x=-16384+(int)(((ix+rng.nextDouble())/40)*32768),z=-16384+(int)(((iz+rng.nextDouble())/40)*32768);
                for(int y:new int[]{64,96,128,192}){if(missing.isEmpty())break scan;String id=provider.getBiome(x,y,z,seed).getID();providerQueries++;if(missing.remove(id))sites.put(id,new Site(seed,x,y,z));}
            }
        }
        System.out.printf("NATIVE_AUTHOR_PROVIDER_PANEL desired=%d missing=%s additionalQueries=%d%n",sought.size(),missing,providerQueries);
        // Save exact native-observed input witnesses so repeated art revisions
        // can revalidate them rather than redo a broad provider scan. No claim
        // about natural placement from the column biome ID alone.
        Path result=Path.of(args[4]);
        try(var witnesses=Files.newBufferedWriter(result.resolveSibling(result.getFileName()+".provider-sites.tsv"),StandardOpenOption.CREATE_NEW)){
            witnesses.write("biome\tcategory\tseed\tx\ty\tz\n");
            for(var id:sought){var site=sites.get(id);if(site!=null){
                must(provider.getBiome(site.x(),site.y(),site.z(),site.seed()).getID().equals(id),"provider witness drift");
                witnesses.write(String.join("\t",id,"route-witness",""+site.seed(),""+site.x(),""+site.y(),""+site.z())+"\n");
            }}
        }
        var entries=new HashMap<String,int[]>();
        for(var row:Files.readAllLines(Path.of(args[5]))){
            var v=row.split("\\t");must(v.length==4,"entry goal shape");
            must(entries.put(v[0],new int[]{Integer.parseInt(v[1]),Integer.parseInt(v[2]),Integer.parseInt(v[3])})==null,"duplicate route goal");
        }
        var samples=new HashMap<String,List<Sample>>();
        var sourceHashes=new HashMap<String,String>();
        var sampleRows=Files.readAllLines(Path.of(args[6]));
        must(sampleRows.getFirst().equals("root\tsha256\tkind\tdx\tdy\tdz\tallowed"),"sample header");
        for(var row:sampleRows.subList(1,sampleRows.size())){
            var f=row.split("\\t",-1);
            must(f.length==7&&f[1].matches("[0-9a-f]{64}")&&(f[2].equals("allowed-set")||f[2].equals("clearance")),"sample predicate");
            var old=sourceHashes.putIfAbsent(f[0],f[1]);must(old==null||old.equals(f[1]),"source pin drift");
            var xyz=new int[]{Integer.parseInt(f[3]),Integer.parseInt(f[4]),Integer.parseInt(f[5])};
            for(var p:xyz)must(p>=-256&&p<=256,"sample extent");
            var allowed=Set.of(f[6].split(","));
            must(f[2].equals("clearance")?allowed.equals(Set.of("minecraft:air")):!allowed.isEmpty()&&allowed.stream().allMatch(id->id.matches("minecraft:[a-z0-9_]+")),"guard material family");
            var list=samples.computeIfAbsent(f[0],k->new ArrayList<>());
            list.add(new Sample(xyz[0],xyz[1],xyz[2],allowed));must(list.size()<=48,"sample bound");
        }
        must(samples.size()==58,"exact dry-root sample count");
        // Fixed finite search: 25 horizontally distinct sites, close rings first.
        List<int[]> offsets=new ArrayList<>();offsets.add(new int[]{0,0});
        for(int ring=1;ring<=2;ring++)for(int dx=-ring;dx<=ring;dx++)for(int dz=-ring;dz<=ring;dz++)
            if(Math.max(Math.abs(dx),Math.abs(dz))==ring)offsets.add(new int[]{32*dx,32*dz});
        must(offsets.size()==25,"bounded horizontal search");
        int entryEligible=0,sampleReads=0,sampleRefused=0,fullAttempts=0,otherDeltaSkipped=0;
        int roots=0,passed=0,eligible=0,attempted=0,generated=0;
        try(var out=Files.newBufferedWriter(Path.of(args[4]),StandardOpenOption.CREATE_NEW)){
            out.write("root\tbiome\tseed\tx\ty\tz\toriginSurface\tverticalOffset\tfirstRouteGoalSurface\tfirstRouteGoalGap\tactualSurfaceBiome\tresult\treads\twrites\tactors\tlastBaseMaterial\tlastReadDX\tlastReadDY\tlastReadDZ\n");
            for(var row:routeRows){var f=row.split("\\t",-1);if(!f[2].equals("dry_natural"))continue;roots++;must(f.length==6,"exact configured surface range required");var root=f[0];var biome=f[3];int min=Integer.parseInt(f[4]),max=Integer.parseInt(f[5]);var ref=sites.get(biome);var entry=Objects.requireNonNull(entries.get(root),"entry goal "+root);
                if(ref==null){out.write(root+"\t"+biome+"\t-\t-\t-\t-\t-\t-\t-\t-\t-\tprovider-not-observed\t0\t0\t0\t-\t-\t-\t-\n");out.flush();continue;}var exp=Objects.requireNonNull(expected.get(root),root);var profile=OrigenBoundsCatalog.requireVerified(root);var script=pack.getRegistry(Structure.class).getByID(root).orElseThrow();var terrain=new Terrain(ref.seed(),generator,provider,air);boolean success=false;var rootSamples=Objects.requireNonNull(samples.get(root),root);
                // Every candidate remains a synthetic exact guard witness, not natural distribution.
                // First declared route goal is only an entry-height proxy; this does not prove access.
                search:for(int[] off:offsets){
                    int x=ref.x()+off[0],z=ref.z()+off[1],surface=terrain.surface(x,z);
                    int entrySurface=surface==Integer.MIN_VALUE?Integer.MIN_VALUE:terrain.surface(x+entry[0],z+entry[2]);
                    boolean fullAttemptedHere=false;
                    for(int delta:new int[]{0,-2,2}){
                    int y=surface==Integer.MIN_VALUE?Integer.MIN_VALUE:surface+delta;attempted++;
                    int gap=entrySurface==Integer.MIN_VALUE||y==Integer.MIN_VALUE?Integer.MIN_VALUE:y+entry[1]-entrySurface;
                    String actual=y==Integer.MIN_VALUE?"wet-or-empty":provider.getBiome(x,y,z,ref.seed()).getID();String verdict;int[] count={0,0,0};String[] last={"-","-","-","-"};
                    if(y==Integer.MIN_VALUE||!actual.equals(biome)||y<min||y>max){verdict="not-surface-candidate";}
                    else if(gap==Integer.MIN_VALUE||gap<-1||gap>2){eligible++;verdict="entry-goal-height-proxy-refused";}
                    else if(fullAttemptedHere){eligible++;entryEligible++;otherDeltaSkipped++;verdict="bounded-one-full-guard-skipped";}
                    else {eligible++;entryEligible++;
                        boolean samplePass=true;
                        for(var sample:rootSamples){sampleReads++;if(!sample.matches(terrain,x,y,z)){samplePass=false;break;}}
                        if(!samplePass){sampleRefused++;verdict="mandatory-sample-refused";}
                        else {fullAttemptedHere=true;fullAttempts++;var guard=new PlacementRuntimeGuard(profile,x,y,z,Bounds3i.QuarterTurn.NONE);var world=(WritableWorld)Proxy.newProxyInstance(NativeSampledEntrySitePanel.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(o,m,a)->{
                        if(m.isDefault())return InvocationHandler.invokeDefault(o,m,a);
                        return switch(m.getName()){
                            case "getSeed"->ref.seed();case "getPack"->pack;case "getBiomeProvider"->provider;
                            case "getBlockState"->{int bx=(int)a[0],by=(int)a[1],bz=(int)a[2];guard.beforeRead(bx,by,bz,true);count[0]++;var b=terrain.at(bx,by,bz);last[0]=NativeTidalTerrain.id(b);last[1]=""+(bx-x);last[2]=""+(by-y);last[3]=""+(bz-z);yield b;}
                            case "setBlockState"->{int bx=(int)a[0],by=(int)a[1],bz=(int)a[2];guard.beforeWrite(bx,by,bz);guard.beforeImplicitWriteRead(bx,by,bz,true);must(!(boolean)a[4],"unexpected physics");count[1]++;if(a[3] instanceof PNXBlockEntityState){guard.beforeBlockEntityIntent(bx,by,bz);count[2]++;}yield null;}
                            default->throw new AssertionError("unexpected "+m.getName());};});
                        boolean ok=script.generate(Vector3Int.of(x,y,z),world,new Random(ref.seed()),Rotation.NONE);
                        if(ok){guard.complete();must(count[1]==exp.writes()&&count[2]==exp.actors(),root+" geometry drift");verdict="guard-accepted-exact-synthetic-sink";success=true;}else{must(count[1]==0&&count[2]==0,root+" partial write on unsuitable site");verdict="guard-refused-no-writes";}
                        }
                    }
                    out.write(String.join("\t",root,biome,""+ref.seed(),""+x,""+y,""+z,""+surface,""+delta,""+entrySurface,""+gap,actual,verdict,""+count[0],""+count[1],""+count[2],last[0],last[1],last[2],last[3])+"\n");out.flush();
                    if(success)break search;
                    }
                }
                generated+=terrain.generated;if(success)passed++;System.out.printf("NATIVE_NATURAL_PANEL root=%s biome=%s accepted=%s baseChunks=%d%n",root,biome,success,terrain.generated);
            }
        }
        must(roots>0,"no dry candidates");System.out.printf("NATIVE_SAMPLED_ENTRY_SITE_PANEL_COMPLETE roots=%d accepted=%d eligible=%d entryEligible=%d attempted=%d baseChunks=%d sampleReads=%d sampleRefused=%d fullAttempts=%d otherDeltaSkipped=%d no distributor/world/client%n",roots,passed,eligible,entryEligible,attempted,generated,sampleReads,sampleRefused,fullAttempts,otherDeltaSkipped);
    }
}
