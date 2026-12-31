package org.powernukkitx.terra.crosschunk.bounds;
import java.util.*;
public final class GridSourceBoundsContracts{
 public static void main(String[] args){
  Random rand=new Random(531);long checks=0;
  for(int i=0;i<2000;i++){
   int r=rand.nextInt(113)+16;int x1=rand.nextInt(2*r+1)-r,z1=rand.nextInt(2*r+1)-r;
   int x2=x1+rand.nextInt(r-x1+1),z2=z1+rand.nextInt(r-z1+1);
   GridSourceBounds a=new GridSourceBounds(x1,z1,x2,z2);
   if(!GridSourceBounds.square(r).contains(a))throw new AssertionError();
   long tx=rand.nextInt(1_000_000)-500_000,tz=rand.nextInt(1_000_000)-500_000;
   for(int j=0;j<100;j++){
    long ox=tx+rand.nextInt(2*r+35)-r-8,oz=tz+rand.nextInt(2*r+35)-r-8;
    boolean direct=ox+x2>=tx&&ox+x1<=tx+15&&oz+z2>=tz&&oz+z1<=tz+15;
    boolean inverse=ox>=a.minOriginX(tx)&&ox<=a.maxOriginX(tx)&&oz>=a.minOriginZ(tz)&&oz<=a.maxOriginZ(tz);
    if(direct!=inverse)throw new AssertionError("signed rectangle inverse");checks++;
   }
  }
  System.out.printf("P121_PRECISE_GRID_CONTRACTS PASS cases=%d%n",checks);
 }
}
