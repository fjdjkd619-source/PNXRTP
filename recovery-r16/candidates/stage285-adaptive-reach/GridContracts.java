package org.powernukkitx.terra.crosschunk.bounds;
import com.dfsek.terra.addons.feature.distributor.distributors.PaddedGridDistributor;
import java.util.*;
public final class GridContracts{
 public static void main(String[] args){
  Random rand=new Random(20261230);int cases=0,positive=0;long calls=0;
  for(long seed:new long[]{20261228L,20261227L,0,-1,Long.MIN_VALUE,Long.MAX_VALUE}){
   for(int j=0;j<250;j++){
    int width=j%5==0?4096:1+rand.nextInt(160),pad=rand.nextInt(80),salt=rand.nextInt();
    var grid=new P121AdaptiveReach.Grid(width,width+pad,salt,99);var nativeGrid=new PaddedGridDistributor(width,pad,salt);
    int x=rand.nextInt(20001)-10000,z=rand.nextInt(20001)-10000,dx=rand.nextInt(96),dz=rand.nextInt(96);
    boolean expected=false;
    for(int xx=x;xx<=x+dx;xx++)for(int zz=z;zz<=z+dz;zz++){calls++;if(nativeGrid.matches(xx,zz,seed))expected=true;}
    boolean actual=grid.possible(seed,x,z,x+dx,z+dz);
    if(expected!=actual)throw new AssertionError("grid mismatch seed="+seed+" rect="+x+","+z+" "+dx+","+dz);
    cases++;if(actual)positive++;
   }
  }
  var g=new P121AdaptiveReach.Grid(4096,4352,1,99);
  if(!g.possible(1,Integer.MAX_VALUE-4,0,(long)Integer.MAX_VALUE+30,30))throw new AssertionError("overflow did not widen");
  if(positive<20)throw new AssertionError("insufficient positive cases");
  System.out.printf("P121_GRID_CONTRACT_PASS cases=%d positive=%d nativeMatches=%d signedExtremes=true%n",cases,positive,calls);
 }
}
