package org.powernukkitx.level.generator;
import java.util.*;
public final class NearHolePriorityContracts {
 static long k(int x,int z){return NearHolePriority.key(x,z);}
 static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
 public static void main(String[] args)throws Exception {
  Class.forName("org.powernukkitx.level.generator.ChunkGenerationManager",false,NearHolePriorityContracts.class.getClassLoader());
  long old=k(15,15), near=k(0,0), right=k(1,0), neighbor=k(2,0), far=k(7,7);
  var base=new ScopedViewReadinessPriority.Snapshot(old,Set.of(old,near,right,far));
  var pick=NearHolePriority.select(base,Set.of(near),List.of(new NearHolePriority.Hole(right,8,neighbor,7),new NearHolePriority.Hole(far,0,far,0)));
  check(pick.roots()==1&&pick.exactNeighbor()&&pick.snapshot().focus()==neighbor&&pick.snapshot().roots().equals(Set.of(right)),"focus actual near blocker");
  check(pick.snapshot().score(8,1,0,4)==0,"existing ready rank");
  check(pick.snapshot().score(8,7,7,4)>0,"remote root not emphasized over actual hole");
  check(NearHolePriority.select(base,Set.of(near),List.of(new NearHolePriority.Hole(neighbor,0,neighbor,0))).snapshot()==base,"unregistered root, no synthetic work");
  check(NearHolePriority.select(base,Set.of(near),List.of()).snapshot()==base,"no holes");
  check(NearHolePriority.select(base,Set.of(),List.of(new NearHolePriority.Hole(near,0,near,0))).snapshot()==base,"no connected players");
  check(NearHolePriority.select(base,Set.of(near,right,far),List.of(new NearHolePriority.Hole(near,0,near,0))).snapshot()==base,"outside two-player scope");
  var noSource=NearHolePriority.select(base,Set.of(near),List.of(new NearHolePriority.Hole(near,9,far,0)));
  check(noSource.snapshot().focus()==old&&!noSource.exactNeighbor(),"invalid source keeps original focus");
  var two=NearHolePriority.select(base,Set.of(near,far),List.of(new NearHolePriority.Hole(near,0,near,0),new NearHolePriority.Hole(far,6,far,6)));
  check(two.roots()==2&&two.snapshot().focus()==far,"two centers, higher progress tie");
  check(NearHolePriority.offset(k(Integer.MAX_VALUE,0),1,0)==null&&NearHolePriority.distance(k(Integer.MAX_VALUE,0),k(Integer.MIN_VALUE,0))==4294967295L,"signed range");
  System.out.println("P121_STAGE675_CONTRACT PASS native manager linked; native score retained; 9 rank cases");
 }
}
