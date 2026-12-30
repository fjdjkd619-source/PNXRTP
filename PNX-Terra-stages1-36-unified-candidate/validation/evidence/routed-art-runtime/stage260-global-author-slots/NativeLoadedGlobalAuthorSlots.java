package org.powernukkitx.terra;
import com.dfsek.terra.api.structure.feature.Feature;
import com.dfsek.terra.api.structure.feature.Distributor;
import com.dfsek.terra.api.util.MathUtil;
import org.powernukkitx.registry.Registries;
import java.nio.file.*;
import java.util.*;
public final class NativeLoadedGlobalAuthorSlots {
 static void require(boolean x,String m){if(!x)throw new IllegalStateException(m);}
 public static void main(String[] args)throws Exception{
  Registries.BLOCK.init();Registries.BIOME.init();
  var p=PNXPlatform.getInstance();var packs=p.getConfigRegistry().entries();require(packs.size()==1,"one exact slot pack");var pack=packs.iterator().next();
  var reg=pack.getRegistry(Feature.class);List<Distributor> slots=new ArrayList<>();String[] aliases=new String[151];
  for(String row:Files.readAllLines(Path.of(args[0]))){var f=row.split("\t");int i=Integer.parseInt(f[0]);require(i==slots.size(),"slot sequence");aliases[i]=f[1];slots.add(reg.getByID(f[2]).orElseThrow().getDistributor());}
  require(slots.size()==151,"all native feature distributors");
  int[] counts=new int[151];long points=0;boolean[] seen=new boolean[151];
  for(long seed:new long[]{20261227,20261228,20261229,0,1,-1,Long.MIN_VALUE,Long.MAX_VALUE}){
   for(int cx=-32;cx<32;cx++)for(int cz=-32;cz<32;cz++){
    var rnd=new Random((MathUtil.murmur64(MathUtil.squash(cx,cz))^seed)+59317);
    int x=cx*256+rnd.nextInt(32),z=cz*256+rnd.nextInt(32),winner=-1;
    for(int i=0;i<151;i++)if(slots.get(i).matches(x,z,seed)){require(winner==-1,"two loaded aliases at "+x+","+z);winner=i;}
    require(winner>=0,"no loaded slot");seen[winner]=true;counts[winner]++;points++;
    // Test actual configured distribution off the exact cell candidate.
    for(int i=0;i<151;i++)require(!slots.get(i).matches(x+1,z,seed),"off-grid selection "+aliases[i]);
   }
  }
  for(boolean b:seen)require(b,"unobserved configured slot");
  System.out.printf("LOADED_GLOBAL_AUTHOR_SLOTS_PASS points=%d featureDistributors=%d allObserved=true exactOneAtGrid=true offGridRefused=true min=%d max=%d noNaturalPlacementClaim=true%n",points,slots.size(),Arrays.stream(counts).min().orElseThrow(),Arrays.stream(counts).max().orElseThrow());
 }
}
