package org.powernukkitx.level.generator;
import java.util.*;
public final class TravelFrontierContracts {
 static long k(int x,int z){return ScopedViewReadinessPriority.key(x,z);}
 static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
 public static void main(String[] args){
  var centers=Set.of(k(0,0),k(0,1));
  var actual=ScopedViewReadinessPriority.ring(centers,4);
  var expected=Set.of(k(2,-1),k(2,0),k(2,1),k(2,2));
  eq(ScopedViewReadinessPriority.frontier(centers,1,0,actual,x->true),expected);
  eq(ScopedViewReadinessPriority.frontier(centers,1,0,Set.of(k(2,0),k(0,0)),x->true),Set.of(k(2,0)));
  eq(ScopedViewReadinessPriority.frontier(centers,1,0,actual,x->x==k(2,2)),Set.of(k(2,2)));
  eq(ScopedViewReadinessPriority.frontier(centers,0,0,actual,x->true),Set.of());
  eq(ScopedViewReadinessPriority.frontier(Set.of(k(Integer.MAX_VALUE,0)),1,0,Set.of(k(Integer.MIN_VALUE,0)),x->true),Set.of());
  var first=ScopedViewReadinessPriority.sampleMotion(null,0,0,100);
  eq(first.dx(),0);
  var next=ScopedViewReadinessPriority.sampleMotion(first,.5,0,100_000_100);
  eq(next.dx(),1);eq(next.dz(),0);
  var turned=ScopedViewReadinessPriority.sampleMotion(next,.5,-.5,200_000_100);
  eq(turned.dx(),0);eq(turned.dz(),-1);
  var stale=ScopedViewReadinessPriority.sampleMotion(turned,.5,-.5,1_000_000_101);
  eq(stale.dx(),0);eq(stale.dz(),0);
  var teleport=ScopedViewReadinessPriority.sampleMotion(next,1000,1000,200_000_100);
  eq(teleport.dx(),0);eq(teleport.dz(),0);
  System.out.println("P121_COTRAVEL_FRONTIER_CONTRACTS_PASS");
 }
}
