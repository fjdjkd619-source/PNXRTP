package org.powernukkitx.terra;
import com.dfsek.terra.api.world.WritableWorld;
import org.powernukkitx.registry.Registries;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;

/** Compare exact authored paths on fixed already-observed native q0 sites.
 * No terrain writes, schedule, or foundation repair; a draft overlay must
 * preserve all original authored cells, and the original route result is a red control. */
public final class NaturalClearanceReplayWitness {
 public static void main(String[] args)throws Exception{
  if(args.length!=5&&(args.length!=6||!args[5].equals("--current-gate")))throw new IllegalArgumentException("original proof, draft proof, exact q0 sites TSV, goals TSV, new output TSV [--current-gate]");
  boolean current=args.length==6;
  Map<String,List<NaturalArchitectureRouteWitness.Goal>> goals=new HashMap<>();
  for(var line:Files.readAllLines(Path.of(args[3]))){var s=line.split("\t");goals.computeIfAbsent(s[0],x->new ArrayList<>()).add(new NaturalArchitectureRouteWitness.Goal(s[1],new NaturalArchitectureRouteWitness.Pos(Integer.parseInt(s[2]),Integer.parseInt(s[3]),Integer.parseInt(s[4]))));}
  Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();if(packs.size()!=1)throw new AssertionError("not unique pack");
  var pack=packs.iterator().next();if(pack.getStages().size()!=13||platform.dependencyReach(pack)!=256)throw new AssertionError("wrong pack");
  var provider=pack.getBiomeProvider();var gen=pack.getGeneratorProvider().newInstance(pack);var air=platform.getWorldHandle().air();
  int beforeTotal=0,afterTotal=0,siteCount=0,goalTotal=0;
  try(var out=Files.newBufferedWriter(Path.of(args[4]),StandardOpenOption.CREATE_NEW)){
   out.write("root\tseed\tx\ty\tz\tbiome\tadded_explicit_air\told_goals\tnew_goals\ttotal_goals\told_reachable\tnew_reachable\tfailed_after\tbase_chunks\n");
   for(var line:Files.readAllLines(Path.of(args[2])).stream().skip(1).toList()){
    var s=line.split("\t",-1);if(s.length!=17)throw new AssertionError("malformed natural site");if(!s[6].equals("0"))continue;
    var root=s[0];long seed=Long.parseLong(s[1]);int x=Integer.parseInt(s[2]),y=Integer.parseInt(s[3]),z=Integer.parseInt(s[4]);
    var base=NaturalArchitectureRouteWitness.shape(Path.of(args[0]),root,0,platform,goals.get(root));var draft=NaturalArchitectureRouteWitness.shape(Path.of(args[1]),root,0,platform,goals.get(root));
    for(var e:base.cells().entrySet())if(!e.getValue().getAsString(true).equals(draft.cells().get(e.getKey()).getAsString(true)))throw new AssertionError("original geometry changed");
    int added=0;for(var e:draft.cells().entrySet())if(!base.cells().containsKey(e.getKey())){if(!e.getValue().isAir())throw new AssertionError("nonclearance draft cell");added++;}
    if(base.minX()!=draft.minX()||base.maxX()!=draft.maxX()||base.minZ()!=draft.minZ()||base.maxZ()!=draft.maxZ()||base.minY()!=draft.minY()||base.maxY()!=draft.maxY())throw new AssertionError("bounds expanded");
    Map<NaturalArchitectureRouteWitness.Point,NativeTidalTerrain.Capture> cache=new HashMap<>();
    WritableWorld world=(WritableWorld)Proxy.newProxyInstance(NaturalClearanceReplayWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)->{
     if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);
     return switch(m.getName()){
      case "getSeed" -> seed;case "getPack" -> pack;case "getGenerator" -> gen;case "getBiomeProvider" -> provider;case "getMinHeight" -> -64;case "getMaxHeight" -> 320;
      case "getBlockState" -> {int bx=(Integer)a[0],by=(Integer)a[1],bz=(Integer)a[2];if(by < -64||by>319)yield air;var k=new NaturalArchitectureRouteWitness.Point(bx>>4,bz>>4);var cap=cache.computeIfAbsent(k,n->{var c=new NativeTidalTerrain.Capture(air);gen.generateChunkData(c,new NativeTidalTerrain.World(seed),provider,n.x(),n.z());return c;});yield cap.getBlock(bx&15,by,bz&15);}
      default -> throw new IllegalStateException("unexpected locator world access "+m.getName());};
    });
    var first=NaturalArchitectureRouteWitness.route(base,world,x,y,z);var second=NaturalArchitectureRouteWitness.route(draft,world,x,y,z);
    int oldGoals=(int)base.goals().stream().filter(g->first.contains(g.pos())).count(),newGoals=(int)draft.goals().stream().filter(g->second.contains(g.pos())).count();
    if(!current&&(oldGoals!=Integer.parseInt(s[12])||first.size()!=Integer.parseInt(s[14])))throw new AssertionError("original q0 control did not reproduce "+root+" "+seed);
    if(current&&(oldGoals!=base.goals().size()||newGoals!=draft.goals().size()||added!=0))throw new AssertionError("current q0 route gate failed "+root+" "+seed);
    if(newGoals<oldGoals)throw new AssertionError("clearance creates route regression");
    var failed=draft.goals().stream().filter(g->!second.contains(g.pos())).map(NaturalArchitectureRouteWitness.Goal::label).toList();
    out.write(String.join("\t",root,s[1],s[2],s[3],s[4],s[5],""+added,""+oldGoals,""+newGoals,""+base.goals().size(),""+first.size(),""+second.size(),String.join(";",failed),""+cache.size())+"\n");out.flush();
    beforeTotal+=oldGoals;afterTotal+=newGoals;goalTotal+=base.goals().size();siteCount++;
   }
  }
  if(current&&(siteCount!=9||goalTotal!=60||afterTotal!=60))throw new AssertionError("incomplete current natural route scope");
  System.out.printf("NATURAL_CLEARANCE_REPLAY sites=%d old=%d/%d new=%d/%d; no foundation change or world writes%n",siteCount,beforeTotal,goalTotal,afterTotal,goalTotal);
 }
}
