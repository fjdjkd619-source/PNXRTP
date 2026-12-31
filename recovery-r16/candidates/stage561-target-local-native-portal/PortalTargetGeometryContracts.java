package org.powernukkitx.level.generator.populator.generic;
import java.util.Random;
public final class PortalTargetGeometryContracts{
 public static void main(String[] args){
  Random random=new Random(561);
  for(int i=0;i<200000;i++){
   int sx=1+random.nextInt(128),sz=1+random.nextInt(128),ox=random.nextInt(10001)-5000,oz=random.nextInt(10001)-5000,cx=ox+random.nextInt(20)-5,cz=oz+random.nextInt(20)-5;
   boolean expected=false;
   for(int x=0;x<sx;x++)if((ox*16+7+x>>4)==cx){for(int z=0;z<sz;z++)if((oz*16+7+z>>4)==cz){expected=true;break;}if(expected)break;}
   if(PortalTargetGeometry.intersects(ox,oz,sx,sz,cx,cz)!=expected)throw new AssertionError("target intersection");
   if(expected&&(cx<ox||cz<oz||cx-ox>PortalTargetGeometry.radius(sx)||cz-oz>PortalTargetGeometry.radius(sz)))throw new AssertionError("source range");
  }
  System.out.println("P121_PORTAL_TARGET_GEOMETRY_CONTRACTS PASS");
 }
}
