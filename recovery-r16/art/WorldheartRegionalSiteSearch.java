package org.powernukkitx.terra;

import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.util.MathUtil;
import org.powernukkitx.registry.Registries;
import java.nio.file.*;
import java.util.*;

/** Read-only bounded hypothetical regional PaddedGrid search. Not an actual
 * registered locator or population frequency; candidate must later be guarded
 * by actual compiled TerraScript and registered feature. Never writes terrain. */
public final class WorldheartRegionalSiteSearch {
    private static final Set<String> REGIONS=Set.of("BADLANDS","GLASSWIND_BADLANDS","WRAITHBONE_STEPPE","FROSTFIRE_CALDERA","OBSIDIAN_CROWN_RANGE","DESERT_TERRACES","ROCKY_DESERT");
    private static final Set<String> GEO=new HashSet<>(Set.of("stone","deepslate","dirt","coarse_dirt","grass_block","dirt_with_roots","moss_block","andesite","diorite","granite","tuff","calcite","clay","sandstone","red_sandstone","terracotta","mud","packed_mud","podzol","mycelium","cobblestone","blackstone","basalt","smooth_basalt","pale_moss_block"));
    static boolean rock(BlockState b){String id=NativeTidalTerrain.id(b);return id.startsWith("minecraft:")&&GEO.contains(id.substring(10));}
    public static void main(String[] args)throws Exception{
        if(args.length!=3&&args.length!=4)throw new IllegalArgumentException("authored proof, dry proof, output TSV [--regional-geology]");
        if(args.length==4){if(!args[3].equals("--regional-geology"))throw new IllegalArgumentException("unknown flag");GEO.addAll(Set.of("smooth_sandstone","white_terracotta","light_gray_terracotta","yellow_concrete","yellow_terracotta","orange_terracotta"));}
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();if(packs.size()!=1)throw new AssertionError("pack");
        var pack=packs.iterator().next();var provider=pack.getBiomeProvider();var gen=pack.getGeneratorProvider().newInstance(pack);var air=platform.getWorldHandle().air();
        var shape=NaturalArchitectureRouteWitness.shape(Path.of(args[0]),"fantasy_basalt_furnace",0,platform,List.of());
        var bottom=new ArrayList<NaturalArchitectureRouteWitness.Pos>();for(String l:Files.readAllLines(Path.of(args[1]).resolve("bottoms.tsv"))){var t=l.split("\t");bottom.add(new NaturalArchitectureRouteWitness.Pos(Integer.parseInt(t[0]),Integer.parseInt(t[1]),Integer.parseInt(t[2])));}
        var mask=new ArrayList<>(shape.cells().keySet());mask.sort(Comparator.comparingInt(NaturalArchitectureRouteWitness.Pos::y).reversed().thenComparingInt(NaturalArchitectureRouteWitness.Pos::x).thenComparingInt(NaturalArchitectureRouteWitness.Pos::z));
        try(var writer=Files.newBufferedWriter(Path.of(args[2]),StandardOpenOption.CREATE_NEW)){
            writer.write("seed\tx\ty\tz\tbiome\tverdict\tsupport\tbase_chunks\tfirst_rejection\n");
            for(long seed:new long[]{20261227,20261228}){
                int examined=0,passed=0,coarse=0;
                for(int ring=0;ring<=20&&examined<48&&passed<2;ring++)for(int gx=-ring;gx<=ring&&examined<48&&passed<2;gx++)for(int gz=-ring;gz<=ring&&examined<48&&passed<2;gz++){
                    if(Math.max(Math.abs(gx),Math.abs(gz))!=ring)continue;
                    Random r=new Random((MathUtil.murmur64(MathUtil.squash(gx,gz))^seed)+55109);
                    int x=gx*2688+r.nextInt(2432),z=gz*2688+r.nextInt(2432);
                    // A finite prefilter only, not a proof of absent regions or sites.
                    if(!REGIONS.contains(provider.getBiome(x,64,z,seed).getID())&&!REGIONS.contains(provider.getBiome(x,100,z,seed).getID()))continue;
                    coarse++;
                    Map<NaturalArchitectureRouteWitness.Point,NativeTidalTerrain.Capture> cache=new HashMap<>();
                    class Base {BlockState at(int bx,int by,int bz){if(by< -64||by>319)return air;var k=new NaturalArchitectureRouteWitness.Point(bx>>4,bz>>4);var cap=cache.computeIfAbsent(k,n->{var c=new NativeTidalTerrain.Capture(air);gen.generateChunkData(c,new NativeTidalTerrain.World(seed),provider,n.x(),n.z());return c;});return cap.getBlock(bx&15,by,bz&15);}}
                    Base b=new Base();int y=319;while(y>=-64&&!NaturalArchitectureRouteWitness.solid(b.at(x,y,z)))y--;y++;
                    String biome=provider.getBiome(x,y,z,seed).getID();if(!REGIONS.contains(biome)||y<72||y>225)continue;
                    examined++;String verdict="PROPOSED_DRY",why="-";int support=0;
                    // Cheap distributed footprint rejection, followed by every exact column.
                    for(int i=0;i<bottom.size();i+=73){var p=bottom.get(i);String rejection=foot(b.at(x+p.x(),y+p.y(),z+p.z()),b::at,x+p.x(),y+p.y(),z+p.z());if(rejection!=null){verdict="REJECT_SAMPLE_FOOT";why=p+":"+rejection;break;}var top=new NaturalArchitectureRouteWitness.Pos(p.x(),5,p.z());if(shape.cells().containsKey(top)&&!b.at(x+p.x(),y+5,z+p.z()).isAir()){verdict="REJECT_SAMPLE_RISE";why=top+":"+NativeTidalTerrain.id(b.at(x+p.x(),y+5,z+p.z()));break;}}
                    if(verdict.equals("PROPOSED_DRY"))for(var p:bottom){int by=y+p.y();BlockState state=b.at(x+p.x(),by,z+p.z());int gap=0;if(state.isAir())for(int off=1;off<=9;off++){state=b.at(x+p.x(),by-off,z+p.z());if(!state.isAir())break;gap++;}if(!rock(state)||gap>8){verdict="REJECT_FOOT";why=p+":"+NativeTidalTerrain.id(state)+":gap="+gap;break;}support+=gap;}
                    if(verdict.equals("PROPOSED_DRY"))for(var p:mask){var state=b.at(x+p.x(),y+p.y(),z+p.z());if(p.y()>=5&&!state.isAir()){verdict="REJECT_UPPER_OVERLAP";why=p+":"+NativeTidalTerrain.id(state);break;}if(p.y()<5&&NaturalArchitectureRouteWitness.fluid(state)){verdict="REJECT_LOWER_FLUID";why=p+":"+NativeTidalTerrain.id(state);break;}}
                    if(verdict.equals("PROPOSED_DRY"))passed++;
                    writer.write(String.join("\t",""+seed,""+x,""+y,""+z,biome,verdict,""+support,""+cache.size(),why)+"\n");writer.flush();
                }
                System.out.printf("WORLDHEART_REGIONAL_SEARCH seed=%d eligiblePrefilter=%d fullCandidates=%d proposed=%d%n",seed,coarse,examined,passed);
            }
        }
    }
    @FunctionalInterface interface Read {BlockState get(int x,int y,int z);}
    private static String foot(BlockState s,Read read,int x,int y,int z){if(!s.isAir())return rock(s)?null:NativeTidalTerrain.id(s)+":depth=0";for(int d=1;d<=9;d++){s=read.get(x,y-d,z);if(!s.isAir())return rock(s)?null:NativeTidalTerrain.id(s)+":depth="+d;}return "air beyond depth9";}
}
