package org.powernukkitx.level.generator.object.structures.utils;
import java.util.*;
public final class NativeActorSelectionContracts {
 static void require(boolean x,String m){if(!x)throw new AssertionError(m);}
 public static void main(String[] args){
  long checks=0;Set<Integer> observed=new HashSet<>();
  for(int x:new int[]{-100,-33,-16,-1,0,15,16,31,100})for(int z:new int[]{-96,-17,-1,0,15,16,99})for(int sections=1;sections<=5;sections++){
   for(boolean horizontal:new boolean[]{true,false}){
    BoundingBox box=new BoundingBox(x,-42,z,x+(horizontal?sections*5-1:2),-40,z+(horizontal?2:sections*5-1));
    for(long seed:new long[]{-1,0,1,20261228,Long.MIN_VALUE,Long.MAX_VALUE}){
     int k=NativeStructureActorSelection.spiderLocalZ(seed,box,sections);
     require(k>=1&&k<=sections*5-2&&(k%5>=1&&k%5<=3),"corridor coordinate out of range");
     require(k==NativeStructureActorSelection.spiderLocalZ(seed,new BoundingBox(box),sections),"unstable across new plan");
     int matches=0;for(int i=sections-1;i>=0;i--)if(k>=1+i*5&&k<=3+i*5)matches++;
     require(matches==1,"multiple target section candidates");observed.add(k%5);checks++;
    }
   }
  }
  require(observed.size()==3,"all offsets not observed");
  System.out.println("NATIVE_MINESHAFT_ACTOR_SELECTION_PASS cases="+checks+" uniqueSection=true stableNewPlan=true");
 }
}
