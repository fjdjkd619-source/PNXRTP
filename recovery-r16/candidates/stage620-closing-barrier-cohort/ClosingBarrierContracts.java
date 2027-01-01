package org.powernukkitx.level.generator;
import java.util.*;
import static org.powernukkitx.level.generator.ScopedViewReadinessPriority.*;
public final class ClosingBarrierContracts {
 private static void require(boolean value,String what){if(!value)throw new AssertionError(what);}
 public static void main(String[] args){
  long target=key(0,0),a=key(-2,1),b=key(3,1),terrain=key(4,2),unrelated=key(12,12);
  var anchors=Set.of(target,a,b,unrelated);
  var weights=new Multi(Map.of(target,4,a,4,b,4,unrelated,4),Map.of(terrain,4,a,4,b,4,unrelated,4),4,4,1);
  var states=new HashMap<Long,Integer>();states.put(target,5);states.put(terrain,0);
  var blocker=new Blocker(target,5,4);
  var g=closingGroup(blocker,Set.of(a,b),anchors,weights,k->states.getOrDefault(k,2),k->true,123L);
  require(g!=null&&g.remaining()==2&&g.hints().size()==2,"actual queued state2 + terrain0 cohort");
  require(g.hints().get(a).nativeState()==2&&g.hints().get(a).source()==a,"ready accepted source");
  require(g.hints().get(terrain).nativeState()==0&&g.hints().get(terrain).source()==b,"actual missing terrain");
  require(!g.hints().containsKey(unrelated)&&!g.hints().containsKey(b),"blocked/unrelated jobs not score-promoted");
  require(closingGroup(blocker,Set.of(a),anchors,weights,k->2,k->true,0L)==null,"no singleton");
  require(closingGroup(blocker,Set.of(a,key(8,8)),anchors,weights,k->states.getOrDefault(k,2),k->true,0L)==null,"uncertified");
  states.put(terrain,-1);
  var only=closingGroup(blocker,Set.of(a,b),anchors,weights,k->states.getOrDefault(k,2),k->true,123L);
  require(only!=null&&!only.hints().containsKey(b)&&!only.hints().containsKey(terrain),"unloaded work cannot be hinted");
  states.put(terrain,1);
  require(closingGroup(blocker,Set.of(a,b),anchors,weights,k->states.getOrDefault(k,2),k->false,123L)==null,"no native demand");
  states.put(terrain,0);states.put(a,3);
  var active=closingGroup(blocker,Set.of(a,b),anchors,weights,k->states.getOrDefault(k,2),k->true,123L);
  require(active!=null&&active.remaining()==2&&active.hints().size()==1&&!active.hints().containsKey(a),"active source costs but cannot be promoted");
  states.put(a,0);
  var sourceTerrain=closingGroup(blocker,Set.of(a,b),anchors,weights,k->states.getOrDefault(k,2),k->true,123L);
  require(sourceTerrain!=null&&sourceTerrain.hints().get(a).nativeState()==0,"source itself may need terrain");
  var edge=key(Integer.MAX_VALUE,0);
  var edgeWeights=new Multi(Map.of(a,1,edge,1),Map.of(edge,1),1,1,1);
  require(closingGroup(blocker,Set.of(a,edge),Set.of(a,edge),edgeWeights,k->k==target?5:0,k->true,123L)==null,"edge overflow cannot generate hint");
  Set<Long> many=new HashSet<>();for(int x=0;x<9;x++)many.add(key(x,8));
  require(closingGroup(blocker,many,many,weights,k->states.getOrDefault(k,2),k->true,0L)==null,"eight anchor cap");
  require(closer(g,new ClosingGroup(g.hints(),3,9,target))==g,"fewer unresolved wins");
  require(closer(g,only)==only,"fewer pending work beats equal remaining");
  var snapshot=new Snapshot(target,Set.of(target),anchors,Set.of(target),Set.of(target),weights,Set.of(),Set.of(),Map.of(),g.hints());
  require(snapshot.score(2,-2,1,16)==(CLOSING_ENABLED?3:5),"source promotion");
  require(snapshot.score(0,4,2,16)==(CLOSING_ENABLED?4:23),"terrain promotion");
  require(snapshot.score(2,12,12,16)==(CLOSING_ENABLED?18:6),"other broad anchors after closure");
  require(snapshot.score(2,4,2,16)==Integer.MAX_VALUE,"terrain never confers anchor priority");
  require(snapshot.score(8,0,0,16)==0&&snapshot.score(4,0,0,16)==2,"native light and closure unchanged");
  var preferred=new ArrayList<>(List.of(new Object(),new Object(),new Object()));
  var oldest=new ArrayList<>(preferred);Collections.reverse(oldest);
  require(interleave(preferred,oldest,7,3).getFirst()==oldest.getFirst(),"oldest lane unchanged");
  System.out.println("P121_CLOSING_COHORT_CONTRACTS enabled="+CLOSING_ENABLED);
 }
}
