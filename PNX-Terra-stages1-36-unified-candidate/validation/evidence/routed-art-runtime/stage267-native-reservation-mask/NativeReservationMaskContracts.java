package org.powernukkitx.level.generator.object.structures.utils;
import java.util.*;
public final class NativeReservationMaskContracts {
 static final String[] TYPES={"minecraft:trial_chambers","minecraft:ancient_city","minecraft:mineshaft","minecraft:stronghold","minecraft:monument"};
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 public static void main(String[] args){
  Random r=new Random(20261230);long cells=0,maskTargets=0;int maxWeight=0;
  for(int n=0;n<40;n++){
   int cx=r.nextInt(300)-150,cz=r.nextInt(300)-150,x0=cx<<4,z0=cz<<4;
   var pieces=new ArrayList<NativeStructureReservations.Piece>();
   for(String type:TYPES)for(int j=0;j<(n<2?n:5+r.nextInt(10));j++){
    int x=x0+r.nextInt(35)-10,y=r.nextInt(500)-100,z=z0+r.nextInt(35)-10;
    pieces.add(new NativeStructureReservations.Piece(type,x,y,z,x+r.nextInt(24),y+r.nextInt(150),z+r.nextInt(24)));
   }
   if(n==3)Collections.reverse(pieces); // preserve first-hit precedence for noncanonical caller order
   var target=new NativeStructureReservations.Target(cx,cz,pieces);maxWeight=Math.max(maxWeight,target.weight());if(pieces.size()>4)maskTargets++;
   for(int x=x0-1;x<=x0+16;x++)for(int z=z0-1;z<=z0+16;z++)for(int y=-66;y<=321;y++){
    String expected=null;for(var q:pieces)if(q.contains(x,y,z)){expected=q.type();break;}
    must(Objects.equals(expected,target.firstHit(x,y,z)),"mask differs at "+x+","+y+","+z+" expected "+expected);cells++;
   }
  }
  System.out.printf("NATIVE_RESERVATION_MASK_PASS targets=40 maskTargets=%d cells=%d maxCacheWeight=%d exactTypeOrder=true signedAndOutside=true%n",maskTargets,cells,maxWeight);
 }
}
