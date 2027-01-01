package org.powernukkitx.terra.crosschunk.bounds;
public final class NonGridSourceCellContracts {
 public static void main(String[] args){
  long checks=0;
  // Exhaustively cover every native stage resolution divisor, signed relative
  // source coordinate and certified write radius; reference enumerates every
  // possible origin in the resolution cell, not a sampled center.
  for(int r:new int[]{1,2,4,8,16})for(int d=-8;d<=8;d++)for(int x=0;x<16;x+=r)
   for(int reach=0;reach<=128;reach++){
    for(long target:new long[]{Integer.MIN_VALUE+4096L,-257,-16,0,16,257,Integer.MAX_VALUE-4096L}){
     boolean reference=false;
     for(int off=0;off<r;off++){
      long origin=target+d*16L+x+off;
      if(origin+reach>=target&&origin-reach<=target+15){reference=true;break;}
     }
     if(reference!=(NonGridSourceCells.axis(d,x,r)<=reach))throw new AssertionError("signed inverse origin/cell reach");
     checks++;
    }
   }
  // 2D Cartesian square intersection is equivalent to both independent axes.
  for(int r:new int[]{1,2,4,8,16})for(int dx=-8;dx<=8;dx++)for(int dz=-8;dz<=8;dz++)
   for(int x=0;x<16;x+=r)for(int z=0;z<16;z+=r){
    int need=NonGridSourceCells.required(dx,dz,x,z,r);
    if(need!=Math.max(NonGridSourceCells.axis(dx,x,r),NonGridSourceCells.axis(dz,z,r)))throw new AssertionError("2D product");
    checks++;
   }
  for(int invalid:new int[]{-9,9})try{NonGridSourceCells.axis(invalid,0,1);throw new AssertionError("overflow source delta accepted");}catch(IllegalArgumentException expected){}
  System.out.println("P121_NON_GRID_CELL_CONTRACT_PASS checks="+checks);
 }
}
