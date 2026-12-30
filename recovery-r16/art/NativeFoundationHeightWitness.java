package org.powernukkitx.terra;

import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.world.WritableWorld;
import org.powernukkitx.registry.Registries;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;

/** Height alternatives at actual distributor X/Z. Diagnostic only: a shifted Y
 * is not a valid placement unless a future locator expressly authorizes it.
 * No excavation beyond existing authored cells, no wet support, no deep piles. */
public final class NativeFoundationHeightWitness {
    record Site(String root,long seed,int x,int y,int z,String biome,int columns,int unsupported,int gap){}
    public static void main(String[] args)throws Exception {
        if(args.length!=5)throw new IllegalArgumentException("proof, actual sites, goals, output, support output");
        Map<String,List<NaturalArchitectureRouteWitness.Goal>> goals=new HashMap<>();
        for(String l:Files.readAllLines(Path.of(args[2]))) {
            String[] t=l.split("\t");
            goals.computeIfAbsent(t[0], k->new ArrayList<>()).add(new NaturalArchitectureRouteWitness.Goal(t[1],
                    new NaturalArchitectureRouteWitness.Pos(Integer.parseInt(t[2]),Integer.parseInt(t[3]),Integer.parseInt(t[4]))));
        }
        Registries.BLOCK.init();Registries.BIOME.init();
        var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();
        if(loaded.size()!=1)throw new AssertionError("pack count");
        var pack=loaded.iterator().next();
        if(pack.getStages().size()!=13||platform.dependencyReach(pack)!=256)throw new AssertionError("input pack");
        var provider=pack.getBiomeProvider();var gen=pack.getGeneratorProvider().newInstance(pack);var air=platform.getWorldHandle().air();
        int sites=0,candidateSites=0,originalSites=0,shiftedOnly=0;
        try(var writer=Files.newBufferedWriter(Path.of(args[3]),StandardOpenOption.CREATE_NEW);
            var supports=Files.newBufferedWriter(Path.of(args[4]),StandardOpenOption.CREATE_NEW)) {
            supports.write("root\tseed\tx\ty\tz\tmaterial\n");
            writer.write("root\tseed\tx\toriginal_y\tz\tbiome\tdeltaY\ty\tcolumns\tunsupported\tmaxGap\tfluid_columns\tauthored_collision\tno_floor\tmax_surface_rise\tdry_fill\toccupied_overlap\tauthored_air_overlap\tgoals_pass\tgoals_total\tverdict\n");
            for(String l:Files.readAllLines(Path.of(args[1])).stream().skip(1).toList()){
                String[] t=l.split("\t",-1);if(t.length!=17)throw new AssertionError("site format");if(!t[6].equals("0"))continue;
                Site site=new Site(t[0],Long.parseLong(t[1]),Integer.parseInt(t[2]),Integer.parseInt(t[3]),Integer.parseInt(t[4]),t[5],
                        Integer.parseInt(t[9]),Integer.parseInt(t[10]),Integer.parseInt(t[11]));
                if(site.root.equals("fantasy_frost_throne"))continue; // requires cave-specific policy
                sites++;
                var shape=NaturalArchitectureRouteWitness.shape(Path.of(args[0]),site.root,0,platform,goals.get(site.root));
                Map<NaturalArchitectureRouteWitness.Point,Integer> bottoms=new HashMap<>();
                for(var entry:shape.cells().entrySet()){
                    var p=entry.getKey();
                    if(!entry.getValue().isAir()&&p.y()<=1)bottoms.merge(new NaturalArchitectureRouteWitness.Point(p.x(),p.z()),p.y(),Math::min);
                }
                if(bottoms.size()!=site.columns)throw new AssertionError("foundation column count");
                Map<NaturalArchitectureRouteWitness.Point,NativeTidalTerrain.Capture> cache=new HashMap<>();
                class Base {
                    BlockState at(int x,int y,int z){
                        if(y< -64||y>319)return air;
                        var k=new NaturalArchitectureRouteWitness.Point(x>>4,z>>4);
                        var cap=cache.computeIfAbsent(k,n->{var c=new NativeTidalTerrain.Capture(air);gen.generateChunkData(c,new NativeTidalTerrain.World(site.seed),provider,n.x(),n.z());return c;});
                        return cap.getBlock(x&15,y,z&15);
                    }
                }
                var base=new Base();
                Map<NaturalArchitectureRouteWitness.Point,Integer> surfaces=new HashMap<>();
                for(var point:bottoms.keySet()){
                    int surface=-65;
                    for(int yy=319;yy>=-64;yy--)if(NaturalArchitectureRouteWitness.solid(base.at(site.x+point.x(),yy,site.z+point.z()))){surface=yy;break;}
                    surfaces.put(point,surface);
                }
                WritableWorld world=(WritableWorld)Proxy.newProxyInstance(NativeFoundationHeightWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)->{
                    if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);
                    return switch(m.getName()){
                        case "getSeed"->site.seed;case "getPack"->pack;case "getGenerator"->gen;case "getBiomeProvider"->provider;
                        case "getMinHeight"->-64;case "getMaxHeight"->320;
                        case "getBlockState"->base.at((int)a[0],(int)a[1],(int)a[2]);
                        default->throw new IllegalStateException("unexpected world access "+m.getName());};
                });
                boolean sitePass=false,originalPass=false;
                for(int delta=-8;delta<=8;delta++){
                    int y=site.y+delta;
                    if(y+shape.minY() < -64||y+shape.maxY()>319)continue;
                    int unsupported=0,maxGap=0,wet=0,collision=0,noFloor=0,rise=Integer.MIN_VALUE,fill=0;
                    for(var e:bottoms.entrySet()){
                        var p=e.getKey();int bx=site.x+p.x(),bz=site.z+p.z(),by=y+e.getValue();
                        rise=Math.max(rise,surfaces.get(p)-y);
                        if(NaturalArchitectureRouteWitness.solid(base.at(bx,by,bz))||NaturalArchitectureRouteWitness.solid(base.at(bx,by-1,bz)))continue;
                        unsupported++;int gap=0,yy=by-1;boolean fluid=false,hit=false;
                        while(yy>=-64&&!NaturalArchitectureRouteWitness.solid(base.at(bx,yy,bz))){
                            gap++;fluid|=NaturalArchitectureRouteWitness.fluid(base.at(bx,yy,bz));
                            hit|=shape.cells().containsKey(new NaturalArchitectureRouteWitness.Pos(p.x(),yy-y,p.z()));yy--;
                        }
                        boolean floor=yy>=-64;
                        if(!floor)noFloor++;
                        if(fluid)wet++;if(hit)collision++;
                        maxGap=Math.max(maxGap,gap);
                        if(floor&&!fluid&&!hit&&gap<=8)fill+=gap;
                    }
                    if(delta==0&&(unsupported!=site.unsupported||maxGap!=site.gap))throw new AssertionError("original foundation differs "+site.root);
                    boolean hard=maxGap<=8&&wet==0&&collision==0&&noFloor==0&&rise<=4;
                    int overlap=0,clearance=0;
                    // Inspect geometry on both original and plausible shifted candidates only.
                    if(delta==0||hard)for(var e:shape.cells().entrySet()){
                        var p=e.getKey();if(p.y()>1&&NaturalArchitectureRouteWitness.solid(base.at(site.x+p.x(),y+p.y(),site.z+p.z()))){
                            if(e.getValue().isAir())clearance++;else overlap++;
                        }
                    }
                    int total=shape.goals().size(),passed=-1;
                    if(delta==0||hard){
                        var seen=NaturalArchitectureRouteWitness.route(shape,world,site.x,y,site.z);
                        passed=(int)shape.goals().stream().filter(g->seen.contains(g.pos())).count();
                    }
                    boolean pass=hard&&passed==total;
                    if(pass){sitePass=true;if(delta==0)originalPass=true;}
                    // Export only supports at an unchanged actual locator position with
                    // zero above-foundation terrain collisions. Alternatives remain proposals.
                    if(pass&&delta==0&&overlap==0&&clearance==0){
                        var plan=new TreeMap<NaturalArchitectureRouteWitness.Pos,BlockState>(
                                Comparator.comparingInt(NaturalArchitectureRouteWitness.Pos::x)
                                        .thenComparingInt(NaturalArchitectureRouteWitness.Pos::z)
                                        .thenComparingInt(NaturalArchitectureRouteWitness.Pos::y));
                        var material=platform.getWorldHandle().createBlockState("minecraft:stone_bricks");
                        if(!NaturalArchitectureRouteWitness.solid(material))throw new AssertionError("support state");
                        boolean airOnly=true;
                        for(var e:bottoms.entrySet()){
                            var p=e.getKey();int bx=site.x+p.x(),bz=site.z+p.z(),by=y+e.getValue();
                            if(NaturalArchitectureRouteWitness.solid(base.at(bx,by,bz))||NaturalArchitectureRouteWitness.solid(base.at(bx,by-1,bz)))continue;
                            for(int yy=by-1;yy>=-64&&!NaturalArchitectureRouteWitness.solid(base.at(bx,yy,bz));yy--){
                                if(!base.at(bx,yy,bz).isAir())airOnly=false;
                                var pos=new NaturalArchitectureRouteWitness.Pos(p.x(),yy-y,p.z());
                                if(shape.cells().containsKey(pos)||plan.put(pos,material)!=null)throw new AssertionError("support overlap");
                            }
                        }
                        if(plan.size()!=fill)throw new AssertionError("support count");
                        if(airOnly){
                            var cells=new HashMap<>(shape.cells());cells.putAll(plan);
                            for(var e:bottoms.entrySet()){
                                var p=e.getKey();int by=e.getValue();
                                var under=new NaturalArchitectureRouteWitness.Pos(p.x(),by-1,p.z());
                                if(!NaturalArchitectureRouteWitness.solid(base.at(site.x+p.x(),y+by,site.z+p.z()))
                                        &&!NaturalArchitectureRouteWitness.solid(cells.getOrDefault(under,base.at(site.x+p.x(),y+by-1,site.z+p.z()))))
                                    throw new AssertionError("still unsupported");
                            }
                            var extended=new NaturalArchitectureRouteWitness.Shape(cells,shape.goals(),shape.minX(),shape.maxX(),
                                    Math.min(shape.minY(),plan.keySet().stream().mapToInt(NaturalArchitectureRouteWitness.Pos::y).min().orElse(shape.minY())),
                                    shape.maxY(),shape.minZ(),shape.maxZ());
                            var seen=NaturalArchitectureRouteWitness.route(extended,world,site.x,y,site.z);
                            if(!shape.goals().stream().allMatch(g->seen.contains(g.pos())))throw new AssertionError("support broke route");
                            for(var p:plan.keySet())supports.write(String.join("\t",site.root,Long.toString(site.seed),""+(site.x+p.x()),""+(y+p.y()),""+(site.z+p.z()),"minecraft:stone_bricks")+"\n");
                            supports.flush();
                            System.out.printf("FOUNDATION_SUPPORT_OVERLAY %s %d exactAirOnly=%d supported=%d goals=%d%n",site.root,site.seed,plan.size(),bottoms.size(),total);
                        }else System.out.printf("FOUNDATION_SUPPORT_REFUSED_NONAIR %s %d%n",site.root,site.seed);
                    }
                    String verdict=pass?(delta==0?"ORIGINAL_CANDIDATE":"SHIFTED_PROPOSAL_NOT_LOCATOR_APPROVED"):
                        maxGap>8?"REJECT_GAP":wet>0?"REJECT_FLUID":collision>0?"REJECT_AUTHORED_COLLISION":noFloor>0?"REJECT_NO_FLOOR":rise>4?"REJECT_SLOPE":"REJECT_ROUTE";
                    writer.write(String.join("\t",site.root,Long.toString(site.seed),Integer.toString(site.x),Integer.toString(site.y),
                            Integer.toString(site.z),site.biome,""+delta,""+y,""+bottoms.size(),""+unsupported,""+maxGap,""+wet,""+collision,
                            ""+noFloor,""+rise,""+fill,delta==0||hard?""+overlap:"NA",delta==0||hard?""+clearance:"NA",""+passed,""+total,verdict)+"\n");
                }
                if(sitePass)candidateSites++;if(originalPass)originalSites++;if(sitePass&&!originalPass)shiftedOnly++;
                writer.flush();System.out.printf("FOUNDATION_HEIGHT_SITE %s %d candidate=%s original=%s%n",site.root,site.seed,sitePass,originalPass);
            }
        }
        if(sites==0)throw new AssertionError("empty sample");
        System.out.printf("FOUNDATION_HEIGHT_COMPLETE sites=%d candidates=%d original=%d shiftedOnly=%d; no world writes, no new locator approval%n",sites,candidateSites,originalSites,shiftedOnly);
    }
}
