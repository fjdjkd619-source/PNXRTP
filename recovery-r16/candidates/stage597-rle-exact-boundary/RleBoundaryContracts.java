package org.powernukkitx.terra;
import java.util.*;
public final class RleBoundaryContracts{
 public static void main(String[] args){
  Random r=new Random(54321);long tested=0;
  for(int n=0;n<20000;n++){
   int rows=1+r.nextInt(512),height=1+r.nextInt(512);
   var ends=new short[rows+height+3];int lo=1+r.nextInt(rows),at=lo;int y=-1;
   while(y<height-1){y=Math.min(height-1,y+1+r.nextInt(16));ends[at++]=(short)y;}
   int hi=at-1;
   for(int rel=0;rel<height;rel++){
    int expected=lo;while(ends[expected]<rel)expected++;
    if(RleBaseTerrain.boundaryRun(ends,lo,hi,rel)!=expected||RleBaseTerrain.referenceRun(ends,lo,hi,rel)!=expected)throw new AssertionError("exact RLE index");
    tested++;
   }
  }
  System.out.println("P121_RLE_BOUNDARY_CONTRACT_PASS cells="+tested);
 }
}
