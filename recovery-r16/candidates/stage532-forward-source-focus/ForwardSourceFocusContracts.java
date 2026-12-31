package org.powernukkitx.level.generator;
import java.util.*;
public final class ForwardSourceFocusContracts{
 static long k(int x,int z){return ScopedViewReadinessPriority.key(x,z);}
 static void yes(boolean x){if(!x)throw new AssertionError("forward source focus");}
 public static void main(String[] a){
  var center=k(0,0);var centers=Set.of(center);
  var ready=ScopedViewReadinessPriority.ring(centers,1);
  yes(ScopedViewReadinessPriority.exactNearReady(centers,ready::contains));
  var missing=new HashSet<>(ready);missing.remove(k(1,0));
  yes(!ScopedViewReadinessPriority.exactNearReady(centers,missing::contains));
  yes(!ScopedViewReadinessPriority.exactNearReady(Set.of(k(Integer.MAX_VALUE,0)),x->true));
  var east=new ScopedExplicitViewDemand.Motion(1,0,1,1,1,0);
  var west=new ScopedExplicitViewDemand.Motion(-1,0,1,1,-1,0);
  var still=new ScopedExplicitViewDemand.Motion(0,0,1,1,0,0);
  var actual=Set.of(k(2,-1),k(2,0),k(3,0),k(3,1),k(4,0),k(8,0),k(-8,0));
  var heads=List.of(new ScopedViewReadinessPriority.Heading(center,east),new ScopedViewReadinessPriority.Heading(k(-6,0),west));
  var selected=ScopedViewReadinessPriority.forwardRoots(heads,actual::contains,x->x==k(2,0)?7:2);
  yes(selected.size()==4&&actual.containsAll(selected)&&selected.contains(k(2,0))&&selected.contains(k(-8,0))&&!selected.contains(k(8,0)));
  yes(ScopedViewReadinessPriority.forwardRoots(List.of(new ScopedViewReadinessPriority.Heading(center,still)),x->true,x->2).isEmpty());
  yes(ScopedViewReadinessPriority.forwardRoots(heads,x->false,x->2).isEmpty());
  var near=ScopedViewReadinessPriority.analyzeRoots(centers,selected,x->x==k(2,0)?7:2);
  yes(near.urgent().equals(selected)&&near.closure().containsAll(selected)&&near.focused());
  var snapshot=new ScopedViewReadinessPriority.Snapshot(near.focus(),actual,Set.of(near.focus()),near.urgent(),near.closure(),null);
  yes(snapshot.score(8,2,0,8)==0);
  yes(snapshot.score(8,8,0,8)>0);
  var shared=ScopedViewReadinessPriority.forwardRoots(List.of(new ScopedViewReadinessPriority.Heading(center,east),new ScopedViewReadinessPriority.Heading(center,east)),actual::contains,k->2);
  yes(shared.size()==4&&actual.containsAll(shared));
  var last=ScopedViewReadinessPriority.interleave(List.of(1,2,3,4,5,6,7,8),List.of(8,7,6,5,4,3,2,1),7,2);
  yes(last.get(0)==8&&last.get(1)==1);
  System.out.println("P121_FORWARD_SOURCE_CONTRACTS PASS exact near readiness, signed edge, actual-only fair bounded targets, shared roots, oldest dispatch");
 }
}
