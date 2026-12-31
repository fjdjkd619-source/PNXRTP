package org.powernukkitx.level.generator.populator.normal;
final class WellTargetGeometry{
 static boolean intersects(int x,int z,int cx,int cz){
  long bx=(long)cx*16,bz=(long)cz*16;return (long)x+2>=bx&&(long)x-2<=bx+15&&(long)z+2>=bz&&(long)z-2<=bz+15;
 }
 static boolean contains(int x,int y,int z,int tx,int ty,int tz){
  return Math.abs((long)tx-x)<=2&&Math.abs((long)tz-z)<=2&&(long)ty>= (long)y-1&&(long)ty<=(long)y+4;
 }
}
