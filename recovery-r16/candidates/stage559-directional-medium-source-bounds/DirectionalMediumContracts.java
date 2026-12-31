package org.powernukkitx.terra.crosschunk.bounds;
import java.util.Random;
public final class DirectionalMediumContracts {
 public static void main(String[] args){
  Random r=new Random(559);long count=0;
  for(int i=0;i<200000;i++){
   int w=1<<r.nextInt(5);int tx=r.nextInt(2001)-1000,tz=r.nextInt(2001)-1000;
   long x=(long)tx*16,z=(long)tz*16,cx=x+(r.nextInt(5)-2)*16L+r.nextInt(16/w)*w,cz=z+(r.nextInt(5)-2)*16L+r.nextInt(16/w)*w;
   int a=r.nextInt(65)-32,b=r.nextInt(65)-32,c=r.nextInt(65)-32,d=r.nextInt(65)-32;
   var box=new GridSourceBounds(Math.min(a,b),Math.min(c,d),Math.max(a,b),Math.max(c,d));
   boolean brute=false;
   for(int dx=0;dx<w;dx++)for(int dz=0;dz<w;dz++){
    long ox=cx+dx,oz=cz+dz;
    if(ox+box.minX()<=x+15&&ox+box.maxX()>=x&&oz+box.minZ()<=z+15&&oz+box.maxZ()>=z)brute=true;
   }
   if(P121SparseReach.possible(box,cx,cz,w,x,z)!=brute)throw new AssertionError("exact intersect");
   count++;
  }
  System.out.println("P121_DIRECTIONAL_MEDIUM_CONTRACTS PASS n="+count);
 }
}
