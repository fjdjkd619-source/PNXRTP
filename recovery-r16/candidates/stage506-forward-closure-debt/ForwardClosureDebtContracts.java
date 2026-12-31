package org.powernukkitx.level.generator;
import java.util.*;
final class ForwardClosureDebtContracts{
 static long k(int x,int z){return ScopedViewReadinessPriority.key(x,z);}
 static void req(boolean ok){if(!ok)throw new AssertionError("forward closure invariant");}
 public static void main(String[]args){
  var centers=Set.of(k(0,0));var forward=Set.of(k(2,0),k(3,0));
  var clear=new ScopedViewReadinessPriority.Near(Set.of(),Set.of(),0,false);
  var busy=new ScopedViewReadinessPriority.Near(Set.of(k(1,0)),Set.of(k(1,0)),k(1,0),true);
  java.util.function.LongToIntFunction state=x->x==k(2,0)||x==k(3,0)?5:8;
  req(ScopedViewReadinessPriority.forwardBlockersIfClear(busy,Set.of(),forward,centers,state).isEmpty());
  req(ScopedViewReadinessPriority.forwardBlockersIfClear(clear,Set.of(k(0,0)),forward,centers,state).isEmpty());
  req(ScopedViewReadinessPriority.forwardBlockersIfClear(clear,Set.of(),Set.of(),centers,state).isEmpty());
  var picks=ScopedViewReadinessPriority.forwardBlockersIfClear(clear,Set.of(),forward,centers,state);
  req(picks.size()==2);req(picks.stream().allMatch(b->forward.contains(b.key())&&b.state()==5));
  req(ScopedViewReadinessPriority.forwardBlockersIfClear(clear,Set.of(),forward,centers,x->8).isEmpty());
  var m=ScopedViewReadinessPriority.weighted(picks,key->Set.of(key));
  req(m!=null&&m.anchors().keySet().equals(forward)&&!m.terrain().isEmpty());
  System.out.println("P121_FORWARD_CLOSURE_CONTRACTS protected_near=true protected_login=true certified_only=true");
 }
}
