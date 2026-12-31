package org.powernukkitx.level.generator.populator.normal;
import java.util.SplittableRandom;
public final class WellTargetGeometryContracts{
 public static void main(String[] args){
  var r=new SplittableRandom(999);long cross=0;
  for(int i=0;i<200000;i++){
   int sx=r.nextInt(-1000000,1000000),sz=r.nextInt(-1000000,1000000),x=sx*16+r.nextInt(15),z=sz*16+r.nextInt(15);
   int cx=sx+r.nextInt(-2,3),cz=sz+r.nextInt(-2,3);boolean expected=false;
   for(int dx=-2;dx<=2;dx++)for(int dz=-2;dz<=2;dz++)if(Math.floorDiv(x+dx,16)==cx&&Math.floorDiv(z+dz,16)==cz)expected=true;
   if(WellTargetGeometry.intersects(x,z,cx,cz)!=expected)throw new AssertionError("signed source geometry");
   if(expected&&(cx!=sx||cz!=sz))cross++;
  }
  if(cross<1000)throw new AssertionError("cross coverage");
  System.out.println("P121_WELL_GEOMETRY_CONTRACT 200000 signed cross="+cross);
 }
}
