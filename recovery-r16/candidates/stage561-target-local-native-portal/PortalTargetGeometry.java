package org.powernukkitx.level.generator.populator.generic;
final class PortalTargetGeometry{
 private PortalTargetGeometry(){}
 static int radius(int extent){if(extent<=0||extent>128)throw new IllegalStateException("unsupported portal extent "+extent);return (7+extent-1)/16;}
 static boolean intersects(int ox,int oz,int sx,int sz,int cx,int cz){
  long x=(long)ox*16+7,z=(long)oz*16+7,tx=(long)cx*16,tz=(long)cz*16;
  return x<=tx+15&&x+sx-1>=tx&&z<=tz+15&&z+sz-1>=tz;
 }
}
