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

  // Actual live accepted debt distinct from geometry-only rank: a state2
  // source and its sole missing terrain dependency may close the voted edge.
  long source=key(8,3),terrain=key(9,3);
  states.clear(); states.put(blocker,5);
  for(long p:ring(Set.of(source),1))states.put(p,2);
  var b=new Blocker(blocker,5,4);
  Set<Long> certified=Set.of(blocker,source);
  var m=weighted(List.of(b),k->certified);
  var hints=new HashMap<Long,LightHint>();
  long now=System.nanoTime();
  addExactClosure(hints,b,2,Set.of(source),certified,m,p->states.getOrDefault(p,-1),p->p==source,now);
  require(hints.size()==1&&hints.get(source).nativeState()==2&&hints.get(source).remaining()==1,"ready accepted final state2 anchor");
  var snap=new Snapshot(center,Set.of(center),null,urgent,near.closure(),m,Set.of(),Set.of(),Map.of(),Map.of(),Map.copyOf(hints));
  require(snap.adjustExactScore(9,2,8,3)==(EXACT_LIGHT_ENABLED?3:9),"only candidate changes eligible score");
  require(snap.adjustExactScore(Integer.MAX_VALUE,2,8,3)==Integer.MAX_VALUE,"never admits noneligible work");
  require(snap.adjustExactScore(9,0,8,3)==9,"wrong state never promoted");
  var stale=new LightHint(blocker,2,Set.of(source),now-1_000_000_000L,2,1);
  var staleSnap=new Snapshot(center,Set.of(center),null,urgent,near.closure(),m,Set.of(),Set.of(),Map.of(),Map.of(),Map.of(source,stale));
  require(staleSnap.adjustExactScore(9,2,8,3)==9,"expired sampled hint never promoted");
  states.put(terrain,0);hints.clear();
  addExactClosure(hints,b,2,Set.of(source),certified,m,p->states.getOrDefault(p,-1),p->p==source,now);
  require(hints.size()==1&&hints.get(terrain).nativeState()==0,"exactly one blocked native terrain dependency");
  states.put(key(7,3),0);hints.clear();
  addExactClosure(hints,b,2,Set.of(source),certified,m,p->states.getOrDefault(p,-1),p->p==source,now);
  require(hints.isEmpty(),"two missing terrain cells not a sole prerequisite");
  states.put(key(7,3),2);states.put(terrain,2);
  addExactClosure(hints,b,0,Set.of(source),certified,m,p->states.getOrDefault(p,-1),p->true,now);
  addExactClosure(hints,b,2,Set.of(source),certified,m,p->states.getOrDefault(p,-1),p->false,now);
  addExactClosure(hints,b,2,Set.of(key(99,99)),certified,m,p->states.getOrDefault(p,-1),p->true,now);
  require(hints.isEmpty(),"unvoted, undemanded or uncertified is not eligible");
  states.put(source,3);
  addExactClosure(hints,b,2,Set.of(source),certified,m,p->states.getOrDefault(p,-1),p->true,now);
  require(hints.isEmpty(),"active native work not re-admitted");
  System.out.println("P121_EXACT_LIGHT_CLOSURE_CONTRACTS complete=true enabled="+EXACT_LIGHT_ENABLED);
 }
}
