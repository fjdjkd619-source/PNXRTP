package org.powernukkitx.terra;

import static org.powernukkitx.terra.EchoSteppedIngressPlanner.*;
import org.powernukkitx.registry.Registries;
import java.nio.file.*;
import java.util.*;
import java.security.*;
import java.nio.charset.StandardCharsets;

/** Detached actual base terrain only. Produces a precise dry excavation proposal,
 * not a placed structure, cave-network proof or playable server acceptance. */
public final class EchoSteppedIngressNativeWitness {
    record Point(int x,int z) {}
    static String digest(String value)throws Exception{
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8)));
    }
    static void require(boolean good,String message){if(!good)throw new AssertionError(message);}
    public static void main(String[] args)throws Exception{
        if(args.length!=4)throw new IllegalArgumentException("sites TSV, result TSV, coordinate plan TSV, guard TSV");
        Registries.BLOCK.init();Registries.BIOME.init();
        var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();
        require(packs.size()==1,"pack");
        var pack=packs.iterator().next();var generator=pack.getGeneratorProvider().newInstance(pack);
        var provider=pack.getBiomeProvider();var air=platform.getWorldHandle().air();
        try(var out=Files.newBufferedWriter(Path.of(args[1]),StandardOpenOption.CREATE_NEW);
            var positions=Files.newBufferedWriter(Path.of(args[2]),StandardOpenOption.CREATE_NEW);
            var guards=Files.newBufferedWriter(Path.of(args[3]),StandardOpenOption.CREATE_NEW)){
            out.write("seed\tx\ty\tz\tquarter\troute\tcarve\tpocket_columns\tvisited\thydrated_chunks\tplan_sha256\tverdict\n");
            positions.write("seed\tx\ty\tz\tquarter\trole\torder\trelX\trelY\trelZ\n");
            guards.write("seed\tx\ty\tz\tquarter\trelX\trelY\trelZ\tmaterial\n");
            for(String line:Files.readAllLines(Path.of(args[0])).stream().skip(1).toList()){
                var t=line.split("\t",-1);
                long seed=Long.parseLong(t[1]);int ox=Integer.parseInt(t[2]),oy=Integer.parseInt(t[3]),oz=Integer.parseInt(t[4]),q=Integer.parseInt(t[6]);
                Map<Point,NativeTidalTerrain.Capture> cache=new HashMap<>();
                java.util.function.Function<Pos,com.dfsek.terra.api.block.state.BlockState> raw=p->{
                    var r=NaturalArchitectureRouteWitness.rotate(p.x(),p.z(),q);
                    int wx=ox+r.x(),wy=oy+p.y(),wz=oz+r.z();
                    if(wy< -64||wy>319)throw new IllegalArgumentException("outside vertical bounds");
                    var k=new Point(wx>>4,wz>>4);
                    var cap=cache.computeIfAbsent(k,n->{var c=new NativeTidalTerrain.Capture(air);
                        generator.generateChunkData(c,new NativeTidalTerrain.World(seed),provider,n.x,n.z);return c;});
                    return cap.getBlock(wx&15,wy,wz&15);
                };
                Terrain terrain=p->{
                    var block=raw.apply(p);
                    if(block.isAir())return Material.AIR;
                    if(NaturalArchitectureRouteWitness.fluid(block))return Material.FLUID;
                    // Dirt was actually encountered by the strict straight trial.
                    if(EchoCaveIngressWitness.rock(block)||block.getBlockType().isSolid()
                        &&NativeTidalTerrain.id(block).equals("minecraft:dirt"))return Material.SOLID_EXCAVATABLE;
                    return Material.OTHER;
                };
                Optional<Plan> result=plan(terrain);
                String prefix=String.join("\t",Long.toString(seed),""+ox,""+oy,""+oz,""+q);
                if(result.isEmpty()){out.write(prefix+"\t0\t0\t0\tNA\t"+cache.size()+"\t-\tNO_BOUNDED_DRY_ROUTE\n");out.flush();continue;}
                Plan p=result.get();require(p.equals(plan(terrain).orElseThrow()),"repeat changed route");
                // Independently check the exact overlay, step clearance and
                // all carved cells against the actual immutable base.
                require(p.route().getFirst().equals(GATE)&&p.naturalWalkable()>=32,"bad endpoint");
                java.util.function.Function<Pos,Material> after=pos->p.excavation().contains(pos)?Material.AIR:terrain.at(pos);
                for(Pos carve:p.excavation()){
                    require(terrain.at(carve)==Material.SOLID_EXCAVATABLE,"excavated foreign state");
                    for(int[] d:new int[][]{{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}})
                        require(terrain.at(carve.plus(d[0],d[1],d[2]))!=Material.FLUID,"wet excavation");
                }
                for(int i=1;i<p.route().size();i++){
                    Pos a=p.route().get(i-1),b=p.route().get(i);
                    require(Math.abs(a.x()-b.x())+Math.abs(a.z()-b.z())==1&&Math.abs(a.y()-b.y())<=1,"bad step");
                    require(after.apply(b.plus(0,-1,0))==Material.SOLID_EXCAVATABLE,"unsupported step");
                    require(after.apply(b)==Material.AIR&&after.apply(b.plus(0,1,0))==Material.AIR,"blocked step");
                    if(a.y()!=b.y()){
                        Pos low=a.y()<b.y()?a:b;
                        if(!low.equals(GATE))require(after.apply(low.plus(0,2,0))==Material.AIR,"blocked stair head");
                    }
                }
                Pos end=p.route().getLast();
                require(terrain.at(end)==Material.AIR&&terrain.at(end.plus(0,1,0))==Material.AIR,"endpoint not natural air");
                var canonical=new StringBuilder();int i=0;
                for(Pos a:p.route()){
                    String row=String.join("\t","route",""+i++,""+a.x(),""+a.y(),""+a.z());
                    canonical.append(row).append('\n');positions.write(prefix+"\t"+row+"\n");
                }
                i=0;for(Pos a:p.excavation()){
                    String row=String.join("\t","carve",""+i++,""+a.x(),""+a.y(),""+a.z());
                    canonical.append(row).append('\n');positions.write(prefix+"\t"+row+"\n");
                }
                positions.flush();
                // Exact native getBlock() names needed by the site-specific
                // diagnostic preflight. Exclude the explicitly authored gate.
                Set<Pos> guarded=new TreeSet<>(Comparator.comparingInt(Pos::z).thenComparingInt(Pos::x).thenComparingInt(Pos::y));
                Set<Pos> clearance=new HashSet<>();
                for(int j=1;j<p.route().size();j++){
                    Pos a=p.route().get(j-1),b=p.route().get(j);
                    guarded.add(b.plus(0,-1,0));clearance.add(b);clearance.add(b.plus(0,1,0));
                    if(a.y()!=b.y()){
                        Pos low=a.y()<b.y()?a:b;
                        if(!low.equals(GATE))clearance.add(low.plus(0,2,0));
                    }
                }
                for(Pos c:clearance){
                    guarded.add(c);
                    for(int[] d:new int[][]{{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}}){
                        Pos b=c.plus(d[0],d[1],d[2]);
                        if(b.z()==-59&&Math.abs(b.x())<=3&&b.y()>=1&&b.y()<=5)continue;
                        // Read-only checks of neighbors near the owned gate are
                        // safe; the later authored shape may replace this base.
                        guarded.add(b);
                    }
                }
                for(Pos g:guarded){
                    String literal=raw.apply(g).getAsString(false);
                    require(literal.matches("minecraft:[a-z0-9_]+"),"unexpected getBlock literal");
                    guards.write(prefix+"\t"+g.x()+"\t"+g.y()+"\t"+g.z()+"\t"+literal+"\n");
                }
                guards.flush();
                out.write(prefix+"\t"+p.route().size()+"\t"+p.excavation().size()+"\t"+p.naturalWalkable()+"\t"+p.visited()+"\t"+cache.size()+"\t"+digest(canonical.toString())+"\tPROPOSAL_ONLY\n");out.flush();
            }
        }
    }
}
