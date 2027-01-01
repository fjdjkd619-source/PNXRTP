package org.powernukkitx.level.generator;
import java.util.*;
import static org.powernukkitx.level.generator.ScopedViewReadinessPriority.*;
public final class ExactLightingBlockerContracts {
 static void require(boolean value,String what){if(!value)throw new AssertionError(what);}
 public static void main(String[] args){
  long center=key(0,0),light=key(1,1),blocker=key(2,2),unrelated=key(-2,-2);
  Set<Long> centers=Set.of(center),urgent=ring(centers,1);
  var near=new Near(urgent,ring(urgent,1),center,true);
  Map<Long,Integer> states=new HashMap<>();
  for(long p:near.closure())states.put(p,2);
  states.put(light,8);states.put(blocker,5);states.put(unrelated,5);
  var ranked=rankBlockers(near,centers,p->states.getOrDefault(p,-1),2);
  require(ranked.votes().equals(Map.of(blocker,1)),"only loaded state5 neighbour of actual state8 near target votes");
  require(ranked.legacy().size()==4&&ranked.exact().size()==4,"original cap preserved");
  require(ranked.legacy().stream().noneMatch(b->b.key()==blocker),"legacy broad priority omits actual direct blocker in this contract");
  require(ranked.exact().getFirst().key()==blocker,"actual light dependency promoted");
  require(selectBlockers(near,centers,p->states.getOrDefault(p,-1)).equals(ranked.legacy()),"existing baseline ordered fallback");
  states.put(light,6);
  var fallback=rankBlockers(near,centers,p->states.getOrDefault(p,-1),2);
  require(fallback.votes().isEmpty()&&fallback.exact().equals(fallback.legacy()),"no speculative vote at native state6; exact fallback");
  states.put(light,8);states.put(blocker,-1);
  fallback=rankBlockers(near,centers,p->states.getOrDefault(p,-1),2);
  require(fallback.votes().isEmpty()&&fallback.exact().equals(fallback.legacy()),"unloaded neighbour never votes");
  states.put(blocker,5);
  var two=Set.of(center,key(6,0));
  var u2=ring(two,1);var n2=new Near(u2,ring(u2,1),center,true);
  for(long k:ring(Set.of(key(6,0)),2))states.put(k,2);
  var fairness=rankBlockers(n2,two,p->states.getOrDefault(p,-1),2);
  require(fairness.exact().size()==4 && distance(fairness.exact().get(0).key(),center)<=2 &&
          distance(fairness.exact().get(1).key(),key(6,0))<=2,"existing one-per-center reserve unchanged");
  long edge=key(Integer.MAX_VALUE,Integer.MAX_VALUE),e2=key(Integer.MAX_VALUE-1,Integer.MAX_VALUE);
  var n3=new Near(Set.of(edge),ring(Set.of(edge),1),edge,true);
  var e=rankBlockers(n3,Set.of(edge),p->p==edge?8:p==e2?5:-1,2);
  require(e.votes().equals(Map.of(e2,1)),"signed edge never wraps");
  System.out.println("P121_EXACT_LIGHT_RANK_CONTRACTS complete=true enabled="+EXACT_LIGHT_ENABLED);
 }
}
