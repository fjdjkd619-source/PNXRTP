package org.powernukkitx.level.generator;
import java.util.*;
import static org.powernukkitx.level.generator.ScopedViewReadinessPriority.*;
public final class CriticalTerrainContracts {
 private static void require(boolean value,String what){if(!value)throw new AssertionError(what);}
 public static void main(String[] args){
  long target=key(-2,3),source=key(-6,7),terrain=key(-7,8),other=key(-6,8);
  var states=new HashMap<Long,Integer>();states.put(terrain,0);
  require(Objects.equals(lastTerrain(source,k->states.getOrDefault(k,2)),terrain),"signed single state0");
  states.put(other,0);require(lastTerrain(source,k->states.getOrDefault(k,2))==null,"two missing");
  states.put(other,1);require(lastTerrain(source,k->states.getOrDefault(k,2))==null,"active not eligible");
  states.put(other,-1);require(lastTerrain(source,k->states.getOrDefault(k,2))==null,"unloaded not eligible");
  states.put(other,2);states.put(source,3);require(lastTerrain(source,k->states.getOrDefault(k,2))==null,"source no longer state2");
  require(lastTerrain(key(Integer.MAX_VALUE,0),k->2)==null,"signed coordinate overflow");
  var m=new Multi(Map.of(source,1),Map.of(terrain,1,other,1),1,1,1);
  var snapshot=new Snapshot(target,Set.of(target),Set.of(source,target),Set.of(target),Set.of(target),m,Set.of(),Set.of(),Map.of(terrain,new Critical(target,source)));
  require(snapshot.score(0,-7,8,16)==(CRITICAL_ENABLED?3:23),"exact critical score");
  require(snapshot.score(0,-6,8,16)>=20,"other terrain unchanged");
  require(snapshot.score(0,-8,8,16)==Integer.MAX_VALUE,"outside certified terrain unchanged");
  require(snapshot.score(2,-7,8,16)==Integer.MAX_VALUE,"state2 not inferred from terrain");
  require(snapshot.score(8,-2,3,16)==0,"urgent light score preserved");
  var preferred=new ArrayList<>(List.of(new Object(),new Object(),new Object()));
  var oldest=new ArrayList<>(preferred);Collections.reverse(oldest);
  require(interleave(preferred,oldest,7,3).getFirst()==oldest.getFirst(),"oldest lane unchanged");
  System.out.println("P121_CRITICAL_TERRAIN_CONTRACTS enabled="+CRITICAL_ENABLED);
 }
}
