package org.powernukkitx.terra.crosschunk.bounds;

/** Minimum symmetric write reach required for any native origin in a resolution
 * cell of a signed source chunk to intersect the target chunk. */
final class NonGridSourceCells {
 private NonGridSourceCells(){}
 static int axis(int sourceDelta,int local,int resolution){
  if(sourceDelta < -8 || sourceDelta > 8 || resolution<=0 || 16%resolution!=0
       || local<0 || local+resolution>16 || local%resolution!=0)
   throw new IllegalArgumentException("uncertified source cell");
  int lo=sourceDelta*16+local,hi=lo+resolution-1;
  return hi<0?-hi:lo>15?lo-15:0;
 }
 static int required(int dx,int dz,int x,int z,int resolution){
  return Math.max(axis(dx,x,resolution),axis(dz,z,resolution));
 }
}
