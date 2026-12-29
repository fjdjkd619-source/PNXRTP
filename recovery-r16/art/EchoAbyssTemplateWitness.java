package org.powernukkitx.terra;

import org.powernukkitx.registry.Registries;
import com.dfsek.terra.api.block.state.BlockState;
import java.nio.file.*;
import java.util.*;
import static org.powernukkitx.terra.NaturalArchitectureRouteWitness.*;

/** Read actual native cave approach templates and finite connected natural
 * pocket witnesses. Relative positions only can be reused by an exact
 * material/geometry preflight; actual site coordinates are diagnostic. */
public final class EchoAbyssTemplateWitness {
    record Site(long seed,int x,int y,int z,int quarter){}
    record Edge(Pos node,Pos parent){}
    static final int[][] H={{0,-1},{-1,0},{1,0},{0,1}};
    static final int[][] N={{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}};
    static Pos add(Pos p,int x,int y,int z){return new Pos(p.x()+x,p.y()+y,p.z()+z);}
    static boolean inside(Pos p){return p.x()>=-16&&p.x()<=16&&p.y()>=-15&&p.y()<=17&&p.z()>=-107&&p.z()<=-60;}
    static boolean rock(BlockState b){return EchoCaveIngressWitness.rock(b)||b.getBlockType().isSolid()&&NativeTidalTerrain.id(b).equals("minecraft:dirt");}
    static boolean natural(java.util.function.Function<Pos,BlockState> base,Pos p){
        if(!inside(p)||!rock(base.apply(add(p,0,-1,0)))||!base.apply(p).isAir()||!base.apply(add(p,0,1,0)).isAir())return false;
        for(var d:N)for(int y=0;y<=1;y++)if(fluid(base.apply(add(p,d[0],d[1]+y,d[2]))))return false;
        return true;
    }
    static List<Edge> pocket(java.util.function.Function<Pos,BlockState> base,Pos first,Set<Pos> routeClear){
        if(!natural(base,first)||routeClear.contains(add(first,0,-1,0)))return List.of();
        var todo=new ArrayDeque<Edge>();var seen=new HashSet<Pos>();var cols=new HashSet<Long>();var out=new ArrayList<Edge>();
        todo.add(new Edge(first,first));seen.add(first);
        while(!todo.isEmpty()&&cols.size()<32&&seen.size()<=2048){
            var e=todo.remove();Pos p=e.node();out.add(e);cols.add(((long)p.x()<<32)^(p.z()&0xffffffffL));
            for(var d:H)for(int dy:new int[]{0,-1,1}){
                Pos q=add(p,d[0],dy,d[1]);if(seen.contains(q)||!natural(base,q)||routeClear.contains(add(q,0,-1,0)))continue;
                Pos low=p.y()<q.y()?p:q;
                if(dy!=0&&!base.apply(add(low,0,2,0)).isAir())continue;
                seen.add(q);todo.add(new Edge(q,p));
            }
        }
        if(cols.size()<32)return List.of();
        return List.copyOf(out);
    }
    public static void main(String[] args)throws Exception{
        if(args.length!=4)throw new IllegalArgumentException("authored proof, natural sites TSV, actual stepped plan TSV, output pocket TSV");
        Registries.BLOCK.init();Registries.BIOME.init();
        var platform=PNXPlatform.getInstance();var pack=platform.getConfigRegistry().entries().iterator().next();
        var generator=pack.getGeneratorProvider().newInstance(pack);var provider=pack.getBiomeProvider();var air=platform.getWorldHandle().air();
        var routes=new LinkedHashMap<Site,List<Pos>>();
        for(var row:Files.readAllLines(Path.of(args[2])).stream().skip(1).toList()){
            var t=row.split("\t");if(!t[5].equals("route"))continue;
            var site=new Site(Long.parseLong(t[0]),Integer.parseInt(t[1]),Integer.parseInt(t[2]),Integer.parseInt(t[3]),Integer.parseInt(t[4]));
            routes.computeIfAbsent(site,k->new ArrayList<>()).add(new Pos(Integer.parseInt(t[7]),Integer.parseInt(t[8]),Integer.parseInt(t[9])));
        }
        try(var out=Files.newBufferedWriter(Path.of(args[3]),StandardOpenOption.CREATE_NEW)){
            out.write("seed\tx\ty\tz\tquarter\trelX\trelY\trelZ\tparentX\tparentY\tparentZ\n");
            for(var e:routes.entrySet()){
                var site=e.getKey();var route=e.getValue();
                Map<Point,NativeTidalTerrain.Capture> cache=new HashMap<>();
                java.util.function.Function<Pos,BlockState> base=p->{
                    var q=rotate(p.x(),p.z(),site.quarter());int x=site.x()+q.x(),z=site.z()+q.z(),y=site.y()+p.y();
                    if(y< -64||y>319)throw new IllegalArgumentException("outside vertical bounds");
                    var key=new Point(x>>4,z>>4);var cap=cache.computeIfAbsent(key,n->{var c=new NativeTidalTerrain.Capture(air);generator.generateChunkData(c,new NativeTidalTerrain.World(site.seed()),provider,n.x(),n.z());return c;});
                    return cap.getBlock(x&15,y,z&15);
                };
                Set<Pos> routeClear=new HashSet<>();
                for(int i=1;i<route.size();i++){
                    Pos p=route.get(i),prev=route.get(i-1);routeClear.add(p);routeClear.add(add(p,0,1,0));
                    if(p.y()!=prev.y()){Pos low=p.y()<prev.y()?p:prev;routeClear.add(add(low,0,2,0));}
                }
                var certificate=pocket(base,route.getLast(),routeClear);
                if(certificate.isEmpty()){System.out.println("ABYSS_TEMPLATE_REFUSED pocket would depend on excavated floor "+site);continue;}
                var shape=shape(Path.of(args[0]),"fantasy_echo_labyrinth",0,platform,List.of());
                int foundation=0,unsupported=0,unsupportedBeyond=0,maxGap=0,fill=0;var foundationMaterials=new TreeMap<String,Integer>();
                for(var block:shape.cells().entrySet())if(block.getKey().y()==-57&&!block.getValue().isAir()){
                    foundation++;var p=add(block.getKey(),0,-1,0);var state=base.apply(p);
                    foundationMaterials.merge(NativeTidalTerrain.id(state),1,Integer::sum);
                    if(!solid(state)){
                        unsupported++;int distance=1;
                        while(distance<=12&&base.apply(add(block.getKey(),0,-distance,0)).isAir())distance++;
                        if(distance>12||!rock(base.apply(add(block.getKey(),0,-distance,0))))unsupportedBeyond++;
                        else{maxGap=Math.max(maxGap,distance-1);fill+=distance-1;}
                    }
                }
                for(var edge:certificate){
                    Pos p=edge.node(),parent=edge.parent();
                    out.write(String.join("\t",""+site.seed(),""+site.x(),""+site.y(),""+site.z(),""+site.quarter(),""+p.x(),""+p.y(),""+p.z(),""+parent.x(),""+parent.y(),""+parent.z())+"\n");
                }
                out.flush();
                System.out.printf("ABYSS_TEMPLATE seed=%d q=%d route=%d pocketNodes=%d foundation=%d unsupported=%d beyond12=%d maxGap=%d fill=%d materials=%s chunks=%d%n",site.seed(),site.quarter(),route.size(),certificate.size(),foundation,unsupported,unsupportedBeyond,maxGap,fill,foundationMaterials,cache.size());
            }
        }
    }
}
