package org.powernukkitx.level.generator;
import java.util.*;
public final class FairDebtWeightsContracts {
 static long k(int x,int z){return ScopedViewReadinessPriority.key(x,z);}
 static void must(boolean yes,String m){if(!yes)throw new AssertionError(m);}
 public static void main(String[] args){
  long a=k(-100,-2),b=k(100,2),s=k(0,0),a2=k(-99,-2);
  var A=new ScopedViewReadinessPriority.Blocker(a,5,9);
  var B=new ScopedViewReadinessPriority.Blocker(b,5,1);
  var AA=new ScopedViewReadinessPriority.Blocker(a2,5,3);
  var centers=Set.of(a,b);
  var one=ScopedViewReadinessPriority.weightedFair(List.of(A,B),centers,q->Set.of(q,s));
  must(one.anchors().get(a)==32&&one.anchors().get(b)==32&&one.anchors().get(s)==64,"equal total and shared benefit");
  var two=ScopedViewReadinessPriority.weightedFair(List.of(A,AA,B),centers,q->Set.of(q));
  must(two.anchors().get(a)==24&&two.anchors().get(a2)==8&&two.anchors().get(b)==32,"relative native impact conserved, balanced total");
  var snap=new ScopedViewReadinessPriority.Snapshot(a,Set.of(a,b),Set.of(a,b),Set.of(),Set.of(),one);
  must(snap.score(2,-100,-2,8)==snap.score(2,100,2,8),"no sign/focus tie bias on disjoint real centers");
  var invalid=ScopedViewReadinessPriority.weightedFair(List.of(A,B),centers,q->q==a?Set.of(a):Set.of(s));
  must(invalid.fairCenters().isEmpty()&&invalid.blockers()==1&&!invalid.anchors().containsKey(b),"uncertified blocker never selected");
  var fallback=ScopedViewReadinessPriority.weightedFair(List.of(A),Set.of(a),q->Set.of(q));
  must(fallback.fairCenters().isEmpty()&&fallback.anchors().get(a)==9,"one player old exact weight");
  System.out.println("P121_FAIR_DEBT_CONTRACT_PASS");
 }
}
