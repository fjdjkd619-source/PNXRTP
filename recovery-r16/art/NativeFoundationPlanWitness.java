package org.powernukkitx.terra;
import com.dfsek.terra.api.block.state.BlockState;
import org.powernukkitx.registry.Registries;
import java.nio.file.*;
import java.util.*;

/** Classify actual detached-base q0 sites of the clearance-integrated art.
 * Propose at most eight dry support cells below each existing bottom column.
 * Never place them, fill fluids or excavate slopes, and never claim frequency. */
public final class NativeFoundationPlanWitness {
 public static void main(String[] args)throws Exception{
  if(args.length!=4&&args.length!=5)throw new IllegalArgumentException("proof dir, actual sites TSV, goals TSV, new output TSV [expected q0 site count]");
  int expectedSites=args.length==5?Integer.parseInt(args[4]):9;if(expectedSites<1||expectedSites>64)throw new IllegalArgumentException("bounded expected site count required");
  Map<String,List<NaturalArchitectureRouteWitness.Goal>> goals=new HashMap<>();
  for(var line:Files.readAllLines(Path.of(args[2]))){var s=line.split("\t");goals.computeIfAbsent(s[0],x->new ArrayList<>()).add(new NaturalArchitectureRouteWitness.Goal(s[1],new NaturalArchitectureRouteWitness.Pos(Integer.parseInt(s[2]),Integer.parseInt(s[3]),Integer.parseInt(s[4]))));}
  Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();if(packs.size()!=1)throw new AssertionError("not unique pack");
  var pack=packs.iterator().next();if(pack.getStages().size()!=13||platform.dependencyReach(pack)!=256)throw new AssertionError("wrong pack");
  var provider=pack.getBiomeProvider();var gen=pack.getGeneratorProvider().newInstance(pack);var air=platform.getWorldHandle().air();
  int candidates=0,rejected=0,sites=0;
  try(var out=Files.newBufferedWriter(Path.of(args[3]),StandardOpenOption.CREATE_NEW)){
   out.write("root\tseed\tx\ty\tz\tbiome\tbase_columns\tunsupported\tgap_1_2\tgap_3_4\tgap_5_8\tgap_above_8\tmaxGap\tfluid_columns\tauthored_collisions\tmax_surface_rise\tdry_fill_cells\tverdict\n");
   for(var line:Files.readAllLines(Path.of(args[1])).stream().skip(1).toList()){
    var s=line.split("\t",-1);if(s.length!=17)throw new AssertionError("bad site row");if(!s[6].equals("0"))continue;
    String root=s[0];long seed=Long.parseLong(s[1]);int x=Integer.parseInt(s[2]),y=Integer.parseInt(s[3]),z=Integer.parseInt(s[4]);sites++;
    var shape=NaturalArchitectureRouteWitness.shape(Path.of(args[0]),root,0,platform,goals.get(root));Map<NaturalArchitectureRouteWitness.Point,Integer> bottoms=new HashMap<>();
    for(var e:shape.cells().entrySet()){var p=e.getKey();if(!e.getValue().isAir()&&p.y()<=1)bottoms.merge(new NaturalArchitectureRouteWitness.Point(p.x(),p.z()),p.y(),Math::min);}
    Map<NaturalArchitectureRouteWitness.Point,NativeTidalTerrain.Capture> cache=new HashMap<>();
    class Base {
     BlockState at(int bx,int by,int bz){
      if(by< -64||by>319)return air;
      var k=new NaturalArchitectureRouteWitness.Point(bx>>4,bz>>4);
      var cap=cache.computeIfAbsent(k,n->{var c=new NativeTidalTerrain.Capture(air);gen.generateChunkData(c,new NativeTidalTerrain.World(seed),provider,n.x(),n.z());return c;});
      return cap.getBlock(bx&15,by,bz&15);
     }
    }
    var base=new Base();int unsupported=0,fluid=0,collision=0,gapMax=0,rise=Integer.MIN_VALUE,fill=0;int[] gapBins=new int[4];boolean underground=root.equals("fantasy_frost_throne");
    for(var e:bottoms.entrySet()){
     var p=e.getKey();int bx=x+p.x(),bz=z+p.z(),bottom=y+e.getValue();
     if(!underground)for(int by=319;by>=-64;by--)if(NaturalArchitectureRouteWitness.solid(base.at(bx,by,bz))){rise=Math.max(rise,by-y);break;}
     if(NaturalArchitectureRouteWitness.solid(base.at(bx,bottom,bz))||NaturalArchitectureRouteWitness.solid(base.at(bx,bottom-1,bz)))continue;
     unsupported++;int gap=0;boolean wet=false,hit=false;
     for(int by=bottom-1;by>=-64&&!NaturalArchitectureRouteWitness.solid(base.at(bx,by,bz));by--){
      gap++;if(NaturalArchitectureRouteWitness.fluid(base.at(bx,by,bz)))wet=true;
      if(shape.cells().containsKey(new NaturalArchitectureRouteWitness.Pos(p.x(),by-y,p.z())))hit=true;
     }
     if(gap==0)throw new AssertionError("unsupported without gap");
     gapMax=Math.max(gapMax,gap);gapBins[gap<=2?0:gap<=4?1:gap<=8?2:3]++;if(wet)fluid++;if(hit)collision++;
     if(gap<=8&&!wet&&!hit)fill+=gap;
    }
    if(bottoms.size()!=Integer.parseInt(s[9])||unsupported!=Integer.parseInt(s[10])||gapMax!=Integer.parseInt(s[11]))throw new AssertionError("foundation control differs "+root+" "+seed);
    if(fill>bottoms.size()*8)throw new AssertionError("support envelope");
    String verdict=underground?"TAILORED_CAVERN_SUPPORT":gapMax>8?"REJECT_DEEP_GAP":fluid>0?"REJECT_FLUID":collision>0?"REJECT_AUTHORED_COLLISION":rise>4?"REJECT_SLOPE":unsupported==0?"SUPPORTED_EXISTING":"PROPOSE_DRY_FILL";
    if(verdict.equals("SUPPORTED_EXISTING")||verdict.equals("PROPOSE_DRY_FILL"))candidates++;else rejected++;
    out.write(String.join("\t",root,s[1],s[2],s[3],s[4],s[5],""+bottoms.size(),""+unsupported,""+gapBins[0],""+gapBins[1],""+gapBins[2],""+gapBins[3],""+gapMax,""+fluid,""+collision,underground?"NA":""+rise,""+fill,verdict)+"\n");out.flush();
   }
  }
  if(sites!=expectedSites)throw new AssertionError("incomplete scope");
  System.out.printf("NATIVE_FOUNDATION_PLAN sites=%d candidates=%d rejected=%d; no world writes, no placement frequency%n",sites,candidates,rejected);
 }
}
